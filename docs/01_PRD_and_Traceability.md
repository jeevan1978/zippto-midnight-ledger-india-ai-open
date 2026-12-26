# Zippto Night Owl | Product requirements & traceability
**Baseline:** v1.0 • 21 December 2026 • **Status:** frozen proposal, awaiting owner acceptance; not a verified dataset report.  
**Owner:** solo India AI Open, Data Analyst (Gen AI), Build participant.  
**Review:** ChatGPT–Gemini planning discussion, 21 Dec 2026. AI review is not independent empirical validation.

## 1. Problem and success
Zippto opened 00:00–04:00 IST delivery in four cities eight weeks ago; randomly assigned half of eligible users a delivery-fee waiver. Determine whether night operations generate contribution and whether the waiver changes customer behaviour sustainably. CFO needs a decision on operating economics; Growth needs evidence on habit formation. Do not presuppose a loss, a lift, or the recommendation.

**Primary deliverable:** an original, reproducible analytics application ("Zippto Night Owl | Midnight Ledger"), public GitHub repository created after brief unlock, public analytical report and one-page CFO memo, working public Streamlit URL, exact queries and result table. The app must be useful even without an LLM key. The participant conducts the walkthrough solo and understands every line shipped.

## 2. Authority and contest research
Source hierarchy: participant's current unlocked official portal brief + questions.md + cost sheet/readme > current official rules > documented design decisions > external context/AI suggestions. Conflict is blocking; do not pick whichever value is convenient.

- Official contest: https://acciojob.com/aiopen (accessed 21 Dec 2026); current landing page advertises Round 2 21–27 Dec, prizes and live-link walkthrough.
- Official rules: https://acciojob.com/aiopen/rules (accessed 21 Dec 2026); states solo, AI tools allowed, fresh repository after 21 Dec unlock, meaningful history, one 15–20 minute walkthrough, three-line submission description, and live link through 31 January 2027. It states deadline 26 Dec 23:59 IST, while supplied updated brief and landing page indicate 27 Dec. **Internal target 26 Dec, 18:00 IST; verify portal today.** No late work reliance.
- Supplied updated brief (read from participant's Gemini conversation, not independently authenticated portal): 50% project / 50% walkthrough; mandatory score 100 + up to 30 bonus; since launch 28 Sep 2026 00:00 IST; night 00:00 inclusive to 04:00 exclusive.
- Supplied v1.1 package: https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip . Earlier v1 link exists; confirm current portal version and checksum. No package contents inspected yet.
- Historical research: search for India AI Open previous editions, winner repositories, and AccioJob 2025/2026 hackathons found no verified prior India AI Open winners or judging samples. This is a search finding, not proof of first edition. Related participant-reported AccioJob Pune dark-store profitability project (https://in.linkedin.com/in/pranav-raskar) used SQL/BI for operational recommendations; unrelated contest, not a winner benchmark; no copied code, numbers or layouts. Current official rubric is the actionable evidence.
- Fair play: original work during build window; no other entrants' code or submissions; no impersonated walkthrough; respect dataset publication rights.

## 3. Scope and acceptance matrix
| ID / points | Required outcome | Evidence / acceptance |
|---|---|---|
| M1 / 12 | Every detected issue, rows affected, rules, before/after | Audit CSV/report, raw/clean row accounting, UTC boundary tests, refund ledger, duplicate/test/city handling. |
| M2 / 18 | Hour-band and city contribution margin and conclusion | Reconciled net revenue and rider/packaging/store costs; separate store-night spine includes zero-order nights; city/day/night totals and per-order denominators. |
| M3 / 20 | All 12 answers and exact executable queries | Q01–Q12 catalog, answer table, query text, scope, units, filters, version, independent checks. |
| M4 / 20 | Waiver experiment validity, conversion, frequency, AOV, margin, uncertainty, novelty | Assignment audit; ITT with zero-order assigned users; effects, p-values, CIs, weekly plot; label assumptions. |
| M5 / 12 | Live dashboard 6 KPIs, four filters and drill-down | Orders, GMV, AOV, CM/order, repeat rate, on-time%; city, band, week, arm filters; metric consistency and live QA. |
| M6 / 10 | One-page CFO memo | Clear decision, exactly three main evidence points, material risks and next-step triggers; linked evidence. |
| M7 / 8 | Authentic AI judgment | Timestamped real interventions, tests/verification, one actual mistake and correction. No retroactive fabrication. |
| B1–B3 / +30 total | Daytime-behaviour analysis; four-week forecast; ask-the-data chat | Complete in order after mandatory criteria. No assumption of individual bonus weights. |
| Release | Fresh public repo, report, live URL, 3 submission lines, live through Jan 31 | Incognito verification, clean install/run, public-access and secret checks, user submits and attends solo. |

## 4. Final priorities and product limits
P0 M1–M7 + verifiable outputs + walkthrough rehearsal. P1 B1 daytime behaviour and evidence drawer. P2 B2 forecast, static break-even calculator. P3 B3 grounded chat only after core QA. Never substitute calculator/chat for any mandatory requirement.
Not in scope: e-commerce ordering, authentication, real-time rider tracking, unsupported maps, production transactions, cloud warehouse, elaborate frontend framework, claims of real-time data or causal price elasticity.

## 5. Release gates
G0 owner accepts v1.0 and confirms official portal/zip. G1 schema, cost rules and KPI contracts resolved. G2 clean pipeline + invariants pass. G3 Q01–Q12 and margin checks pass; experiment reviewed. G4 live deployment/UI/report smoke tests. G5 actual AI log, final source review, solo rehearsal and owner approval. No gate may pass based solely on AI agreement. See 06 for change control.
