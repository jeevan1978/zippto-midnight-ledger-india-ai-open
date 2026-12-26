import csv
from datetime import datetime
import json
import duckdb
import pytest
from src import pipeline
from src.reconcile import reconcile

def test_source_integrity():
    m=pipeline.verify_source(pipeline.ROOT/"raw")
    assert m["zip_sha256"]==pipeline.ZIP_SHA256
    assert len(m["members"])==9

def test_g1_independent_reconciliation(full_db):
    db,evidence=full_db
    actual=reconcile(pipeline.ROOT/"raw",db)
    sql=json.loads((evidence/"g2_pipeline_summary.json").read_text())
    assert actual["counts"]==sql["counts"]==pipeline.G1_COUNTS
    assert actual["status"]=="PASS"

def test_unique_and_row_conservation(con):
    assert pipeline.scalar(con,"SELECT count(*)=count(DISTINCT order_id) FROM canonical_events")
    assert pipeline.scalar(con,"SELECT count(*)=count(DISTINCT order_id) FROM clean_orders")
    assert pipeline.scalar(con,"SELECT count(*) FROM event_lineage")==340249
    assert pipeline.scalar(con,"SELECT count(*) FROM event_lineage WHERE NOT is_survivor")==3702
    assert pipeline.scalar(con,"SELECT count(*) FROM event_lineage WHERE is_survivor")==336547
    assert pipeline.counts(con)==pipeline.G1_COUNTS

def test_timezone_night_boundaries(con):
    examples=[
        ("2026-09-27T18:29:59Z","legacy_pos",datetime(2026,9,27,23,59,59),"day"),
        ("2026-09-27T18:30:00Z","legacy_pos",datetime(2026,9,28,0,0,0),"night"),
        ("2026-09-27T22:29:59Z","legacy_pos",datetime(2026,9,28,3,59,59),"night"),
        ("2026-09-27T22:30:00Z","legacy_pos",datetime(2026,9,28,4,0,0),"day"),
        ("2026-09-28 00:00:00","app",datetime(2026,9,28,0,0,0),"night"),
    ]
    for ts,source,expected,band in examples:
        assert con.execute("SELECT placement_ist(?,?),order_band(placement_ist(?,?))",[ts,source,ts,source]).fetchone()==(expected,band)

@pytest.mark.parametrize("ts,source",[("2026-09-28 00:00:00","legacy_pos"),("2026-09-28T00:00:00Z","app"),("not-a-date","app"),("2026-02-30 00:00:00","app"),("2026-09-28 00:00:00","unknown")])
def test_bad_timestamp_fails_closed(con,ts,source):
    assert con.execute("SELECT placement_ist(?,?)",[ts,source]).fetchone()[0] is None

def test_refund_integrity(con):
    assert con.execute("SELECT parent_refund_id('O1234567-R'),parent_refund_id('O1234567')").fetchone()==("O1234567",None)
    assert pipeline.scalar(con,"SELECT count(*) FROM refund_events")==10005
    assert pipeline.scalar(con,"SELECT count(*) FROM refund_events WHERE refunded_gmv=parent_gross_gmv")==66
    assert pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE refunded_gmv>gross_gmv")==0
    assert pipeline.scalar(con,"SELECT count(*) FROM refund_events WHERE refund_occurred_ist>=TIMESTAMP '2026-11-23'")==36
    assert pipeline.scalar(con,"SELECT count(*) FROM refund_events WHERE parent_placed_ist>=TIMESTAMP '2026-11-23'")==0
    assert pipeline.scalar(con,"SELECT sum(refunded_gmv) FROM refund_events")==pipeline.scalar(con,"SELECT sum(refunded_gmv) FROM clean_orders")

def test_clean_orders_domains(con):
    assert pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE delivered_minutes IS NULL OR promised_minutes<=0")==0
    assert pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE order_band(placed_ist)<>hour_band")==0
    assert pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE gross_gmv<=0 OR discount>gross_gmv OR net_gmv<0")==0
    assert pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE city NOT IN ('Bengaluru','Mumbai','Gurugram','Hyderabad')")==0

def test_full_spine(con):
    assert con.execute("SELECT count(*),sum(night_store_cost),sum(night_orders) FROM store_nights").fetchone()[:2]==(896,2060800)
    assert pipeline.scalar(con,"SELECT count(*) FROM store_nights WHERE night_orders=0")==0
    assert pipeline.scalar(con,"SELECT sum(night_orders) FROM store_nights")==pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE since_launch AND hour_band='night'")

def test_zero_order_spine_fixture():
    c=duckdb.connect()
    c.execute("CREATE TABLE raw_stores AS SELECT 'S' AS store_id,'Mumbai' AS city,true AS night_enabled UNION ALL SELECT 'D','Mumbai',false")
    c.execute("CREATE TABLE clean_orders AS SELECT 'S' AS store_id, DATE '2026-09-28' AS placed_date_ist,true AS since_launch,'night' AS hour_band")
    c.execute("CREATE TABLE cost_config AS SELECT 2300 AS night_store_cost")
    pipeline.run_sql(c,"04_store_nights.sql")
    assert c.execute("SELECT count(*),count(*) FILTER(WHERE night_orders=0),sum(night_store_cost) FROM store_nights").fetchone()==(56,55,128800)
    c.close()

def test_assignment_denominator(con):
    assert pipeline.scalar(con,"SELECT count(*) FROM raw_assignment")==42000
    assert pipeline.scalar(con,"SELECT count(*) FROM raw_assignment a WHERE NOT EXISTS(SELECT 1 FROM clean_orders o WHERE o.customer_id=a.customer_id AND o.since_launch AND o.hour_band='night')")==33032
    assert pipeline.scalar(con,"SELECT count(*) FROM clean_orders WHERE since_launch AND hour_band='night' AND NOT ((experiment_group='free_delivery' AND delivery_fee=0) OR (experiment_group='control' AND delivery_fee=25))")==0

def test_canonical_duplicate_conflict_fixture():
    c=duckdb.connect()
    c.execute("""CREATE TABLE normalized_events AS SELECT 1 AS raw_row_id,'O0000001' AS order_id,
       'C' AS customer_id,'S' AS store_id,'R' AS rider_id,'Mumbai' AS city,TIMESTAMP '2026-09-28' AS placed_ist,
       'DELIVERED' AS status,100.00 AS gmv,0.0 AS discount,25.0 AS delivery_fee,NULL::VARCHAR AS promo_code,
       10 AS promised_minutes,9 AS delivered_minutes,false AS is_test""")
    c.execute("INSERT INTO normalized_events SELECT 2,* EXCLUDE(raw_row_id) FROM normalized_events")
    pipeline.validate_canonical_conflicts(c)
    c.execute("UPDATE normalized_events SET gmv=101 WHERE raw_row_id=2")
    with pytest.raises(pipeline.ContractError,match="Conflicting canonical duplicate"):
        pipeline.validate_canonical_conflicts(c)
    c.close()

def test_audit_no_customer_or_order_ids(full_db):
    _,evidence=full_db
    with (evidence/"g2_audit.csv").open() as file:
        rows=list(csv.DictReader(file))
    assert len(rows)==12
    assert {r["issue"] for r in rows}>={"exact_duplicate","semantic_duplicate","test_events","refund_events","city_normalization","timestamp_normalization"}
    assert "customer_id" not in rows[0] and "order_id" not in rows[0]
    removed=sum(int(r["removed"]) for r in rows)
    assert 340249-removed==316981

def test_review_diagnostics(con):
    d=pipeline.validation_diagnostics(con)
    assert d.pop("nov23_refund_occurrences")==36
    assert d.pop("full_refunds")==66
    assert all(v==0 for v in d.values())
    assert pipeline.scalar(con,"SELECT count(*) FROM delivered_base")==pipeline.scalar(con,"SELECT count(*) FROM clean_orders")

def test_completion_manifest(full_db,tmp_path):
    db,evidence=full_db
    assert pipeline.verify_release(db,evidence)["independent_reconciliation"]=="PASS"
    import shutil
    target=tmp_path/"evidence"
    shutil.copytree(evidence,target)
    with (target/"g2_audit.csv").open("a") as f: f.write("unexpected")
    with pytest.raises(pipeline.ContractError,match="Evidence mismatch"):
        pipeline.verify_release(db,target)
