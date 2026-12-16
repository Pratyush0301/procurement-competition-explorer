# Indicator definitions (written 2026-12-16, before any Milestone 3 analysis)

Data: award notices of Germany, Poland and France, published 2024-10-01 to 2026-12-14 (see
`reports/02_cleaning.md`). Results are **risk indicators**, never findings about a named buyer
or company.

## Time split (frozen in `config/config.yaml`)
- train 2024-10-01 to 2025-12-31; tune 2026-01-01 to 2026-06-30; test 2026-07-01 to 2026-12-14.
- Milestone 3 analyses train and tune only. `indicators.analysis_frame` removes test months and
  fails if they remain. Disclosure: the Milestone 2 report already showed country-level monthly
  single-bid shares for all months, test months included. That is an aggregate descriptive table;
  no setting, feature or model choice used it.

## Units
- **Lot** (one row of `lots`): used for bid-based indicators. **Notice**: used for winner-based
  indicators, because winners cannot be linked to lots from the published lists.
- **Buyer** = country + buyer identifier (first buyer of the notice). **Category** = CPV division
  (first two digits of the notice's most frequent CPV code). **Peers** = same country and CPV
  division.
- Competitive procedures: open, restricted, negotiated with call, competitive dialogue, innovation.

## Indicators
| Indicator | Definition | Unit and denominator | Minimum for display |
|---|---|---|---|
| Single-bid share | lots with exactly one tender / lots with at least one tender | lots with usable bid count, competitive procedures | 30 lots |
| No-call negotiation share | notices with procedure `neg-wo-call` / notices with a known procedure | notices | 30 notices |
| Top-supplier share | notices won by the most frequent winner / notices with a named winner | notices in the buyer-category group | 20 notices |
| Supplier HHI | sum over winners of (winner-notice pairs / all pairs) squared | winner-notice pairs in the group; shown with the number of suppliers | 20 notices |
| Repeat-winner share | winner-notice pairs held by winners with 3 or more pairs in the group / all pairs | same | 20 notices |
| SME bid share | tenders from SMEs / total tenders (lots where both are given) | lots with total on the `tenders` basis | 30 lots |
| Value distribution | median and quartiles of estimated and result value, per currency | lots with a value | 30 lots |

Rules for every indicator: shown with its numerator, denominator and a 95% Wilson interval for
shares; below the minimum it is shown as "not enough data", never as zero; no composite score.

## Peer comparison
Buyer rate against the rate of the other buyers in the same country and CPV division
(own lots excluded). A buyer is "above peers" if the whole interval lies above the peer rate,
"below peers" if it lies below, else "in line". This says the buyer differs from its peers, not
why. Many small buyers are tested at once, so a few "above" results are expected by chance.

## Stability check
Buyer single-bid shares in 2024-10 to 2025-09 against 2025-10 to 2026-06 (Spearman correlation,
buyers with at least 10 usable competitive lots in each period). Low stability would mean the
buyer-level indicator mostly measures noise.

## Known limits
- Winners are matched by normalised name; spelling variants split a firm and a shared name merges
  firms. Winners can be natural persons: the website will show only names with a legal-form marker
  (GmbH, SA, sp. z o.o., SAS and similar); this is a heuristic, not a guarantee.
- The bid count basis differs by country (total tenders versus electronic submissions); it is
  stored in `bids_basis` and the indicator tables report it.
- Single-bid is a proxy for weak competition, not for wrongdoing: niche markets, small lots and
  framework call-offs also produce single bids.
