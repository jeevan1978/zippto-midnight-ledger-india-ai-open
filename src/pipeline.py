"""Deterministic G2 pipeline. Raw data, row-level provenance and DuckDB stay private."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile
import duckdb

ROOT = Path(__file__).resolve().parents[1]
ZIP_NAME = "zippto_night_owl_v1.1.zip"
ZIP_SHA256 = "51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e"
SCHEMAS = {
    "orders": {"order_id":"VARCHAR","customer_id":"VARCHAR","store_id":"VARCHAR","rider_id":"VARCHAR",
        "city":"VARCHAR","created_at":"VARCHAR","source_system":"VARCHAR","status":"VARCHAR",
        "gmv":"DECIMAL(16,2)","discount":"DECIMAL(16,2)","delivery_fee":"DECIMAL(16,2)",
        "promo_code":"VARCHAR","promised_minutes":"INTEGER","delivered_minutes":"INTEGER","is_test":"BOOLEAN"},
    "customers":{"customer_id":"VARCHAR","city":"VARCHAR","signup_date":"DATE"},
    "stores":{"store_id":"VARCHAR","city":"VARCHAR","night_enabled":"BOOLEAN"},
    "riders":{"rider_id":"VARCHAR","city":"VARCHAR"},
    "assignment":{"customer_id":"VARCHAR","experiment_group":"VARCHAR","assigned_at":"DATE"},
    "rider_cost":{"hour":"INTEGER","rider_cost_per_order":"DECIMAL(16,2)"},
}
FILES = {**{k:k+".csv" for k in ("orders","customers","stores","riders")},
         "assignment":"experiment_assignment.csv","rider_cost":"cost_rider_by_hour.csv"}
REQUIRED_MEMBERS = set(FILES.values()) | {"README.md","questions.md","cost_sheet.json"}
CANONICAL_FIELDS = ["customer_id","store_id","rider_id","city","placed_ist","status","gmv",
                    "discount","delivery_fee","promo_code","promised_minutes","delivered_minutes","is_test"]
G1_COUNTS = {"raw_rows":340249,"exact_duplicate_rows":1133,"semantic_duplicate_rows":2569,
             "duplicate_rows":3702,"canonical_events":336547,"raw_test_rows":917,"canonical_test_events":900,
             "non_test_events":335647,"cancelled_events":8661,"refund_events":10005,"delivered_orders":316981,
             "raw_utc_rows":102224,"raw_city_alias_rows":102359,"raw_night_band_flips":17710,
             "refund_band_flips":4303,"refund_launch_flips":33,"eligible_store_nights":896,
             "empty_store_nights":0,"assigned_users":42000,"fixed_store_cost_inr":2060800,
             "free_users":21098,"control_users":20902,"raw_refund_events":10128}
class ContractError(RuntimeError):
    """Input violates the approved data contract; do not publish partial results."""
def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)
def scalar(con, sql, params=None):
    return con.execute(sql,params or []).fetchone()[0]
def zero(con, query, label):
    n=scalar(con,query)
    require(n==0,f"{label}: {n} violating rows")
def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
def verify_source(raw: Path) -> dict:
    """Only the approved zip and exact extracted members are accepted."""
    archive=raw/ZIP_NAME
    require(archive.is_file(),f"Missing {archive}. Extract approved v1.1 ZIP in raw directory.")
    require(sha256(archive)==ZIP_SHA256,"ZIP checksum differs from approved G1 dataset")
    with zipfile.ZipFile(archive) as z:
        require(z.testzip() is None,"ZIP CRC validation failed")
        require(set(z.namelist())==REQUIRED_MEMBERS,"Unexpected or missing archive members")
        members={}
        for member in sorted(REQUIRED_MEMBERS):
            p=raw/member
            require(p.is_file(),f"Missing extracted member {member}")
            digest=hashlib.sha256(z.read(member)).hexdigest()
            require(sha256(p)==digest,f"Extracted member mismatch: {member}")
            members[member]={"sha256":digest,"bytes":p.stat().st_size}
    return {"dataset":ZIP_NAME,"zip_sha256":ZIP_SHA256,"members":members}
def load_raw(con, raw:Path) -> None:
    """Typed strict CSV ingestion; single reader thread + preserved insertion order supply ordinals."""
    con.execute("SET threads=1; SET preserve_insertion_order=true; SET TimeZone='Asia/Kolkata'")
    for name, schema in SCHEMAS.items():
        path=raw/FILES[name]
        with path.open(newline="",encoding="utf-8") as f:
            require(next(csv.reader(f))==list(schema),f"Unexpected header in {path.name}")
        # SQL structure is developer-owned; file path is bound, not interpolated.
        cols="{"+",".join(f"'{k}':'{v}'" for k,v in schema.items())+"}"
        ordinal="row_number() OVER () AS raw_row_id, " if name=="orders" else ""
        con.execute(f"CREATE TABLE raw_{name} AS SELECT {ordinal}* FROM read_csv(?,header=true,auto_detect=false,columns={cols},delim=',',quote='\"',escape='\"',nullstr='',strict_mode=true)",[str(path)])
    cost=json.loads((raw/"cost_sheet.json").read_text())
    require(cost["gross_margin_on_goods"]==0.22 and cost["packaging_cost_per_order"]==7
            and cost["night_store_cost_per_store_per_night_inr"]==2300,"Cost sheet differs from approved contract")
    con.execute("CREATE TABLE cost_config AS SELECT CAST(? AS DECIMAL(10,4)) AS gross_margin_on_goods, CAST(? AS DECIMAL(16,2)) AS packaging_cost, CAST(? AS DECIMAL(16,2)) AS night_store_cost",
                [cost["gross_margin_on_goods"],cost["packaging_cost_per_order"],cost["night_store_cost_per_store_per_night_inr"]])
def run_sql(con, filename):
    con.execute((ROOT/"sql"/filename).read_text())
def validate_raw(con):
    required=[k for k in SCHEMAS["orders"] if k not in {"promo_code","delivered_minutes"}]
    zero(con,"SELECT count(*) FROM raw_orders WHERE "+" OR ".join(k+" IS NULL" for k in required),"Missing required raw order fields")
    for name,key in [("customers","customer_id"),("stores","store_id"),("riders","rider_id"),("assignment","customer_id"),("rider_cost","hour")]:
        fields=SCHEMAS[name]
        zero(con,f"SELECT count(*) FROM raw_{name} WHERE "+" OR ".join(k+" IS NULL" for k in fields),f"Null {name}")
        zero(con,f"SELECT count(*) FROM (SELECT {key} FROM raw_{name} GROUP BY {key} HAVING count(*)<>1)",f"Nonunique {name} key")
    require(scalar(con,"SELECT count(*) FROM raw_rider_cost")==24,"Rider cost needs 24 hours")
    zero(con,"SELECT count(*) FROM raw_rider_cost WHERE hour NOT BETWEEN 0 AND 23 OR rider_cost_per_order<>CASE WHEN hour<=3 THEN 58 WHEN hour IN(4,5,22,23) THEN 42 ELSE 34 END","Rider cost table contract")
    zero(con,"SELECT count(*) FROM raw_assignment WHERE experiment_group NOT IN ('free_delivery','control') OR assigned_at<>DATE '2026-09-28'","Assignment date/group")
    zero(con,"SELECT count(*) FROM raw_assignment a FULL JOIN raw_customers c USING(customer_id) WHERE a.customer_id IS NULL OR c.customer_id IS NULL","Customer-assignment key coverage")
    zero(con,"SELECT count(*) FROM raw_orders WHERE status NOT IN ('DELIVERED','CANCELLED','REFUNDED') OR (status='REFUNDED')<>(gmv<0) OR gmv=0 OR discount<0 OR delivery_fee<0 OR promised_minutes<=0","Status/value domain")
    zero(con,"SELECT count(*) FROM raw_orders WHERE (status='DELIVERED' AND (delivered_minutes IS NULL OR delivered_minutes<=0)) OR (status<>'DELIVERED' AND delivered_minutes IS NOT NULL)","SLA status consistency")
def validate_canonical_conflicts(con):
    """Never choose a survivor if canonical business fields conflict."""
    zero(con,"SELECT count(*) FROM normalized_events WHERE city IS NULL OR placed_ist IS NULL","Unmapped city or timestamp")
    fields=", ".join(CANONICAL_FIELDS)
    # DISTINCT (not hashes) preserves null-safe equality of the full projected record.
    zero(con,f"SELECT count(*) FROM (SELECT order_id FROM (SELECT DISTINCT order_id,{fields} FROM normalized_events) GROUP BY order_id HAVING count(*)>1)","Conflicting canonical duplicate IDs")
def validate_non_test(con):
    zero(con,"""SELECT count(*) FROM canonical_events e
      LEFT JOIN raw_customers c USING(customer_id) LEFT JOIN raw_stores s USING(store_id)
      LEFT JOIN raw_riders r USING(rider_id) WHERE NOT e.is_test
      AND (c.customer_id IS NULL OR s.store_id IS NULL OR r.rider_id IS NULL
      OR e.city<>c.city OR e.city<>s.city OR e.city<>r.city OR CAST(e.placed_ist AS DATE)<c.signup_date)""","Non-test orphan/city/signup mismatch")
    zero(con,"SELECT count(*) FROM canonical_events WHERE NOT is_test AND ((status<>'REFUNDED' AND NOT regexp_full_match(order_id,'O[0-9]{7}')) OR (status='REFUNDED' AND NOT regexp_full_match(order_id,'O[0-9]{7}-R')) OR (gmv>0 AND discount>gmv))","Non-test identifier/overdiscount")
    zero(con,"SELECT count(*) FROM canonical_events WHERE NOT is_test AND status='DELIVERED' AND ((promo_code IS NULL AND discount<>0) OR (promo_code IS NOT NULL AND discount<=0))","Promo consistency")
    zero(con,"SELECT count(*) FROM canonical_events e JOIN raw_assignment a USING(customer_id) WHERE e.is_test","Test/assignment overlap")
    zero(con,"SELECT count(*) FROM canonical_events e LEFT JOIN raw_assignment a USING(customer_id) WHERE NOT e.is_test AND e.status='DELIVERED' AND a.customer_id IS NULL","Unassigned delivered event before join")
    # Pre-join check prevents the inner join from silently dropping unlinked refunds.
    zero(con,"""SELECT count(*) FROM canonical_events f LEFT JOIN canonical_events d ON parent_refund_id(f.order_id)=d.order_id
        WHERE NOT f.is_test AND f.status='REFUNDED' AND (d.order_id IS NULL OR d.is_test OR d.status<>'DELIVERED'
        OR f.customer_id<>d.customer_id OR f.store_id<>d.store_id OR f.rider_id<>d.rider_id OR f.city<>d.city
        OR f.promised_minutes<>d.promised_minutes OR -f.gmv>d.gmv OR f.placed_ist<>d.placed_ist+INTERVAL '6 hours')""","Refund parent linkage, magnitude and delay")
    zero(con,"SELECT count(*) FROM (SELECT parent_refund_id(order_id) FROM canonical_events WHERE NOT is_test AND status='REFUNDED' GROUP BY 1 HAVING count(*)>1)","Refund parent unique")
def validate_facts(con):
    require(scalar(con,"SELECT count(*) FROM delivered_base")==scalar(con,"SELECT count(*) FROM clean_orders"),"Delivered fact join fanout/drop")
    require(scalar(con,"SELECT count(*) FROM canonical_events WHERE NOT is_test AND status='REFUNDED'")==scalar(con,"SELECT count(*) FROM refund_events"),"Refund join dropped records")
    zero(con,"SELECT count(*) FROM canonical_events e LEFT JOIN event_lineage l ON e.raw_row_id=l.raw_row_id WHERE l.raw_row_id IS NULL OR NOT l.is_survivor","Broken event provenance")
    require(scalar(con,"SELECT count(*) FROM event_lineage")==scalar(con,"SELECT count(*) FROM raw_orders"),"Raw lineage not exhaustive")
    zero(con,"SELECT count(*) FROM clean_orders WHERE placed_date_ist NOT BETWEEN DATE '2026-08-03' AND DATE '2026-11-22' OR (hour_band='night' AND NOT since_launch)","Delivered placement window")
    zero(con,"SELECT count(*) FROM clean_orders o JOIN raw_stores s USING(store_id) WHERE hour_band='night' AND NOT s.night_enabled","Night store eligibility")
    zero(con,"SELECT count(*) FROM clean_orders WHERE since_launch AND hour_band='night' AND NOT ((experiment_group='free_delivery' AND delivery_fee=0) OR (experiment_group='control' AND delivery_fee=25))","Night assignment fee mismatch")
    zero(con,"SELECT count(*) FROM clean_orders WHERE hour_band='day' AND delivery_fee<>15","Unexpected day fee")
    require(scalar(con,"SELECT count(*) FROM store_nights")==scalar(con,"SELECT count(*) FROM raw_stores WHERE night_enabled")*56,"Store-night calendar not exhaustive")
    require(scalar(con,"SELECT coalesce(sum(night_orders),0) FROM store_nights")==scalar(con,"SELECT count(*) FROM clean_orders WHERE since_launch AND hour_band='night'"),"Store-night order coverage")
    require(scalar(con,"SELECT coalesce(sum(refunded_gmv),0) FROM refund_events")==scalar(con,"SELECT coalesce(sum(refunded_gmv),0) FROM clean_orders"),"Refund amount reconciliation")
def build_tables(con):
    validate_raw(con)
    run_sql(con,"01_normalize.sql")
    validate_canonical_conflicts(con)
    run_sql(con,"02_deduplicate.sql")
    validate_non_test(con)
    run_sql(con,"03_clean_facts.sql")
    run_sql(con,"04_store_nights.sql")
    validate_facts(con)
def counts(con) -> dict:
    fields=", ".join(SCHEMAS["orders"])
    q={
        "raw_rows":"SELECT count(*) FROM raw_orders",
        "exact_duplicate_rows":f"SELECT (SELECT count(*) FROM raw_orders)-count(*) FROM (SELECT DISTINCT {fields} FROM raw_orders)",
        "duplicate_rows":"SELECT (SELECT count(*) FROM raw_orders)-count(*) FROM canonical_events",
        "canonical_events":"SELECT count(*) FROM canonical_events",
        "raw_test_rows":"SELECT count(*) FROM raw_orders WHERE is_test",
        "canonical_test_events":"SELECT count(*) FROM canonical_events WHERE is_test",
        "non_test_events":"SELECT count(*) FROM canonical_events WHERE NOT is_test",
        "cancelled_events":"SELECT count(*) FROM canonical_events WHERE NOT is_test AND status='CANCELLED'",
        "refund_events":"SELECT count(*) FROM refund_events",
        "delivered_orders":"SELECT count(*) FROM clean_orders",
        "raw_utc_rows":"SELECT count(*) FROM raw_orders WHERE source_system='legacy_pos' AND ends_with(created_at,'Z')",
        "raw_city_alias_rows":"SELECT count(*) FROM raw_orders r JOIN city_map m ON r.city=m.raw_city WHERE r.city<>m.canonical_city",
        "raw_night_band_flips":"""SELECT count(*) FROM raw_orders WHERE order_band(try_strptime(replace(replace(created_at,'T',' '),'Z',''),'%Y-%m-%d %H:%M:%S'))<>order_band(placement_ist(created_at,source_system))""",
        "refund_band_flips":"SELECT count(*) FROM refund_events WHERE order_band(refund_occurred_ist)<>order_band(parent_placed_ist)",
        "refund_launch_flips":"SELECT count(*) FROM refund_events WHERE (refund_occurred_ist>=TIMESTAMP '2026-09-28')<>(parent_placed_ist>=TIMESTAMP '2026-09-28')",
        "eligible_store_nights":"SELECT count(*) FROM store_nights",
        "empty_store_nights":"SELECT count(*) FROM store_nights WHERE night_orders=0",
        "assigned_users":"SELECT count(*) FROM raw_assignment",
        "fixed_store_cost_inr":"SELECT sum(night_store_cost) FROM store_nights",
        "free_users":"SELECT count(*) FROM raw_assignment WHERE experiment_group='free_delivery'",
        "control_users":"SELECT count(*) FROM raw_assignment WHERE experiment_group='control'",
        "raw_refund_events":"SELECT count(*) FROM raw_orders WHERE status='REFUNDED'",
    }
    d={key:int(scalar(con,sql)) for key,sql in q.items()}
    d["semantic_duplicate_rows"]=d["duplicate_rows"]-d["exact_duplicate_rows"]
    require(d["raw_rows"]==d["duplicate_rows"]+d["canonical_test_events"]+d["cancelled_events"]+d["refund_events"]+d["delivered_orders"],"Row conservation")
    return d
def audit_rows(con,d):
    """Aggregates only. Affected counts can overlap; sequence removals reconcile separately."""
    raw=d["raw_rows"]; canon=d["canonical_events"]; nt=d["non_test_events"]
    def row(issue,grain,before,affected,removed,after,action,residual):
        return dict(issue=issue,grain=grain,before=before,affected=affected,removed=removed,after=after,fix=action,residual=residual)
    return [
        row("exact_duplicate","raw events",raw,d["exact_duplicate_rows"],d["exact_duplicate_rows"],raw-d["exact_duplicate_rows"],"Exact redundant source rows (diagnostic component of ID dedup)","0 exact duplicates in canonical events"),
        row("semantic_duplicate","remaining events",raw-d["exact_duplicate_rows"],d["semantic_duplicate_rows"],d["semantic_duplicate_rows"],canon,"City/time normalization then identical canonical ID; preserve raw ordinal lineage","0 repeated canonical IDs"),
        row("city_normalization","raw events",raw,d["raw_city_alias_rows"],0,raw,"Map 13 spellings to 4; retained raw provenance","0 unmapped or non-test dimension mismatches"),
        row("timestamp_normalization","raw events",raw,d["raw_utc_rows"],0,raw,"Strict legacy UTC +05:30; app IST; derive hour later",f"0 unresolved; {d['raw_night_band_flips']} raw band flips"),
        row("test_events","canonical events",canon,d["canonical_test_events"],d["canonical_test_events"],nt,"Exclude flag after dedup, retain event audit", "0 test in delivered facts"),
        row("cancelled_events","non-test canonical events",nt,d["cancelled_events"],d["cancelled_events"],nt-d["cancelled_events"],"Exclude cancellations from delivered; preserve audit","0 cancelled in facts"),
        row("refund_events","non-test non-cancelled events",nt-d["cancelled_events"],d["refund_events"],d["refund_events"],d["delivered_orders"],"Route negative -R events into separate linked refund ledger, not deleted", "0 unlinked; parent placement scope"),
        row("missing_promo","raw events",raw,scalar(con,"SELECT count(*) FROM raw_orders WHERE promo_code IS NULL"),0,raw,"Expected absence; leave null","0 delivered null-promo/positive-discount"),
        row("missing_delivery_minutes","raw events",raw,scalar(con,"SELECT count(*) FROM raw_orders WHERE delivered_minutes IS NULL"),0,raw,"Expected cancellation/refund absence; do not impute","0 delivered missing"),
        row("orphan_customer","raw events",raw,scalar(con,"SELECT count(*) FROM raw_orders o LEFT JOIN raw_customers c USING(customer_id) WHERE c.customer_id IS NULL"),0,raw,"Audit test-only orphan separately; removed by test filter","0 non-test orphan"),
        row("overdiscount","raw events",raw,scalar(con,"SELECT count(*) FROM raw_orders WHERE gmv>0 AND discount>gmv"),0,raw,"Test-only invalid discount; removed by test filter","0 non-test"),
        row("store_night_coverage","eligible store-nights",d["eligible_store_nights"],d["empty_store_nights"],0,d["eligible_store_nights"],"Complete eligible calendar independent of refunds and orders","0 omitted eligible nights"),
    ]
def validation_diagnostics(con):
    queries = {
        "test_assignment_overlap": "SELECT count(*) FROM canonical_events e JOIN raw_assignment a USING(customer_id) WHERE e.is_test",
        "postlaunch_unassigned_delivered": "SELECT count(*) FROM delivered_base d LEFT JOIN raw_assignment a USING(customer_id) WHERE d.placed_ist>=TIMESTAMP '2026-09-28' AND a.customer_id IS NULL",
        "cancelled_refund_parents": "SELECT count(*) FROM refund_events f JOIN canonical_events e USING(order_id) WHERE e.status='CANCELLED'",
        "nov23_refund_occurrences": "SELECT count(*) FROM refund_events WHERE refund_occurred_ist>=TIMESTAMP '2026-11-23'",
        "delivered_invalid_gmv_or_discount": "SELECT count(*) FROM clean_orders WHERE gross_gmv<=0 OR discount>gross_gmv",
        "delivered_invalid_sla": "SELECT count(*) FROM clean_orders WHERE promised_minutes<=0 OR delivered_minutes IS NULL OR delivered_minutes<=0",
        "day_fee_deviation": "SELECT count(*) FROM clean_orders WHERE hour_band='day' AND delivery_fee<>15",
        "raw_missing_store_fk": "SELECT count(*) FROM raw_orders o LEFT JOIN raw_stores s USING(store_id) WHERE s.store_id IS NULL",
        "raw_missing_rider_fk": "SELECT count(*) FROM raw_orders o LEFT JOIN raw_riders r USING(rider_id) WHERE r.rider_id IS NULL",
        "full_refunds": "SELECT count(*) FROM refund_events WHERE refunded_gmv=parent_gross_gmv",
    }
    return {k:int(scalar(con,q)) for k,q in queries.items()}

def build_fingerprint(source):
    paths=[ROOT/"src"/"pipeline.py",ROOT/"src"/"reconcile.py",ROOT/"requirements.txt",*sorted((ROOT/"sql").glob("*.sql"))]
    code={str(p.relative_to(ROOT)):sha256(p) for p in paths}
    fingerprint=hashlib.sha256(json.dumps({"source":source,"code":code},sort_keys=True).encode()).hexdigest()
    return fingerprint,code

def verify_release(db, evidence):
    """Completion marker detects interrupted multi-file promotion; never trust a mixed build."""
    manifest=json.loads((evidence/"g2_build_manifest.json").read_text())
    for name,digest in manifest["evidence_sha256"].items():
        require(sha256(evidence/name)==digest,f"Evidence mismatch: {name}; rerun G2")
    with duckdb.connect(str(db),read_only=True) as con:
        require(scalar(con,"SELECT fingerprint FROM build_info")==manifest["build_fingerprint"],"DB/manifest mismatch; rerun G2")
    return manifest

def run(raw:Path, db:Path, evidence:Path):
    from src.reconcile import reconcile
    source=verify_source(raw)
    fingerprint,code=build_fingerprint(source)
    db.parent.mkdir(parents=True,exist_ok=True)
    evidence.mkdir(parents=True,exist_ok=True)
    # All validation and independent reconciliation happen before promotion.
    with tempfile.TemporaryDirectory(dir=db.parent) as temp, tempfile.TemporaryDirectory(dir=evidence) as evtemp:
        tmp=Path(temp)/"build.duckdb"
        stage=Path(evtemp)
        con=duckdb.connect(str(tmp))
        try:
            load_raw(con,raw)
            build_tables(con)
            observed=counts(con)
            mismatches={k:(G1_COUNTS[k],observed.get(k)) for k in G1_COUNTS if observed.get(k)!=G1_COUNTS[k]}
            require(not mismatches,f"G1 reconciliation failure: {mismatches}")
            audit=audit_rows(con,observed)
            diagnostics=validation_diagnostics(con)
            con.execute("CREATE TABLE build_info AS SELECT ? AS fingerprint",[fingerprint])
            con.execute("CHECKPOINT")
        finally:
            con.close()
        independent=reconcile(raw,tmp)
        require(independent["counts"]==observed==G1_COUNTS,"Independent G1 reconciliation failure")
        independent["g1_and_sql_count_match"]="PASS"
        payload={"dataset":source,"duckdb_version":duckdb.__version__,"counts":observed,
                 "g1_expected":G1_COUNTS,"g1_reconciliation":"PASS","validation_diagnostics":diagnostics,
                 "scope":"G2 data quality; not final M2/M3/M4"}
        (stage/"g2_pipeline_summary.json").write_text(json.dumps(payload,indent=2)+"\n")
        (stage/"g2_independent_reconciliation.json").write_text(json.dumps(independent,indent=2)+"\n")
        with (stage/"g2_audit.csv").open("w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(audit[0])); w.writeheader(); w.writerows(audit)
        manifest={"build_fingerprint":fingerprint,"dataset_sha256":ZIP_SHA256,"code_sha256":code,
                  "evidence_sha256":{p.name:sha256(p) for p in sorted(stage.iterdir())},"counts":observed,
                  "independent_reconciliation":"PASS"}
        (stage/"g2_build_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
        # Cross-file rename cannot be truly atomic. Remove marker first, publish it last.
        (evidence/"g2_build_manifest.json").unlink(missing_ok=True)
        os.replace(tmp,db)
        for p in sorted(stage.iterdir()):
            if p.name!="g2_build_manifest.json": os.replace(p,evidence/p.name)
        os.replace(stage/"g2_build_manifest.json",evidence/"g2_build_manifest.json")
    verify_release(db,evidence)
    print(json.dumps(observed,indent=2))
    print("G2 SQL pipeline, G1 and independent reconciliation PASS")
    return observed
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--raw-dir",type=Path,default=ROOT/"raw")
    ap.add_argument("--db",type=Path,default=ROOT/"private"/"zippto.duckdb")
    ap.add_argument("--evidence",type=Path,default=ROOT/"evidence")
    args=ap.parse_args()
    run(args.raw_dir,args.db,args.evidence)
if __name__=="__main__":
    main()
