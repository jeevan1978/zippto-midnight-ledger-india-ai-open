# G4 — Randomized fee-waiver experiment, daytime habit and demand forecast

**21 December 2026 IST.** Input: locked G1 v1.1 data contract, G2 and G3 evidence. All 42,000 assigned users, complete 8-week post-launch window (28 Sep–22 Nov 2026 IST), delivered orders only. G4 starts from the private G2 DB, read-only temporary G3 views. Independent raw pandas reconstruction agrees at every user, user-week and city-day grain. No source identifiers or user-level outputs published.

## Experiment validity

- Assignment user-level, same launch date, no missing customer/assignment matches, no duplicate users. 21,098 free / 20,902 control. Chi-square SRM 0.9146667, p=0.338879: no detected 50/50 imbalance at alpha .05; not proof of randomization. City p=.2566/.4264/.9631/.2368; prelaunch orders SMD −.00215, GMV −.00607, tenure −.02555, city maximum absolute SMD .01293. Mechanism or strata not supplied; brief says randomized.
- 15,754 free night delivered orders paid zero, 13,589 control paid INR25; no deviations in observed delivered orders. No unassigned orders. 33,032 assigned users made no delivered night order; retained with zero frequency and margin. Night conversion is **delivered-night-order adoption**, not session/checkout conversion (no impression/click/session data).
- User is the clustering/analysis unit; Welch intervals and tests for mean differences, Newcombe-Wilson difference CI and pooled two-proportion z test for adoption, user-cluster delta method AOV and variable CM/order (ratio of sums). 5,000 within-arm whole-user bootstrap (seed 20261221) provides sensitivity CI for frequency, margin and ratios; no order-row independence assumption. Two-sided alpha=.05; frequency primary; variable CM/user financial guardrail; secondary family conversion/AOV/CM per order Holm adjustment. Exploratory spillover, total and city outcomes unadjusted and not confirmatory. Weekly intervals pointwise, not simultaneous. Numerical p-value floor 1e-300 for underflow (report <1e-299, not zero).
- Independence/no-interference is an assumption; both arms use shared store/rider capacity. Actual night on-time control 80.26%, free 80.36% (descriptive conditional SLA; not proof of no interference). Possible interference, unobserved randomization protocol, operational shocks, refunds and short follow-up limit generalization. ITT of assignment, not effect of launching night delivery or effect of night ordering itself.

## Core results

All differences free minus control. INR units where applicable. 95% CI for absolute difference; bootstrap alternatives in JSON.

| Metric | Free | Control | Difference (95% CI) | Two-sided p |
|---|---:|---:|---|---:|
| Night adoption | 21.528% | 21.175% | +0.353 pp (−0.431, 1.137) | .3773 |
| Night orders/assigned user | .746706 | .650129 | +.096577 (.066960, .126193) | 1.66e-10 |
| Night AOV | 475.536 | 474.543 | +.993 (−4.206, 6.193) | .7081 |
| Variable night CM/assigned user | 27.821 | 40.298 | −12.477 (−14.155, −10.799) | 5.50e-48 |
| Variable night CM/order | 37.258 | 61.985 | −24.727 (−25.868, −23.586) | <1e-299 |
| Refund-adjusted night CM/assigned user | 25.708 | 38.442 | −12.734 (−14.347, −11.121) | 7.31e-54 |
| Day orders/assigned user | 3.45393 | 3.42130 | +.03263 (−.02598, .09124) | .2752 |
| Day variable CM/assigned user | 336.550 | 331.537 | +5.012 (−1.069, 11.093) | .1062 |
| Total orders/assigned user | 4.20064 | 4.07143 | +.12921 (.06353, .19488) | .000115 |
| Total variable CM/assigned user | 364.371 | 371.836 | −7.465 (−13.772, −1.158) | .0204 exploratory |

Holm secondary p: adoption .75456, AOV .75456, variable CM/order <1e-299. Bootstrap 95% absolute CI frequency [.06640,.12572], variable CM/user [−14.209,−10.871], AOV [−4.069,6.103], CM/order [−25.836,−23.606]. Frequency relative lift +14.855%; bootstrap relative CI in evidence. Ratio outcomes conditional on induced order mix, not individual causal effects. No statistically distinguishable adoption or AOV effect. Buyer intensity 3.469 orders/free buyer (4,542 buyers) vs 3.070/control buyer (4,426); conditional descriptive, not a causal identification of a fixed buyer stratum. Higher frequency with nearly unchanged adoption suggests intensity rather than broad acquisition, without proving same individuals would buy in both arms.

Financial decision guardrail is negative: +14.855% volume at −INR12.477 variable CM per assigned user. Point-estimate scaling to 21,098 free users gives ~2,038 additional orders and ~INR263,248 lower variable CM under stable effects and same mix (roughly −INR129 per incremental order). Not realized counterfactual cash loss and not a guaranteed recovery from switching policies; transition/capacity/interference can change response. Total variable CM difference remains negative on exploratory unadjusted inference; no statistically reliable daytime halo detected.

## Novelty and habit

| Week | Free orders/user | Control orders/user | Difference |
|---|---:|---:|---:|
| 1 | .10840 | .07937 | +.02903 |
| 2 | .10034 | .07889 | +.02145 |
| 3 | .09536 | .08511 | +.01025 |
| 4 | .09044 | .07904 | +.01140 |
| 5 | .08830 | .08014 | +.00817 |
| 6 | .09167 | .08148 | +.01019 |
| 7 | .08797 | .08186 | +.00611 |
| 8 | .08423 | .08425 | −.00002 |

Prespecified early (weeks 1–2 mean) vs late (weeks 7–8 mean): paired within-user weekly changes, then Welch free-minus-control change (difference in differences). Effect −.02219494 orders/assigned user/week, 95% CI [−.02789445,−.01649544], p=2.35e-14. Control early→late +.00392; free −.01827. Strong evidence of fading incremental waiver lift, not proof of exact zero late effect or of behavior after the waiver stops. Week 8 interval [−.00632,.00627].

Bonus B1: customers with any night delivery postlaunch (8,968) daytime orders/user/week .43174 pre → .42989 post; non-buyers (33,032) .42489 → .42966. Self-selected cohorts; neither evidence of causal habit nor comparable randomized segments. Randomized waiver effect on day orders and day contribution uncertain (CIs cross zero); effect of night ordering itself not identified. Do not claim no possible halo.

## Accounting city-arm view, not causal full CM

Use v1.1 full store-night cost across all eligible nights, allocated two ways: realized order-share and separately preassigned-city user share. Both reconcile. At fixed city exposure and stable effects under no interference, standardized city control accounting is a static all-paid policy scenario, not a measured rollout or guaranteed operating result. All-paid extrapolation may fail upon fee reinstatement and user backlash.

| City | Control CM/order, standardized 8w | Free CM/order, standardized 8w | Control CM/order, standardized weeks 7–8 |
|---|---:|---:|---:|
| Bengaluru | +7.90 | −10.33 | +8.03 |
| Mumbai | −0.74 | −16.59 | +2.47 |
| Gurugram | −47.92 | −52.94 | −43.47 |
| Hyderabad | −43.85 | −59.66 | −44.06 |

Control and free nationally standardized fully loaded −13.65 and −28.32/order; realized order-share accounting −8.31 vs −32.91/order. Accountancy allocations must not be called causal store overhead effects.

## Bonus B2: four-week demand forecast

56 complete daily city observations for 4 eligible stores per city. Calendar spine includes every eligible night; not zero-filled invented missing dates. Forecast origin 22 Nov 2026; next days 23 Nov–20 Dec are out-of-sample relative to supplied data (historical forecast at data cutoff, not current-date prediction; no actuals supplied).

Two expanding-window 7-day selection folds, train through days 28 and 35; choose lower city-day WAPE before untouched days 43–56 final holdout. Models seasonal naive same weekday last week and linear weekday/trend regression. Validation naive 8.96%, trend 8.01%; holdout naive 7.61%, selected trend 8.43%. Network-total-day holdout WAPE naive 3.81%, trend 4.65%. Retain selected policy rather than retroactively shopping on holdout; show both errors and flag baseline stability. Refit 56 days; no future labels. City totals sum to network. Heuristic scenario bands from 5000 draws of four centered 7-day out-of-sample joint city residual blocks (two selection folds and two holdout weeks). Not calibrated 90% prediction intervals, too few independent blocks, do not widen by horizon; display as scenario range only.

| Forecast week | Dates | Network point | Heuristic scenario range |
|---|---|---:|---:|
| 1 | Nov 23–29 | 3,436 | 3,358–3,526 |
| 2 | Nov 30–Dec 6 | 3,384 | 3,306–3,474 |
| 3 | Dec 7–13 | 3,332 | 3,255–3,422 |
| 4 | Dec 14–20 | 3,281 | 3,203–3,370 |

Trend may extrapolate transient novelty decay beyond its plateau; possible explanation for baseline outperforming trend on holdout, not proven structural mechanism. Forecast is historical mixed fee-policy status quo; cannot forecast all-paid or fewer store-nights from these observations. 8 weeks too short to infer long-run seasonality. Before a business deployment use updated data, revalidate and favor stable baseline if appropriate.

## Gemini critical review and dispositions

Gemini reviewed only aggregate outputs; did not run code or inspect raw data. It verified arithmetic and suggested: note interference (added arm SLA diagnostic, no proof of no crowding); clarify early-late as two-arm paired user change and exact weekly units (done); check control weeks 7–8 city economics (done, Mumbai slightly positive late); distinguish conditional intensity from causal acquisition (done); report exact Holm and cluster ratio CIs (already computed, documented); disclose potential novelty-confounded trend, limited non-widening historical scenarios and mixed-policy forecast (done). Gemini proposed immediate cessation, city shutdown/consolidation and a specific price test; final CFO recommendation should be cautious and strategic: stop scaling blanket waiver, staged fee reinstatement/monitoring, paid pilot in Bengaluru/Mumbai, assess actual avoidable fixed costs and test limited operating footprint in Gurugram/Hyderabad rather than guaranteeing savings or elasticity. No proven precise optimal fee or store count.

## Provisional business decision for G6

The current universal subsidy should not be expanded. Seek staged rollback of free delivery, with control-style payment and monitoring for retention, refunds, on-time and variable CM/user. Prioritize Bengaluru and Mumbai controlled optimization (late accounting near/over break-even) and investigate major operating cost reductions or pause tests in Gurugram/Hyderabad if fixed costs avoidable. Three core pieces of evidence: (1) night full CM −INR6.32 lakh (−21.52/order), (2) randomized fee waiver raises frequency but lowers variable CM/user by INR12.48 with narrow CI, (3) strong fading incremental lift with no statistically reliable daytime halo. Remaining risk: interference and policy transition, refund cost beyond supplied sheet, sticky costs, model drift/short window. Avoid claiming that an observed loss is profit loss inclusive of all costs.

Evidence: `evidence/g4_balance.json`, `g4_experiment.json`, `g4_cost_accounting.json`, `g4_forecast.json`, `g4_reconciliation.json`. Tests and script reproduce without publishing user-grain rows. G4 includes bonuses B1 and B2; grounded ask-the-data chat reserved for dashboard G5. G5/G6 still require live deploy, final report and public repo under portal rules.

## Execution and reproducibility record

- Production `python -m src.g4` with 5,000 bootstrap draws: PASS, all 42,000 users, 336,000 user-weeks and 224 daily city rows independently matched.
- Full pytest suite **38 passed in 47.15s** (28 previous + 10 G4 tests; tests use 500 bootstraps for speed; production uses 5,000).
- Second full production execution: six G4 evidence files byte-identical by SHA-256 comparison.
- First forecast validation rejected a date index whose storage unit was microseconds instead of nanoseconds despite matching dates; normalized index precision and retained strict 56-day completeness check. No data changed.
