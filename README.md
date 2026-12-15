# NET_MSR_Axial_Beff

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25096268.svg)](https://doi.org/10.5281/zenodo.25096268)

Data and code for

> J. Lee, S.Y. Paek, J. Kim, *Quantification and reduced-order correlation of the flow-effective
> delayed-neutron contribution under axial power-shape bias in a circulating-fuel molten salt
> reactor*, Nuclear Engineering and Technology (under review).

The repository holds every number needed to reproduce the manuscript results from the Serpent
outputs onward: axial power shapes of all 148 analysis states, the static delayed-neutron data
(β_i, λ_i) of each state, the case matrix, the post-processing code, and the Simulink model.
The revision (R1) adds two further seeds of a reference and eight drum configurations and the
axial importance weights of three states, with the scripts that use them.
The Serpent reference reactor input is not included (see [Scope of release](#scope-of-release)).

## Quick start

```bash
pip install -r requirements.txt      # numpy, matplotlib
python scripts/01_case_metrics.py    # 148 cases: Δz_P, D_L2, β_flow, L_β; compared with the published values
python scripts/02_tables.py          # Tables 3-6, a and b with 95% intervals, holdout tests
python scripts/03_supplementary_S1.py  # Supplementary S1: group-wise kernel and convergence
python scripts/04_figures.py         # data of Figures 4-8
python scripts/05_seed_and_bin_sensitivity.py  # Section 3.3: seed spread, seed replacement, bin merging
python scripts/06_importance_weighting.py      # Section 4.5: L_β with axial importance weights
python scripts/07_text_statistics.py           # other statistics quoted in Sections 3.2-4.2
```

Outputs are written to `results/`. `01_case_metrics.py` exits with status 0 only if every
recomputed quantity agrees with `data/case_metrics_published.csv` to within 1e-6
(the observed largest difference is about 2e-10 pcm).

Expected key results: L_β = 3.1449 Δz_P + 0.1469 D_L2 (RMSE 1.299 pcm, R² 0.9917, n = 118);
largest outlet-side loss +26.359 pcm at Δz_P = +7.326 cm; largest inlet-side gain −21.409 pcm
at Δz_P = −7.545 cm. Replacing the repeated cases with another seed changes a and b by less than
0.1%, and merging the 200 bins to 50 by less than 0.4%. With state-specific importance weights the
two extreme losses change by −6.33 and +19.46 pcm.

## Contents

| Path | Content |
|---|---|
| `data/` | CSV data; column definitions in [`data/README.md`](data/README.md) |
| `src/beff_shape/` | `kernel.py` plug-flow precursor kernel (direct and Fourier), `metrics.py` Δz_P and D_L2, `regression.py` correlation, holdout and bootstrap, `pipeline.py` case-level recomputation, `data.py` readers |
| `scripts/` | reproduction scripts listed above; each writes its output to `results/` |
| `simulink/` | Simulink model of the system example (MATLAB R2025a, Simulink 25.1); see [`simulink/README.md`](simulink/README.md) |
| `serpent/` | Serpent 2.1.29 detector and run cards, and the generator of the case-specific drum-rotation cards; see [`serpent/README.md`](serpent/README.md) |

## Method in brief

For each delayed-neutron group i (μ_i = λ_i τ_c, ν_i = λ_i τ_l, τ_c = 10.3 s, τ_l = 14.9 s),

    A_i = (1 − e^{−ν_i}) / (1 − e^{−(μ_i+ν_i)}),
    F_i = 1 − A_i ∫₀¹ φ(x) e^{−μ_i(1−x)} dx,     β_flow = Σ β_i F_i,

with φ normalized to unit mean over the active height and x = 0 at the core inlet. The
shape-induced loss L_β = −10⁵ [β_flow(φ_state) − β_flow(φ_ref)] holds β_i and λ_i at the values of
the matched reference state, so it isolates the effect of the power shape. The integral is
evaluated by the midpoint rule over the detector bins; a K-term Fourier sine series is used as a
cross-check. The derivation and convergence checks are in Supplementary Material S1.

## Scope of release

Released: all post-processed Serpent results used in the paper (power shapes, β_i, λ_i, k_eff,
their relative errors), the case matrix, the detector and run settings, all post-processing code,
and the Simulink model. For the importance weighting, only the weights of the 20 active-core layers
are released, not the Serpent sensitivity inputs or outputs.

Withheld: the Serpent reference reactor input, that is, the fuel-salt composition and the core,
reflector and control-drum geometry. These belong to the reference reactor design data, whose
release is restricted. They are available from the corresponding author on reasonable request,
subject to the agreement of the data owner. None of the scripts here needs them. The radial
dimension is also left out of the r-z power maps (annulus index only), because it would reveal
the core radius.

## License

Code: MIT (see `LICENSE`). Data in `data/` and `results/`: CC BY 4.0.
Please cite the article and the archived release, https://doi.org/10.5281/zenodo.25096268 (all versions; see `CITATION.cff`).
