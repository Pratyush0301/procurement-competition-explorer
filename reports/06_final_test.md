# Milestone 6: final test

Run once on 2026-12-16T13:45:03 with the settings in `config/model_frozen.json` (model hash 026c1ce16665). Test awards: 2026-07-01 to 2026-12-14. Nothing was changed after seeing these numbers.

## Population

| step | lots |
|---|---|
| award lots | 177,286 |
| open or restricted procedure | 162,512 |
| usable bid count of at least one | 113,572 |
| linked to a contract notice | 102,770 |
| announced before the award notice | 102,770 |

Single-bid rate: 32.8% (tune: 36.4%).

## Results

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.568 | 0.192 | 0.470 | 0.696 | 0.028 |
| B2 country x category rate | 0.521 | 0.173 | 0.582 | 0.775 | 0.021 |
| B3 buyer past rate | 0.526 | 0.175 | 0.594 | 0.774 | 0.020 |
| logistic regression | 0.506 | 0.167 | 0.650 | 0.795 | 0.019 |
| LightGBM | 0.501 | 0.166 | 0.657 | 0.804 | 0.034 |
| LightGBM calibrated | 0.498 | 0.164 | 0.650 | 0.804 | 0.018 |

Tune, for comparison:

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.572 | 0.194 | 0.517 | 0.711 | 0.016 |
| B2 country x category rate | 0.526 | 0.176 | 0.618 | 0.785 | 0.015 |
| B3 buyer past rate | 0.526 | 0.174 | 0.653 | 0.793 | 0.026 |
| logistic regression | 0.506 | 0.167 | 0.697 | 0.813 | 0.022 |
| LightGBM | 0.498 | 0.164 | 0.708 | 0.821 | 0.028 |

LightGBM calibrated - B3 buyer past rate, 95% bootstrap over procedures: log loss -0.033 to -0.024, PR-AUC +0.045 to +0.068.

LightGBM calibrated - logistic regression, 95% bootstrap over procedures: log loss -0.011 to -0.005, PR-AUC -0.005 to +0.005.

## Weighted per notice

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.534 | 0.177 | 0.391 | 0.678 | 0.051 |
| B2 country x category rate | 0.471 | 0.152 | 0.560 | 0.784 | 0.020 |
| B3 buyer past rate | 0.479 | 0.156 | 0.552 | 0.774 | 0.016 |
| logistic regression | 0.456 | 0.147 | 0.610 | 0.801 | 0.019 |
| LightGBM | 0.449 | 0.144 | 0.623 | 0.810 | 0.023 |
| LightGBM calibrated | 0.447 | 0.144 | 0.616 | 0.809 | 0.010 |

## By country

**DEU** (single-bid rate 15.9%, 29,269 lots)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.440 | 0.134 | 0.159 | 0.500 | 0.021 |
| B2 country x category rate | 0.396 | 0.121 | 0.328 | 0.721 | 0.025 |
| B3 buyer past rate | 0.402 | 0.124 | 0.324 | 0.703 | 0.018 |
| logistic regression | 0.390 | 0.120 | 0.355 | 0.736 | 0.017 |
| LightGBM | 0.383 | 0.118 | 0.378 | 0.756 | 0.026 |
| LightGBM calibrated | 0.380 | 0.117 | 0.369 | 0.756 | 0.005 |

**FRA** (single-bid rate 18.4%, 26,016 lots)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.479 | 0.151 | 0.184 | 0.500 | 0.023 |
| B2 country x category rate | 0.456 | 0.144 | 0.273 | 0.651 | 0.022 |
| B3 buyer past rate | 0.464 | 0.147 | 0.262 | 0.627 | 0.016 |
| logistic regression | 0.459 | 0.146 | 0.273 | 0.661 | 0.027 |
| LightGBM | 0.445 | 0.140 | 0.317 | 0.691 | 0.019 |
| LightGBM calibrated | 0.444 | 0.140 | 0.311 | 0.690 | 0.010 |

**POL** (single-bid rate 51.2%, 47,485 lots)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.695 | 0.251 | 0.512 | 0.500 | 0.036 |
| B2 country x category rate | 0.633 | 0.221 | 0.629 | 0.675 | 0.022 |
| B3 buyer past rate | 0.637 | 0.222 | 0.648 | 0.688 | 0.030 |
| logistic regression | 0.604 | 0.208 | 0.719 | 0.737 | 0.030 |
| LightGBM | 0.606 | 0.209 | 0.722 | 0.740 | 0.047 |
| LightGBM calibrated | 0.601 | 0.207 | 0.716 | 0.740 | 0.033 |

## Calibration of the calibrated model

| predicted band | lots | mean predicted | observed |
|---|---|---|---|
| 0.0-0.1 | 21,102 | 5.8% | 6.0% |
| 0.1-0.2 | 22,537 | 14.7% | 16.0% |
| 0.2-0.3 | 15,510 | 24.7% | 25.4% |
| 0.3-0.4 | 6,846 | 33.4% | 35.5% |
| 0.4-0.5 | 7,648 | 46.6% | 44.0% |
| 0.5-0.6 | 7,803 | 55.7% | 53.7% |
| 0.6-0.7 | 4,846 | 62.7% | 60.9% |
| 0.7-0.8 | 11,487 | 74.2% | 69.0% |
| 0.8-0.9 | 4,937 | 85.1% | 81.1% |
| 0.9-1.0 | 54 | 97.9% | 90.7% |

## Reading the result

- **The model holds up on unseen months.** Calibrated LightGBM: log loss 0.498, the same as on tune.
- **Gain over the baselines is real but modest.** 5.3% lower log loss than the frozen baseline
  (buyer past rate), and 4.4% lower than the country x category rate, which did slightly better
  than the frozen baseline on test (0.521 against 0.526).
- **PR-AUC fell from 0.708 (tune) to 0.657.** The single-bid rate also fell (36.4% to 32.8%),
  which lowers PR-AUC by itself; how much of the fall that explains was not measured.
- **Against logistic regression the gain is small:** log loss slightly better, PR-AUC the same
  (interval includes zero). In Poland the two are about equal.
- **Calibration is good up to about 0.7**; above that the model is over-confident by 4 to 7 points.
- France remains the weakest country (ROC-AUC 0.69).
- December 2026 is partial, and the limits in `04_model.md` still apply.
