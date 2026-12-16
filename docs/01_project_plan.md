# Public procurement competition and risk platform: project plan

Status: proposal for approval. No code exists. Based on `00_data_feasibility.md`.

## 1. The problem
Public bodies in the EU spend a large share of their budgets through tenders. Two groups lack a
good view of how competitive that market is:
- **Auditors, journalists and watchdogs** need to know which buyers and markets show weak
  competition (one bid, repeat winners, direct awards) without reading thousands of notices.
- **Small and medium businesses** need to know where bidding is realistic: which buyers and
  categories attract few bids, what contract sizes win, and which open tenders to look at first.

Existing tools (opentender.eu, Hungary's Red Flags, dashboards of the EU public procurement data
space) publish indicators and rankings. What I did not find, from one search, is a public tool that
adds a **calibrated, explained estimate for an individual tender** plus an **SME-facing view**.
That is the intended difference, and it must be re-checked before building.

## 2. Users and success criteria
| User | Needs | Success criterion |
|---|---|---|
| Analyst or journalist | Find buyers and markets with weak competition, with evidence | Every indicator links to the notices behind it |
| SME bidder | Find tenders and categories where entry is realistic | Filter by country, category, size; sees typical bids and winner sizes |
| Reviewer of the project | Judge rigour | Time-split evaluation, baselines, intervals, limits stated on the site |

Measurable criteria, fixed before results are seen:
1. Data: at least 90% of award lots in the chosen countries have a bids-received value, or the
   gap is reported per country.
2. Model: calibrated single-bid probability; reported against baselines with confidence
   intervals. Beating the baselines is a hypothesis, not a promise.
3. Product: all pages work on real data; API and pipeline tested; a clean clone rebuilds the
   warehouse and passes CI; data freshness shown on the site.

## 3. Scope
In: EU award and contract notices from TED, three countries chosen by measured data quality
(Milestone 1), recent eForms years, competitive procedures for the model.
Out: corruption "detection", individual people, countries outside TED, user accounts, paid data,
legal advice. Direct awards are described, not modelled.

Language rule: results are called **risk indicators**. The site never says a buyer or company is
corrupt. Single bidding can have innocent causes.

## 4. Data
| Item | Detail |
|---|---|
| Source | TED search API and XML packages, anonymous |
| Licence | Notices freely reusable (Commission Decision 2011/833/EU); acknowledge source |
| Unit | Lot-level award result (notice x lot x tender) |
| Key fields | buyer, country, CPV, procedure type, bids received, winner and size, tender value, dates |
| Pre-award fields | Contract notices of the same procedure (estimated value, deadline, award criteria), joined by procedure identifier if the join is reliable |
| Not stored in git | All downloaded data; tests use small synthetic notices |
| Refresh | Daily job pulling new notices (Milestone 9) |

Known risks: uneven completeness by country, parallel-list fields per lot, old schema vs eForms,
winners that are individuals. Handled in Milestones 1-2 and the privacy rule below.

## 5. Methods
**5.1 Indicators (descriptive, no model).** Defined from published literature and written down
before use: single-bid share, direct-award share, supplier concentration per buyer and category
(HHI, top-supplier share), repeat-winner share, SME winner share, value distribution. Each is
shown with the number of notices behind it and compared with peers (same country and category).
No arbitrary composite score; indicators are shown side by side.

**5.2 Single-bid model.** Target: one bid received on a lot in an open or restricted procedure.
Features known before the award: country, buyer type and size, CPV division, procedure, lot value,
estimated value if available, buyer history computed only from earlier notices, seasonality.
- Baselines: country rate; buyer's past rate; country x CPV rate.
- Models: regularised logistic regression, then gradient boosting (LightGBM), calibrated.
- Split: by time. Train on earlier months, tune on the next block, test on the final block once,
  with a frozen settings file and a lock, as in my earlier projects.
- Metrics: PR-AUC (class imbalance), ROC-AUC, Brier score, calibration curve, by-country results,
  bootstrap intervals; paired differences against baselines.
- Explanation: SHAP for the boosted model, shown per tender with its limits.
- Hypotheses written first: (a) buyer history is the strongest single predictor; (b) the boosted
  model beats the best baseline only slightly; (c) performance drops across countries it was not
  trained on.

**5.3 Market structure.** Buyer-supplier bipartite graph per country and category: concentration,
repeat pairs and a simple measure of how much of a buyer's spending goes to its top suppliers.
Network measures are descriptive.

**5.4 Opportunity view.** For SMEs: per category and region, the median bids, single-bid share,
typical contract value and winner size; open tenders (contract notices with future deadlines)
ranked by how thin past competition was for similar tenders. Reported as a guide, not a
recommendation.

**5.5 Checking the indicators.** No ground truth. Checks: stability over time, agreement with
published findings, sensitivity to missing data, and manual review of a sample of flagged
notices, reported honestly. World Bank debarment data is not used.

## 6. Architecture
```
TED API / packages --> ingest (raw JSON, local) --> clean + align lots --> DuckDB/Parquet warehouse
                                                                   |
                          indicators, buyer history features, graph <-+--> model training (batch)
                                                                   |
                                    FastAPI (read-only, validated inputs) <-- scheduled refresh job
                                                   |
                                      React front end (Plotly charts)
```
| Choice | Why | Alternative |
|---|---|---|
| DuckDB + Parquet | Read-mostly analytics, free, no database server to host; used in an earlier project | PostgreSQL: more standard in industry but needs hosting, adds little here |
| FastAPI | Typed, documented API, tested with pytest | Flask |
| React (Vite) + Plotly | Interactive charts, standard in industry | Next.js: only useful if server rendering is needed |
| LightGBM + logistic regression | Strong on tabular data, interpretable baseline | Deep learning: no reason here |
| Docker + GitHub Actions | Reproducible build and CI | None |
| No user accounts | Public data, read-only product; access control would be decoration | Add only if a private feature appears |

Hosting must be free. Free tiers are small and sleep when idle, so the warehouse is precomputed,
the API is light, and the model is small. The host is chosen in Milestone 9 after checking
current limits; a static front end with a small API is the fallback.

Security and privacy: read-only API, input validation, rate limiting, no personal data
shown (legal entities only; natural-person winners aggregated or omitted), no secrets in the
repository.

## 7. Website
Pages: Overview; Market explorer (category x country); Buyer profile; Supplier profile (companies
only); Tender checker (look up a notice: estimated single-bid probability, drivers, peers);
Opportunities; Model performance; Methodology and limits; Data status. CSV export where useful.
Every score sits beside its explanation and the number of notices behind it. Loading and error
states, responsive layout and plain-language help are required; visual polish comes after function.

## 8. Roadmap (each milestone ends with tests, a short report and your approval)
| # | Milestone | Output |
|---|---|---|
| 1 | Pull 12-24 months for candidate countries; measure completeness | Report; choose three countries |
| 2 | Cleaning, lot alignment, warehouse, tests | Reproducible build from raw files |
| 3 | Indicators and descriptive analysis | Indicator definitions, EDA report |
| 4 | Single-bid model on development months | Baselines, models, calibration, SHAP |
| 5 | Market structure and opportunity metrics | Graph and SME metrics |
| 6 | Freeze settings, final test run once | Final results, expectations vs outcome |
| 7 | API with tests | OpenAPI docs, integration tests |
| 8 | Front end | All pages on real data |
| 9 | Docker, free hosting, refresh job, monitoring | Live site, data freshness page |
| 10 | README, experiment report, interview guide, GitHub | Repository, Word guide with deployment points |

Monitoring in production: data freshness, share of missing fields, volume per country, input
drift of model features, and calibration on newly published outcomes.

## 9. Risks
| Risk | Mitigation |
|---|---|
| A country's data is too incomplete | Choose countries by measured completeness (Milestone 1) |
| Model barely beats the baseline | Report it as the finding; the indicators and the product still stand |
| The tool looks like an accusation | Wording rules, explanations, limits on every page |
| Free hosting too small | Precompute, small API, static fallback |
| Existing tools already cover it | Re-check before Milestone 4; keep the SME view and per-tender estimate as the focus |
| TED schema changes | Schema checks in ingestion, tests, data status page |

## 10. Working rules (unchanged)
Nothing paid. No data or secrets in git. No claim without a run behind it. Settings frozen
before the final test. Commit and push only when asked. The repository never mentions the
tools used to write it.
