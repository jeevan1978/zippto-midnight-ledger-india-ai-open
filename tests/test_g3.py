import duckdb
import pytest
from decimal import Decimal
from src.g3 import connect_model, run, validate_model, SQL
from src.pipeline import ROOT

@pytest.fixture(scope="module")
def g3_full(full_db,tmp_path_factory):
    db,g2e=full_db
    return run(ROOT/"raw",db,tmp_path_factory.mktemp("g3"),g2e)

def test_full_independent_g3(g3_full):
    answers,analyses,report=g3_full
    assert report["status"]=="PASS"
    assert report["question_count"]==12
    assert report["order_financial_rows_compared"]==316981
    assert report["aggregate_rows_compared"]=={"rollup":90,"hourly":110,"empty_nights":0,"break_even":5,"hourly_coverage":120}
    assert all(x["independent_check"]=="PASS" for x in answers)

def test_actual_q6_q7_and_q12(g3_full):
    a,_,_=g3_full
    band={x["hour_band"]:x for x in a[5]["result"]}
    assert band["night"]["cm_per_order"]==pytest.approx(-21.521774515216578)
    assert band["day"]["cm_per_order"]==pytest.approx(97.17427785265578)
    assert a[6]["result"][0]["city"]=="Hyderabad"
    arms={x["experiment_group"]:x for x in a[11]["result"]}
    assert sum(x["assigned_users"] for x in arms.values())==42000
    assert arms["free_delivery"]["lift_vs_control_pct"]==pytest.approx(14.8549978189)

def test_actual_fixed_and_threshold(g3_full):
    _,a,_=g3_full
    total=next(x for x in a["break_even"] if x["city"]=="All")
    assert total["fixed_cost"]==2060800
    assert total["required_total_orders"]==42308
    assert total["additional_orders"]==12965
    assert total["refund_adjusted_required_orders"]==44929
    for r in a["break_even"]:
        vc=Decimal(str(r["variable_cm"]))
        fixed=Decimal(str(r["fixed_cost"]))
        n=Decimal(str(r["orders"]))
        required=Decimal(str(r["required_total_orders"]))
        assert (required-1)*vc < fixed*n <= required*vc

def test_hour_coverage(g3_full):
    _,a,_=g3_full
    empty=[r for r in a["hourly_coverage"] if r["orders"]==0]
    assert len(empty)==10
    assert {r["hour"] for r in empty}=={4,5}
    assert all(r["allocated_cm_per_order"] is None for r in empty)

@pytest.fixture
def synthetic():
    c=duckdb.connect()
    c.execute("""
      CREATE TABLE clean_orders(order_id VARCHAR, customer_id VARCHAR,store_id VARCHAR,city VARCHAR,
        placed_date_ist DATE,placed_hour_ist INTEGER,hour_band VARCHAR,since_launch BOOLEAN,launch_week INT,
        gross_gmv DECIMAL(16,2),discount DECIMAL(16,2),delivery_fee DECIMAL(16,2),refunded_gmv DECIMAL(16,2),net_gmv DECIMAL(16,2),on_time BOOLEAN);
      CREATE TABLE raw_rider_cost AS SELECT 0 AS hour,58::DECIMAL(16,2) rider_cost_per_order UNION ALL SELECT 1,58;
      CREATE TABLE cost_config AS SELECT 7::DECIMAL(16,2) packaging_cost,0.22::DECIMAL(10,4) gross_margin_on_goods;
      CREATE TABLE store_nights(store_id VARCHAR,city VARCHAR,date_ist DATE,launch_week INT,night_orders INT,night_store_cost DECIMAL(16,2));
      INSERT INTO store_nights VALUES ('S0','Empty','2026-09-28',1,0,2300),('S1','Negative','2026-09-28',1,1,2300),('S2','Profitable','2026-09-28',1,2,2300);
      INSERT INTO clean_orders VALUES
      ('A','u1','S1','Negative','2026-09-28',0,'night',true,1,100,10,0,0,100,true),
      ('B','u2','S2','Profitable','2026-09-28',0,'night',true,1,10000,0,25,10,9990,true),
      ('C','u2','S2','Profitable','2026-09-28',1,'night',true,1,10000,0,25,0,10000,true);
    """)
    c.execute((SQL/"financial_model.sql").read_text())
    yield c
    c.close()

def test_empty_store_night_keeps_cost_and_null_margin(synthetic):
    c=synthetic
    assert c.execute("SELECT orders,fixed_cost,full_cm,cm_per_order FROM launch_rollup WHERE city='Empty' AND launch_week=0").fetchone()==(0,Decimal(2300),Decimal(-2300),None)
    assert c.execute("SELECT empty_nights,unallocated_fixed FROM empty_night_residual").fetchone()==(1,Decimal(2300))
    assert c.execute("SELECT required_total_orders,additional_orders FROM break_even WHERE city='Empty'").fetchone()==(None,None)

def test_negative_variable_margin_unattainable(synthetic):
    assert synthetic.execute("SELECT variable_cm,required_total_orders,additional_orders FROM break_even WHERE city='Negative'").fetchone()==(Decimal("-45.2"),None,None)
    assert synthetic.execute("SELECT demand_threshold(2300,0,3)").fetchone()[0] is None

def test_profitable_slice_and_exact_threshold(synthetic):
    assert synthetic.execute("SELECT required_total_orders,additional_orders FROM break_even WHERE city='Profitable'").fetchone()==(2,0)
    assert synthetic.execute("SELECT demand_threshold(2300,230,1),demand_threshold(2300.0001,230,1)").fetchone()==(10,11)

def test_filter_invariant_hour_cost(synthetic):
    c=synthetic
    assert c.execute("SELECT allocated_fixed FROM economics WHERE city='Profitable' AND placed_hour_ist=1").fetchone()[0]==1150
    assert c.execute("SELECT SUM(allocated_fixed) FROM economics").fetchone()[0]==4600
    validate_model(c)

def test_sla_and_discount_domain(full_db):
    db,_=full_db
    c=connect_model(db)
    try:
        assert c.execute("SELECT count(*) FROM clean_orders WHERE discount<0 OR discount>gross_gmv OR delivered_minutes IS NULL OR promised_minutes IS NULL OR on_time<>(delivered_minutes<=promised_minutes)").fetchone()[0]==0
        assert c.execute("SELECT count(*) FROM clean_orders WHERE delivered_minutes=promised_minutes AND NOT on_time").fetchone()[0]==0
        assert c.execute("SELECT count(*) FROM clean_orders WHERE delivered_minutes=promised_minutes").fetchone()[0]>0
    finally:c.close()

def test_repeat_non_additive_and_assignment_zero():
    c=duckdb.connect()
    c.execute("""CREATE TABLE clean_orders AS SELECT 'u1' customer_id,'a' order_id,true since_launch,'night' hour_band,1 launch_week
      UNION ALL SELECT 'u1','b',true,'night',2 UNION ALL SELECT 'u2','c',true,'night',1;
      CREATE TABLE raw_assignment AS SELECT 'u1' customer_id,'free_delivery' experiment_group UNION ALL SELECT 'u2','control' UNION ALL SELECT 'u3','free_delivery';""")
    assert c.execute((SQL/"questions/q08.sql").read_text()).fetchone()==(2,1,50.0)
    rows=c.execute((SQL/"questions/q12.sql").read_text()).fetchall()
    assert rows[1][:4]==("free_delivery",2,2,1.0)
    c.close()
