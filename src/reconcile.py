"""Independent pandas recomputation: compare all events/facts and every G1 count.

Read-only on the private source and DB; outputs only assertions and aggregate status.
No pipeline SQL reused for pandas transforms, no copying SQL materialized results as inputs.
"""
from pathlib import Path
import argparse
import json
import os
import duckdb
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
def paise(x):
    return np.rint(x.astype(float)*100).astype("int64")
def compare_frames(expected, observed, key, label):
    a=expected.sort_values(key).reset_index(drop=True)
    b=observed.sort_values(key).reset_index(drop=True)
    pd.testing.assert_frame_equal(a,b,check_dtype=False,check_exact=True,obj=label)
def reconcile(raw:Path, db:Path):
    o=pd.read_csv(raw/"orders.csv",keep_default_na=True)
    cities={"Bangalore":"Bengaluru","BLR":"Bengaluru","bengaluru ":"Bengaluru","Bombay":"Mumbai","mumbai":"Mumbai",
            "Gurgaon":"Gurugram","gurugram":"Gurugram","Hyd":"Hyderabad","hyderabad ":"Hyderabad"}
    c=pd.read_csv(raw/"customers.csv")
    a=pd.read_csv(raw/"experiment_assignment.csv")
    stores=pd.read_csv(raw/"stores.csv")
    utc=o.source_system.eq("legacy_pos")
    assert utc.equals(o.created_at.str.endswith("Z"))
    raw_naive=pd.to_datetime(o.created_at.str.slice(0,10)+" "+o.created_at.str.slice(11,19),format="%Y-%m-%d %H:%M:%S")
    # Alternate independent explicit tz localization to Asia/Kolkata.
    ts=pd.Series(pd.NaT,index=o.index,dtype="datetime64[ns]")
    ts.loc[utc]=pd.to_datetime(o.loc[utc,"created_at"],utc=True).dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    ts.loc[~utc]=pd.to_datetime(o.loc[~utc,"created_at"],format="%Y-%m-%d %H:%M:%S")
    x=o.assign(raw_row_id=np.arange(1,len(o)+1),city=o.city.replace(cities),placed_ist=ts).drop(columns=["created_at","source_system"])
    for column in ["gmv","discount","delivery_fee"]:
        x[column]=paise(x[column])
    p=x.drop(columns="raw_row_id")
    assert not p.drop_duplicates().order_id.duplicated().any()
    canon=x.drop_duplicates("order_id",keep="first")
    nt=canon.loc[~canon.is_test]
    d=nt.loc[nt.status.eq("DELIVERED")].copy()
    f=nt.loc[nt.status.eq("REFUNDED")].copy()
    f["order_id"]=f.order_id.str.removesuffix("-R")
    assert f.order_id.is_unique and f.order_id.isin(d.order_id).all()
    refund=f.set_index("order_id")
    d["refund_paise"]=-d.order_id.map(refund.gmv).fillna(0).astype("int64")
    d["net_paise"]=d.gmv-d.refund_paise
    d["experiment_group"]=d.customer_id.map(a.set_index("customer_id").experiment_group)
    d["hour_band"]=np.where(d.placed_ist.dt.hour<4,"night","day")
    launch=pd.Timestamp("2026-09-28")
    d["since_launch"]=d.placed_ist.ge(launch)
    d["launch_week"]=(d.placed_ist.dt.normalize()-launch).dt.days//7+1
    d["on_time"]=d.delivered_minutes.le(d.promised_minutes)
    f["parent_placed_ist"]=f.order_id.map(d.set_index("order_id").placed_ist)
    nights=pd.date_range("2026-09-28","2026-11-22")
    sn=pd.MultiIndex.from_product([stores.loc[stores.night_enabled,"store_id"],nights],names=["store_id","date_ist"]).to_frame(index=False)
    night=d[d.since_launch & d.hour_band.eq("night")].assign(date_ist=lambda z:z.placed_ist.dt.normalize())
    actual=night.groupby(["store_id","date_ist"]).size().rename("night_orders")
    sn=sn.join(actual,on=["store_id","date_ist"]).fillna({"night_orders":0})
    sn["night_orders"]=sn.night_orders.astype("int64")
    sn["night_store_cost"]=2300
    con=duckdb.connect(str(db),read_only=True)
    try:
        cn=con.execute("""SELECT raw_row_id,order_id,customer_id,store_id,rider_id,city,placed_ist,status,
            cast(gmv*100 AS BIGINT) AS gmv,cast(discount*100 AS BIGINT) AS discount,
            cast(delivery_fee*100 AS BIGINT) AS delivery_fee,promo_code,promised_minutes,delivered_minutes,is_test
            FROM canonical_events""").df()
        compare_frames(canon[cn.columns],cn,"order_id","all canonical events including retained raw ordinals")
        facts=con.execute("""SELECT order_id,customer_id,store_id,rider_id,city,placed_ist,
             cast(gross_gmv*100 AS BIGINT) AS gmv,cast(discount*100 AS BIGINT) AS discount,
             cast(delivery_fee*100 AS BIGINT) AS delivery_fee,cast(refunded_gmv*100 AS BIGINT) AS refund_paise,
             cast(net_gmv*100 AS BIGINT) AS net_paise,experiment_group,hour_band,since_launch,launch_week,
             promised_minutes,delivered_minutes,on_time
             FROM clean_orders""").df()
        compare_frames(d[facts.columns],facts,"order_id","all clean facts")
        actual_refunds=con.execute("""SELECT order_id,parent_placed_ist,refund_occurred_ist,
            cast(refunded_gmv*100 AS BIGINT) AS refund_paise FROM refund_events""").df()
        p_ref=f[["order_id","parent_placed_ist","placed_ist","gmv"]].rename(columns={"placed_ist":"refund_occurred_ist","gmv":"refund_paise"}).copy()
        p_ref["refund_paise"]=-p_ref.refund_paise
        compare_frames(p_ref,actual_refunds,"order_id","all linked refund events")
        sn_db=con.execute("SELECT store_id,cast(date_ist AS TIMESTAMP) AS date_ist,night_orders,cast(night_store_cost AS INTEGER) AS night_store_cost FROM store_nights").df()
        compare_frames(sn[sn_db.columns],sn_db,["store_id","date_ist"],"complete store-night spine")
    finally:
        con.close()
    exact=int(o.duplicated().sum())
    return {"status":"PASS","canonical_rows_compared":len(canon),"delivered_rows_compared":len(d),"refund_rows_compared":len(f),
            "store_nights_compared":len(sn),"comparisons":"all canonical fields including survivor ordinal, all key delivered metrics and assignment, all refund parent timestamps/amounts, all store-night dates/counts/costs",
            "counts":{"raw_rows":len(o),"exact_duplicate_rows":exact,"semantic_duplicate_rows":len(o)-len(canon)-exact,
             "duplicate_rows":len(o)-len(canon),"canonical_events":len(canon),"raw_test_rows":int(o.is_test.sum()),
             "canonical_test_events":int(canon.is_test.sum()),"non_test_events":len(nt),"cancelled_events":int(nt.status.eq("CANCELLED").sum()),
             "refund_events":len(f),"delivered_orders":len(d),"raw_utc_rows":int(utc.sum()),
             "raw_city_alias_rows":int(o.city.isin(cities).sum()),"raw_night_band_flips":int(((raw_naive.dt.hour<4)!=(ts.dt.hour<4)).sum()),
             "refund_band_flips":int(((f.placed_ist.dt.hour<4)!=(f.parent_placed_ist.dt.hour<4)).sum()),
             "refund_launch_flips":int((f.placed_ist.ge(launch)!=f.parent_placed_ist.ge(launch)).sum()),
             "eligible_store_nights":len(sn),"empty_store_nights":int(sn.night_orders.eq(0).sum()),
             "fixed_store_cost_inr":int(sn.night_store_cost.sum()),"assigned_users":len(a),
             "free_users":int(a.experiment_group.eq("free_delivery").sum()),"control_users":int(a.experiment_group.eq("control").sum()),
             "raw_refund_events":int(o.status.eq("REFUNDED").sum())}}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir",type=Path,default=ROOT/"raw")
    ap.add_argument("--db",type=Path,default=ROOT/"private"/"zippto.duckdb")
    ap.add_argument("--summary",type=Path,default=ROOT/"evidence"/"g2_pipeline_summary.json")
    ap.add_argument("--output",type=Path,default=ROOT/"evidence"/"g2_independent_reconciliation.json")
    args=ap.parse_args()
    result=reconcile(args.raw_dir,args.db)
    sql=json.loads(args.summary.read_text())
    assert result["counts"]==sql["counts"]==sql["g1_expected"],"G1, SQL and independent pandas counts differ"
    result["g1_and_sql_count_match"]="PASS"
    temp=args.output.with_suffix(".json.tmp"); temp.write_text(json.dumps(result,indent=2)+"\n"); os.replace(temp,args.output)
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
