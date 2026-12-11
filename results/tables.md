# Reproduced manuscript tables

## Table 3 Integrated calculation campaign and metric ranges

| Dataset | n | Delta z_P [cm] | Maximum D_L2 [%] | L_beta [pcm] |
|---|---|---|---|---|
| Axially segmented external drums | 118 | -7.545 to +7.544 | 21.521 | -21.409 to +26.359 |
| Temperature gradient | 20 | -0.747 to +0.612 | 2.045 | -2.379 to +1.934 |
| Radially asymmetric external drums (D_L2 of the r-z map) | 10 | -0.046 to +0.034 | 8.563 | -0.050 to +0.389 |

## Table 4 Representative power shapes and direct-integration results

| Representative shape | Case | Delta z_P [cm] | Upper-lower change [pp] | D_L2 [%] | L_beta [pcm] |
|---|---|---|---|---|---|
| Largest upper/outlet-side loss | B2_span120_10zone_bottom_bank_N06_A180 | +7.326 | +18.141 | 21.503 | +26.359 |
| Largest lower/inlet-side gain | B3_span120_10zone_top_bank_N05_A180 | -7.545 | -19.424 | 21.452 | -21.409 |
| Nearly symmetric central suppression | center_notch_060 | +0.052 | +0.136 | 11.582 | +5.624 |
| Largest temperature-gradient loss | case_01 | +0.612 | +1.475 | 1.677 | +1.934 |
| Radially asymmetric arrangement | case_09 | +0.034 | - | 8.563 | +0.389 |

## Table 5 Fitting and holdout-validation performance of the reduced-order correlation

| Evaluation | Split | Training/test n | a [pcm/cm] | b [pcm/%] | RMSE [pcm] | Maximum error [pcm] | R^2 |
|---|---|---|---|---|---|---|---|
| Integrated-data reproduction | all 118 cases | 118/118 | 3.1449 | 0.1469 | 1.299 | 3.759 | 0.9917 |
| Five-segment resolution test | train 10-segment cases, test 5-segment cases | 44/74 | 3.1400 | 0.1435 | 1.370 | 3.799 | 0.9826 |
| Ten-segment resolution test | train 5-segment cases, test 10-segment cases | 74/44 | 3.1554 | 0.1531 | 1.188 | 2.956 | 0.9961 |
| Arrangement-type holdout | leave one of 16 arrangement types out | variable/118 | fitted in each fold | fitted in each fold | 1.321 | 3.792 | 0.9914 |

## Statistics quoted in the text

- a = 3.144880599 pcm/cm, b = 0.146873412 pcm/%
- 95% CI (t): a 3.092-3.198, b 0.129-0.165; bootstrap: a 3.094-3.197, b 0.130-0.165; corr(a,b) = 0.012
- Delta z_P-only fit: slope 3.139 pcm/cm, RMSE 2.374 pcm, R^2 0.9723; upper 3.546, lower 2.743 pcm/cm
- Maximum direct-Fourier difference of the shape change: 0.151 pcm (118 cases), 0.151 pcm (148 cases); of absolute beta_flow: 0.830 pcm

## Table 6 Principal results of the Simulink example

| Item | Final or extreme value |
|---|---|
| Delta z_P | +7.3258 cm |
| D_L2 | 21.5026% |
| L_beta (correlation) | 26.1969 pcm |
| beta_flow | 485.6284 -> 459.4315 pcm |
| P/P0 | minimum 0.9418; final 0.9837 |
| rho_thermal | +26.1420 pcm |
| rho_effective | -0.0550 pcm |
| T_core | 647.58 C |
| Q_load | 98.40 MW |
