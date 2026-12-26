import json
import numpy as np
import pandas as pd
import pytest
from src.pipeline import ROOT
from src.g4 import run
from src.g3 import run as run_g3
from src.g4_inference import conversion,welch,ratio_delta,boot_means,holm,SEED
from src.g4_forecast import predict,forecast

@pytest.fixture(scope="module")
def result(full_db,tmp_path_factory):
    db,g2=full_db
    # Recompute G3 in the temporary fixture so its manifest references the
    # locally built G2 fingerprint on both Windows and POSIX.
    run_g3(ROOT/"raw",db,g2,g2)
    target=tmp_path_factory.mktemp("g4")
    out=run(ROOT/"raw",db,target,g2,500) # reduced resamples for test speed; production 5,000
    return out,target

def test_full_user_reconciliation(result):
    (b,e,c,f),target=result
    assert b["assigned_users"]==42000
    assert b["global_srm_p"]==pytest.approx(.338879239207488)
    r=json.loads((target/"g4_reconciliation.json").read_text())
    assert r["independent_pandas"]=={"user_rows":42000,"user_week_rows":336000,"daily_city_rows":224,"status":"PASS"}
    assert r["g3_reconciliation"]=="PASS"

def test_experiment_decision(result):
    (_,e,c,_),_=result
    m={x["metric"]:x for x in e["metrics"]}
    assert m["night_orders"]["difference"]==pytest.approx(.09657667465393)
    assert m["night_orders"]["ci95"][0]>0
    assert m["night_cm"]["ci95"][1]<0
    assert m["night_conversion"]["ci95"][0]<0<m["night_conversion"]["ci95"][1]
    assert m["night_aov"]["ci95"][0]<0<m["night_aov"]["ci95"][1]
    assert m["day_orders"]["ci95"][0]<0<m["day_orders"]["ci95"][1]
    assert e["novelty"]["ci95"][1]<0
    assert len(e["weekly"])==8
    assert sum(x["standardized_assigned_city_fixed"] for x in c["arm_totals"])==pytest.approx(2060800)

def test_conversion_zero_buyers_denominator():
    a,b,d,lo,hi,p=conversion([0,0,2,1],[0,0,0,1])
    assert (a,b,d)==(.5,.25,.25)
    assert lo<d<hi and 0<=p<=1

def test_welch_constant_and_holm():
    assert welch([1,1],[1,1])==(0,0,0,1)
    assert holm([.01,.04,.03])==pytest.approx([.03,.06,.06])

def test_ratio_no_orders_and_cluster_units():
    assert ratio_delta([0,0],[0,0],[5,5],[1,1]) is None
    a,b,d,*_=ratio_delta([0,200],[0,2],[100,0],[1,0])
    assert (a,b,d)==(100,100,0)

def test_bootstrap_deterministic_and_whole_users():
    x=np.array([[0,0],[1,10],[2,20]])
    a=boot_means(x,np.random.default_rng(SEED),100)
    b=boot_means(x,np.random.default_rng(SEED),100)
    np.testing.assert_array_equal(a,b)
    np.testing.assert_allclose(a[:,0]*10,a[:,1])

def test_seasonal_forecast_no_leakage():
    x=np.arange(28*2).reshape(28,2)
    p=predict(x,14,"seasonal_naive")
    np.testing.assert_array_equal(p[:7],x[-7:])
    np.testing.assert_array_equal(p[7:],x[-7:])

def test_forecast_temporal_holdout_and_coherence(result):
    (_,_,_,f),_=result
    assert f["refit_days"]==56 and f["selected_model"]=="weekday_trend"
    assert len(f["forecast_daily"])==112
    for w in range(1,5):
        rr=[r for r in f["forecast_weekly"] if r["week"]==w]
        assert sum(r["point_orders"] for r in rr if r["city"]!="All")==pytest.approx(next(r["point_orders"] for r in rr if r["city"]=="All"))
    assert f["untouched_holdout"]["scores"]["weekday_trend"]["city_day_wape_pct"]>f["untouched_holdout"]["scores"]["seasonal_naive"]["city_day_wape_pct"]

def test_forecast_missing_calendar_fails_closed():
    dates=pd.date_range("2026-09-28",periods=55)
    d=pd.DataFrame([(c,dt,3,4) for c in ["A","B","C","D"] for dt in dates],columns=["city","date_ist","night_orders","eligible_stores"])
    with pytest.raises(AssertionError):forecast(d)

def test_late_paid_and_buyer_intensity(result):
    (_,e,c,_),_=result
    assert sum(r["night_buyers"] for r in e["buyer_intensity"])==8968
    assert len(c["late_paid_city_accounting"])==4
    assert sum(x["orders"] for x in c["night_sla_by_arm"])==29343
    assert all(0<=x["on_time_pct"]<=100 for x in c["night_sla_by_arm"])
