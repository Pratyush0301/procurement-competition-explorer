# Milestone 1: TED data volume and completeness

Sample: one calendar week (days 10-16 of the middle month) per quarter, 2024Q1 to 2026Q4, all award notices (`can-standard`); 70,614 notices, 250,485 lot results. Volumes are full counts from the API.

Shares are over lot results and approximate: the API returns parallel lists per lot and they are compared with the number of lot identifiers, capped at 1. Notices with no lot identifier count as one lot. The week is one sample per quarter, not a random sample.

## Selection rule (fixed before looking at results)

Pass if pooled bids-known share >= 90%, >= 80% in every quarter with 100+ lots, and >= 4,000 award notices a year. Recommend the three passing countries with the most notices.

## By country (sample weeks pooled, rule as pre-set)

| country | notices/year | lots | bids known | single-bid | winner named | value known | estimate known | winner size | eForms | competitive | worst quarter bids | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEU | 57,522 | 20990 | 96% | 31% | 56% | 66% | 10% | 69% | 100% | 92% | 93% | yes |
| POL | 44,890 | 37345 | 89% | 61% | 20% | 79% | 20% | 32% | 100% | 93% | 39% | no |
| FRA | 31,409 | 17972 | 86% | 20% | 33% | 80% | 12% | 61% | 100% | 94% | 55% | no |
| ESP | 26,163 | 10437 | 90% | 45% | 50% | 87% | 54% | 65% | 100% | 92% | 46% | no |
| CZE | 25,366 | 6585 | 99% | 57% | 54% | 76% | 73% | 69% | 100% | 96% | 92% | yes |
| ROU | 24,349 | 99141 | 84% | 62% | 5% | 90% | 23% | 17% | 100% | 99% | 32% | no |
| BGR | 16,030 | 6360 | 100% | 42% | 49% | 75% | 92% | 63% | 100% | 83% | 99% | yes |
| ITA | 12,846 | 5696 | 85% | 37% | 38% | 80% | 89% | 16% | 100% | 96% | 23% | no |
| SWE | 8,672 | 3109 | 91% | 23% | 55% | 60% | 63% | 38% | 100% | 94% | 0% | no |
| NLD | 8,320 | 2145 | 96% | 50% | 75% | 81% | 65% | 69% | 100% | 86% | 60% | no |
| LTU | 7,442 | 4513 | 93% | 38% | 33% | 66% | 40% | 26% | 100% | 96% | 0% | no |
| PRT | 6,111 | 3799 | 86% | 48% | 32% | 78% | 60% | 32% | 100% | 99% | 8% | no |
| HRV | 6,018 | 6173 | 98% | 65% | 19% | 72% | 100% | 40% | 100% | 95% | 87% | yes |
| LVA | 5,953 | 3200 | 100% | 64% | 40% | 84% | 0% | 53% | 100% | 96% | 96% | yes |
| AUT | 5,838 | 2040 | 71% | 39% | 58% | 87% | 9% | 27% | 100% | 83% | 11% | no |
| BEL | 5,701 | 2425 | 97% | 27% | 40% | 81% | 14% | 37% | 99% | 95% | 86% | yes |
| FIN | 5,214 | 2272 | 93% | 18% | 44% | 52% | 18% | 37% | 100% | 94% | 23% | no |
| SVK | 4,542 | 1663 | 98% | 59% | 48% | 88% | 48% | 65% | 100% | 98% | 85% | yes |
| SVN | 4,330 | 3804 | 98% | 87% | 23% | 77% | 86% | 80% | 100% | 91% | 89% | yes |
| HUN | 4,316 | 2436 | 100% | 88% | 30% | 85% | 24% | 57% | 100% | 83% | 100% | yes |
| IRL | 3,833 | 1241 | 70% | 24% | 68% | 61% | 79% | 43% | 100% | 94% | 0% | no |
| EST | 3,600 | 1961 | 93% | 58% | 41% | 86% | 0% | 34% | 100% | 94% | 77% | no |
| GRC | 3,379 | 1854 | 91% | 46% | 36% | 77% | 85% | 37% | 100% | 98% | 13% | no |
| DNK | 3,351 | 1536 | 95% | 33% | 43% | 78% | 64% | 48% | 100% | 84% | 91% | no |
| NOR | 3,194 | 986 | 91% | 19% | 63% | 49% | 43% | 41% | 100% | 97% | 98% | no |
| MLT | 980 | 265 | 68% | 29% | 62% | 50% | 98% | 23% | 99% | 89% | n/a | no |
| CYP | 855 | 290 | 68% | 32% | 59% | 61% | 91% | 17% | 100% | 84% | n/a | no |
| LUX | 730 | 247 | 76% | 29% | 65% | 72% | 10% | 60% | 99% | 91% | n/a | no |

## EU-wide by quarter

| quarter | notices | lots | bids known | eForms | single-bid |
|---|---|---|---|---|---|
| 2024Q1 | 4541 | 18770 | 46% | 100% | 45% |
| 2024Q2 | 6030 | 25899 | 56% | 100% | 45% |
| 2024Q3 | 4116 | 11155 | 79% | 100% | 42% |
| 2024Q4 | 6365 | 22584 | 94% | 100% | 51% |
| 2025Q1 | 6148 | 18954 | 94% | 100% | 48% |
| 2025Q2 | 7314 | 25842 | 95% | 100% | 50% |
| 2025Q3 | 4812 | 18439 | 99% | 100% | 55% |
| 2025Q4 | 6201 | 20790 | 99% | 100% | 52% |
| 2026Q1 | 6691 | 24950 | 99% | 100% | 54% |
| 2026Q2 | 5539 | 19920 | 99% | 100% | 59% |
| 2026Q3 | 6324 | 22112 | 99% | 100% | 53% |
| 2026Q4 | 6533 | 21070 | 99% | 100% | 58% |

## Award notices per year, full counts

| country | 2024 | 2025 | 2026 |
|---|---|---|---|
| AUT | 5,488 | 5,581 | 6,444 |
| BEL | 5,361 | 5,903 | 5,840 |
| BGR | 15,769 | 17,382 | 14,940 |
| CYP | 732 | 1,032 | 801 |
| CZE | 22,002 | 27,451 | 26,644 |
| DEU | 56,261 | 59,252 | 57,054 |
| DNK | 3,249 | 3,559 | 3,245 |
| ESP | 23,627 | 28,029 | 26,833 |
| EST | 3,292 | 3,761 | 3,746 |
| FIN | 4,922 | 5,089 | 5,632 |
| FRA | 31,879 | 32,783 | 29,564 |
| GRC | 2,814 | 3,691 | 3,632 |
| HRV | 3,774 | 5,828 | 8,451 |
| HUN | 4,076 | 4,357 | 4,515 |
| IRL | 2,678 | 4,170 | 4,652 |
| ITA | 8,058 | 13,654 | 16,825 |
| LTU | 6,800 | 7,141 | 8,386 |
| LUX | 567 | 795 | 829 |
| LVA | 5,232 | 6,279 | 6,347 |
| MLT | 909 | 1,108 | 922 |
| NLD | 8,019 | 8,463 | 8,477 |
| NOR | 3,103 | 3,250 | 3,228 |
| POL | 40,574 | 46,079 | 48,018 |
| PRT | 4,844 | 6,559 | 6,931 |
| ROU | 25,470 | 24,459 | 23,118 |
| SVK | 4,089 | 4,659 | 4,877 |
| SVN | 3,709 | 4,340 | 4,941 |
| SWE | 8,581 | 8,719 | 8,717 |

## Result of the rule as pre-set: DEU, CZE, BGR

Reserves in order: HRV, LVA, BEL.

## Post-hoc sensitivity (added after seeing the results above)

Bids-received data is much less complete before 2024Q4 (see the quarterly table), which pulls down the 'worst quarter' test for large countries. Because the modelling window would start at 2024Q4 anyway, the same rule was re-applied to 2024Q4 onward (volumes: mean of 2025, 2026). This is a judgement made after the fact, not a pre-set result.

| country | notices/year | lots | bids known | single-bid | winner named | value known | estimate known | winner size | eForms | competitive | worst quarter bids | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DEU | 58,153 | 16409 | 97% | 31% | 57% | 77% | 11% | 70% | 100% | 92% | 93% | yes |
| POL | 47,048 | 30163 | 97% | 62% | 20% | 81% | 20% | 38% | 100% | 93% | 90% | yes |
| FRA | 31,174 | 13485 | 95% | 20% | 33% | 87% | 12% | 65% | 100% | 95% | 84% | yes |
| ESP | 27,431 | 8430 | 96% | 45% | 51% | 89% | 54% | 69% | 100% | 92% | 86% | yes |
| CZE | 27,048 | 5187 | 100% | 60% | 56% | 77% | 75% | 69% | 100% | 96% | 100% | yes |
| ROU | 23,788 | 74427 | 99% | 64% | 5% | 91% | 31% | 23% | 100% | 99% | 94% | yes |
| BGR | 16,161 | 4795 | 100% | 45% | 52% | 77% | 92% | 66% | 100% | 84% | 99% | yes |
| ITA | 15,240 | 5181 | 90% | 37% | 37% | 83% | 91% | 17% | 100% | 96% | 46% | no |
| SWE | 8,718 | 2413 | 100% | 22% | 57% | 72% | 61% | 49% | 100% | 94% | 100% | yes |
| NLD | 8,470 | 1653 | 100% | 50% | 75% | 85% | 64% | 74% | 100% | 87% | 99% | yes |
| LTU | 7,764 | 2807 | 100% | 39% | 40% | 79% | 48% | 41% | 100% | 96% | 99% | yes |
| HRV | 7,140 | 5432 | 98% | 66% | 18% | 79% | 100% | 38% | 100% | 95% | 87% | yes |
| PRT | 6,745 | 3226 | 96% | 49% | 35% | 82% | 57% | 36% | 100% | 99% | 80% | yes |
| LVA | 6,313 | 2674 | 99% | 65% | 38% | 84% | 0% | 63% | 100% | 97% | 96% | yes |
| AUT | 6,012 | 1688 | 80% | 41% | 57% | 87% | 9% | 32% | 100% | 83% | 12% | no |
| BEL | 5,872 | 1900 | 98% | 28% | 41% | 82% | 14% | 46% | 100% | 95% | 98% | yes |
| FIN | 5,360 | 1735 | 99% | 18% | 43% | 58% | 20% | 43% | 100% | 94% | 97% | yes |
| SVK | 4,768 | 1378 | 99% | 59% | 47% | 88% | 49% | 63% | 100% | 98% | 95% | yes |
| SVN | 4,640 | 3163 | 99% | 88% | 22% | 75% | 84% | 79% | 100% | 91% | 93% | yes |
| HUN | 4,436 | 1757 | 100% | 87% | 33% | 87% | 23% | 52% | 100% | 81% | 100% | yes |
| IRL | 4,411 | 997 | 87% | 24% | 72% | 73% | 84% | 54% | 100% | 93% | 0% | no |
| EST | 3,754 | 1485 | 97% | 56% | 42% | 88% | 0% | 45% | 100% | 93% | 91% | no |
| GRC | 3,662 | 1633 | 99% | 46% | 36% | 81% | 85% | 42% | 100% | 98% | 97% | no |
| DNK | 3,402 | 1238 | 98% | 31% | 42% | 81% | 65% | 52% | 100% | 83% | 91% | no |
| NOR | 3,239 | 757 | 100% | 19% | 64% | 60% | 42% | 52% | 100% | 97% | 98% | no |
| MLT | 1,015 | 210 | 77% | 26% | 64% | 61% | 99% | 30% | 100% | 89% | n/a | no |
| CYP | 916 | 228 | 86% | 32% | 62% | 72% | 89% | 21% | 100% | 80% | n/a | no |
| LUX | 812 | 210 | 86% | 29% | 63% | 80% | 10% | 68% | 100% | 90% | n/a | no |

Result from 2024Q4: DEU, POL, FRA. Reserves: ESP, CZE, ROU.

## Findings and cautions

- **Bids-received data changes character in 2024Q4:** about 46-56% of lot results had it in
  2024Q1-Q2, 79% in Q3 and 94-99% from Q4. The cause is not established. The model window should
  start at 2024Q4, about two years.
- **All sampled notices are eForms** in every quarter, so the old schema is not an issue here.
- **Single-bid share is high:** from 2024Q4, about 53% of lot results with a known bid count (all
  procedure types; 53% in competitive procedures only). I have not checked this against published
  figures, and it is lot-weighted: one Romanian notice has 760 lots and ROU has about 99,000 of the
  roughly 250,000 lots in the sample. Milestone 2 must fix the definition (notice or lot weighting,
  which procedures, how lots are aligned) before any single-bid number is used.
- **Winner-name and winner-size shares are unreliable here:** the API lists each distinct winner
  once, so a winner of many lots makes the share look low (POL 20%, ROU 5%). Milestone 2 must
  align winners to lots, probably from the notice XML.
- **One sample week per quarter, not a random sample;** weekly patterns and country-specific
  publishing habits are not captured.
- **The sample files total 451 MB** (data/raw, not committed). The full 2024Q4-2026Q4 data for
  three countries is roughly 130,000-140,000 notices a year.

## Correction found in Milestone 2 (the single-bid and bids-known figures above are wrong)

The field `BT-759-LotResult` holds several statistics per lot, each labelled by `BT-760-LotResult`:
total tenders received (`tenders`), tenders submitted electronically (`t-esubm`), from SMEs
(`t-sme`), from other EEA countries, and so on. Milestone 1 treated every value as a bid count and
counted any value equal to 1 as a single bid. That inflated the single-bid shares in this report:
for Germany, Poland and France from 2024Q4 the correct figures (total tenders, usable lots) are
about 21%, 50% and 17%, not 31%, 62% and 20%. The EU-wide "about 53%" is also overstated.
The completeness shares and the country recommendation used "any statistic present" and are
only approximately right; `02_cleaning.md` has the corrected definitions. The country choice
(Germany, Poland, France) is unchanged because it rested on volume and on whether bid statistics
were present, not on the single-bid levels.
