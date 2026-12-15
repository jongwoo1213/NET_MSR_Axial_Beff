# Data dictionary

All files are UTF-8 CSV. Campaign identifiers:

| campaign | n | Description |
|---|---|---|
| `external_drum_5zone` | 46 | Initial campaign: absorber orientation varied in five axial segments |
| `external_drum_high_distortion` | 72 | Extended campaign: 28 five-segment and 44 ten-segment cases, pad spans 90-180°, and three seed replicates (series `C_independent_seed_confirmation`) |
| `temperature_gradient` | 20 | Linear axial fuel-salt temperature profile at a mean of 580 °C, ΔT = T_outlet − T_inlet from −90 to +100 °C in 10 °C steps; fuel density and cross-section temperature varied together, the density correlation extrapolated below 580 °C; drums all out |
| `drum_asymmetry_rz` | 10 | Radially asymmetric drum insertion; r-z power maps |

The 118 external-drum cases (`in_regression_set = 1`) form the regression data set.

## case_matrix.csv

| Column | Meaning |
|---|---|
| `campaign`, `case_id` | Case key |
| `family` | Axial absorber-arrangement type; the folds of the arrangement-type holdout (16 types) |
| `stage` | Stage of the extended campaign (A, B, C) |
| `reference_campaign`, `reference_case_id` | Matched reference state that supplies φ_ref, β_i and λ_i for L_β |
| `in_regression_set` | 1 for the 118 external-drum cases |
| `axial_profile_bins` | 200 (external drums), 100 (temperature), 40 (r-z map) |
| `zone_count`, `pad_span_deg` | Axial segments and absorber-pad angular span |
| `Z1_rotation_deg` ... `Z10_rotation_deg` | Absorber rotation of each segment, bottom (Z1) to top; 0° = all out (facing away from the core), 180° = full in |
| `temperature_gradient_C` | T_hot − T_cold for the temperature campaign |
| `inserted_drum_count`, `insertion_angle_deg` | r-z campaign settings |
| `seed` | Serpent random seed (blank = Serpent default) |

## delayed_neutron_data.csv

Serpent 2.1.29 `ABS_KEFF`, `BETA_EFF` (total and six groups) and `LAMBDA` (six groups) of each
state, with Serpent relative errors (`*_relerr`). β values are absolute fractions (multiply by 10⁵
for pcm); λ in s⁻¹.

## axial_profiles.csv

One row per axial bin for the 138 axial cases (100 bins for the temperature campaign, 200 for the
external-drum campaigns). `z_min_cm`, `z_max_cm`, `z_mid_cm`: bin limits in cm, active core
−63.49 ≤ z ≤ +63.49 cm (z increases toward the outlet). `phi`: fission-energy density normalized to
unit mean over the active height. `relerr`: Serpent relative error of the bin score.

## rz_power_maps.csv

Fission-energy fraction of each (annulus, axial bin) cell for the r-z campaign: 24 equal-width
annuli (`r_index` 1 = centre) by 40 axial bins. `power_fraction` sums to one per case. The annulus
width is withheld (it would reveal the core radius); none of the calculations needs it.

## case_metrics_published.csv

Case-level values as used in the manuscript (Δz_P, D_L2, upper–lower shift, k_eff, static
β_eff and its 1σ, β_flow by direct integration and by Fourier series, circulation loss,
L_β = `shape_beff_loss_pcm`, Fourier shape change, total-flow change). `scripts/01_case_metrics.py`
recomputes all of them from the three files above. For `drum_asymmetry_rz`, D_L2 is that of the
full r-z map.

## seed_replicate_cases.csv, seed_replicate_axial_profiles.csv, seed_replicate_delayed_neutron_data.csv

Two further Serpent seeds (`replicate` S1 = 202612121, S2 = 202612122) of the common reference
`reference_segmented_all_out` and eight drum configurations of the regression set (Section 3.3).
The main data set (seed 202608401) is replicate S0; `main_campaign` gives its campaign. Within each
replicate the reference and the eight states use the same seed and identical run settings, so each
state is measured against the reference of the same seed. Profiles and delayed-neutron data have the
same columns as `axial_profiles.csv` and `delayed_neutron_data.csv`, keyed by (`replicate`,
`case_id`) instead of (`campaign`, `case_id`).

## importance_weights.csv

Axial importance weights of three states of `external_drum_high_distortion` (the reference
`B1_span120_10zone_allout_reference` and the two extreme cases B2 and B3; Section 4.5), for 20
equal layers of the active core (`layer` 1 at the inlet). `nu_fission_share`: the layer's share of
nu-fission in the whole fuel salt; `keff_nubar_sensitivity`: sensitivity of k_eff to total nu of
the layer's fuel (Serpent 2.1.29, IFP-based, 20 latent generations), which is its share of
adjoint-weighted production; `weight` = sensitivity share / nu-fission share. Both shares are
normalized over the whole fuel salt, including the heads and nozzles outside the active height,
whose rows are not released. These runs repeated the three states with the fuel salt split into
axial material zones; the published power shapes are used with the weights.

## simulink_time_history.csv, simulink_summary.csv

Output of `simulink/run_MSR_Axial_Shape_Beff_System.m` for the Table 6 example (step input of the
largest outlet-side loss metrics at 30 s).
