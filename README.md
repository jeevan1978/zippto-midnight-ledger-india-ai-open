# Zippto Midnight Ledger

India AI Open · Data Analyst (Build)

An interactive analysis of Zippto's midnight-to-4 AM delivery economics and randomized delivery-fee waiver. Explore verified city aggregates, inspect experiment uncertainty and review the forecast and CFO recommendation. Store-level data stays local pending publication approval.

## Live dashboard

[Open the live Midnight Ledger dashboard](https://zippto-midnight-ledger.streamlit.app/)

[Submission report with CFO memo](report/Submission_Report.pdf)

[Shared report on Google Drive](https://drive.google.com/file/d/1BqczgAevpIw2pMatiBer1f_3EIb1Yebo/view?usp=sharing)

## Run locally

Use Python 3.12 from the repository root.

```bash
python -m pip install -r dashboard/requirements.txt
python -m streamlit run app.py
```

No API key or private database is needed for the dashboard. Ask the Data is a deterministic, read-only question router.

## Submission files

- `app.py`, `dashboard/`, `theme.py` and `.streamlit/` contain the dashboard.
- `report/CFO_Memo.pdf` and `report/Midnight_Ledger_Analytical_Report.pdf` contain the decision and evidence.
- `evidence/` contains verified aggregate outputs and the official answer table.
- `src/` and `sql/` contain the reproducible analytical pipeline and queries.
- `docs/` contains the specifications, metric contract, QA and submission checklist.
- `tests/` contains regression checks. Run `python -m pip install -r requirements.txt` and `python -m pytest tests/test_g5.py -q` for the public dashboard checks.

## Full analytical reproduction

Obtain the authorized v1.1 competition dataset separately. The [official ZIP](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip) has SHA-256 `51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e`. Place the ZIP and its nine extracted members in `raw/` without committing them. Install `requirements.txt`, then run `python -m src.pipeline`, `python -m src.g3`, `python -m src.g4` and `python -m pytest -q`. The full suite needs the private input. Follow the platform-specific staging instructions in `docs/G2_Implementation_and_QA.md` if a manifest check fails.

## Interpretation and privacy

Night means 00:00 inclusive to 04:00 exclusive IST, using placement time. Delivered orders include fully refunded deliveries. Full contribution includes the approved whole-store-night fixed cost allocation, which is an accounting allocation. Experiment inference uses assigned users, including those with zero orders. Forecast ranges are heuristic scenarios. The dashboard contains aggregate data only, and small-cell checks do not eliminate differencing risk.

## Submission

See `report/Submission_Description.md` for the three-line summary and `docs/SUBMISSION_REQUIREMENTS.md` for the release checklist. The participant must complete the solo walkthrough.
