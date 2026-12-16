# Deployment (Milestone 9)

One container serves the website and the read-only API. Raw data and model libraries stay on your
PC; the server only gets the computed tables (about 2.5 MB).

## What was tested on this PC (2026-12-16)
- Image built and run with a 512 MB memory limit: page and API answered, about 252 MB in use.
- One real refresh (`scripts/refresh.py --as-of 2026-12-16`): data moved from 14 to 15 December.
- Not tested: any hosting provider, and the GitHub workflows (they run after the first push).

## Host
- **Render free web service** (recommended): 512 MB memory; sleeps after 15 minutes idle and takes
  about a minute to wake; 750 hours a month; Render says not to use it for production. These come
  from third-party summaries read on 2026-12-16; check render.com before relying on them.
- Hugging Face Spaces was considered: running a Docker Space now appears to need a paid plan.

## Publish (first time)
The bundle is its own small repository, so data never enters the code repository.

```powershell
.venv\Scripts\python scripts\m9_bundle.py   # needs PYTHONPATH=src, web built, store built
cd deploy\bundle
git init -b main; git add .; git commit -m "Deploy bundle"
gh repo create tender-explorer-deploy --public --source . --push
```

Then on render.com: sign up, New, Blueprint (or Web Service), connect `tender-explorer-deploy`,
choose the free plan. `render.yaml` sets the health check to `/api/health`.

## Refresh
```powershell
$env:PYTHONPATH="src"; .venv\Scripts\python scripts\refresh.py
cd deploy\bundle; git add -A; git commit -m "Data refresh"; git push
```
Run it on your PC (raw data is several GB, too large for free CI). The model is not retrained and
the milestone reports are not overwritten (`reports/refresh_*.md` instead). Open tenders go stale
within weeks, so refresh before showing the site.

## Monitoring
- `scripts/m9_monitor.py` writes `reports/monitoring.md`: predicted against observed single-bid
  share and log loss by month and country.
- `.github/workflows/uptime.yml` checks `/api/health` daily once the repository variable `SITE_URL`
  is set.

## Safeguards and gaps
- 120 API requests a minute per client (`TEDRISK_RATE_LIMIT`), kept in memory.
- Read-only, no accounts, no user data stored by the app; the host keeps its own access logs.
- No custom domain, no error tracking, no automatic rollback beyond redeploying an earlier commit.
