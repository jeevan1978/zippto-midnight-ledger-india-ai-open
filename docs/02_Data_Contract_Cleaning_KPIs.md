# Zippto Night Owl | Data contract, cleaning and metric dictionary
**Baseline:** v1.0 • 21 Dec 2026 • frozen proposed rules; all schema-dependent decisions are blocking until verified.

## Source inventory and open questions
Record every ZIP member filename, sha256, size, raw count, columns, types, nulls, candidate PK/FK, sample values, date coverage and data dictionary. Never assume an items table exists: earlier brief mentioned it, updated brief may combine order/promo fields. Raw files immutable, local/private unless licensing permits public sharing. Maintain raw-row identifier and source provenance. Verify currency, tax, merchant revenue/take rate/COGS if supplied, delivery fee, funding of discounts, refund fields, rider cost basis, packaging basis, store eligibility and opening calendar.

| TBD | Owner action / blocking effect |
|---|---|
| D01 current ZIP version, checksum, questions.md, readme, cost sheet | Participant verifies portal; block ingestion until selected version confirmed. |
| D02 order grain and keys, duplicate identity, refund event keys and parent linkage, conflicting versions | Profile raw data; block dedup/refund rules. Never dedup just by order_id if legitimate refund rows share it. |
| D03 timezone encoding (explicit Z/offset, marker or naive IST); order vs refund timestamps | Inspect exact examples; no inference by time of day. Quarantine unresolved encoding; block final counts. |
| D04 city aliases, canonical city source, joins and store city changes | Compare distinct values, dimensions; disclose unknowns; prevent join fanout. |
| D05 test and delivered flags/statuses, promised and actual duration/timestamps | Inspect dictionary; block delivered count and SLA definition. |
| D06 revenue/discount/refund/fee formula, rider and packaging rates, tax/cost units | Reconcile cost sheet with examples; block margin until verified. Do not equate GMV to platform revenue if take rate/COGS is specified. |
| D07 store eligible opening nights, dates, fixed cost grain, closure/activation dates, calendar coverage | Build complete eligible store-night spine only after verifying; block full-loaded margin. |
| D08 assignment ID, group mappings, assignment dates, eligibility, duplicate/crossover, pre-assignment city | Verify all assigned users incl. non-orderers; block ITT and allocated group overhead if unresolved. |
| D09 exact definition of refund rate, pre/post scope, AOV, on-time, data completeness | Verify questions.md/brief. Record deviations by controlled change. |
| D10 public-data rights, sensitive columns and hostable artifact limits | Publish only authorized minimum aggregates; block public deployment if privacy/licensing uncertain. |

## Cleaning protocol
1. Read raw rows with stable source ID. Profile missingness, invalid types, uniqueness, foreign keys and temporal coverage. Count UTC raw rows **before** removing duplicates/test/refunds.
2. Detect exact duplicate event rows and conflicting business-key records; only remove with documented rule and deterministic winner. Preserve duplicate evidence and Q10 exact removal count. Retain legitimate refund events.
3. Normalize city whitespace/case/known aliases via explicit mapping from source and dimensions; report changed rows and unresolved cities.
4. Convert order placement instant to Asia/Kolkata once. Explicit UTC to IST +05:30, offset-aware converted rather than relabeled; documented naive IST localized; ambiguous quarantine. Night [00:00,04:00) IST, day otherwise; date/week derived after conversion. Post-launch >= 2026-09-28 00:00 IST. Weeks anchored to launch, report partial weeks.
5. Exclude test/internal orders using confirmed rules; count rows and affected distinct orders. Keep non-delivered status for audit; primary questions use cleaned delivered orders.
6. Separate signed refund events from order grain; link to original order; preserve gross GMV and positive refund magnitude. Validate unmatched/multiple/partial/full refunds; no double subtraction of refunds already embedded in totals. Adopt source-defined recognition period; disclose cross-period/unmatched cases rather than guess. A fully refunded delivered order remains delivered unless authoritative status says otherwise.
7. Aggregate items/promo/refunds to order grain before joining; validate expected join cardinality, unmatched keys and sums. Never multiply revenue or costs by detail rows. Re-run pipeline from immutable raw deterministically.
8. Audit table: issue_id, source, predicate, grain, count before/affected/removed/modified/after, overlapping issue flags, severity, rule, rationale, evidence/test, residual. Sequential exclusions reconcile totals; affected counts may overlap and must not be summed as deletions.

## Canonical logical tables (physical names TBD)
raw_events; clean_orders (one row/delivered order with flags/GMV/refund/net revenue/variable costs/IST dates); refund_events (one event); store_nights (one eligible store/date incl zero orders, cost); assignments (one eligible assigned user at assignment); user_metrics (one user incl zero orders); user_week; audit; metric_catalog; answer_table. Preserve row/grain contracts; reject join multiplicity changes.

## Metrics
Unless explicitly all 16 weeks, Q02–Q09 and Q12 post-launch. Gross GMV = source gross order GMV (before refund), net GMV = gross GMV − valid refund magnitude, AOV = gross GMV / delivered count. Net revenue = confirmed revenue basis less relevant merchant/platform discounts and refunds plus actual recognized delivery fee **if** required by source; do not add fee if already included. Document precise formula after D06. Currency INR, retain integer paise/decimal where supported; round only for display.
| ID | Formula/source scope |
|---|---|
| k_orders | COUNT distinct delivered order IDs |
| k_gmv | SUM gross GMV; net GMV separate label |
| k_aov | SUM gross GMV / count delivered; not mean of daily/city means |
| k_refund | SUM valid refund magnitude / SUM gross GMV × 100 |
| k_ontime | delivered within promised duration / delivered with valid duration+promise ×100; report missing count, confirm denominator with brief |
| k_repeat | distinct users with >=2 eligible orders / distinct users with >=1 within filtered cohort/window; recompute at customer grain, not average subgroups; Q08 night only post-launch |
| ue_var | SUM net revenue − SUM rider costs − SUM packaging costs (and other specified variable cost only) |
| ue_full | ue_var − SUM eligible store-night overhead in scope, incl zero-order nights. Per order = total / delivered count; if zero orders show N/A and actual total loss, not zero. Day incremental night overhead = zero. |
| exp_freq | total delivered night orders / all eligible assigned users per arm, including zeros |
| exp_lift | (treatment/control − 1) ×100 (undefined if control zero) |

### Cost ledger and filter policy
Do not replicate store costs on every order. Aggregate order component and independent store-night cost components across aligned dimensions. All group/all hours full-loaded is canonical. For within-night hourly views, allocate fixed store-night cost across actual open hours using time-open fraction (equal only if verified 4 equivalent hours); zero-order hour retains cost, per-order N/A. Report as accounting allocation, not avoidable hourly cost. For experiment group, present variable ITT margin separately; if displaying fully allocated margin, use a prespecified assignment share based on eligible pre-treatment assigned city (not realized order share), plus unassigned/residual bucket if needed; weights must sum to 1, including zero-order nights. If pre-assignment city unavailable, globally allocate by assigned group share and label city-arm cuts as conditional or suppress full-loaded arm/city split until defensible. No fabricated city or per-store assignment. Reconcile total costs across all groups/hours; disclose assumptions. No store-cost multiplication by filters. Scope windows must include only eligible operating nights.

## Answer catalog (pending execution — no numbers)
Each query ID maps to its SQL file; exact query, result value/units, dataset checksum, scope, version, evidence and independent verification status recorded.
| ID | Question / defined scope |
|---|---|
| Q01 | Clean delivered order count, all 16 weeks. |
| Q02 | Net GMV by city since launch, ranked descending, show tie policy. |
| Q03 | Night orders / all delivered post-launch orders ×100. |
| Q04 | Gross GMV AOV night vs day, post-launch. |
| Q05 | On-time % night vs day since launch. |
| Q06 | Full-loaded CM/order night vs day since launch, include zero-order store-nights. |
| Q07 | Worst city by full-loaded night CM/order; exclude undefined zero-denominator cells from rank, disclose actual cost. |
| Q08 | Night repeat rate post-launch (>=2 night orders among >=1 night order customers). |
| Q09 | Refunded GMV / gross GMV for night and day since launch. |
| Q10 | Duplicate order rows removed (audit; raw-to-clean delta specifically attributable to dedup). |
| Q11 | Raw rows with UTC timestamps (before cleaning). |
| Q12 | Night orders per assigned user free vs control, percentage lift since launch. |

No illustrative value is an answer; fill only by executed reproducible query after G1/G2.
