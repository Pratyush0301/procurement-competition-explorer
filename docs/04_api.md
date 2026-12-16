# API (Milestone 7)

Build the store, then run the server (from the project folder, in PowerShell):

```powershell
$env:PYTHONPATH="src"; .venv\Scripts\python scripts\m7_build_store.py
.venv\Scripts\python -m uvicorn tedrisk.api:app --app-dir src --port 8000
```

Interactive documentation: http://localhost:8000/docs

| Endpoint | Returns |
|---|---|
| `/meta` | data period, model test results, category labels, caveat and source |
| `/countries`, `/categories?country=` | indicators and supplier-network measures |
| `/suppliers?country=&cpv2=` | largest company suppliers in a market |
| `/buyers?country=&q=`, `/buyers/{id}` | buyer search and indicators, with links to notices |
| `/segments?country=&cpv3=` | past competition in a market |
| `/opportunities?country=&cpv2=&region=&sort=` | open tenders |
| `/tenders/{publication_number}` | estimate, main factors, past competition |

Design: read-only; all numbers are computed beforehand (store of about 2 MB), so the server needs no
model libraries or raw data and fits a free host. `TEDRISK_ORIGINS` sets the allowed web origins.

Limits:
- Estimates exist only for tenders open on the build date. The data does not refresh by itself yet.
- Calibrated probabilities come in steps (72 distinct values over 28,256 open lots), so many
  tenders tie.
- A buyer is one identifier. Organisations that publish under several identifiers are split, and
  buyers with fewer than 30 lots (or 20 notices) in every category are not listed.
- No authentication or rate limiting; add rate limiting before public hosting.
