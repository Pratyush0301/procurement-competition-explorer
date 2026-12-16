# Final report

## Question
Where do public tenders in Germany, France and Poland attract little competition, and can a
single bid be predicted from what is known when the tender is announced?

## Data
TED award and contract notices, October 2024 to 14 December 2026: 308,676 award notices with
858,068 lots, plus contract notices from June 2024. Checks and gaps: `02_cleaning.md`,
`03b_contract_link.md`.

## Findings
1. **Competition differs more by category than between Germany and France.** Single-bid lots:
   Germany 18.7%, France 19.7%, Poland 54.6% (train and tune months, `03_indicators.md`).
2. **Poland's level depends on what is bought:** 49.9% per notice and 38.2% without medical and
   pharmaceutical supplies.
3. **Segments that had little competition keep having little competition**
   (`05_market_opportunity.md`).
4. **Prediction is possible but the gain over simple rates is modest** (`04_model.md`,
   `06_final_test.md`): test log loss 0.498 against 0.521 to 0.526 for the best simple rates.

## Hypotheses set before modelling
| Hypothesis | Outcome |
|---|---|
| Buyer history is the strongest predictor | Not supported: tender design and category mattered more |
| LightGBM beats the best baseline only slightly | Supported |
| Performance drops on a country not trained on | Supported; on Poland worse than Poland's average |

## What went wrong and was fixed
- A first analysis counted every bid statistic as a bid count and overstated single bids; the
  correction is recorded in `01_completeness.md`.
- Repeated lots and buyers in several countries broke integrity checks; both handled and counted.
- Rolling purchasing systems appeared as open tenders; filtered by the length of the window.

## Not done
- No person has reviewed flagged notices, and figures were not compared with published ones.
- The site is prepared for hosting but not hosted.
- No user testing.

## Next steps if continued
More countries (each needs its own data checks and training), contract values from the notice
XML, buyer identity matching across identifiers, scheduled refresh, review of flagged notices.
