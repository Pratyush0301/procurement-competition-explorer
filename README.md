# Tender Competition Explorer

How much competition do public tenders attract, which open tenders are likely to get only one
bid, and how far can that be predicted? A working website and a tested model on EU procurement
notices from **Germany, France and Poland** (TED, October 2024 to December 2026).

Everything uses free tools and open data. Results are **risk indicators**, not findings or
accusations about any buyer or company.

**Live site:** https://tender-competition-explorer.onrender.com (free hosting; the first visit can
take about a minute).

![Overview page](docs/images/overview.png)

## What it does
- **Indicators** by country, category and buyer: single-bid share against similar buyers, supplier
  concentration, negotiation without a call, with links to the notices behind them.
- **Open tenders** ordered by how little competition is expected.
- **Tender checker:** estimated chance of a single bid, the main factors, similar past tenders.

![Tender checker](docs/images/tender.png)

## Results
Final test, run once on 102,770 lots awarded July to December 2026 that the model had not seen
([report](reports/06_final_test.md)):

| Model | Log loss (lower is better) | PR-AUC |
|---|---|---|
| Country average | 0.568 | 0.470 |
| Country x category rate | 0.521 | 0.582 |
| Buyer's past rate (frozen baseline) | 0.526 | 0.594 |
| Logistic regression | 0.506 | 0.650 |
| LightGBM, calibrated | **0.498** | 0.650 |

The honest summary: the model is stable on unseen months and beats simple rates by a modest
margin (4 to 5% in log loss). It adds little over logistic regression. It should not be used for
a country it was not trained on, and it over-estimates above about 70%.

Other things measured:
- Ranking market segments by past competition holds up later (rank correlation 0.79 to 0.83).
- Poland's single-bid share is 54% of lots, but 38% without medical and pharmaceutical supplies.

## How it works

```
TED search API -> monthly JSONL -> cleaning and alignment -> Parquet tables
   -> indicators, markets, model -> small serving store -> FastAPI -> React site
```

- **Data problem solved:** the API returns bid statistics as flat lists. The rule that assigns
  them to lots was checked against the notice XML for one day; ambiguous notices are dropped.
- **No leakage:** history features use only awards published before the tender was announced;
  time split; settings frozen and hashed before the single test run.
- **Same features in training and serving**, checked on 3,000 lots.
- **Privacy:** supplier names are shown only if they carry a company legal form.

Details: [data feasibility](docs/00_data_feasibility.md), [plan](docs/01_project_plan.md),
[indicator definitions](docs/02_indicator_definitions.md),
[model protocol](docs/03_model_protocol.md), [API](docs/04_api.md), [website](docs/05_website.md),
[deployment](docs/06_deployment.md), [final report](reports/07_final_report.md).

## Run it
Python 3.12 and Node 26. From the project folder (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q
```

Data is not in the repository. To rebuild it (about 5 GB of downloads, a few hours), set
`$env:PYTHONPATH="src"` and run these scripts in order:

```
m2_pull, m3_pull_contracts, m2_build, m3_link, m3_indicators, m3_report,
m4_train, m4_report, m5_market, m5_report
```

`m6_final_test.py` is locked after its one run. `m4_train.py` rewrites the frozen settings, and
notices are corrected over time, so a rebuild can differ slightly from the numbers above. Then:

```powershell
.venv\Scripts\python scripts\m7_build_store.py
.venv\Scripts\python -m uvicorn tedrisk.api:app --app-dir src --port 8000
```

and in `web\`: `npm install`, `npm run dev`, then open http://localhost:5173.

## Limits
- Only lots with a usable bid count and a linked contract notice are modelled.
- Bid counts are sometimes only the electronic submissions.
- French supplier names mostly lack a legal form and are therefore hidden.
- Data refreshes only when the refresh script is run.

## Data and licence
Source: TED (Tenders Electronic Daily), Publications Office of the European Union; notices are
reusable with the source acknowledged, and only the Official Journal is authentic. Code: MIT.
