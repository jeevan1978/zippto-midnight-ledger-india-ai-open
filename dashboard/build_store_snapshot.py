"""Build a local store aggregate from the verified private database.

The output includes store IDs and stays in private/ until redistribution is reviewed.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from dashboard.metrics import ADDITIVE, ROOT
from src.g3 import connect_model, frame_records
from src.pipeline import verify_release, sha256

OUTPUT = ROOT / "private" / "store_snapshot.json"
MIN_BUYERS = 5


def build():
    # A local Windows rebuild can have a different fingerprint because the
    # original manifest used POSIX path separators. Verify both manifests and
    # compare normalized code paths and source counts before using that DB.
    staged = ROOT / "private/staging_evidence"
    if staged.exists():
        local = verify_release(ROOT / "private/zippto.duckdb", staged)
        original = json.loads((ROOT / "evidence/g2_build_manifest.json").read_text())
        assert all(sha256(ROOT / "evidence" / name) == digest for name, digest in original["evidence_sha256"].items())
        normalize = lambda paths: {name.replace("\\", "/"): digest for name, digest in paths.items()}
        assert normalize(local["code_sha256"]) == normalize(original["code_sha256"])
        assert local["counts"] == original["counts"] and local["dataset_sha256"] == original["dataset_sha256"]
    else:
        verify_release(ROOT / "private/zippto.duckdb", ROOT / "evidence")
    snapshot = json.loads((ROOT / "dashboard/snapshot.json").read_text(encoding="utf-8"))
    con = connect_model(ROOT / "private/zippto.duckdb")
    try:
        cells = con.execute("""
            SELECT e.city, e.store_id AS store,
              launch_week+8 AS week, hour_band AS band, experiment_group AS arm,
              COUNT(*) AS orders, COUNT(*) FILTER (WHERE on_time) AS on_time_orders,
              SUM(gross_gmv) AS gross_gmv, SUM(discount) AS discount,
              SUM(refunded_gmv) AS refunded_gmv, SUM(net_gmv) AS net_gmv,
              SUM(delivery_fee) AS delivery_fee, SUM(goods_revenue) AS goods_revenue,
              SUM(net_revenue) AS net_revenue, SUM(rider_cost) AS rider_cost,
              SUM(packaging_cost) AS packaging_cost, SUM(variable_cm) AS variable_cm,
              SUM(allocated_fixed) AS fixed_cost,
              SUM(refund_commission_sensitivity) AS refund_commission_sensitivity,
              COUNT(DISTINCT customer_id) AS privacy_buyers
            FROM economics e
            GROUP BY ALL ORDER BY city, store, week, band, arm
        """).df()
        assert not cells.empty and cells.privacy_buyers.min() >= MIN_BUYERS
        minimum = int(cells.privacy_buyers.min())
        assert cells.store.str.fullmatch(r"[A-Za-z0-9_-]+").all()
        cells = cells.drop(columns="privacy_buyers")
        # Reconcile every additive city cell to the existing verified dashboard.
        keys = ["city", "week", "band", "arm"]
        actual = cells.groupby(keys)[ADDITIVE].sum().sort_index()
        expected = pd.DataFrame(snapshot["cells"]).groupby(keys)[ADDITIVE].sum().sort_index()
        assert actual.index.equals(expected.index)
        assert np.allclose(actual.to_numpy(dtype=float), expected.to_numpy(dtype=float), rtol=0, atol=1e-5)
    finally:
        con.close()
    out = {"schema": "store-aggregate-2", "dataset_sha256": snapshot["dataset_sha256"],
           "city_snapshot_sha256": hashlib.sha256((ROOT / "dashboard/snapshot.json").read_bytes()).hexdigest(),
           "validation": {"status": "PASS", "min_atomic_distinct_buyers": minimum,
                          "threshold": MIN_BUYERS, "city_cells_reconciled": len(actual)},
           "cells": frame_records(cells)}
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(out, separators=(",", ":"), allow_nan=False) + "\n", encoding="utf-8")
    print(f"Saved local store aggregates. Reconciled {len(actual)} city cells; minimum buyers {minimum}.")


if __name__ == "__main__":
    build()
