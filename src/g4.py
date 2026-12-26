"""G4 experiment, daytime halo, and four-week forecast. No user-level output."""
from pathlib import Path
import argparse
import json
import tempfile
import os
import duckdb
import pandas as pd
import numpy as np
from scipy import stats
from src.pipeline import ROOT,verify_release,verify_source,sha256
from src.g3 import connect_model
from src.g4_inference import *
from src.g4_forecast import forecast
from src.g4_independent import check_users
SQL4=ROOT/"sql/g4"

def native(x):
    if isinstance(x,np.generic):return x.item()
    raise TypeError(type(x))

def arm_balance(u):
    a=u[u.experiment_group.eq("free_delivery")];b=u[u.experiment_group.eq("control")]
    size=[len(a),len(b)]
    chi,p=stats.chisquare(size)
    cities=[]
    for city in sorted(u.city.unique()):
        x=int(a.city.eq(city).sum());y=int(b.city.eq(city).sum())
        s,pp=stats.chisquare([x,y])
        cities.append(dict(city=city,free=x,control=y,srm_chi2=s,srm_p=pp,city_indicator_smd=smd(a.city.eq(city),b.city.eq(city))))
    balance=[dict(metric=m,free_mean=a[m].mean(),control_mean=b[m].mean(),smd=smd(a[m],b[m])) for m in ["tenure_days","pre_orders","pre_gmv","pre_day_orders"]]
    return dict(assigned_users=sum(size),free_users=size[0],control_users=size[1],global_chi2=chi,global_srm_p=p,city_balance=cities,prelaunch_balance=balance,mechanism_note="Brief states random assignment 50/50 by user. Assignment algorithm/strata unavailable; SRM checks are diagnostics, not proof of randomization.")

def experiment(u,w,reps=BOOT):
    u=u.copy()
    u["active_night"]=(u.night_orders>0).astype(int)
    u["total_orders"]=u.night_orders+u.day_orders
    u["total_cm"]=u.night_cm+u.day_cm
    free=u[u.experiment_group.eq("free_delivery")];ctl=u[u.experiment_group.eq("control")]
    cols=["night_orders","night_gmv","night_cm","night_cm_refund","day_orders","day_cm","total_orders","total_cm"]
    rng=np.random.default_rng(SEED)
    ba=boot_means(free[cols],rng,reps);bb=boot_means(ctl[cols],rng,reps)
    metrics=[]
    ca,cb,d,lo,hi,p=conversion(free.night_orders,ctl.night_orders)
    metrics.append(dict(metric="night_conversion",unit="percentage points",free=ca*100,control=cb*100,difference=d*100,relative_lift_pct=rel(ca,cb),ci95=[lo*100,hi*100],p_value=p,method="Newcombe-Wilson difference CI, pooled two-proportion z test"))
    for col,unit in [("night_orders","orders/assigned user"),("night_cm","INR/assigned user"),("night_cm_refund","INR/assigned user"),("day_orders","orders/assigned user"),("day_cm","INR/assigned user"),("total_orders","orders/assigned user"),("total_cm","INR/assigned user")]:
        j=cols.index(col);metrics.append(metric(col,free[col],ctl[col],unit,ba[:,j],bb[:,j]))
    for numerator,name in [("night_gmv","night_aov"),("night_cm","night_variable_cm_per_order")]:
        j=cols.index(numerator);metrics.append(ratio_metric(name,free[numerator],free.night_orders,ctl[numerator],ctl.night_orders,ba[:,j]/ba[:,0],bb[:,j]/bb[:,0]))
    secondary=["night_conversion","night_aov","night_variable_cm_per_order"]
    idx=[i for i,m in enumerate(metrics) if m["metric"] in secondary]
    for i,p in zip(idx,holm([metrics[i]["p_value"] for i in idx])):metrics[i]["holm_secondary_p"]=p
    for m in metrics:
        m["n_free"]=len(free);m["n_control"]=len(ctl)
        m["role"]="primary" if m["metric"]=="night_orders" else "decision guardrail" if m["metric"]=="night_cm" else "secondary" if m["metric"] in secondary else "exploratory sensitivity/bonus"
    # Weekly fixed assignment denominator, pointwise intervals, paired early-late change.
    weekly=[]
    for week in range(1,9):
        v=w[w.week==week];aa=v[v.experiment_group.eq("free_delivery")];bb_=v[v.experiment_group.eq("control")]
        row={"week":week,"frequency":metric("night_orders",aa.night_orders,bb_.night_orders,"orders/assigned user"),"variable_cm":metric("night_cm",aa.night_cm,bb_.night_cm,"INR/assigned user")}
        aa_,bb_,d,l,h,p=conversion(aa.night_orders,bb_.night_orders)
        row["conversion"]={"free_pct":100*aa_,"control_pct":100*bb_,"difference_pp":100*d,"ci95_pp":[100*l,100*h],"p_value":p}
        weekly.append(row)
    wide=w.pivot(index=["customer_id","experiment_group"],columns="week",values="night_orders")
    # Define first two vs final two weeks before viewing effects; user-level within-person changes.
    change=wide[[7,8]].mean(axis=1)-wide[[1,2]].mean(axis=1)
    nov=metric("late_minus_early_treatment_effect",change.xs("free_delivery",level="experiment_group"),change.xs("control",level="experiment_group"),"orders/assigned user/week")
    nov["relative_lift_pct"]=None
    nov["note"]="Difference in weekly treatment effects (weeks 7–8 minus weeks 1–2); paired within user, then independent arms; late vs early preselected, not proof of durability beyond eight weeks."
    # City effects are exploratory, assigned city pre-treatment. Fixed cost accounting separately.
    city=[]
    for c in sorted(u.city.unique()):
        aa=free[free.city==c];bb_=ctl[ctl.city==c]
        city.append(dict(city=c,n_free=len(aa),n_control=len(bb_),frequency=metric("night_orders",aa.night_orders,bb_.night_orders,"orders/assigned user"),variable_cm=metric("night_cm",aa.night_cm,bb_.night_cm,"INR/assigned user")))
    # Descriptive buyer cohort; prelaunch difference shows self-selection, not halo causality.
    cohort=[]
    for buyer,v in u.groupby(u.night_orders.gt(0)):
        cohort.append(dict(cohort="night_buyer" if buyer else "no_night_order",users=len(v),pre_day_orders_per_user_week=v.pre_day_orders.mean()/8,post_day_orders_per_user_week=v.day_orders.mean()/8,day_change_per_user_week=(v.day_orders-v.pre_day_orders).mean()/8))
    buyer_intensity=[{"experiment_group":name,"night_buyers":int((x.night_orders>0).sum()),"orders_per_night_buyer":float(x.night_orders.sum()/(x.night_orders>0).sum())} for name,x in u.groupby("experiment_group")]
    # Illustrative policy extrapolation under stable treatment/mixture and no interference.
    freq=next(m for m in metrics if m["metric"]=="night_orders")
    cm=next(m for m in metrics if m["metric"]=="night_cm")
    scenario={"variable_cm_difference_scaled_to_current_free_users":cm["difference"]*len(free),"incremental_orders_scaled_to_current_free_users":freq["difference"]*len(free),"variable_cm_difference_per_incremental_order":cm["difference"]/freq["difference"],"note":"Point-estimate scaling, not realized incremental cash loss or a measured post-waiver switch; assumes stable effects, no interference or transition effects."}
    return dict(metrics=metrics,weekly=weekly,novelty=nov,city_exploratory=city,daytime_cohort=cohort,buyer_intensity=buyer_intensity,policy_scenario=scenario,bootstrap={"seed":SEED,"replicates":reps,"method":"within-arm whole-user resamples, percentile intervals; Welch tests for means, ratio delta tests for ratio, Newcombe for conversion"},notes="Absolute differences free minus control. Relative lifts with negative baselines not interpreted as improvement. Weekly CIs pointwise; no simultaneous bands. Frequency primary, variable CM/user guardrail, secondary Holm family as marked. Daytime and total outcomes exploratory.")

def cost_accounting(u,con):
    fixed=con.execute("SELECT city,SUM(night_store_cost) AS fixed_cost FROM store_nights GROUP BY city").df().set_index("city").fixed_cost
    results=[]
    for (city,arm),x in u.groupby(["city","experiment_group"]):
        n=x.night_orders.sum();var=x.night_cm.sum();share=len(x)/(u.city==city).sum()
        realized=x.night_realized_fixed.sum();standard=float(fixed[city])*share
        results.append(dict(city=city,experiment_group=arm,assigned_users=len(x),night_orders=int(n),variable_cm=var,variable_cm_per_order=var/n if n else None,
                            actual_order_share_fixed=realized,standardized_assigned_city_fixed=standard,actual_order_share_full_cm=var-realized,standardized_full_cm=var-standard,
                            standardized_full_cm_per_order=(var-standard)/n if n else None))
    assert abs(sum(r["standardized_assigned_city_fixed"] for r in results)-fixed.sum())<1e-6
    # All actual eligible nights have orders. If not, add separate unallocated residual instead of losing cost.
    residual=con.execute("SELECT COALESCE(SUM(night_store_cost),0) FROM store_nights WHERE night_orders=0").fetchone()[0]
    assert abs(sum(r["actual_order_share_fixed"] for r in results)+float(residual)-float(fixed.sum()))<1e-6
    totals=[]
    for arm in ["control","free_delivery"]:
        rr=[r for r in results if r["experiment_group"]==arm]
        t={k:sum(r[k] for r in rr) for k in ["assigned_users","night_orders","variable_cm","actual_order_share_fixed","standardized_assigned_city_fixed","actual_order_share_full_cm","standardized_full_cm"]}
        t["experiment_group"]=arm
        for k in ["variable_cm","actual_order_share_full_cm","standardized_full_cm"]:
            t[k+"_per_order"]=t[k]/t["night_orders"] if t["night_orders"] else None
        totals.append(t)
    late=con.execute((SQL4/"late_paid_diagnostic.sql").read_text()).df()
    sla=con.execute("SELECT experiment_group,COUNT(*) AS orders,100.0*COUNT(*) FILTER(WHERE on_time)/COUNT(*) AS on_time_pct FROM economics WHERE since_launch AND hour_band='night' GROUP BY experiment_group ORDER BY experiment_group").df()
    return dict(city_arm=results,arm_totals=totals,late_paid_city_accounting=late.to_dict("records"),night_sla_by_arm=sla.to_dict("records"),actual_order_share_residual_fixed=float(residual),notes="Accounting allocations only: fixed store cost by actual order shares and separately prespecified preassigned city shares; not a causal cost effect.")

def run(raw,db,evidence,g2_evidence,reps=BOOT):
    verify_source(raw);g2=verify_release(db,g2_evidence)
    g3_manifest=json.loads((g2_evidence/"g3_manifest.json").read_text())
    assert g3_manifest["g2_build_fingerprint"]==g2["build_fingerprint"]
    for name,digest in g3_manifest["evidence_sha256"].items():assert sha256(g2_evidence/name)==digest
    con=connect_model(db)
    try:
        u=con.execute((SQL4/"user_metrics.sql").read_text()).df()
        w=con.execute((SQL4/"user_week.sql").read_text()).df()
        daily=con.execute((SQL4/"daily_demand.sql").read_text()).df()
        assert len(u)==u.customer_id.nunique()==42000
        assert len(w)==len(u)*8 and not w.duplicated(["customer_id","week"]).any()
        assert not u.isna().any().any() and not w.isna().any().any()
        assert u.night_orders.sum()==w.night_orders.sum()==daily.night_orders.sum()==29343
        assert abs(u.night_cm.sum()-w.night_cm.sum())<1e-6
        assert u.day_orders.sum()==144383
        assert (con.execute("SELECT count(*) FROM clean_orders WHERE since_launch AND hour_band='night' AND ((experiment_group='free_delivery' AND delivery_fee<>0) OR (experiment_group='control' AND delivery_fee<>25))").fetchone()[0])==0
        distinct=con.execute("SELECT count(DISTINCT assigned_at) FROM raw_assignment").fetchone()[0]
        assert distinct==1
        assert (u.tenure_days>=0).all()
        independent=check_users(raw,u,w,daily)
        balance=arm_balance(u); exp=experiment(u,w,reps);acct=cost_accounting(u,con);fc=forecast(daily)
        # Reconcile published G3 official Q12 and margin before release.
        g3=json.loads((g2_evidence/"g3_answers.json").read_text())
        q12={r["experiment_group"]:r for r in g3[11]["result"]}
        for arm,x in u.groupby("experiment_group"):
            assert len(x)==q12[arm]["assigned_users"] and x.night_orders.sum()==q12[arm]["night_orders"]
            assert abs(x.night_orders.mean()-q12[arm]["orders_per_assigned_user"])<1e-12
        g3eco=json.loads((g2_evidence/"g3_economics.json").read_text())
        night=next(x for x in g3eco["rollup"] if x["city"]=="All" and x["hour_band"]=="night" and x["launch_week"]==0)
        assert abs(u.night_cm.sum()-night["variable_cm"])<1e-7
        release={"g2_build_fingerprint":g2["build_fingerprint"],"g3_evidence_sha256":sha256(g2_evidence/"g3_manifest.json"),"assigned_user_rows":len(u),"private_week_rows":len(w),"g3_reconciliation":"PASS","independent_pandas":independent,"seed":SEED,"bootstrap_reps":reps}
    finally:con.close()
    evidence.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=evidence) as t:
        temp=Path(t)
        for name,v in {"g4_balance.json":balance,"g4_experiment.json":exp,"g4_cost_accounting.json":acct,"g4_forecast.json":fc,"g4_reconciliation.json":release}.items():
            (temp/name).write_text(json.dumps(v,indent=2,allow_nan=False,default=native)+"\n")
        manifest={"code_sha256":{str(p.relative_to(ROOT)):sha256(p) for p in [ROOT/"src/g4.py",ROOT/"src/g4_inference.py",ROOT/"src/g4_forecast.py",ROOT/"src/g4_independent.py",*sorted(SQL4.glob("*.sql"))]},"evidence_sha256":{p.name:sha256(p) for p in sorted(temp.iterdir())},"g3_manifest_sha256":release["g3_evidence_sha256"],"status":"PASS"}
        (temp/"g4_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
        (evidence/"g4_manifest.json").unlink(missing_ok=True)
        for p in sorted(temp.iterdir()):
            if p.name!="g4_manifest.json":os.replace(p,evidence/p.name)
        os.replace(temp/"g4_manifest.json",evidence/"g4_manifest.json")
    print(json.dumps(release,indent=2))
    return balance,exp,acct,fc

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("--raw-dir",type=Path,default=ROOT/"raw");ap.add_argument("--db",type=Path,default=ROOT/"private/zippto.duckdb");ap.add_argument("--evidence",type=Path,default=ROOT/"evidence")
    args=ap.parse_args();run(args.raw_dir,args.db,args.evidence,args.evidence)
if __name__=="__main__":main()
