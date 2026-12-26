"""Run all G3 SQL, independently reconcile from raw CSVs, publish aggregate answers."""
from pathlib import Path
import argparse
import json
import os
import tempfile
import duckdb
import pandas as pd
import numpy as np
from src.pipeline import ROOT, verify_source, verify_release, sha256, require
from src.g3_independent import independent

SQL=ROOT/"sql"/"g3"
QUESTIONS=[
"Delivered orders after cleaning (all 16 weeks)",
"Net GMV by city since launch, ranked",
"Share of orders since launch that are night orders",
"Gross-GMV AOV by hour band since launch",
"On-time percentage by hour band since launch",
"Full contribution margin per order by hour band since launch, all eligible fixed costs",
"City with most negative contribution per night order",
"Night repeat rate among customers with at least one delivered night order",
"Refunded GMV as percentage of gross GMV by hour band since launch",
"Duplicate order rows removed (raw-to-canonical)",
"Raw rows timestamped in UTC",
"Night orders per assigned user by arm since launch and lift versus control",
]
MONEY=["gross_gmv","discount","delivery_fee","refunded_gmv","net_gmv","goods_revenue","net_revenue","rider_cost","packaging_cost","variable_cm","refund_commission_sensitivity"]
def connect_model(db):
    con=duckdb.connect(str(db),read_only=True)
    con.execute("SET threads=1")
    con.execute((SQL/"financial_model.sql").read_text())
    return con

def compare(actual,expected,label):
    """Check matching schemas and row order; no material currency difference hidden by rounding."""
    assert set(actual.columns)==set(expected.columns), f"{label} unequal fields: {set(actual.columns)^set(expected.columns)}"
    x=actual.reset_index(drop=True)
    y=expected[x.columns].reset_index(drop=True)
    pd.testing.assert_frame_equal(x,y,check_dtype=False,check_exact=False,atol=1e-7,rtol=1e-12,obj=label)

def validate_model(con):
    def one(q):return con.execute(q).fetchone()[0]
    assert one("SELECT COUNT(*) FROM economics")==one("SELECT COUNT(*) FROM clean_orders")
    assert one("SELECT COUNT(*)-COUNT(DISTINCT order_id) FROM economics")==0
    assert one("SELECT COUNT(*) FROM economics WHERE variable_cm IS NULL OR allocated_fixed IS NULL")==0
    assert one("SELECT COUNT(*) FROM economics WHERE hour_band='day' AND allocated_fixed<>0")==0
    assert one("SELECT SUM(fixed_cost) FROM launch_rollup WHERE city='All' AND launch_week=0")==one("SELECT SUM(night_store_cost) FROM store_nights")
    a=one("SELECT COALESCE(SUM(allocated_fixed),0) FROM launch_hourly WHERE city='All'")
    b=one("SELECT COALESCE(SUM(unallocated_fixed),0) FROM empty_night_residual")
    assert abs(float(a)+float(b)-float(one("SELECT SUM(night_store_cost) FROM store_nights")))<1e-6
    for col in ["orders","gross_gmv","discount","refunded_gmv","net_gmv","net_revenue","rider_cost","packaging_cost","fixed_cost","variable_cm","full_cm","refund_adjusted_cm"]:
        total=one(f"SELECT SUM({col}) FROM launch_rollup WHERE city='All' AND launch_week=0")
        city=one(f"SELECT SUM({col}) FROM launch_rollup WHERE city<>'All' AND launch_week=0")
        week=one(f"SELECT SUM({col}) FROM launch_rollup WHERE city='All' AND launch_week>0")
        both=one(f"SELECT SUM({col}) FROM launch_rollup WHERE city<>'All' AND launch_week>0")
        assert total==city==week==both,col

def frame_records(df):
    # JSON native values, no NaN/Infinity. Preserve exact money to four fractional INR digits.
    return json.loads(df.to_json(orient="records",double_precision=15))

def run(raw,db,evidence,g2_evidence):
    source=verify_source(raw)
    g2=verify_release(db,g2_evidence)
    con=connect_model(db)
    try:
        validate_model(con)
        expected_q,expected_a,d=independent(raw)
        # Full private row-level comparison: independent exact money units 1/10000 INR.
        sel=", ".join(f"CAST({m}*10000 AS BIGINT) AS {m}" for m in MONEY)
        sql_facts=con.execute(f"SELECT order_id,{sel} FROM economics ORDER BY order_id").df()
        pd.testing.assert_frame_equal(sql_facts.reset_index(drop=True),d[["order_id"]+MONEY].sort_values("order_id").reset_index(drop=True),check_dtype=False,check_exact=True,obj="all order economics")
        answers=[]
        for i,question in enumerate(QUESTIONS,1):
            path=SQL/"questions"/f"q{i:02}.sql"
            query=path.read_text()
            actual=con.execute(query).df()
            compare(actual,pd.DataFrame(expected_q[i]),f"Q{i:02}")
            answers.append({"id":f"Q{i:02}","question":question,"scope":"all 16 weeks" if i==1 else ("raw before cleaning" if i in [10,11] else "since launch, delivered orders"),"query_file":str(path.relative_to(ROOT)),"query":query.strip(),"result":frame_records(actual),"independent_check":"PASS"})
        analyses={}
        for name,exp in expected_a.items():
            actual=con.execute((SQL/"analysis"/f"{name}.sql").read_text()).df()
            compare(actual,exp,name)
            analyses[name]=frame_records(actual)
        report={"status":"PASS","question_count":len(answers),"order_financial_rows_compared":len(sql_facts),"aggregate_rows_compared":{k:len(v) for k,v in analyses.items()},"currency_unit":"INR, calculations exact at 1/10000 INR except ratios and allocated hourly fixed","g2_build_fingerprint":g2["build_fingerprint"],"input_sha256":source["zip_sha256"],"contract":"v1.1","notes":"Pandas recomputed from untouched CSVs; all 12 queries and city/weekly/hourly and break-even aggregates reconciled. No user-level output."}
    finally:con.close()
    evidence.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=evidence) as tmp:
        stage=Path(tmp)
        artifacts={"g3_answers.json":answers,"g3_economics.json":analyses,"g3_reconciliation.json":report}
        for name,value in artifacts.items():
            (stage/name).write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
        # Human-readable answer table plus exact SQL included in the JSON and individual files.
        lines=["# G3 — official answer table","","All currency INR. Monetary answers displayed to 2 decimals; percentages to 2 decimals; frequencies to 6 decimals. Full-precision results and exact SQL in evidence/g3_answers.json. Each query runs after sql/g3/financial_model.sql on verified G2 DuckDB.","","| ID | Question | Answer (executed) | Query | Check |","|---|---|---|---|---|"]
        for a in answers:
            def fmt(k,v):
                if isinstance(v,float):
                    if k in {"orders","city_rank","assigned_users","total_orders","night_orders","on_time_orders","night_buyers","repeat_buyers"}:return f"{v:,.0f}"
                    return f"{v:,.6f}" if k=="orders_per_assigned_user" else f"{v:,.2f}"
                if isinstance(v,int):return f"{v:,}"
                return str(v)
            pretty="<br>".join("; ".join(f"{k.replace('_',' ')}: {fmt(k,v)}" for k,v in r.items()) for r in a["result"])
            lines.append(f"| {a['id']} | {a['question']} | {pretty} | [SQL](../{a['query_file']}) | PASS |")
        lines+=["","## Exact queries",""]
        for a in answers:lines += [f"### {a['id']}","", "~~~sql",a["query"],"~~~",""]
        (stage/"g3_answer_table.md").write_text("\n".join(lines)+"\n")
        code={str(p.relative_to(ROOT)):sha256(p) for p in [ROOT/"src/g3.py",ROOT/"src/g3_independent.py",*sorted(SQL.rglob("*.sql"))]}
        manifest={"g2_build_fingerprint":g2["build_fingerprint"],"code_sha256":code,"evidence_sha256":{p.name:sha256(p) for p in sorted(stage.iterdir())},"status":"PASS"}
        (stage/"g3_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
        (evidence/"g3_manifest.json").unlink(missing_ok=True)
        for p in sorted(stage.iterdir()):
            if p.name!="g3_manifest.json":os.replace(p,evidence/p.name)
        os.replace(stage/"g3_manifest.json",evidence/"g3_manifest.json")
    print(json.dumps(report,indent=2))
    return answers,analyses,report

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir",type=Path,default=ROOT/"raw")
    ap.add_argument("--db",type=Path,default=ROOT/"private/zippto.duckdb")
    ap.add_argument("--evidence",type=Path,default=ROOT/"evidence")
    ap.add_argument("--g2-evidence",type=Path,default=ROOT/"evidence")
    args=ap.parse_args()
    run(args.raw_dir,args.db,args.evidence,args.g2_evidence)
if __name__=="__main__":main()
