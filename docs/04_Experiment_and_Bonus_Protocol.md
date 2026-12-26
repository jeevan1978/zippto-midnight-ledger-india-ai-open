# Zippto Night Owl | Experiment and bonus analysis protocol
**Baseline:** v1.0 • 21 Dec 2026 • preregistered proposed analysis; not run. Resolve D08 before effects.

## Primary experiment estimand and validity
Randomized fee waiver among users, expected ~50/50. Assignment table defines denominator, not order table. Verify unit, randomization mechanism, eligibility, dates, duplicate/crossover, exposure timing, pre-treatment city/behaviour and missingness. Anchor one row per eligible assigned user, left join eligible post-assignment/post-launch events, retain zeros. Dynamic assignments: use documented at-risk exposure/consistent window; Q12 follows official since-launch definition even if separate inference needs cohort adjustment. Never condition primary analysis on actual received fee, active customers, or post-treatment city/behaviour. Report noncompliance and attribution.
Before looking at effects: chi-square/binomial SRM vs intended allocation (if stratified/timed, use protocol-specific expected counts), group counts, missing assignment, prelaunch order count/GMV and city if recorded pre-treatment; standardized mean differences and distributions. SRM flag p<0.05 prompts investigation, not proof of bias; do not silently rebalance. If randomization compromised, state limits and show sensitivity; not causal certainty.

## Metrics and inference
| ID | Estimand | Method |
|---|---|---|
| E01 conversion | fraction assigned with >=1 delivered night order | difference pp, group proportions, 95% CI for difference (Newcombe or justified method), two-proportion test; handle small cells. |
| E02 frequency (primary) | night orders / assigned user | mean difference, relative lift, Welch or assignment-respecting randomization test; user bootstrap 95% CI. |
| E03 AOV | total gross night GMV / night orders | ratio-of-sums difference/relative lift, user-cluster bootstrap or delta method, p-value via appropriate inference (not order-row t-test), conditional order-mix interpretation. |
| E04 variable CM/user | total variable CM / assigned users | mean difference, bootstrap CI + justified test. Zero orders -> zero variable margin. |
| E05 variable/full CM/order | ratio-of-sums, full cost allocation shown separately for accounting | user-cluster inference for variable ratio; accounting allocations clearly labeled, not treated as causal individual costs. |
| E06 novelty | weekly per-assigned-user frequency, conversion, CM | same fixed eligible denominator when valid; weekly treatment-control effects with 95% CIs, compare early vs late using user-level repeated outcomes/cluster-aware inference. |

Report point estimates both arms, absolute effect, relative effect if denominator nonzero, n, CI, p, units, window, method, missingness. Pre-specify E02 primary, E04 decision guardrail, remaining secondary/exploratory; report unadjusted and Holm secondary p-values if feasible, no cherry-picking. Two-sided alpha 0.05. Bootstrap seed 20261221, target 5,000 user-level resamples (adjust for runtime transparently); resample entire user histories within arms or randomization blocks. For ratio denominator zero, report undefined; for weak evidence state uncertainty. Weekly pointwise intervals aren't simultaneous confidence bands; don't declare novelty from one significant week. Explain power, spillover, schedule changes, compliance, generalization, multiple outcomes and short follow-up. Do not infer Night Owl launch causality merely from waiver.

## Bonus B1 daytime habit/halo
(1) Descriptive post-launch night-user vs non-night-user cohorts: compare daytime orders/user/week and prelaunch daytime baseline; show selection bias and cohort denominators. (2) Randomized waiver ITT effect on daytime orders/user and total orders/margin/user incl zeros: same assignment, report CI. Causal effect of waiver on daytime ordering under verified assumptions, **not** causal effect of night ordering or proof of habit. Distinguish substitution from total incremental demand. Prefer B1 first.

## Bonus B2 four-week demand forecast
Daily night delivered orders per city/total after launch. Verify complete days and store exposure; no filling missing days as zeros without evidence. Hold out final 1–2 weeks and use rolling-origin validation if enough complete days; compare seasonal-naive (same weekday last week) and simple ETS/weekday regression. No leakage from holdout or future data. Select lower validation MAE/WAPE (if denominator nonzero); report train/test, baseline, errors, uncertainty intervals, seasonality and eight-week post-launch limitation. Refit on all verified post-launch observations and forecast next 28 calendar days, summarize four weeks. No unsupported policy forecasts. If model fails or no reliable dates, label insufficient evidence.

## Bonus B3 grounded chat and optional CFO simulation
Chat contract in 03; answer only from verified metrics. For calculator, use static scenario T = q*(variable contribution per order + incremental fee) − avoidable fixed cost with explicit assumptions; do not assume fee change maintains demand or an operating-hour closure saves all costs. Show break-even q = fixed/positive unit contribution, else no finite break-even; use actual verified ledger. No causal elasticity estimate without evidence.
