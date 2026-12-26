# G2 — implementation and critical review

Date: 21 December 2026. Scope: build deterministic cleaned data, audit and independent reconciliation. G1 contract v1.1 remains authoritative.

## Verified evidence

- SQL build checks the approved ZIP SHA-256 and all nine archived members, loads strict typed schemas, maps city aliases, parses source-specific timestamps, rejects conflicting canonical IDs, records raw ordinal lineage, filters tests, and links refunds to delivered parents.
- Conservation: 340,249 = 3,702 duplicate rows + 900 canonical tests + 8,661 non-test cancelled + 10,005 non-test refund records + 316,981 non-test delivered.
- Exact duplicates 1,133; additional semantic duplicates 2,569. Q11 is raw staging only: 102,224 UTC. City variants affect 102,359 raw events; normalization changes 17,710 raw night/day classifications.
- Pandas independently rebuilds the canonical, delivered, refund and store-night populations and compares every row in each selected projection, including exact integer paise values and retained source ordinals. It reproduces all 23 G1 count fields. No business conclusion is asserted in G2.
- The logical store-night calendar is 16 eligible stores × 56 nights = 896; INR 2,060,800 fixed cost. Actual empty count zero; a synthetic eligible-store fixture exercises 55 empty nights.

## Gemini review and dispositions

Gemini was given the G2 architecture and aggregate evidence, not raw data or records. It did not execute code or inspect the repository. Its recommendations were audited against the approved contract and local tests.

| Risk raised | Disposition |
|---|---|
| Metadata lost in canonical dedup and Q11 scope | Source system, source timestamp and city remain in raw orders; only normalized business fields are used for conflict detection. Raw-row lineage retains every raw ordinal. Q11 explicitly counts raw legacy UTC, before dedup. |
| Monetary/SLA domain validation; Nov 23 and cancelled refunds | Existing checks reject unexpected status/value conditions; test-only overdiscount is audited, not imputed. Added diagnostics for invalid delivered GMV/discount, SLA and day fees (zero); confirmed 36 canonical Nov 23 refund occurrences, 66 full refunds, zero cancelled parents. |
| Stale database vs evidence | Changed build to stage SQL and independent pandas reconciliation before publication; manifest contains input, code and evidence hashes plus DB fingerprint. Completion marker is published last and tamper test verifies mismatch rejection. Multi-file promotion is detectable, not a single atomic transaction. |
| Deterministic ordinal | Explicit materialized source ordinal with single-thread preserved insertion order, then deterministic first ordinal. Pandas independently matches every retained ordinal. |
| Common-mode and missing edge tests | Timestamp boundaries, conflict fixture, zero-store-night fixture, join fanout and foreign keys already covered. Added explicit diagnostics and marker integrity test. Exact multi-week repeat-rate behavior belongs in G3/M5 tests because no repeat metric is implemented here. |
| Hour/group fixed costs | Retain approved G1 contract, rather than replacing it with Gemini's suggested hourly proration: realized full-store-night order denominator invariant under filters; residual fixed cost ledger for empty store-nights. Q6/Q7 independently aggregate fixed costs; arm allocation is accounting, not causal. |
| Assignment and zero users | Explicit pre-join checks; zero test/assignment overlap and zero unassigned postlaunch delivered. 42,000 assigned denominator, including 33,032 without a launch-night delivered order. |
| Dashboard non-additive metrics and privacy | Agree exact distinct/repeat must be dynamically recomputed, not averaged across slices. Reject Gemini's suggestion to publish a user-grain hashed table absent permission: hashed IDs can still be linkable. Resolve with authorized private runtime or safe exact filter-combination aggregates in deployment gate. |

Gemini's review was helpful but not an independent executed verification. G1's documented SRM arithmetic correction remains the concrete M7 AI error. Its claimed January dashboard availability date was not independently verified in this review; do not rely on that assertion. No speculative deployment guarantee.

## Remaining gates

G3: implement the 12 executable SQL answers and unit economics; reconcile independent formulas and fixed-store-cost conservation. M4: full user-level ITT and uncertainty, randomization, novelty. M5–M7: approved dashboard and memo, real AI log. Public GitHub remote and live dashboard are not created by this G2 snapshot. Data access/publication remains gated on rights.

## Final execution record

- Python 3.12.16; DuckDB 1.4.4.
- `python -m src.pipeline`: PASS; all 23 G1 counts match.
- `python -m pytest -q`: **18 passed in 13.83s**.
- Second full pipeline run: all four safe aggregate evidence files byte-for-byte identical (SHA-256 comparison).
- Release verification detects modified audit evidence; actual build manifest is verified.
