# G6 review and report QA

**Status:** dashboard changes implemented from owner review; local desktop and mobile browser verification remain incomplete. Memo and analytical report PDFs built from the verified G1-G5 aggregate evidence. No public repository or deployment created.

## Owner-directed dashboard changes

- The night heatmap now renders hours 00-03 only; the day view renders 04-23, and the all-hours view renders 00-23. The amber night bracket remains in night and all-hours scopes.
- The city contribution chart now reserves more left margin for city labels and more right margin for value labels.
- The owner selected both treatments after reviewing prior real desktop screenshots in the sibling preview folder.

The existing G5 AppTest suite passes after these changes: `7 passed`. The connected in-app browser cannot reach the local workspace Streamlit server, consistent with the previous local-browser limitation recorded in G5. The updated desktop layout and mobile layout have not been visually rendered, so no responsive or interaction pass is claimed. The app was started locally under an isolated environment; the local browser could not connect to its port.

## Decision deliverables

- `report/CFO_Memo.pdf` is one page and contains exactly three main evidence points, the decision, monitoring actions, caveats and source provenance.
- `report/Midnight_Ledger_Analytical_Report.pdf` contains the locked metric contract, G2 reconciliation, unit economics, all 12 official answers, experiment methods and uncertainty, novelty results, forecast validation and limitations, AI judgment, and an appendix of exact Q01-Q12 SQL.
- `report/Submission_Description.md` contains the prepared three-line submission summary; the public URL is intentionally absent until a deployment is verified.
- Markdown sources and a local builder are in `report/`. To rebuild: install `report/requirements.txt`, then run `python report/build_pdfs.py`. PDF page images were rendered at 120 DPI and all five pages inspected. Output: memo 1 page; report 4 pages.

## Local test and runtime notes

The full `python -m pytest -q` attempt in this workspace produced 19 passed, 2 failed and 24 errors. The errors require the private official v1.1 ZIP under `raw/`, which is absent from this public-safe snapshot. The remaining initial G5 failure was due system Python 3.10 missing Plotly. After providing Plotly in the workspace `.venv`, `python -m pytest tests/test_g5.py -q` passed: `7 passed in 11.07s`.

This machine has Python 3.10 only. The pinned dashboard NumPy 2.3.5 requires Python 3.11 or later, so the exact `dashboard/requirements.txt` install could not be validated here. The root requirements file and all locked G2 dependency hashes were left unchanged. Streamlit Cloud must be checked with the documented Python 3.12 runtime before deployment.

The current Community Cloud layout is structurally supported by [Streamlit's dependency-file guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies), [file-organization guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization), and [deployment guidance](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy): the selected entrypoint may be in a subdirectory, its dependency file may sit beside it, and the root `.streamlit/config.toml` is the required configuration location. The app entrypoint is `dashboard/streamlit_app.py`, `dashboard/requirements.txt` is adjacent, and the configuration is at the repository root. An entrypoint-directory dependency file takes precedence over root dependency files; Community Cloud currently defaults to Python 3.12. This validates the layout, not a successful hosted build; only a real deployment can verify package installation and startup.

## Privacy and release gate

The project root has no `.git` directory. No GitHub repository was created, no files were published, and no Streamlit deployment was attempted. File-name and credential-pattern scans found no raw ZIP, private DuckDB, Parquet, `.env`, Streamlit secrets file, or credential-like value in the reviewed source and report paths. The included snapshot is aggregate-only under the G5 documented checks; the minimum-cell safeguard is not a formal anonymity or differencing guarantee. Public use still requires permission for redistribution of the aggregate snapshot. Obtain that permission and owner approval before creating the public repository or deploying it.

Remaining G6/G7 gates: visually inspect the changed dashboard at desktop and mobile sizes, verify supported filter and router interactions in an accessible browser, validate the exact dependency set on Python 3.12 / Streamlit Cloud, complete privacy and regression review with authorized private input, and receive owner approval for publication.

## Judge walkthrough and adversarial review

| Rubric surface | Evidence in this snapshot | Adversarial limit to say aloud |
|---|---|---|
| Cleaning and audit | G2 audit and conservation; timezone, duplicate, refund and empty-night rules documented | Full raw-data rebuild needs the private source ZIP; do not imply a judge can reproduce it from this public-safe snapshot. |
| Unit economics and 12 answers | G3 answer table, exact SQL, SQL/pandas reconciliation and store-night ledger | Full contribution is the supplied cost-sheet result, not profit; hourly and arm overhead allocations do not estimate avoidable cost. |
| Experiment | All assigned users included; SRM/balance checks, user-level uncertainty, Holm correction and weekly novelty | Assignment mechanism is not supplied; shared capacity may cause interference; post-waiver effects are not measured. |
| Dashboard | Five Streamlit pages; aggregate-only snapshot; G5 AppTest passes, including filters, reset, router refusal and page navigation | AppTest is not browser QA. The new heatmap and label spacing, mobile viewport and Cloud cold-start remain visually unverified. |
| Memo and report | One-page memo and four-page report, with all Q01-Q12 answers and SQL appendix | The forecast is a historical 56-day exercise and its scenario ranges are not calibrated prediction intervals. |
| AI judgment | Actual documented Gemini SRM arithmetic error and correction, independently checked in code | AI agreement is not evidence. The record is limited to the documented interaction and does not claim Gemini executed code. |

Walkthrough sequence from the frozen UX spec: business question and definitions; one raw-to-canonical/timezone example; full contribution and Q06/Q07; user-level ITT and uncertainty; dashboard filters and evidence drill-down; memo, AI correction and limitations. Keep the source ZIP private and explain that a local-data reproduction requires the authorized v1.1 input.
