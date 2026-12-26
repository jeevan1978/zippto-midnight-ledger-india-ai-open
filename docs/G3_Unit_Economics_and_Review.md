# G3 — Unit economics, official answers and critical review

**Date:** 21 December 2026 IST. **Input:** verified v1.1 SHA-256 as in G1 and G2. G2 approved and locked by owner; files and private DB are unchanged. G3 uses read-only DuckDB connection and temporary views. No metric contract change.

## Executive finding (not the final CFO memo)

The actual 8-week night operation has positive variable contribution of INR 1,429,286.5704 (48.7096265/order) but negative full-loaded incremental contribution of INR 631,513.4296 loss (−21.5217745/order) after the required INR 2,060,800 night-store cost. Every city and each of the eight launch weeks has negative night full-loaded CM. Day CM under the provided cost sheet is +97.1742779/order. This is contribution, not business-wide profit: the supplied sheet excludes other operating expense, tax, inventory loss details and baseline day fixed costs.

### Waterfall (INR; 28 Sep–22 Nov 2026 placement IST, delivered)

| Component | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Gross GMV | 83,063,651.18 | 13,940,154.26 |
| Discounts | 1,693,106.82 | 318,078.94 |
| 22% goods revenue on GMV less discount | 17,901,519.7592 | 2,996,856.5704 |
| Actual delivery fees | 2,165,745.00 | 339,725.00 |
| **Net revenue** | **20,067,264.7592** | **3,336,581.5704** |
| Rider cost | 5,026,270.00 | 1,701,894.00 |
| Packaging | 1,010,681.00 | 205,401.00 |
| Variable CM | 14,030,313.7592 | 1,429,286.5704 |
| Fixed night stores | 0 | 2,060,800 |
| **Full CM** | **14,030,313.7592** | **−631,513.4296** |
| Full CM / order | 97.17 | −21.52 |
| Refunded GMV | 1,503,782.75 | 378,998.28 |
| Net GMV | 81,559,868.43 | 13,561,155.98 |
| 22% refund commission sensitivity (additional deduction) | 330,832.2050 | 83,379.6216 |
| Sensitivity CM / order | 94.88 | −24.36 |

Primary margin is literal cost sheet, not subtracting refunds twice or treating gross GMV as revenue. All refunds affect net GMV and refund rate; sensitivity assumes loss of 22% on refunded GMV. Actual refund liability, inventory/COGS recovery, credit adjustments or payment costs are not supplied. If unrecovered extra losses exist, actual contribution may be worse. Do not assume either distributor or platform absorbs 100%. All calculations retain fractional paise (1/10000 INR); only ratios and hourly cost allocation use floating point, displayed values rounded.

## City economics and break-even scenario

| City | Night orders | Full CM INR | CM/order INR | Extra orders to break even | Required uplift |
|---|---:|---:|---:|---:|---:|
| Bengaluru | 10,070 | −17,815.72 | −1.77 | 361 | 3.58% |
| Mumbai | 8,973 | −84,421.58 | −9.41 | 1,759 | 19.60% |
| Gurugram | 5,239 | −265,379.95 | −50.65 | 5,566 | 106.24% |
| Hyderabad | 5,061 | −263,896.17 | −52.14 | 5,315 | 105.02% |
| All | 29,343 | −631,513.43 | −21.52 | 12,965 | 44.18% |

Hyderabad is Q7 (lowest CM/order); Gurugram has the largest absolute loss. Bengaluru is near break-even under these accounting assumptions, but no final city policy is justified until G4.

Threshold = ceiling of fixed cost / observed variable CM per order. Exact discrete calculation uses integer fractional-paise amounts: ceil(fixed_cost × observed_orders / observed_variable_CM); extra orders max(0, threshold − observed_orders). No finite positive-volume threshold inferred if historical variable CM/order is non-positive; no rate extrapolated for zero-volume slices. Global 42,308 orders over 56 nights, compared with 29,343 actual; 12,965 additional at same blended economics. City-specific break-even requires 13,001 combined extra because each city must cover its own overhead using its own variable CM/order (36 more than blended global threshold; not a reconciliation discrepancy). No general inequality claimed. Refund commission sensitivity raises the global threshold to **44,929** (+15,586). At unchanged demand, variable CM/order must rise from 48.71 to 70.23 (21.52 improvement). These are static accounting scenarios, **not forecasts** or causal fee elasticity estimates; assume marginal orders comparable to current mix, no capacity/rider-cost step-up or other cost changes, no daytime cannibalization, fixed calendar.

## Hour and week analysis

Actual global night hour demand 00–01: 12,281; 01–02: 8,796; 02–03: 5,303; 03–04: 2,963. Realized allocation gives CM/order −21.24, −21.84, −21.55, −21.68 respectively. This is an accounting allocation, NOT the avoidable cost of closing an hour; decisions on shorter opening windows require actual incremental shift costs and demand response.

All eight weeks are negative, week 1: −18.96/order (3,946 orders), week 8: −22.73/order (3,538). Do not interpret simple weekly change as treatment novelty; that requires group-level comparison.

Rollup row count 90 = 2 bands × (1 all city + 4 cities) × (1 all launch + 8 launch weeks). Hourly observed 110 = (1 all city + 4 cities) × 22 observed hours, because actual delivered placements are absent 04:00–05:59 IST in every city. New explicit coverage output has 120 rows = 5 × 24 hours; 10 rows have zero orders and undefined CM/order. No zero-volume hours silently represented as profitable. No prelaunch data included in these G3 profitability grids. Q01 remains all 16 weeks.

A separate fixed-cost ledger covers every eligible store-night. Hour-level fixed share is original whole store-night fixed/whole store-night delivered night order count, not filtered denominator, in line with v1.1. Empty eligible nights contribute fixed cost to band/city/week and are shown in residual ledger, never invented hourly. The actual residual contains no rows (zero empty nights). The synthetic fixture shows INR 2,300 empty-night loss, NULL per-order CM and an explicit INR 2,300 residual. Full CM across all cities/hours is reconciled to total fixed cost including residual.

## Official answer table

[Executed answers and exact queries](../evidence/g3_answer_table.md). Machine-readable [answers](../evidence/g3_answers.json) and [aggregates](../evidence/g3_economics.json). Query files are in `sql/g3/questions/`; run after `sql/g3/financial_model.sql`. Q12 uses all 42,000 assignment rows (including zero purchasers); control 0.65012917 vs free 0.74670585 night orders per assigned user, +14.8550% descriptive difference. Q8: 7,687/8,968 = 85.7159%, conditioned on actual night buyers; neither metric establishes habit causality or statistically significant lift without G4.

## Gemini critical review — 21 Dec 2026

Shared only computed aggregate results and implementation description; no raw data, user records, IDs or DB. Gemini explicitly stated it had not executed code. It recalculated reported arithmetic, and recommended the following. Dispositions independently validated in code.

| Review observation | Disposition |
|---|---|
| Refund liability could extend beyond commission | Documented literal primary and additional sensitivity, no unsupported COGS liability assumption. Additional sensitivity break-even computed. |
| 90/110 grid rows unclear | Documented grouping sets + 22 observed hours; explicit full hour grid including 04–05 and 05–06 zeros. |
| City/global threshold discrepancy | Documented constrained individual thresholds vs blended threshold, no claim of universally applicable Jensen inequality. Exact integer ceiling and minimality test. |
| Hourly accounting is not marginal closure economics | Clearly labeled allocation, whole-night denominator and residual. No hour-close recommendation. |
| Synthetic edge cases | Added empty store-night, non-positive variable CM (including zero), already profitable slice and exact-ceiling boundary fixtures; fixed allocation invariant and non-additive repeat/zero-arm denominator tests. |
| SLA and discount common-mode risk | Added actual-data checks for inclusive SLA boundary and valid discount domain. G2 validates fee compliance, raw schema and joins. |
| Free-waiver decision | No counterfactual conclusion from fee arithmetic. 15,754 × INR25 = INR393,850 nominal fee value at unchanged order count, not causal loss or recovered net revenue; withdrawing fee can change demand/mix. G4 to assess arm-specific user ITT, city heterogeneity and daytime spillover. |
| Repeat and conversion | Q8 conditional on buyers, Q12 descriptive assigned-user frequency; no significance or habit causality claimed in G3. |

AI review is not a substitute for independent numerical reconciliation and contract checks. No change to approved definitions. G1 real Gemini SRM error remains in M7 log.

## Reproduction

```bash
python -m src.pipeline
python -m src.g3
python -m pytest -q
```

G3 verifies the G2 input fingerprint, source ZIP and completion receipt; compare every one of 316,981 order-level monetary component rows to independent pandas calculation rebuilt from private raw data, all 12 question results, 90 rollup, 110 observed hourly, 120 complete hourly coverage, and 5 threshold rows. Aggregate output promotion uses a manifest written last; no cross-file atomicity claim. G2 remains unchanged. No raw, ID-grain, or private DB export.

Final regression suite: `28 passed in 41.55s` (18 prior G2 tests plus 10 G3 tests). All independent checks passed. One implementation defect surfaced in validation during the first full run (float plus Decimal when comparing hourly allocated cost and residual); explicitly converted both to float for that tolerance-based allocated-cost check, preserving exact decimal band/city/week sums. No change to data or financial definitions.
Second full G3 execution: all five aggregate evidence files have identical SHA-256 checksums. Reproducible outputs verified.
