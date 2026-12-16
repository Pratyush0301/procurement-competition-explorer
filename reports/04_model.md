# Milestone 4: single-bid model (train and tune months only)

Protocol: `docs/03_model_protocol.md`. Test months were not loaded. **These numbers are optimistic**: the tune months chose the settings. The number that counts is the single test run of Milestone 6.

## Population

| step | lots |
|---|---|
| award lots | 680,782 |
| open or restricted procedure | 621,745 |
| usable bid count of at least one | 458,996 |
| linked to a contract notice | 388,184 |
| announced before the award notice | 388,082 |

Train 275,792 lots, tune 112,290 lots. Single-bid rate on tune: 36.4%. PR-AUC of a random ranking equals that rate.

## Results on tune (lower is better for log_loss, brier, ece)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.572 | 0.194 | 0.517 | 0.711 | 0.016 |
| B2 country x category rate | 0.526 | 0.176 | 0.618 | 0.785 | 0.015 |
| B3 buyer past rate | 0.526 | 0.174 | 0.653 | 0.793 | 0.026 |
| logistic regression | 0.506 | 0.167 | 0.697 | 0.813 | 0.022 |
| LightGBM | 0.498 | 0.164 | 0.708 | 0.821 | 0.028 |

Best baseline by log loss: B3 buyer past rate. LightGBM minus that baseline, 95% bootstrap over procedures: log loss -0.032 to -0.024, PR-AUC +0.045 to +0.068. LightGBM minus logistic regression: log loss -0.011 to -0.005, PR-AUC +0.007 to +0.016.

### Weighted per notice

Each notice counts once, so large multi-lot notices do not dominate.

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.528 | 0.175 | 0.441 | 0.709 | 0.040 |
| B2 country x category rate | 0.465 | 0.151 | 0.608 | 0.808 | 0.024 |
| B3 buyer past rate | 0.471 | 0.152 | 0.619 | 0.802 | 0.029 |
| logistic regression | 0.449 | 0.144 | 0.661 | 0.824 | 0.026 |
| LightGBM | 0.438 | 0.140 | 0.677 | 0.835 | 0.022 |

## By country

**DEU** (single-bid rate 15.0%, 27,958 lots)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.426 | 0.128 | 0.150 | 0.500 | 0.030 |
| B2 country x category rate | 0.376 | 0.114 | 0.322 | 0.740 | 0.025 |
| B3 buyer past rate | 0.391 | 0.119 | 0.303 | 0.708 | 0.032 |
| logistic regression | 0.371 | 0.113 | 0.342 | 0.758 | 0.022 |
| LightGBM | 0.363 | 0.111 | 0.379 | 0.772 | 0.029 |

**FRA** (single-bid rate 17.1%, 25,203 lots)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.462 | 0.143 | 0.171 | 0.500 | 0.036 |
| B2 country x category rate | 0.444 | 0.138 | 0.246 | 0.637 | 0.027 |
| B3 buyer past rate | 0.451 | 0.141 | 0.235 | 0.619 | 0.031 |
| logistic regression | 0.447 | 0.140 | 0.254 | 0.641 | 0.030 |
| LightGBM | 0.434 | 0.135 | 0.284 | 0.674 | 0.029 |

**POL** (single-bid rate 54.8%, 59,129 lots)

| model | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| B1 country rate | 0.689 | 0.248 | 0.548 | 0.500 | 0.000 |
| B2 country x category rate | 0.632 | 0.221 | 0.651 | 0.662 | 0.012 |
| B3 buyer past rate | 0.621 | 0.215 | 0.697 | 0.698 | 0.028 |
| logistic regression | 0.596 | 0.204 | 0.747 | 0.741 | 0.029 |
| LightGBM | 0.589 | 0.202 | 0.757 | 0.746 | 0.027 |

## Calibration (isotonic fitted on 2026 Q1, checked on Q2)

| LightGBM | log_loss | brier | pr_auc | roc_auc | ece |
|---|---|---|---|---|---|
| Q2 raw | 0.481 | 0.157 | 0.708 | 0.830 | 0.033 |
| Q2 calibrated on Q1 | 0.481 | 0.156 | 0.698 | 0.829 | 0.015 |

| predicted band | lots | mean predicted | observed |
|---|---|---|---|
| 0.0-0.1 | 11,291 | 5.3% | 5.7% |
| 0.1-0.2 | 11,298 | 14.8% | 15.5% |
| 0.2-0.3 | 4,230 | 25.3% | 24.1% |
| 0.3-0.4 | 3,547 | 33.1% | 30.6% |
| 0.4-0.5 | 2,511 | 47.1% | 40.0% |
| 0.5-0.6 | 3,940 | 52.1% | 50.9% |
| 0.6-0.7 | 4,768 | 61.7% | 61.1% |
| 0.7-0.8 | 5,394 | 75.4% | 72.2% |
| 0.8-0.9 | 3,315 | 84.8% | 83.0% |
| 0.9-1.0 | 500 | 92.2% | 87.4% |

## Hypotheses

**(a) Buyer history is the strongest single predictor: not supported.** Rise in tune log loss when a feature group is removed (a negative value means the model did slightly better without it):

| group removed | change in log loss |
|---|---|
| tender design | +0.0140 |
| category | +0.0075 |
| buyer history | +0.0047 |
| buyer type | +0.0024 |
| country and region | +0.0021 |
| value | +0.0018 |
| season | -0.0013 |
| market history | -0.0033 |

Groups overlap (a buyer's history also reflects what it buys), so removal understates each group. Mean absolute SHAP value, top ten:

| feature | mean abs SHAP |
|---|---|
| cpv3 | 0.622 |
| country | 0.153 |
| main_activity | 0.141 |
| hist_buyerdiv_rate | 0.140 |
| cpv2 | 0.134 |
| hist_buyer_rate | 0.099 |
| log_lots | 0.088 |
| region | 0.074 |
| hist_market_n | 0.058 |
| month | 0.049 |

**(b) LightGBM beats the best baseline only slightly: supported.** Log loss is 5.3% lower (0.526 to 0.498), PR-AUC 0.653 to 0.708. The gain is consistent but modest, and smaller still over logistic regression.

**(c) Performance drops on a country not trained on: supported.**

| country | log loss, trained with it | trained without it | its country-rate baseline |
|---|---|---|---|
| DEU | 0.363 | 0.393 | 0.426 |
| FRA | 0.434 | 0.473 | 0.462 |
| POL | 0.589 | 0.838 | 0.689 |

Trained on Germany and France only, the model is worse on Poland (0.838) than knowing Poland's own average (0.689). The model must not be used for a country it has not seen.

## Limits

- Only linked lots with a usable bid count are modelled; the funnel shows what is lost, and the loss may not be random.
- History starts in October 2024, so early training rows have little of it and later rows much more.
- France is predicted much less well than Germany or Poland.
- Lots of one procedure are strongly related; see the per-notice table and the procedure-level bootstrap.
- The bid count is partly the electronic-submission count (see `02_cleaning.md`).
- A high predicted probability means weak expected competition, not wrongdoing.
