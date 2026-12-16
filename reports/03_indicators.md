# Milestone 3: indicators and descriptive analysis

Months analysed: train and tune only (2024-10-01 to 2026-06-30). Test months are excluded in code. Definitions: `docs/02_indicator_definitions.md`. All numbers are risk indicators on published notices, not findings about any buyer or company.

## 1. Single-bid share by country (competitive procedures, usable lots)

| country | n | k | share |
|---|---|---|---|
| DEU | 127,928 | 23,921 | 18.7% (18.5%-18.9%) |
| FRA | 120,071 | 23,614 | 19.7% (19.4%-19.9%) |
| POL | 240,664 | 131,404 | 54.6% (54.4%-54.8%) |

n = lots with at least one tender, k = lots with exactly one. Interval: 95% Wilson, which treats lots as independent; lots in one notice are not, so the true uncertainty is wider.

## 2. Sensitivity of the country levels

| country | notice_weighted | no_div33 | median_lots_per_notice | p95_lots_per_notice |
|---|---|---|---|---|
| DEU | 17.0% | 18.0% | 1 | 3 |
| FRA | 18.7% | 19.2% | 1 | 8 |
| POL | 49.9% | 38.2% | 1 | 15 |

notice_weighted = mean over notices of the notice's single-bid share; no_div33 = lot share without CPV division 33 (medical equipment, pharmaceuticals). Poland falls from 55% of lots to 50% per notice and 38% without division 33, so a large part of the Polish level comes from pharmaceutical and medical lots (a plausible reason is products with one possible supplier; not tested here). Germany and France barely move.

## 3. By bid-count basis

| country | bids_basis | n | share |
|---|---|---|---|
| DEU | t-esubm | 27,078 | 16.5% (16.0%-16.9%) |
| DEU | tenders | 100,850 | 19.3% (19.1%-19.5%) |
| FRA | t-esubm | 62,519 | 21.0% (20.6%-21.3%) |
| FRA | tenders | 57,552 | 18.3% (18.0%-18.6%) |
| POL | t-esubm | 175,184 | 54.2% (53.9%-54.4%) |
| POL | tenders | 65,480 | 55.8% (55.4%-56.1%) |

`tenders` = total tenders received; `t-esubm` = electronic submissions only (used when the total is missing). The two bases give similar shares in Germany and France; in Poland they differ by 1.6 points. The basis is kept as a column in the warehouse.

## 4. By contract nature

| country | contract_nature | n | share |
|---|---|---|---|
| DEU | services | 56,282 | 17.5% (17.2%-17.8%) |
| DEU | supplies | 34,190 | 32.4% (31.9%-32.9%) |
| DEU | works | 37,456 | 8.0% (7.8%-8.3%) |
| FRA | services | 57,071 | 20.9% (20.6%-21.2%) |
| FRA | supplies | 37,658 | 23.5% (23.1%-24.0%) |
| FRA | works | 25,342 | 11.2% (10.8%-11.6%) |
| POL | services | 48,754 | 39.6% (39.2%-40.0%) |
| POL | supplies | 188,696 | 59.2% (59.0%-59.5%) |
| POL | works | 3,214 | 10.5% (9.5%-11.6%) |

Works have far fewer single bids than supplies in all three countries.

## 5. Negotiation without a call for competition (share of notices)

| country | n | share |
|---|---|---|
| DEU | 102,486 | 7.8% (7.6%-8.0%) |
| FRA | 56,083 | 3.0% (2.9%-3.2%) |
| POL | 84,262 | 6.4% (6.2%-6.5%) |

Includes lawful uses (urgency, a single possible supplier, extensions). It is an exposure measure, not a breach rate.

## 6. SME share of tenders

| country | lots | sme | total | sme_bid_share |
|---|---|---|---|---|
| DEU | 52,272 | 201,100 | 260,576 | 77.2% |
| FRA | 7,643 | 18,485 | 30,568 | 60.5% |
| POL | 45,745 | 64,445 | 102,720 | 62.7% |

Only lots with an SME count and a total-tenders count. Coverage is small for France (7.6k lots), so the French figure is the least reliable.

## 7. Supplier concentration per buyer and category

Groups with at least 20 notices: 1,383 (DEU 693, FRA 144, POL 546). Median per group:

| country | notices | suppliers | top_share | hhi | repeat_share |
|---|---|---|---|---|---|
| DEU | 32 | 30 | 8.0% | 0.039 | 6.5% |
| FRA | 26 | 53 | 11.1% | 0.021 | 7.5% |
| POL | 35 | 58 | 20.8% | 0.029 | 47.2% |

Poland has a much higher repeat-winner share (a few suppliers win many notices from the same buyer). A plausible reason is repeated purchases of the same products, which was not tested. Winners are counted per notice and matched by name.

## 8. Buyers against their peers

Buyer-category groups: 66,954; with at least 30 usable lots: 2,025 (1,507 buyers). Share of reportable groups by comparison with the other buyers of the same country and category:

| country | above peers | in line | below peers |
|---|---|---|---|
| DEU | 13.1% | 63.9% | 23.0% |
| FRA | 21.9% | 56.8% | 21.4% |
| POL | 28.7% | 37.2% | 34.1% |

Only 3.0% of groups reach the display minimum; most buyers publish too few lots for a buyer-level indicator. Intervals ignore multiple testing, so a share of 'above peers' is expected by chance and proves nothing about an individual buyer.

## 9. Stability over time

Spearman correlation of a buyer's single-bid share in 2024-10..2025-09 and 2025-10..2026-06 (buyers with at least 10 usable competitive lots in both). 'Adjusted' subtracts the country-category average first, so it measures the buyer, not the product mix.

| country | buyers | spearman | spearman_adj |
|---|---|---|---|
| DEU | 755 | 0.39 | 0.24 |
| FRA | 854 | 0.26 | 0.18 |
| POL | 918 | 0.71 | 0.48 |

Buyer rates persist, strongly in Poland and weakly in France, and persistence falls once the category mix is removed (Poland 0.71 to 0.48, Germany 0.39 to 0.24, France 0.26 to 0.18). So part of 'buyer history' is what the buyer buys. This bears on hypothesis (a) of the plan, which stays untested until the model.

## 10. Spread across categories

| country | count | min | 50% | max |
|---|---|---|---|---|
| DEU | 43 | 6.4% | 25.5% | 52.5% |
| FRA | 44 | 8.3% | 22.9% | 42.4% |
| POL | 43 | 11.7% | 36.1% | 65.4% |

Single-bid share by CPV division (divisions with at least 30 lots): the spread inside a country is larger than the gap between Germany and France, so country comparisons without category adjustment can mislead.
