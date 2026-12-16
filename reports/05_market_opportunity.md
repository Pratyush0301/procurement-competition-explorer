# Milestone 5: supplier markets and the opportunity view

Award data: train and tune months (2024-10 to 2026-06). Test months are untouched. A segment is country x CPV group, optionally x region; it is shown only with at least 30 lots from at least 10 notices. Thin past competition is a guide for a bidder, not a recommendation and not evidence of wrongdoing.

## 1. Buyer-supplier networks (country x CPV division)

Medians over markets with at least 100 winner-notice pairs.

| country | markets | buyers | suppliers | top-5 supplier share | suppliers with one buyer | repeat share |
|---|---|---|---|---|---|---|
| DEU | 40 | 403 | 577 | 9.7% | 80.1% | 8.8% |
| FRA | 42 | 348 | 664 | 7.7% | 82.3% | 1.2% |
| POL | 41 | 246 | 560 | 10.7% | 80.1% | 18.1% |

Most suppliers in a market win from a single buyer. Winners are matched by name, so spelling variants make markets look less concentrated than they are.

## 2. Does the ranking hold up later?

Segments were ranked by single-bid share on the train months, split into bands, and the share observed in the tune months is shown (past → later), within each country.

**country x cpv3**

| country | lowest band → highest band |
|---|---|
| DEU | 5%→5%, 10%→8%, 17%→15%, 24%→23%, 41%→36% |
| POL | 22%→26%, 55%→53%, 70%→74%, 75%→74% |
| FRA | 9%→9%, 12%→10%, 18%→17%, 27%→25%, 37%→28% |

Rank correlation of segment shares between the two periods: 0.79 over 348 segments (DEU 0.75, FRA 0.72, POL 0.80).

**country x cpv3 x region**

| country | lowest band → highest band |
|---|---|
| DEU | 3%→4%, 7%→7%, 10%→10%, 15%→14%, 37%→31% |
| POL | 24%→27%, 54%→55%, 59%→56%, 69%→73%, 74%→75% |
| FRA | 5%→8%, 9%→8%, 12%→13%, 20%→21%, 38%→30% |

Rank correlation of segment shares between the two periods: 0.83 over 450 segments (DEU 0.76, FRA 0.69, POL 0.85).

The order carries over in all three countries. The highest band in Germany and France falls back somewhat later, as expected when the most extreme segments are picked. Fewer than five bands appear where many segments tie. These are lots, so large notices weigh more.

## 3. Open tenders

9,085 open or restricted tenders with a deadline within 180 days of 2026-12-16 and not yet awarded (DEU 4,007, FRA 2,888, POL 2,190). 2,119 with longer windows (rolling systems, placeholder dates) were dropped. Past-competition match: country x cpv3 x region: 6,545, country x cpv3: 2,408, country x cpv2: 130, no segment: 2.

The list is ranked within each country by the matched segment's past single-bid share. The top entries are specialised supplies and services (in Poland, medical supplies and their repair), where one possible supplier may be the reason (not tested). A user needs to filter by their own category.

## 4. Checks

| check | result |
|---|---|
| country x cpv3: shares without the electronic-only bid counts | rank correlation 0.93, median gap 2.0 points (462 segments) |
| country x cpv3 x region: shares without the electronic-only bid counts | rank correlation 0.96, median gap 1.7 points (715 segments) |
| lots with a value in EUR | 15% |
| winner names with a company legal form | DEU 84%, FRA 15%, POL 78% |
| reportable segments | country x cpv3 x region: 1,223 of 6,462, country x cpv3: 583 of 873, country x cpv2: 130 of 135 |

## Limits

- **French supplier names mostly cannot be shown.** Only 15% of French winner names carry a legal form, so the rule that protects natural persons hides most French firms. Germany (84%) and Poland (78%) are usable.
- Typical contract value is known for only 15% of lots; show it with its count or not at all.
- Winner size is not linked to lots, so the SME share of tenders is used instead.
- Region comes from the contract notice, so unlinked awards count only in country segments.
- Not done: comparison with published single-bid figures, and the manual review of flagged notices (`05_review_sample.md` lists 10 for a person to check).
