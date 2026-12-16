# Milestone 2: cleaned tables and checks

Files read: 81; notice rows read 308,826; distinct notices 308,676; duplicates dropped 150.
Dates: 2024-10-01 to 2026-12-14.
Notices with buyers in more than one country: 144.
Lots listed more than once in a notice (collapsed): 4,312; of these, bid counts disagree in 152.

## Tables

- notices: 308,676 rows; lots: 858,068 rows; winners: 553,062 rows (176,349 distinct names).

## Per country

| country | notices | lots | lots in aligned notices | tenders basis | esubm fallback | no stats | single-bid (all) | single-bid (competitive) | zero-tender lots | result value | tender value | estimate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEU | 131,250 | 205,207 | 92.1% | 73.9% | 16.1% | 0.6% | 22.0% | 18.2% | 3.6% | 5.4% | 47.3% | 10.3% |
| FRA | 70,705 | 207,959 | 83.0% | 43.7% | 38.7% | 2.2% | 20.5% | 19.4% | 7.9% | 30.1% | 69.3% | 11.6% |
| POL | 106,721 | 444,902 | 75.0% | 26.9% | 46.7% | 1.5% | 55.0% | 53.9% | 8.3% | 0.4% | 80.3% | 19.1% |

## Procedure types (share of notices)

| procedure | DEU | FRA | POL |
|---|---|---|---|
| open | 72.8% | 83.7% | 91.2% |
| neg-w-call | 16.8% | 8.4% | 0.2% |
| neg-wo-call | 7.7% | 2.8% | 6.3% |
| restricted | 1.7% | 2.0% | 1.4% |
| (empty) | 0.6% | 1.5% | 0.1% |
| oth-single | 0.2% | 0.7% | 0.5% |
| oth-mult | 0.1% | 0.4% | 0.1% |
| comp-dial | 0.1% | 0.5% | 0.1% |
| innovation | 0.0% | 0.0% | 0.0% |
| comp-tend | 0.0% | 0.0% | 0.0% |

## Single-bid share by month (usable lots, competitive procedures)

| month | DEU | FRA | POL |
|---|---|---|---|
| 2024-10 | 20.8% | 23.3% | 56.6% |
| 2024-11 | 21.7% | 22.8% | 53.9% |
| 2024-12 | 22.6% | 22.7% | 55.5% |
| 2025-01 | 21.3% | 22.8% | 54.7% |
| 2025-02 | 17.7% | 22.1% | 56.4% |
| 2025-03 | 17.8% | 18.8% | 54.9% |
| 2025-04 | 20.8% | 20.0% | 56.7% |
| 2025-05 | 19.1% | 17.8% | 53.3% |
| 2025-06 | 16.3% | 18.3% | 55.3% |
| 2025-07 | 17.5% | 19.3% | 52.7% |
| 2025-08 | 16.8% | 17.1% | 51.6% |
| 2025-09 | 17.9% | 17.9% | 55.9% |
| 2025-10 | 19.7% | 23.4% | 54.0% |
| 2025-11 | 18.7% | 20.6% | 52.7% |
| 2025-12 | 22.1% | 21.2% | 54.4% |
| 2026-01 | 19.1% | 21.5% | 55.4% |
| 2026-02 | 16.9% | 14.9% | 53.9% |
| 2026-03 | 19.3% | 18.9% | 55.6% |
| 2026-04 | 15.5% | 15.8% | 56.0% |
| 2026-05 | 15.0% | 15.1% | 52.5% |
| 2026-06 | 15.3% | 15.9% | 53.8% |
| 2026-07 | 16.5% | 17.1% | 49.1% |
| 2026-08 | 13.9% | 19.2% | 51.0% |
| 2026-09 | 16.0% | 17.9% | 50.5% |
| 2026-10 | 17.6% | 19.7% | 50.2% |
| 2026-11 | 17.4% | 18.1% | 50.3% |
| 2026-12 | 18.2% | 20.3% | 55.8% |

## Integrity checks

- PASS: no duplicate (notice, lot) rows
- PASS: every lot belongs to a notice
- PASS: tenders received are non-negative integers
- PASS: single_bid only where bids_usable
- PASS: all buyers are in the pulled countries
- PASS: no negative values

Per-file counts are compared with the API totals in `data/processed/m2_pull.log`.

## Findings and decisions

- **Scale:** 308,676 award notices, 858,068 lots, 2024-10-01 to 2026-12-14 (December 2026 is
  partial). All 81 monthly files match the API's own counts. Raw JSON 1.8 GB, not in git.
- **Definition of tenders received:** the `tenders` statistic of the lot; if absent, the
  electronic submissions count (`t-esubm`), flagged in `bids_basis`. Used only when the notice's
  statistic lists have the regular lot-by-lot shape. Lots with zero tenders (unawarded) are
  excluded from single-bid rates. Single bid = exactly one tender.
- **Alignment validated, within limits:** for the 1,175 award notices with statistics published
  on 2025-10-17 (all countries, one day; `scripts/m2_xml_check.py`), the API lists equal the XML in
  1,173 notices; the shape rule accepted 1,125 (all with regular XML) and rejected 50: 33 with
  irregular XML (correctly) and 17 with regular XML (conservative). It never accepted an
  irregular notice.
  Not validated for Germany, Poland and France separately or for other days.
- **Usable lots:** about 90% (DEU), 82% (FRA) and 74% (POL) of lots have a usable bid count.
  Poland relies on the electronic count for 47% of its lots; Germany and France on the total.
- **Single-bid, competitive procedures, by country:** DEU 18.2%, FRA 19.4%, POL 53.9%, stable by
  month. Milestone 1 wrongly suggested France was much lower than Germany; it is not.
- **Values are poor in award notices:** result value is present for 5% (DEU), 30% (FRA) and 0.4%
  (POL) of lots; tender values (all tenders, not the final price) for 47-80%; estimated value
  for 10-19%. Value-based indicators and pre-award features need the contract notices.
- **Winners:** only at notice level (176,349 distinct names after case and punctuation folding),
  no reliable winner-to-lot link and no verified identifiers. Supplier concentration will be
  per notice, not value-weighted, and name matching will merge or split some firms.
- **Repeated lots:** 4,312 lots appear more than once in a notice; collapsed to the first row,
  with bid counts disagreeing in 152.
- **Multi-country buyers:** 144 notices list buyers in several countries; each is assigned to the
  first of Germany, Poland, France in its buyer list.
- **Environment:** the work used the Python environments of the earlier projects; nothing was
  installed. A dedicated environment (LightGBM, SHAP, NetworkX, FastAPI) is needed from Milestone 4.
