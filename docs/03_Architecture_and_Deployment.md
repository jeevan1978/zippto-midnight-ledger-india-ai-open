# Zippto Night Owl | Architecture and deployment
**Baseline:** v1.0 • 21 Dec 2026 • design approved by AI reviewers, actual versions and data contracts pending inspection.

## Stack and rationale (locked decision)
Python + DuckDB SQL (local analytical workload); pandas independent calculations; NumPy/SciPy/statsmodels; Parquet as columnar derived artifact; Plotly + Streamlit; pytest; public GitHub repo after unlock; Streamlit Community Cloud. Pin tested versions and Python runtime after first clean environment test. No distributed stack, extra database service, or mandatory API key. OpenAI Data Analytics, DuckDB/Streamlit skills and K-Dense statistical skills are dev assistance only, not runtime dependencies.

## Data flow and boundaries
Raw ZIP (immutable, checksummed) -> profiling and audited deterministic clean -> canonical fact/assignment/cost tables -> named SQL/experiment/forecast outputs -> independent Python verification -> minimum deployable Parquet tables -> shared metric API -> Streamlit + report + answer table. Fail closed on missing schema, unresolved costs or tests. No notebook-only hidden state. Same dataset checksum, model version, query registry and computation definitions for all surfaces.

## Proposed repo layout
```
README.md
docs/                    # this six-doc baseline + change records
data/raw/                # gitignored, original ZIP
data/derived/            # only publish authorized sanitized artifacts
src/ingest.py
src/clean.py
src/metrics.py
src/experiment.py
src/forecast.py
src/verify.py
sql/q01.sql ... q12.sql
sql/unit_economics.sql
sql/metric_catalog.*
notebooks/               # walkthrough-friendly reproducible analysis
tests/                   # fixtures, invariants, reconciliations, app smoke
app.py
app_pages/               # explicit Streamlit navigation
theme.py                 # central Midnight Ledger chart tokens
.streamlit/config.toml
report/                  # public report, CFO memo, AI log excluding secrets
requirements.txt
.gitignore
```
Logical names are design, not claims about ZIP column names. User-level records and IDs must not leak into public exports. Don't commit secrets, tokens, raw private records or competitor solutions. If terms allow derived data public, prefer minimal granular sanitized facts over unsafe pre-aggregation. Repeat and ITT require distinct-user/assigned-user grain (or exact precomputed metrics for supported slices); do not approximate by summing per-week repeat rates. Keep fixed overhead costs separate. If publishing required grain is disallowed, choose a permission-compliant deployment path or explicitly resolve with organizer; do not silently compromise filters.

## Interface contracts
Pipeline emits audit with counts, clean order and cost ledgers, data manifest (SHA256, versions, coverage, counts), query results with evidence metadata, experiment inference outputs, optional forecast validation. Metrics API accepts city, hour band, week, experiment arm; explicitly maintains data grain, denominator, missing/undefined states, cost allocation policy and timestamp semantics. App renders verified values; no hard-coded results. Use cached read-only data and parameterized queries. Evidence viewer shows SQL, metric version, denominator, audit/test status (real statuses only) and source date scope. Report exports generated from same artifacts.

## Deployment / reliability
Deploy minimal app with authorized test/verified artifact by 21–22 Dec, then update from clean pipeline. Pin versions, relative paths, configuration, deterministic seeds. Avoid download at every rerun and oversized artifacts; measure actual cold start, responsive usability, filter latency, app memory. Target <3 s typical warmed filter response and cold startup within host limits; targets not guarantees. Include documented build commands and single command to run tests. Test incognito with no login and no optional API key. Ensure public repo, public report, URLs and live app remain available through Jan 31 2027; monitor host sleep/restart and provide restart path. Keep live deployment access read-only. Commit meaningful stages and original work after unlock; owner reviews each stage before merging. No implementation initiated by this document.

## Optional ask-the-data
Only after mandatory release gates: use read-only whitelisted named queries/semantic metrics and parameterized filters. Schema and metric definitions are allowlisted, no raw PII, no arbitrary writes or external data. Return result, metric/query ID and scope; uncertain or unsupported asks get explicit refusal. API key via hosting secrets only; app survives missing key; fixed question shortcuts can work without LLM but must not be misrepresented as chat. Log error cases and test adversarial prompts.
