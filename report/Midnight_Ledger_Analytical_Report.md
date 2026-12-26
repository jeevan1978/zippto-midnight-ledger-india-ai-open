# Midnight Ledger: night delivery economics and fee-waiver experiment

**Decision report**  
**Evidence cutoff:** 22 November 2026, IST  
**Source:** official v1.1 package, SHA-256 `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`  
**Analysis window:** launch-relative W9–W16, 28 September–22 November 2026, unless noted  
**Currency:** INR

## Executive decision

Do not expand the blanket free-delivery waiver. In the randomized experiment, free delivery raised delivered night order frequency by 14.85% but lowered variable night contribution by INR 12.48 per assigned user. The actual night operation also had negative full contribution under the supplied cost sheet: −INR 631,513, or −INR 21.52 per delivered night order. The incremental frequency advantage faded across eight weeks, and the randomized daytime outcome was uncertain.

Stage a return to paid delivery with a concurrent control. Monitor adoption, repeat ordering, refunds, on-time delivery and variable contribution per assigned user. Investigate Bengaluru and Mumbai as controlled optimization pilots. In Gurugram and Hyderabad, test cost reductions only after confirming which costs can actually be avoided. Neither the experiment nor the allocated fixed-cost ledger supports a guaranteed demand response or closure saving.

## Scope and metric contract

The source contains 340,249 raw order events and 42,000 customers with assignment records. Canonicalization leaves 336,547 events; after test events, cancellations and refunds are separated, there are 316,981 delivered non-test orders. The launch-window analysis uses 173,726 delivered orders, including 29,343 night orders.

Night means placement time from 00:00 inclusive to 04:00 exclusive in IST. UTC source timestamps are converted to IST; documented naive timestamps are treated as IST. Launch begins at 2026-09-28 00:00 IST. Refund events remain separate and are linked to their delivered parent; a fully refunded delivered order remains delivered.

Gross GMV is the source order GMV before refund. Net GMV subtracts linked refund magnitude. Under the official cost sheet, net revenue is `0.22 × (gross GMV − discount) + actual delivery fee`. Variable contribution subtracts rider cost and INR 7 packaging per delivered order. Full contribution also subtracts INR 2,300 for each eligible store-night, including empty nights. The observed 16 night-enabled stores across 56 launch nights produce 896 store-night rows and INR 2,060,800 fixed cost. The observed empty-night count is zero; the pipeline separately tests synthetic empty nights.

The primary cost-sheet formula does not subtract refunds from goods revenue. Refund effects are reported as a sensitivity that subtracts 22% of refunded GMV; other refund liabilities and recovery are not supplied. Full contribution is an accounting result under the cost sheet, not business-wide profit. Store cost allocation across orders or experiment arms is not a causal effect and does not establish avoidable savings.

## Data quality and verification

The raw-to-canonical reconciliation is 340,249 = 3,702 duplicate rows + 900 canonical test events + 8,661 non-test cancellations + 10,005 refund events + 316,981 delivered orders. The duplicate total contains 1,133 exact duplicates and 2,569 formatting-only semantic duplicates. Source-specific timestamp parsing identified 102,224 raw UTC rows and changed 17,710 raw night/day classifications after normalization. Thirteen city spellings map to four canonical cities; 102,359 raw city records are affected.

The G2 pipeline checks the input checksum, preserves source-row lineage, rejects conflicting canonical IDs, links refunds, validates foreign keys and creates the complete store-night spine. Independent pandas reconciliation matched the SQL build. G3 independently recomputed the order-level financial components and all 12 official answers. G4 independently reconstructed the assignment-user, user-week and city-day aggregates. The project docs record the commands and earlier verification results; this public snapshot does not include the private input ZIP, so those full-data runs cannot be repeated from this folder alone.

## Night unit economics

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Gross GMV | INR 83,063,651.18 | INR 13,940,154.26 |
| Net GMV | INR 81,559,868.43 | INR 13,561,155.98 |
| Net revenue | INR 20,067,264.76 | INR 3,336,581.57 |
| Rider cost | INR 5,026,270.00 | INR 1,701,894.00 |
| Packaging cost | INR 1,010,681.00 | INR 205,401.00 |
| Variable contribution | INR 14,030,313.76 | INR 1,429,286.57 |
| Eligible night-store cost | INR 0.00 | INR 2,060,800.00 |
| Full contribution | INR 14,030,313.76 | **−INR 631,513.43** |
| Full contribution per order | INR 97.17 | **−INR 21.52** |
| Refund rate by gross GMV | 1.81% | 2.72% |

All four cities and all eight launch weeks have negative night full contribution. Bengaluru is closest to break-even at −INR 1.77 per order; Mumbai is −INR 9.41; Gurugram is −INR 50.65; Hyderabad is −INR 52.14 and is the worst city per order. Gurugram has the largest absolute city loss (−INR 265,379.95). The static blended break-even volume is 42,308 night orders, 12,965 above the observed 29,343, assuming unchanged mix and variable contribution per order. This is a scenario, not a forecast or causal fee elasticity estimate.

Refund sensitivity reduces night full contribution by a further INR 83,379.62 to approximately −INR 714,893, or −INR 24.36 per order. The supplied data do not identify the ultimate party bearing refund cost or any additional COGS liability.

## Official answers and query provenance

The table below reproduces the executed G3 answer table. Each query ran against the verified v1.1 G2 database after `sql/g3/financial_model.sql`, and each result has an independent check recorded as PASS. Exact SQL text is available in [the complete answer table](../evidence/g3_answer_table.md); the corresponding executable query file is linked by ID.

| ID | Official question | Executed answer | Query file |
|---|---|---|---|
| Q01 | Delivered orders after cleaning, all 16 weeks | 316,981 | [q01.sql](../sql/g3/questions/q01.sql) |
| Q02 | Net GMV by city since launch, ranked | Bengaluru INR 32,123,771.74; Mumbai INR 29,164,027.49; Gurugram INR 17,017,372.66; Hyderabad INR 16,815,852.52 | [q02.sql](../sql/g3/questions/q02.sql) |
| Q03 | Night share of delivered orders since launch | 29,343 / 173,726 = 16.89% | [q03.sql](../sql/g3/questions/q03.sql) |
| Q04 | Gross-GMV AOV by hour band | Day INR 575.30; night INR 475.08 | [q04.sql](../sql/g3/questions/q04.sql) |
| Q05 | On-time percentage by hour band | Day 66.58%; night 80.31% | [q05.sql](../sql/g3/questions/q05.sql) |
| Q06 | Full contribution per order by band, including eligible fixed costs | Day INR 97.17; night −INR 21.52 | [q06.sql](../sql/g3/questions/q06.sql) |
| Q07 | City with most negative night contribution per order | Hyderabad, 5,061 orders; −INR 263,896.17 total; −INR 52.14/order | [q07.sql](../sql/g3/questions/q07.sql) |
| Q08 | Night repeat rate among customers with ≥1 night order | 7,687 / 8,968 = 85.72% | [q08.sql](../sql/g3/questions/q08.sql) |
| Q09 | Refunded GMV / gross GMV by band | Day INR 1,503,782.75 / INR 83,063,651.18 = 1.81%; night INR 378,998.28 / INR 13,940,154.26 = 2.72% | [q09.sql](../sql/g3/questions/q09.sql) |
| Q10 | Duplicate order rows removed | 3,702 | [q10.sql](../sql/g3/questions/q10.sql) |
| Q11 | Raw rows with UTC timestamps | 102,224 | [q11.sql](../sql/g3/questions/q11.sql) |
| Q12 | Night orders per assigned user and free-arm lift | Control 0.650129; free 0.746706; +14.85% | [q12.sql](../sql/g3/questions/q12.sql) |

Q08 is conditional on customers who bought at night; it is not an assigned-user retention estimate. Q12 includes all eligible assigned users, including non-buyers, and is descriptive until interpreted with G4 inference.

## Randomized fee-waiver experiment

The experiment assigns users, so ITT estimates use all 42,000 assigned users, including 33,032 with no delivered night order. There are 21,098 free-delivery and 20,902 control users. The 50/50 sample-ratio check gives chi-square 0.9147 and p=0.3389; this finds no detected sample-ratio mismatch but does not prove randomization. Assignment mechanism and strata were not supplied. Prelaunch standardized differences were small, with the largest absolute city difference 0.01293.

Night conversion is delivered-night-order adoption, not session or checkout conversion. Frequency is the prespecified primary endpoint; variable contribution per assigned user is the financial guardrail. Tests are two-sided at 0.05. Frequency and per-user contribution use user-level Welch inference; adoption uses a Newcombe-Wilson difference interval and pooled proportion test. AOV and variable contribution/order use user-cluster ratio delta methods; user-level bootstrap intervals are sensitivity checks with 5,000 resamples (seed 20261221). Secondary p-values use Holm adjustment where specified. Ratios are conditional on the order mix induced by each arm.

| Outcome | Free | Control | Free minus control, 95% CI | p-value |
|---|---:|---:|---:|---:|
| Night adoption | 21.528% | 21.175% | +0.353 pp [−0.431, +1.137] | 0.3773; Holm 0.7546 |
| Night orders per assigned user, primary | 0.746706 | 0.650129 | +0.096577 [+0.066960, +0.126193] | 1.66×10⁻¹⁰ |
| Night AOV | INR 475.536 | INR 474.543 | +INR 0.993 [−4.206, +6.193] | 0.7081; Holm 0.7546 |
| Variable night contribution per assigned user, guardrail | INR 27.821 | INR 40.298 | −INR 12.477 [−14.155, −10.799] | 5.50×10⁻⁴⁸ |
| Variable night contribution per order | INR 37.258 | INR 61.985 | −INR 24.727 [−25.868, −23.586] | <1×10⁻²⁹⁹; Holm <1×10⁻²⁹⁹ |
| Day orders per assigned user, exploratory | 3.45393 | 3.42130 | +0.03263 [−0.02598, +0.09124] | 0.2752 |
| Day variable contribution per assigned user, exploratory | INR 336.550 | INR 331.537 | +INR 5.012 [−1.069, +11.093] | 0.1062 |
| Total variable contribution per assigned user, exploratory | INR 364.371 | INR 371.836 | −INR 7.465 [−13.772, −1.158] | 0.0204, unadjusted |

The free arm has +14.855% night frequency, with user-bootstrap relative 95% CI +10.05% to +19.72%. Its contribution guardrail is negative, with user-bootstrap CI −INR 14.21 to −INR 10.87 per assigned user. Scaling the point-estimated difference to the 21,098 free users implies about 2,038 additional orders and about INR 263,248 lower variable contribution under stable effects and mix. This is not realized counterfactual cash loss or guaranteed recovery after policy change.

Weekly frequency differences taper from +0.02903 orders/user in week 1 and +0.02145 in week 2, to +0.00611 in week 7 and −0.00002 in week 8. The prespecified early-versus-late difference-in-differences estimate (weeks 1–2 versus weeks 7–8) is −0.02219494 orders/user/week, 95% CI [−0.02789445, −0.01649544], p=2.35×10⁻¹⁴. This supports fading incremental waiver lift; it does not establish exact zero long-term effect or post-waiver behavior.

Potential interference remains because treatment and control share riders and store capacity. Actual night on-time rates are 80.36% free and 80.26% control; the descriptive difference is not proof of no crowding. Observational comparisons between night buyers and non-buyers are selected cohorts and do not identify the causal effect of night ordering. The randomized waiver effect on daytime orders is uncertain, not proof of no halo.

## Four-week demand forecast

The forecast is historical and uses 56 complete post-launch days at the 22 November 2026 data cutoff, not current data. Two expanding-window validation folds compare seasonal naive (same weekday last week) with weekday/trend regression; the trend model was selected on validation. City-day WAPE was 8.01% for the selected trend model versus 8.96% for the naive baseline on validation. On the untouched final holdout, trend WAPE was 8.43% and seasonal naive 7.61%; the selected policy is retained, and the baseline outperforming it is disclosed. Network-total-day holdout WAPE was 4.65% trend and 3.81% naive.

| Forecast week | Dates | Network orders | Heuristic scenario range |
|---|---|---:|---:|
| 1 | Nov 23–29, 2026 | 3,436 | 3,358–3,526 |
| 2 | Nov 30–Dec 6 | 3,384 | 3,306–3,474 |
| 3 | Dec 7–13 | 3,332 | 3,255–3,422 |
| 4 | Dec 14–20 | 3,281 | 3,203–3,370 |

The ranges are centered residual-block scenarios from only four out-of-sample weekly blocks, not calibrated prediction intervals; they do not widen with horizon. The forecast reflects historical mixed-fee status quo. Eight weeks do not establish long-run seasonality, and the trend may extend transient novelty decay. Do not use it to forecast paid-fee rollout or fewer stores without new evidence.

## AI judgment record

One documented error occurred during G1 review. Gemini initially reported the 50/50 assignment imbalance as z≈1.91, p≈0.056. Rechecking the counts showed each arm differed from its expected count by 98, so χ² = 2×98²/21,000 = 0.9146667 and z = 196/√42,000 ≈ 0.956. SciPy returned p=0.3388792392. Gemini acknowledged and corrected the arithmetic. Gemini also initially said refund adjustment would not change the decision before the sensitivity was computed; that unsupported statement was withdrawn. This is an authentic documented correction, not independent validation. The executed SQL/pandas checks provide the analytical verification.

## Limits and next steps

The supplied cost sheet omits other operating expenses, tax, inventory recovery detail, and full refund liability. Store overhead is an accounting allocation, not an identified avoidable cost. Randomization details are unavailable and no-interference may fail. The historical window is short. Re-estimate the outcomes using updated data before a live business decision, test fee reinstatement with a concurrent control, and measure actual avoidable fixed cost before changing operating footprint.

## Reproducibility and query registry

The authoritative answer table contains every exact SQL query, answer scope, units and independent-check status: [evidence/g3_answer_table.md](../evidence/g3_answer_table.md). Query source files are `sql/g3/questions/q01.sql` through `q12.sql`; the financial views are in `sql/g3/financial_model.sql`. G2–G4 evidence manifests record source/code/evidence fingerprints and reconciliation. The dashboard ships only aggregate snapshot data; no customer-, order-, rider- or store-level rows are included.

## Appendix: exact official SQL

Each query below is the executed SQL recorded in the G3 answer registry. Queries run after `sql/g3/financial_model.sql` against the verified G2 DuckDB database; independent-check status is PASS for each answer.

| ID | File | Exact query |
|---|---|---|
| Q01 | q01.sql | `SELECT COUNT(*) AS delivered_orders FROM clean_orders;` |
| Q02 | q02.sql | `SELECT city,SUM(net_gmv) AS net_gmv_inr,DENSE_RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS city_rank FROM clean_orders WHERE since_launch GROUP BY city ORDER BY city_rank,city;` |
| Q03 | q03.sql | `SELECT COUNT(*) FILTER (WHERE hour_band='night') AS night_orders,COUNT(*) AS total_orders, 100.0*COUNT(*) FILTER (WHERE hour_band='night')/NULLIF(COUNT(*),0) AS night_share_pct FROM clean_orders WHERE since_launch;` |
| Q04 | q04.sql | `SELECT hour_band,COUNT(*) AS orders,SUM(gross_gmv) AS gross_gmv_inr,AVG(gross_gmv) AS aov_inr FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;` |
| Q05 | q05.sql | `SELECT hour_band,COUNT(*) AS orders,COUNT(*) FILTER (WHERE on_time) AS on_time_orders, 100.0*COUNT(*) FILTER (WHERE on_time)/NULLIF(COUNT(*),0) AS on_time_pct FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;` |
| Q06 | q06.sql | `SELECT hour_band,orders,net_revenue,rider_cost,packaging_cost,fixed_cost,full_cm,cm_per_order FROM launch_rollup WHERE city='All' AND launch_week=0 ORDER BY hour_band;` |
| Q07 | q07.sql | `SELECT city,orders,full_cm,cm_per_order FROM launch_rollup WHERE city<>'All' AND launch_week=0 AND hour_band='night' AND cm_per_order IS NOT NULL ORDER BY cm_per_order,city LIMIT 1;` |
| Q08 | q08.sql | `WITH buyers AS (SELECT customer_id,COUNT(*) AS n FROM clean_orders WHERE since_launch AND hour_band='night' GROUP BY customer_id) SELECT COUNT(*) AS night_buyers,COUNT(*) FILTER (WHERE n>=2) AS repeat_buyers, 100.0*COUNT(*) FILTER (WHERE n>=2)/NULLIF(COUNT(*),0) AS repeat_pct FROM buyers;` |
| Q09 | q09.sql | `SELECT hour_band,SUM(refunded_gmv) AS refunded_gmv_inr,SUM(gross_gmv) AS gross_gmv_inr, 100.0*SUM(refunded_gmv)/NULLIF(SUM(gross_gmv),0) AS refund_rate_pct FROM clean_orders WHERE since_launch GROUP BY hour_band ORDER BY hour_band;` |
| Q10 | q10.sql | `SELECT COUNT(*) FILTER (WHERE NOT is_survivor) AS duplicate_rows_removed FROM event_lineage;` |
| Q11 | q11.sql | `SELECT COUNT(*) AS raw_utc_rows FROM raw_orders WHERE source_system='legacy_pos' AND ends_with(created_at,'Z');` |
| Q12 | q12.sql | `WITH person AS (SELECT a.customer_id,a.experiment_group,COUNT(o.order_id) AS n FROM raw_assignment a LEFT JOIN clean_orders o ON a.customer_id=o.customer_id AND o.since_launch AND o.hour_band='night' GROUP BY a.customer_id,a.experiment_group), arms AS (SELECT experiment_group,COUNT(*) AS assigned_users,SUM(n) AS night_orders,AVG(n) AS orders_per_assigned_user FROM person GROUP BY experiment_group), baseline AS (SELECT orders_per_assigned_user AS f FROM arms WHERE experiment_group='control') SELECT experiment_group,assigned_users,night_orders,orders_per_assigned_user,100.0*(orders_per_assigned_user/NULLIF(f,0)-1) AS lift_vs_control_pct FROM arms CROSS JOIN baseline ORDER BY experiment_group;` |
