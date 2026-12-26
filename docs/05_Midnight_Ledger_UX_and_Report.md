# Zippto Night Owl | Midnight Ledger UX and reporting specification
**Baseline:** v1.0 • 21 Dec 2026 • original theme approved in ChatGPT–Gemini design discussion; not yet implemented.

## Visual research and original design
Reference principles, not copies of layouts/assets:
- Isaac Sanchez, Fleet & Delivery Performance Dashboard, logistics hierarchy and dense readable analytics: https://dribbble.com/shots/27081980-Fleet-Delivery-Performance-Dashboard-UI
- Rayhan Nasir, Financial Analytics Dashboard Dark Mode, financial status hierarchy: https://dribbble.com/shots/25298301-Financial-Analytics-Dashboard-Dark-Mode
- Md. Fazle Rabbi, FazleBudget, restrained palette and typography: https://dribbble.com/shots/27837136-FazleBudget-Dark-Mode-Analytics-Dashboard-UI
Accessed 21 Dec 2026. Do not reproduce screenshots, assets, logos or proprietary UI. No generic six equal gradient cards, neon glassmorphism, arbitrary illustrations, fabricated maps or “AI powered” filler. Original visual identity: **MIDNIGHT LEDGER**, a finance-editorial operations interface, motivated by the late-night time window.

## Theme tokens (locked)
| Role | Token | Usage |
|---|---|---|
| Background | #101820 | ink canvas |
| Surface | #19252D | sections |
| Raised surface | #23323C | filters, evidence panels |
| Text | #F3EDE2 | warm parchment, high contrast |
| Secondary text | #B8C5CD | axes, secondary labels (test contrast) |
| Border | #3C5360 | subtle separators |
| Night window | #E7B65C | amber bracket 00:00–04:00 IST, not loss signal |
| Control | #83A8FF | blue comparison |
| Treatment | #DDBB70 | amber comparison (distinguished by labels/line styles) |
| Positive margin | #55D2AC | plus sign + label |
| Negative margin | #FF8A80 | minus sign + label |
| Neutral/no data | #B8C5CD / hatched or N/A | never encode missing as zero |

Use Streamlit native theme in .streamlit/config.toml, centralized theme.py for Plotly; minimal scoped CSS only if necessary. Modern sans system font (Inter if available, system fallback), tabular numerals, 4/8/16/24 spacing, 8px corners, no gratuitous shadows. Test dropdowns, tooltips, table scrolling, keyboard focus, contrast (target WCAG AA text), mobile stacking and narrow screen readability. Use signs/labels and line styles in addition to color. No externally loaded font dependency required.

## Dashboard IA and UX
Home / Decision desk: header with data window, data checksum/version short label, verified status only if tests pass; persistent filters City, Hour band, Week, Experiment group with reset, applied scope, empty-state. Asymmetric layout: dominant 24-hour × city signed-margin matrix, compact rail of 6 required KPI values, margin waterfall directly below/alongside. At narrow widths stack vertically with scrollable chart labels. Use concise headings and insights actually generated from verified values.
Signature visual **Midnight Window**: 24 IST hour columns × actual canonical cities. Highlight [00:00,04:00) with thin amber bracket. Diverging zero-centered CM/order color scale; text signs/hover; display N/A when orders zero (show fixed costs on hover separately), appropriate common scale, legend INR/order. Hover/select shows city/hour, orders, gross GMV, verified net revenue, rider, packaging, allocated or full store overhead, total/CM per order, query ID. Click cell/drill-down via supported selection or explicit selectors; do not rely on fragile JS. Selected hour-band filter visibly changes scope. If 24-hour cost allocation unverified, display variable hourly margin and clearly labeled full cost at day/night level until resolved.
Profit waterfall: gross GMV -> verified revenue/discount/refund/fee components -> rider -> packaging -> overhead -> CM, with accounting reconciliation and units. City rank and on-time/refund trends, separate post-launch scope. No misleading dual axes.
Experiment Lab: arm size/validity, effect + CI forest plot (metric units labeled; separate incompatible scales), weekly treatment/control lift with uncertainty, ratio/zero-order explanation, assigned scope. Include variable ITT vs allocated full-loaded accounting label, not silently interchangeable.
Evidence / Data Trust: row audit by issue, before/after counts, source grain, test status, raw-to-clean reconciliation, Q01–Q12 answer table with expandable exact SQL, definition and verification status. Only aggregate/sample synthetic examples for public deployment; no identifiers.
CFO Decision: static break-even calculator if P2 time; evidence-backed recommendation with three findings, risk flags, assumptions. Optional bonus pages B1/B2/B3 clearly marked; show no fake chart if unavailable.
All 6 KPIs compute from verified shared metrics with City/Hour band/Week/Group filters; nonadditive metrics recomputed correctly; all-group includes unassigned if relevant, experiment-only groups limited to valid cohort with clear exclusions. No visual claims before data. Empty slice count=0, ratios=N/A; distinguish actual zero from missing. Draw responsive filter states, active filter tags, reset and export validated table if allowed.

## Reporting and submission
Public analytical report: executive answer, methods/data quality with counts, margin waterfall and city/hour table, Q01–Q12 answer+query table, experiment validity/effects/CIs/novelty, dashboard link, bonus evidence if done, limitations and sources, AI judgment. Make PDF in repo or public doc after results, no fabricated numbers, source/version/date scope per figure. One-page CFO memo: decision first; 3 quantified pieces of evidence with IDs, risks/assumptions, next action and monitoring trigger. Actual public URL and commit hash at submission.
Walkthrough route (15–20 min solo): business problem + metric definitions (2m); raw/clean example + timezone/refund/dedup tests (4m); full-loaded margin incl zero orders + Q06/Q07 (4m); experiment ITT, ratio inference and uncertainty (4m); live filter & evidence drill-down (3m); memo/AI mistake + limitations (2m). Rehearse without AI live help; explain why every code path exists. No claim of guaranteed ranking.
