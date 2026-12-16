# Single-bid model protocol (written 2026-12-16, before any model was trained)

## Question
For a lot in an announced open or restricted procedure, what is the probability that exactly one
tender arrives, given that at least one does? Use: the tender checker and the opportunity view.

## Population
Award lots of Germany, Poland and France that have: procedure `open` or `restricted`; a usable bid
count of at least one; a linked contract notice published before the award notice. The count lost
at each step is reported. Unlinked lots are excluded, which may bias the sample.

## Split (by award publication date, as in `config/config.yaml`)
Train 2024-10-01 to 2025-12-31; tune 2026-01-01 to 2026-06-30. Test (2026-07-01 onward) is not
loaded by any Milestone 4 script. It is run once in Milestone 6 with the frozen settings.

## Features: only what is known when the tender is announced
- From the contract notice: country, CPV division and group, procedure, nature, region (NUTS 1),
  framework, buyer activity, lots in the procedure, award-criteria summary, days to deadline,
  duration, estimated value in EUR (PLN at a fixed 0.23; missing flagged), e-auction, reserved,
  month of announcement. Buyer legal type (a fixed property of the buyer) from the award notice.
- History, computed only from award notices published **before** the announcement date: the
  buyer's lot count and single-bid rate, the same within the CPV division, and the rate of the
  country-division market. Rates are shrunk toward the market rate with weight 20 lots.
- Never used: tender counts, winners, award or tender values of the lot itself.

## Models and baselines
Baselines: (B1) country rate, (B2) country x CPV-division rate, both from train; (B3) the buyer's
shrunk past rate. Models: L2 logistic regression; LightGBM. Small grid; choose by **log loss on
tune**. Calibration: isotonic regression fitted on 2026 Q1, checked on 2026 Q2; for the frozen
model it is refitted on all of tune.

## Metrics
Log loss, Brier score, PR-AUC, ROC-AUC, expected calibration error; overall, by country, and
weighted per notice (lots in a notice are not independent). Differences against the best baseline
with a bootstrap over procedures. Tune results are optimistic (tune picks the settings); only the
Milestone 6 test number counts.

## Hypotheses (from the project plan, 5.2)
- (a) Buyer history is the strongest single predictor. Test: drop each feature group and compare
  tune log loss; SHAP importance as a second view.
- (b) LightGBM beats the best baseline only slightly.
- (c) Performance drops on a country not trained on. Test: train on two countries, score the third.
