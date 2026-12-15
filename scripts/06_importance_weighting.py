"""Sensitivity of L_beta to spatial importance weighting (Section 4.5, response to R1-09).

data/importance_weights.csv gives, for the reference and the two extreme drum configurations,
a weight for each of 20 equal layers of the active core: the layer's share of the Serpent
sensitivity of k_eff to total nu, divided by its share of nu-fission (normalized over all fuel).
The weight is applied at the precursor decay site, and beta_flow is normalized by the weighted
production. Weights equal to one recover Eq. (5).

  ref_w : the reference weights in both states (power shape changes, importance fixed)
  own_w : each state with its own weights (importance changes with drum position)

Output: results/importance_weighting.md
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, kernel  # noqa: E402

CAMP = "external_drum_high_distortion"
REF = "B1_span120_10zone_allout_reference"
STATES = (("outlet shift", "B2_span120_10zone_bottom_bank_N06_A180"),
          ("inlet shift", "B3_span120_10zone_top_bank_N05_A180"))
LAYERS = 20


def weighted_beta_flow(p, w, beta, lam):
    """Sum_i beta_i (weighted in-core decays) / (weighted production), in pcm.

    For a precursor born at x, the weighted decay inside the core is integrated exactly over the
    piecewise-constant weights, including all later passes after the external loop.
    """
    x, dx, phi = p["x"], p["dx"], p["phi"]
    j = np.minimum((x * LAYERS).astype(int), LAYERS - 1)
    mu = lam * kernel.TAU_CORE_S
    h = np.exp(-mu / LAYERS)
    left = np.zeros((LAYERS + 1, len(mu)))  # weighted decay from the start of layer k to the outlet
    for k in reversed(range(LAYERS)):
        left[k] = w[k] * (1 - h) + h * left[k + 1]
    loop = np.exp(-lam * kernel.TAU_LOOP_S)
    inlet = left[0] / (1 - loop * h ** LAYERS)  # a precursor entering at the inlet, all passes
    after = left[1:] + np.exp(-np.arange(LAYERS - 1, -1, -1)[:, None] * mu / LAYERS) * loop * inlet
    survival = np.exp(-((j + 1) / LAYERS - x)[:, None] * mu)  # to the end of the birth layer
    value = w[j, None] * (1 - survival) + after[j] * survival
    birth = phi * dx
    return 1e5 * (birth @ value @ beta) / (birth @ w[j])


def main():
    data.RESULTS.mkdir(exist_ok=True)
    profiles = data.axial_profiles()
    d = data.delayed_data()[(CAMP, REF)]
    beta, lam = d["betas"], d["lambdas"]
    w = data.importance_weights()
    ref = profiles[(CAMP, REF)]
    unit = np.ones(LAYERS)
    assert abs(weighted_beta_flow(ref, unit, beta, lam) - 1e5 * kernel.beta_flow(
        ref["x"], ref["dx"], ref["phi"], beta, lam)) < 1e-8
    base = {"unit": weighted_beta_flow(ref, unit, beta, lam), "w": weighted_beta_flow(ref, w[REF], beta, lam)}
    lines = ["# Importance-weighting sensitivity (Section 4.5)", "",
             "| State | L_β uniform [pcm] | ref_w [pcm] | own_w [pcm] | ref_w − uniform [pcm] | own_w − uniform [pcm] |",
             "|---|---|---|---|---|---|"]
    for label, cid in STATES:
        p = profiles[(CAMP, cid)]
        lu = base["unit"] - weighted_beta_flow(p, unit, beta, lam)
        lr = base["w"] - weighted_beta_flow(p, w[REF], beta, lam)
        lo = base["w"] - weighted_beta_flow(p, w[cid], beta, lam)
        lines.append(f"| {label} ({cid}) | {lu:+.3f} | {lr:+.3f} | {lo:+.3f} | {lr - lu:+.2f} | {lo - lu:+.2f} |")
    (data.RESULTS / "importance_weighting.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
