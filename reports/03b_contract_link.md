# Milestone 3: contract notices and the link to awards

Contract notices: 527,259 read from 93 monthly files (2024-06 to 2026-12); 389,096 distinct procedures after dropping repeated announcements; 1,166,625 lots. Award lots analysed: train and tune months only (680,782).

## Link rate (award lot to its contract notice)

| group | award lots | procedure found | lot found |
|---|---|---|---|
| DEU | 159,831 | 82.2% | 81.5% |
| FRA | 169,202 | 68.4% | 67.7% |
| POL | 351,749 | 88.5% | 87.5% |
| 2024Q4 | 96,471 | 66.0% | 65.2% |
| 2025Q1 | 107,601 | 77.5% | 76.4% |
| 2025Q2 | 83,448 | 83.8% | 82.7% |
| 2025Q3 | 94,857 | 85.9% | 85.0% |
| 2025Q4 | 99,595 | 86.3% | 85.7% |
| 2026Q1 | 106,856 | 87.0% | 86.1% |
| 2026Q2 | 91,954 | 88.1% | 87.3% |

A procedure is matched by its procedure identifier, a lot by identifier within it. Awards in early quarters have a lower rate because their announcements may predate the first contract month pulled.

## Pre-award fields on linked lots

| country | linked lots | estimated value | deadline | place (NUTS) | duration | price-only criteria |
|---|---|---|---|---|---|---|
| DEU | 130,320 | 10.8% | 85.2% | 76.9% | 21.2% | 51.7% |
| FRA | 114,565 | 33.7% | 97.5% | 64.0% | 68.1% | 2.2% |
| POL | 307,617 | 13.1% | 99.5% | 91.9% | 82.0% | 49.7% |

## Single-bid share against pre-award fields (linked, usable, competitive lots)

Descriptive only. Value bands are quartiles within country and currency.

**price is the only award criterion**

| band | DEU (n) | FRA (n) | POL (n) |
|---|---|---|---|
| False | 21.7% (52,382) | 19.3% (80,117) | 56.2% (105,122) |
| True | 15.3% (59,739) | 18.3% (1,885) | 53.4% (107,476) |

**days from announcement to tender deadline**

| band | DEU (n) | FRA (n) | POL (n) |
|---|---|---|---|
| <=14 | 19.8% (711) | 21.7% (660) | 60.0% (6,436) |
| 15-30 | 17.5% (30,744) | 19.6% (19,478) | 54.9% (71,397) |
| 31-45 | 16.9% (55,668) | 19.0% (45,287) | 54.8% (131,896) |
| 46-60 | 16.3% (7,119) | 19.4% (9,319) | 36.7% (1,471) |
| >60 | 17.6% (1,757) | 21.7% (5,246) | 44.4% (189) |

**lots in the procedure**

| band | DEU (n) | FRA (n) | POL (n) |
|---|---|---|---|
| 1 | 15.7% (64,530) | 17.9% (18,986) | 45.1% (26,815) |
| 2-3 | 22.9% (16,541) | 18.4% (18,825) | 49.4% (18,892) |
| 4-10 | 18.8% (17,073) | 21.8% (23,913) | 52.1% (42,055) |
| >10 | 23.9% (13,977) | 18.4% (20,278) | 58.5% (124,836) |

**estimated value quartile**

| band | DEU (n) | FRA (n) | POL (n) |
|---|---|---|---|
| Q1 low | 26.5% (2,997) | 20.7% (6,604) | 45.2% (7,134) |
| Q2 | 15.3% (2,997) | 18.7% (6,859) | 52.6% (7,073) |
| Q3 | 17.0% (2,997) | 16.8% (6,348) | 57.9% (7,103) |
| Q4 high | 15.9% (2,997) | 16.0% (6,604) | 47.3% (7,103) |

## Open tenders in the data

Contract notices with a first tender deadline on or after 2026-12-16: 11,338 (DEU 6,046, FRA 3,096, POL 2,196). These feed the opportunity view in a later milestone.

## What this means for the model

- Most award lots link to an announcement (France least, about two in three). From 2025Q2 the overall rate is 84-88%; 2024Q4 is 66%, so early training months lose more lots, and which lots link may not be random.
- Deadline, place and (outside Germany) duration are usable features. Estimated value is missing for 66-89% of linked lots: it needs a missing-value flag and cannot carry the model. The value quartiles rest on the few lots that have it.
- Differences in single-bid share by field are not adjusted for category or nature. For example, lower shares for price-only tenders in Germany may reflect which categories use price only; not tested.
- The price-only flag and criteria counts are per procedure, not per lot.
