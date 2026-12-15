# Statistics quoted in the text

## Section 3.2
- Pearson r(Δz_P, L_β) = 0.9931 (n = 118)
- Δz_P > 0.1 cm: 44 cases; Δz_P < −0.1 cm: 44 cases; same sign of L_β and Δz_P in 88 of 88
- remaining 30 cases: 8 matched references; signs differ in 4 of the other 22

## Section 3.3
- median absolute residual 0.494 pcm; largest 3.759 pcm (center_notch_060)
- rounding a and b to four decimals changes the prediction by at most 0.0007 pcm

## Sections 3.5 and 4.2 (temperature gradients, not used in the fit)
- ΔT from -90 to +100 °C; max |L_β| 2.379 pcm; L_β monotonic in ΔT: True
- nominal ΔT = 80 °C: Δz_P = -0.595 cm, L_β = -1.886 pcm
- Eq. (11): RMSE 0.170 pcm, largest error 0.331 pcm
- linear interpolation between neighbouring cases: largest error 0.152 pcm

## Section 4.1
- Eq. (11) predicts the wrong sign in 2 cases:
  - local_Z5_D005_A015: Δz_P = +0.002 cm, direct -0.013 pcm, Eq. (11) +0.024 pcm
  - symmetric_end_020: Δz_P = +0.005 cm, direct -2.180 pcm, Eq. (11) +0.859 pcm
- mirrored perturbations δ(1 − x) of the two extreme cases (reference β_i, λ_i of the matched reference):

| Case | Δz_P [cm] | L_β [pcm] | mirrored Δz_P [cm] | mirrored L_β [pcm] | odd part [pcm] | even part [pcm] | tangent kernel [pcm] |
|---|---|---|---|---|---|---|---|
| B2_span120_10zone_bottom_bank_N06_A180 | +7.326 | +26.359 | -7.326 | -19.643 | ±23.001 | +3.358 | +16.782 / -16.782 |
| B3_span120_10zone_top_bank_N05_A180 | -7.545 | -21.409 | +7.545 | +25.633 | ±23.521 | +2.112 | -17.285 / +17.285 |
