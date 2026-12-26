# G5 — Midnight Ledger interactive dashboard

**Date:** 21 December 2026 IST. Locked G1–G4 definitions unchanged. The approved original ink/amber theme is implemented in Streamlit and Plotly; no copied visual assets or existing proprietary interfaces. Local Python app and aggregate artifacts only; actual public repo and hosted URL pending G6. No screenshot or mobile browser assurance is claimed.

## Implementation

- `app.py` local entrypoint; `dashboard/streamlit_app.py` app entrypoint, `theme.py` chart tokens, `.streamlit/config.toml` native dark theme.
- Decision desk default W9–16, night, both arms, all cities. Required six KPIs: orders, **Gross** GMV, AOV, full CM/order, repeat rate, on-time. Net GMV and refund rate in context. Total full contribution leads; asymmetric 24-hour matrix + KPI rail, goods-take waterfall, city ranking, weekly trend, exact scoped aggregate CSV and city/hour drill-down.
- Four persistent controls: multi-city, contiguous W1–16 range (W9 launch), night/day/all bands, control/free/both. W1–8 assigned-arm label is future assignment, not exposure. Empty scopes return undefined ratios, not invented zero margin; drill-down hour is separate from KPI scope.
- Experiment lab (explicit fixed W9–16 assigned cohort, not silently controlled by sidebar) shows SRM/balance, point estimates/95% CIs/p/Holm, weekly arms and ITT frequency intervals, accounting arm comparison and daytime cohorts. Decision & forecast holds night-only break-even scenario with explicit fixed scope, four-week baseline forecast and performance limitations.
- Evidence page lists actual cleaning audit, 12 answers, exact executable SQL and independent check. Ask-the-data is a **deterministic offline natural-language router**, not an LLM or unrestricted SQL. Supported questions route to aggregate metric IDs or official Q01–12. Examples, explicit scope, refusals of private data/causal and unsupported dimensions; optional generative API not added, no credentials needed.

## Aggregate snapshot / privacy

`dashboard/build_snapshot.py` verifies G2–G4 manifests and G3 locked values, uses private read-only DuckDB to build `dashboard/snapshot.json` (about 1.14 MB), and exports only:
1. 2,560 observed city × study week × hour × arm aggregate cells. Minimum distinct buyers per nonempty atomic cell is **9** (threshold 5, actual buyer count itself not exposed). All cells are additive for orders, financial components and on-time numerator.
2. 3,264 exact repeat denominator/numerator cells (4 cities × 2 arms × 3 bands × 136 contiguous week intervals). Private user-week counts are used only in generation; no user key, order key, rider ID or store ID is exported. Distinct city and arm membership per user were checked, so counts may be summed across those disjoint partitions only. Bands and weeks never summed for repeat: each supported combination has an exact precomputed interval row. Nonempty repeat numerator minimum 30 and buyer denominator minimum 215.
3. Source and evidence hashes, validation summaries; app verifies evidence hashes on startup.

36 deterministic SQL filter slices directly matched snapshot totals and distinct/repeat counts. Q01, Q08 and full-night/day G3 ledger totals match, including fixed cost. Actual zero empty eligible store-nights; builder rejects future data with residual fixed costs rather than dropping them. Group-level realized full allocation reconciles to G3/G4 accounting figures (not assigned-share allocation). Group/weekly/hours remain exact for observed data up to floating-point tolerance for prorated fixed overhead; display rounded two decimals. Snapshot privacy checks are minimum-cell safeguards, **not a formal anonymity/differencing guarantee**; overlapping intervals can be differenced. No raw data or user-level table should be uploaded, including as hidden app assets. Confirm organizer allows aggregate artifact redistribution before public release if uncertain.

### Fixed-cost distinction

Decision desk always uses the approved v1.1 realized order-share over the **original whole store-night** order count, not the filtered denominator. Arm-filtered view explicitly labels realized accounting. Experiment lab contains both actual realized and standardized assigned-city allocations under distinct field names, the former matches Decision desk when identically scoped; primary causal guardrail is variable ITT CM/user. We do not replace the approved contract with assigned-city hourly allocation or label either accounting allocation causal. Hour drill-down does not imply a new repeat-rate estimate.

## Gemini review (aggregate summary only)

Gemini did not run code or inspect UI. It raised cross-page allocated cost consistency, contiguous interval guards, gross/net labeling, no-data hour presentation, uncertainty for browser layout, privacy differencing, router false matches and live deploy. We kept both approved overhead policies explicitly labeled rather than change G1; default formula and W9–16 metrics match official answers. Added net GMV/22% take-rate labels, scope and nonadditive repeat explanation, examples and refusal tests; documented non-DP limitation and raw exclusion. Browser visual verification remains outstanding: local Chromium executable absent; installer returned 403. No public deploy claimed. Public repo/live hosting and real incognito desktop/mobile validation next.

## Run on a computer (including Windows Desktop)

1. Extract the portable project ZIP on Desktop. **Do not add the raw archive to the public repository.** This dashboard runs with included safe aggregate data alone.
2. Have Python 3.12, then double-click `RUN_DASHBOARD.cmd` on Windows (creates a local virtual environment and installs pinned dashboard dependencies), or open a terminal in project root:
```bash
python -m pip install -r dashboard/requirements.txt
python -m streamlit run app.py
```
No API token, private files or DB needed to render.
3. For full analytical regeneration with private original data, follow root README requirements and pipeline commands, then run `python -m dashboard.build_snapshot`. The root requirements remain unchanged because they are hashed into G2 provenance; use dashboard/requirements.txt additionally for dashboard running/tests.

## G6 publication acceptance checklist

- New public repo created after unlock; must be in participant's own GitHub; no .gitignored data/secrets; ensure exact repo root and intended branch.
- Streamlit Cloud entrypoint `dashboard/streamlit_app.py`, dependency file adjacent `dashboard/requirements.txt`. Verify deployment reads dependencies/config at correct path; do not assume host behavior without checking.
- Confirm real URL (no login), incognito first load, actual values match default, all 5 pages, filters/reset including prelaunch night empty, export, router refusal.
- Desktop (1280px or greater): verify 24-hour labels/tooltips, no clipping, table contrast, navigation/focus, responsive chart sizes. Mobile (390px): sidebar collapses, readable heatmap with zoom/hover or accessible exact drill table, no horizontal viewport overflow, table scroll, no clipped metrics. Browser QA is a release blocker, not complete.
- Cold-start/restart/uptime to Jan 31, plus report/memo, final submission and walkthrough. Only after verified live links may M5 be claimed fully complete.

## Execution record

- Full pytest: **45 passed in 48.51s**, including 7 G5 tests and 38 prior-stage tests; all five navigation pages, filter/reset, exact repeat, empty case, router and snapshot safety covered. Streamlit AppTest verifies app state, not full browser rendering.
- Local server started on 127.0.0.1:8501; browser binary missing and installer blocked, so actual browser screenshots/visual checks remain incomplete.
- G5 snapshot independently built and repeat build checked byte-for-byte. The G2 root dependency hash was preserved; separate dashboard dependencies pinned.
