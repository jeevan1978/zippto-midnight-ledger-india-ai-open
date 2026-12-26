"""One-time private-to-aggregate dashboard build; output contains no IDs or row-level data."""
from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd
from src.g3 import connect_model,frame_records
from src.pipeline import ROOT,verify_release,sha256

SQL=ROOT/"sql/g5"
OUT=ROOT/"dashboard"/"snapshot.json"
K=5 # minimum distinct buyers for every nonempty published atomic hour cell
ADDITIVE=["orders","on_time_orders","gross_gmv","discount","refunded_gmv","net_gmv","delivery_fee","goods_revenue","net_revenue","rider_cost","packaging_cost","variable_cm","fixed_cost","refund_commission_sensitivity"]

def repeat_cube(users):
    """Exact numerator/denominator for every contiguous interval and band, per disjoint city/arm."""
    results=[]
    for (city,arm),d in users.groupby(["city","arm"],sort=True):
        for band in ["all","day","night"]:
            v=d if band=="all" else d[d.band==band]
            if v.empty: counts=np.zeros((0,16),dtype=np.int64)
            else:
                counts=v.pivot_table(index="customer_id",columns="week",values="orders",aggfunc="sum",fill_value=0).reindex(columns=range(1,17),fill_value=0).to_numpy(dtype=np.int64)
            prefix=np.column_stack([np.zeros(len(counts),dtype=np.int64),counts.cumsum(axis=1)])
            for start in range(1,17):
                for end in range(start,17):
                    x=prefix[:,end]-prefix[:,start-1]
                    results.append([city,arm,band,start,end,int((x>0).sum()),int((x>=2).sum())])
    return results

def build():
    g2=verify_release(ROOT/"private/zippto.duckdb",ROOT/"evidence")
    evidence=ROOT/"evidence"
    for gate in ["g3","g4"]:
        m=json.loads((evidence/f"{gate}_manifest.json").read_text())
        for p,d in m["evidence_sha256"].items():assert sha256(evidence/p)==d
    c=connect_model(ROOT/"private/zippto.duckdb")
    try:
        # Distinct customer groups are disjoint; sum repeat counts across city and assignment arm only.
        assert c.execute("SELECT COUNT(*) FROM (SELECT customer_id FROM economics GROUP BY customer_id HAVING COUNT(DISTINCT city)>1 OR COUNT(DISTINCT experiment_group)>1)").fetchone()[0]==0
        # Current dataset has no empty store-night. Fail closed for a future dataset until residual allocation is implemented.
        assert c.execute("SELECT COUNT(*) FROM empty_night_residual").fetchone()[0]==0
        cells=c.execute((SQL/"hourly_cube.sql").read_text()).df()
        assert cells.privacy_buyers.min()>=K
        min_buyers=int(cells.privacy_buyers.min())
        cells=cells.drop(columns="privacy_buyers")
        users=c.execute((SQL/"repeat_private.sql").read_text()).df()
        repeat=repeat_cube(users)
        r=pd.DataFrame(repeat,columns=["city","arm","band","start","end","buyers","repeat_buyers"])
        assert r.query("buyers>0").buyers.min()>=K
        # Check random filter slices vs direct SQL. Independent of repeat pivot logic.
        rng=np.random.default_rng(20261221); filters_checked=0
        for i in range(36):
            city=list(sorted(cells.city.unique()))[i%4]
            arm=["control","free_delivery"][i%2]
            band=["all","day","night"][i%3]
            start=int(rng.integers(1,17));end=int(rng.integers(start,17))
            wh="city=? AND experiment_group=? AND launch_week+8 BETWEEN ? AND ?"+(" AND hour_band=?" if band!="all" else "")
            args=[city,arm,start,end]+([band] if band!="all" else [])
            sql=c.execute(f"SELECT COUNT(*),COALESCE(SUM(gross_gmv),0),COALESCE(SUM(variable_cm),0),COALESCE(SUM(allocated_fixed),0) FROM economics WHERE {wh}",args).fetchone()
            x=cells[(cells.city==city)&(cells.arm==arm)&cells.week.between(start,end)]
            if band!="all":x=x[x.band==band]
            assert int(x.orders.sum())==sql[0]
            assert np.allclose([x.gross_gmv.sum(),x.variable_cm.sum(),x.fixed_cost.sum()],list(map(float,sql[1:])),rtol=0,atol=1e-6)
            z=c.execute(f"SELECT COUNT(*),COUNT(*) FILTER(WHERE n>=2) FROM (SELECT customer_id,COUNT(*) n FROM economics WHERE {wh} GROUP BY customer_id)",args).fetchone()
            v=r.query("city==@city and arm==@arm and band==@band and start==@start and end==@end").iloc[0]
            assert (v.buyers,v.repeat_buyers)==z
            filters_checked+=1
        g3=json.loads((evidence/"g3_economics.json").read_text())
        for row in g3["rollup"]:
            if row["city"]!="All" or row["launch_week"]!=0:continue
            x=cells[(cells.week>=9)&(cells.band==row["hour_band"])]
            for name in ["orders","gross_gmv","net_gmv","variable_cm","fixed_cost"]:
                assert abs(float(x[name].sum())-float(row[name]))<1e-6
        assert cells.orders.sum()==316981
        q8=r.query("band=='night' and start==9 and end==16")[["buyers","repeat_buyers"]].sum()
        assert tuple(q8)==(8968,7687)
    finally:c.close()
    out={"schema":"g5-1","contract":"v1.1","dataset_sha256":g2["input_sha256"] if "input_sha256" in g2 else json.loads((evidence/"g3_reconciliation.json").read_text())["input_sha256"],"g2_fingerprint":g2["build_fingerprint"],
         "data_window":{"first":"2026-08-03","last":"2026-11-22","launch":"2026-09-28"},
         "cells":frame_records(cells),"repeat_columns":list(r.columns),"repeat":repeat,
         "validation":{"status":"PASS","orders":int(cells.orders.sum()),"atomic_cells":len(cells),"repeat_cells":len(repeat),"min_atomic_distinct_buyers":min_buyers,"privacy_threshold":K,"direct_sql_slices_checked":filters_checked,"exact_repeat_disjoint_city_arm":True,"empty_store_nights":0,"note":"No user-grain export; aggregate minimum cell check is not a formal differential privacy guarantee."},
         "evidence_hashes":{p.name:sha256(p) for p in sorted(evidence.glob("g[234]*")) if p.is_file()}}
    OUT.write_text(json.dumps(out,separators=(",",":"),allow_nan=False)+"\n")
    print(out["validation"]);print("bytes",OUT.stat().st_size)
    return out
if __name__=="__main__":build()
