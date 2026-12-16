# Website (Milestone 8)

React and Vite, in `web/`. It only reads the API (`docs/04_api.md`).

Run the API first, then in a second PowerShell window from `web/`:

```powershell
npm install
npm run dev
```

Open http://localhost:5173. `npm test` runs the helper tests; `npm run build` writes `web/dist/`,
a static site. For hosting, set `VITE_API_URL` to the API address when building, and set
`TEDRISK_ORIGINS` on the API to the site's address.

| Page | Shows |
|---|---|
| Overview | single-bid share by country and category, chart or table |
| Buyers | search, and per category: share, peers, top supplier, links to single-bid notices |
| Open tenders | filter by category and region, order by estimate, past share or deadline |
| Tender checker | estimate, main factors, similar past tenders, link to the official notice |
| Method | data source, final model test, limits |

Choices: plain CSS bars instead of a chart library (one series, smaller download); hash routes, so
any static host works without rewrite rules; no accounts, no tracking.
