# Zippto Midnight Ledger — G1 verified data-contract addendum
**21 December 2026 • CR-G1-001 • proposed v1.1 data contract, supplements approved v1.0**  
**Status:** technical G1 profiling complete; methods reviewed by ChatGPT and Gemini; owner acceptance and public-data usage permission pending. No production cleaning pipeline, final answer table, margin conclusion, forecast, or app has been implemented. G2 must reproduce these provisional canonical counts independently in DuckDB SQL.

## 1. Authoritative sources and contest changes
- Actual participant portal observed 21 December, Round 2 (https://placement.acciojob.com/aiopen/): Data Analyst (Gen AI), Build, shortlisted; solo, AI allowed; fresh public repository after 21 Dec 00:00; commits across five days; dashboard/report without login; three-line summary (600 chars); links lock on submission; live until 31 January. Deadline **27 December 2026 23:59 IST** verified in participant portal, superseding earlier generic public rules discrepancy. Internal target remains 26 Dec 18:00 IST. Portal says 100 core + up to 30 bonus **capped at 100**, then 50% project/50% walkthrough. Bonus can protect project score, not increase it beyond 100. Submit yourself, own and explain all analysis; no live AI help during walkthrough.
- v1.1 ZIP URL https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip, downloaded and checked with unzip CRC. SHA256 `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`. v1 also downloaded; SHA256 per member comparison: all seven shared files identical; only README and questions.md added. Separate official questions file https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797841249760-zippto_12_questions.txt is byte-identical to questions.md (SHA256 `182127572eda790da460d73f006decd3d777f2bfa7633bf92853fa56c13bb916`). Portal confirms both links.
- Raw ZIP and extracted data remain immutable/private. Portal authorizes public submission artifacts, but does not expressly authorize raw-data redistribution. Publish only authorized aggregate outputs; no raw customer, order, rider IDs or individually identifying rows in repo/dashboard. Verify permitted deployment data access with organizer before public launch. No raw file publication authorized by this addendum. Keep local raw path gitignored.

## 2. Inventory and actual schemas (verified)
| Member | Rows or contents | Columns / logical data types |
|---|---:|---|
| orders.csv | 340,249 × 15 | order_id, customer_id, store_id, rider_id, city, created_at, source_system, status (strings); gmv, discount, delivery_fee (decimal currency); promo_code (nullable string); promised_minutes (integer); delivered_minutes (nullable integer concept, CSV read as float); is_test (boolean) |
| customers.csv | 42,000 × 3 | customer_id unique, city, signup_date ISO date |
| experiment_assignment.csv | 42,000 × 3 | customer_id unique, experiment_group, assigned_at ISO date |
| stores.csv | 28 × 3 | store_id unique, city, night_enabled boolean |
| riders.csv | 240 × 2 | rider_id unique, city |
| cost_rider_by_hour.csv | 24 × 2 | hour integer unique 0–23, rider_cost_per_order decimal INR |
| cost_sheet.json | 3 constants + notes | gross_margin_on_goods 0.22; packaging_cost_per_order 7; night_store_cost_per_store_per_night_inr 2300 |
| README.md | v1.1 details | confirms negative refund records and mixed source timestamps; v1 shared contents unchanged |
| questions.md | 12 questions | scope, placement in IST, launch, cleaned delivered orders |

No items or separate promo file exists. Promo fields embedded in orders. All dimension PKs unique, complete, no duplicated rows. See executed notebook for all column missingness/distinct counts, schema, exact per-file checksums, input values, and executable diagnostics. Currency decimal/paise should be maintained for monetary sums; source amounts have two decimals, percentage multiplication may yield fractional paise so do not prematurely round.

## 3. Audit findings & canonicalization (counts are observed; final pipeline not yet run)
### Row conservation
| Stage | Rows |
|---|---:|
| Raw | 340,249 |
| Exact redundant rows | -1,133 |
| Remaining non-identical but semantically duplicate rows (same order_id; city or timezone format only) | -2,569 |
| Canonical events | 336,547 |
| Test events | -900 |
| Canonical non-test events | 335,647 |
| Cancelled | 8,661 |
| Refund events | 10,005 |
| Delivered order facts | **316,981** |

Raw status counts delivered 321,328 / cancelled 8,793 / refunded 10,128. Canonical before removing test delivered 317,851 / cancelled 8,691 / refunded 10,005. After test removal, reconcile above. Duplicate IDs each exactly two raw rows (3,702 pairs); redundant rows include 17 test duplicates. All 2,569 nonexact pairs agree on canonical city and IST instant; nonformat fields identical. 1,794 pairs differ raw city; 1,547 pairs differ timestamp/source (overlap). Do not dedup before preserving raw UTC and test counts. Record original raw row ordinal and all duplicate provenance; deterministic survivor by explicit raw ordinal only after equality assertion. Fail closed on conflicting nonformat fields. Canonical refunds have distinct -R event IDs; do not strip suffix before dedup.

### Issue register (raw affected counts may overlap; only row-flow exclusions sum)
| Issue / severity | Actual evidence | Fix / acceptance |
|---|---|---|
| Duplicates / critical | 3,702 total redundant IDs; 1,133 exact, 2,569 formatting only | Normalize city/time first; validate each repeated ID identical in canonical fields; dedup once. Q10=3,702 incl 17 test copies; reproducible subcounts. |
| Mixed timezone / critical | 102,224 legacy_pos strings UTC Z, 238,025 app strings naive IST; 17,710 raw events flip night/day when converted | Strict parse by source and Z marker, convert UTC +05:30, localize app naive IST, derive placement date/hour/week afterward. No ambiguous/unparseable observed. Q11=102,224 raw before any exclusions. |
| City aliases / high | 102,359 raw noncanonical city records, 13 source spellings to 4 cities | Exact mapping below. Every non-test normalized city matches store, rider and customer dimensions. |
| Refund events / critical | 10,128 raw negative rows; 10,005 canonical all status REFUNDED; 66 full refunds | Terminal `-R` stripped to parent key *after* event dedup. All 10,005 unique parents match one delivered order, identifiers/city/promise match, refund magnitude ≤ parent gross, delay exactly +6h. Keep delivered count even for full refunds. |
| Test orders / high | 917 raw flag true; 900 canonical, 870 delivered + 30 cancelled; all 917 raw unmatched customer IDs and nonstandard IDs, 171 raw positive-GMV discounts > GMV (all test) | Exclude is_test=true after dedup; do not use unknown IDs as blanket deletion; no remaining non-test FK or overdiscount issue. |
| Cancellations / high scope | 8,793 raw, 8,661 canonical non-test | Exclude from delivered question and cost metrics; retain audit. |
| Missing fields / expected | promo_code null 280,899 raw; delivered_minutes null 18,921 raw = cancelled/refunded exactly, no delivered null | Missing promo means no promo; no delivered discount with null promo or present promo with zero discount. Preserve missing cancelled/refund delivery time; do not impute as zero. SLA denominator all clean delivered; valid positive promise/actual observed. |
| Time coverage / high | 112 delivered placement dates, 2026-08-03 06:00:31 to 2026-11-22 23:59:33 IST; 36 canonical Nov 23 refund events only | End operating spine on Nov 22, not refund event max. Late refunds attach to parent placed Nov 22. No prelaunch night delivered or postlaunch night on disabled stores. |
| Referential integrity / high | 917 raw orphan customer rows all test; 0 store/rider orphans; no non-test orphan or normalized city mismatch | Validate FK and one-to-one/many-to-one join cardinality explicitly. Customer signup precedes all delivered orders. |
| Assignment / high | 42,000 unique assignments bilateral match customers; all assigned Sep 28; 33,032 assigned users no postlaunch night order; 1,666 no delivered order ever | Anchor all assigned users including zeros; validate pre-treatment city and assignment. |

City mapping (counts of noncanonical raw variants): Bangalore→Bengaluru 11,578; BLR→Bengaluru 11,501; 'bengaluru '→Bengaluru 11,624; Bombay→Mumbai 15,687; mumbai→Mumbai 15,577; Gurgaon→Gurugram 9,228; gurugram→Gurugram 9,088; Hyd→Hyderabad 9,035; 'hyderabad '→Hyderabad 9,041. Canonical names unchanged. Sum 102,359. Preserve the raw city on provenance and never silently invent alias rules.

## 4. Locked metric decisions that resolve D01–D09
- Delivered orders: canonical event group one row per delivered non-test order; refund separate ledger, parent one-to-one. Night = placement IST hour 0–3 inclusive; 04:00 exact day. Since launch >= 2026-09-28 00:00 IST; main scope end exclusive 2026-11-23 00:00 IST. 8 launch-relative weeks; all-time Aug3–Nov22 (16 weeks).
- Gross GMV is delivered positive order GMV; refund magnitude = -refund event GMV. Q2 and Q9 attribute refund to parent's original city, hour, week and launch cohort (not refund event). **4,303 refund events cross night/day, 33 cross launch date** by occurrence vs parent; separate refund event time retained for audit. Q4 AOV uses gross GMV, not net. Q5 valid delivered actual <= promised minutes (all clean delivered complete).
- Official cost note is authoritative: net revenue = **0.22 × (gross GMV − discount) + actual delivery_fee**. Primary margin = this minus rider cost by normalized placement hour, ₹7 packaging per delivered order, and eligible fixed night overhead. Cost sheet does not explicitly reduce goods margin for refunds, therefore literal primary formula for Q6/M2. Refunds explicitly included in net GMV/refund rate; show separately labeled sensitivity subtracting 22% × refunded GMV from primary CM, conditional on refund economics. Do not claim sensitivity outcome unchanged until actually run. No double subtraction of discounts, fees or refunds.
- Rider: 0–3 ₹58, 4–5 and 22–23 ₹42, 6–21 ₹34. Night-enabled stores: 4 per city × 4 cities = 16; 56 launch nights Sep28–Nov22 => 896 store-night rows. Observed all 896 have at least one delivered order: actual zero-order count **0**, but still build complete spine. ₹2,300/store/night => ₹2,060,800 fixed total (₹515,200 per city). Cost sheet says spread over each store-night's orders: order-level allocated fixed cost for observed nights = fixed / count of all delivered night orders in store-night; do not recalc denominator on filtered group/hour. For zero-order synthetic cases maintain cost as residual ledger, never lose it. At group/hour view, distinguish realized order-share accounting allocation matching literal store-night spreading (not causal metric) from optionally standardized assigned-city share sensitivity; do not present group allocations as causal. Store-night cost full total remains invariant; retain independent ledger. Primary Q6/Q7 aggregated independent cost, exactly once. To comply with prior v1.0 group policy, separately label standardized preassigned city arm allocation (weights using assigned users rather than actual orders; zero-order costs retained) if showing full-loaded comparison by experiment. Avoid switching definition without label. Variable ITT margin remains causal decision metric only under valid experiment assumptions.
- Repeat rate = distinct ≥2 delivered night orders / distinct ≥1 in exact selected scope, recompute not average. Q12 denominator all 42,000 eligible assigned users split by assigned arm; day/other user metrics same anchor. No conditioning on purchase.
- Actual night fee compliance: aggregate cross-tab 13,589 delivered control orders paid ₹25, 15,754 treatment paid ₹0, no deviation. This is audit, not treatment effects.
- Global 50/50 SRM: 21,098 free / 20,902 control, expected 21,000 each, scipy.stats.chisquare χ²=0.9146666667, p=0.3388792392. No detected global SRM at 0.05; not proof of randomization. Per-city diagnostic p Bengaluru .25664, Gurugram .42643, Hyderabad .96306, Mumbai .23683 (unadjusted). Full prelaunch balance, confidence intervals, novelty and effect analysis reserved M4. No causal conclusions now.

## 5. AI judgment (actual mistake, not invented)
21 Dec 2026 — Gemini reviewed aggregate G1 counts and initially stated z≈1.91, p≈.056, describing randomization as borderline. ChatGPT challenged arithmetic: deviation of each group from expected is 98, not 196; χ²=2×98²/21000=0.9146667, z=196/√42000≈.956. Gemini explicitly acknowledged and corrected. Independently executed SciPy returned p=0.33887923920748797. Also corrected Gemini's unsupported claim that refund adjustment would not change decision before margin is computed; it acknowledged sensitivity output unknown. Record this real event in M7 alongside check and correction; user must understand underlying math.

## 6. Gate decision / remaining checks
D01 verified portal/v1.1 and questions; D02–D09 technically resolved with documented assumptions above; D10 raw publishing rights absent in portal, still pending publication gate. Technical G1 approved by AI reviewers with correction; actual audit invariants executed in pandas (not production tests). No overwrite of approved v1.0; owner accepts addendum CR-G1-001 before G2. Required G2: DuckDB deterministic canonicalization, exact row accounting with raw scope, conflict and key validation, timezone tests, all refund links, store-night spine incl synthetic zero scenario, exact Q10/Q11, independent reconciliation against notebook. No M2 result yet. No final links submitted. Portal confirms bonus cap and locked links; plan 26 Dec internal deadline with actual portal 27 Dec 23:59.
