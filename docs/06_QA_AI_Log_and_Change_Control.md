# Zippto Night Owl | Acceptance, AI judgment and change control
**Baseline:** v1.0 • 21 Dec 2026 • frozen pending user acceptance; review by ChatGPT and Gemini complete at design level only.

## Evidence policy and no-hallucination contract
Source statuses: CONFIRMED_BRIEF, VERIFIED_DATA (actual observed file/query), DESIGN_DECISION, TBD_BLOCKING, HYPOTHESIS, ILLUSTRATIVE. Tag internal numbers with status. Never invent table/column names, data counts, answers, p-values, winners, results, deployment, tests passing or AI mistakes. No generated figures/screens can imply real results before G3. Never treat AI consensus as evidence. Every published KPI/narrative value must have named query/metric ID, dataset checksum, code/version, filter scope, values/units, denominator, run timestamp and test/independent review status. No source = no claim. If unknown, label it and block affected result. Conflicts go to owner and current official portal/cost sheet.

## Tests and acceptance gates (planned, NOT run)
| Test ID | Required behavior |
|---|---|
| T01 raw | source checksum, raw row counts/columns frozen; no raw edits; UTC raw count before deletions. |
| T02 dedup | duplicate pair reduces exactly one, legitimate refund events maintained, conflict handled, deterministic rerun. |
| T03 timezone | 18:29:59 UTC -> 23:59:59 IST day; 18:30 -> midnight next date; 22:29:59 -> 03:59:59; 22:30 -> day. Explicit IST unchanged; launch boundary previous UTC date; ambiguous quarantined. |
| T04 refunds | synthetic 500 positive −500 refund => net GMV 0, 100% refund, delivered order still counted if valid; partial/multiple/repeated/unmatched cases and no double subtraction. |
| T05 tests/cities | test orders excluded and counted; canonical city mapping deterministic; unknowns flagged. |
| T06 joins | unique clean delivered grain, item/refund pre-aggregate, sums conserved, FK violations logged. |
| T07 reconciliation | day+night=post-launch; cities sum to global, raw sequential audit deltas balance. |
| T08 cost | store-night with zero orders retains fixed cost; no cost fanout; day night-overhead 0; allocate across hours/arms with weights sum 1, include residual. Zero orders => CM/order N/A. |
| T09 ITT | all eligible assigned users incl zero orders, correct group sizes, unassigned reported, SRM check, user-level not order-level resampling. Control zero => undefined lift. |
| T10 ratio | ratio of sums for AOV and margin; no mean-of-means; repeat at distinct-user grain; on-time missing policy. |
| T11 novelty | weekly denominator/exposure correct; resample whole user histories; no cross-time leakage. |
| T12 Q01–Q12 | exact SQL outputs independently recomputed in pandas/Python from canonical data with separately implemented logic. Counts exact; currency reconcile absolute tolerance <= ₹0.01 (or integer paise exact); unrounded ratios absolute tolerance <=1e-6. Tighten if source supports. Assert before rounding. |
| T13 filters | all/filter combinations, city/hour/week/arm, empty slice, one city, zero-order costs, repeated customers; compare app to SQL; evidence text correct. |
| T14 deploy | incognito public links; clean env; cold start; no local paths, no secrets, no required LLM credentials; desktop/mobile and keyboard contrast; check host restart; app report queries share same release. |
| T15 publication | authorized dataset/aggregates only, no raw PII/API secrets, public fresh repo commit history + report and URL + 3 lines; user can explain. |
| T16 optional | forecast time holdout and baseline; descriptive versus causal wording; chat unsupported/unsafe input returns no invented answer; static calculator assumptions visible. |

G0 participant approves specs and verifies portal, data version. G1 resolve D01–D10, inspect actual schema, sign metric dictionary revision. G2 T01–T08. G3 T09–T12 + experiment interpretation + bonus checks. G4 T13–T15, report reconciled. G5 solo rehearsal, real AI log, user acceptance; internal submission 26 Dec 18:00 IST, verify portal; monitor to Jan 31 2027. Any mandatory failed/unknown gate = not ready to submit.

## Real AI judgment log (append only; no fictional errors)
| Date/time IST | Task / model | AI proposal | Evidence/check & outcome | Correction, commit, owner understanding |
|---|---|---|---|---|
| 21 Dec 2026 | ChatGPT & Gemini planning | Separate store-night ledger; user-level ITT; original Midnight Ledger theme; six specs | Reviewed brief text, official rules conflicts and proposed synthetic invariants; not dataset tests | Design accepted by both AI reviewers; participant approval pending; real implementation error not yet identified. |
Future entry template: timestamp | task | exact proposed change | actual commands/tests and outcome | reason accepted/rejected | commit/hash | explain in own words. Capture at least one real AI mistake with evidence; if none yet, say pending and deliberately challenge real calculations rather than manufacture an error. During round walkthrough no external model assistance; participant takes it personally.

## Frozen baseline / amendment protocol
Six files version 1.0 form a planning baseline. Freeze design and metrics intent, not unverifiable schema assumptions. A blocking TBD is NOT permission to invent. Once G0 accepted, put all six specs under docs/ with commit hash/tag (e.g. spec-v1.0); manifest hashes for integrity. Amend via explicit dated change request: CR-ID, old/new requirement, triggering official source or observed data, rationale, affected metrics/queries/tests/pages, owner approval, reviewers, version, re-run tests. Bump patch for typo/nonsemantic, minor for verified schema clause, major for definition/scope change; commit separately. Never silently alter denominator, cost formula, cohort, deadline, palette or scope. Maintain traceability matrix and update linked docs together. User approval is still required; model sign-off is recommendation only.

## Schedule and release checklist
21–22 Dec G0/G1/G2 + deployment shell; 23 Dec M2/M3; 24 Dec M4 and B1; 25 Dec M5, B2/simulator if gates pass; 26 Dec M6/M7, optional B3 only if safe, public tests and rehearsal. Target 18:00 IST 26 Dec (earlier public rules deadline 23:59 on 26 Dec; current landing/brief show 27 Dec). No deadline assumption without checking portal. Never trade P0 requirements or solo comprehension for additional features.

**Owner acceptance:** Pending. **AI reviewer sign-off:** design-level approved with guardrails, 21 Dec 2026. **Data and release sign-off:** not started.
