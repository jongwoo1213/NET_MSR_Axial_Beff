"""Reproduce Supplementary Material S1: group-wise kernel values and quadrature/Fourier convergence.

Reference state: B1_span120_10zone_allout_reference; test state: the largest outlet-side loss case.
The 100-bin profile is obtained by merging adjacent pairs of the 200 detector bins.
Output: results/supplementary_S1.md, results/supplementary_S1.json
"""

import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, kernel  # noqa: E402

CAMP = "external_drum_high_distortion"
REF, CASE = "B1_span120_10zone_allout_reference", "B2_span120_10zone_bottom_bank_N06_A180"


def merge_pairs(p):
    w = p["phi"] * p["dx"]
    dx = p["dx"][0::2] + p["dx"][1::2]
    x = 0.5 * (p["x"][0::2] + p["x"][1::2])
    return {"x": x, "dx": dx, "phi": (w[0::2] + w[1::2]) / dx}


def exact_bin_integral(p, mu):
    lo, hi = p["x"] - p["dx"] / 2, p["x"] + p["dx"] / 2
    return float(np.sum(p["phi"] * (np.exp(-mu * (1 - hi)) - np.exp(-mu * (1 - lo))) / mu))


def beta_flow(p, betas, lambdas, integral):
    total = 0.0
    for b, lam in zip(betas, lambdas):
        mu, nu = lam * kernel.TAU_CORE_S, lam * kernel.TAU_LOOP_S
        total += b * (1 - kernel.loop_factor(mu, nu) * integral(p, mu))
    return 1e5 * total


def main():
    prof = data.axial_profiles()
    dd = data.delayed_data()[(CAMP, REF)]
    betas, lambdas = dd["betas"], dd["lambdas"]
    p200 = {c: prof[(CAMP, c)] for c in (REF, CASE)}
    p100 = {c: merge_pairs(p) for c, p in p200.items()}
    mid = lambda p, mu: kernel.retention_integral_direct(p["x"], p["dx"], p["phi"], mu)  # noqa: E731

    groups = []
    for i, (b, lam) in enumerate(zip(betas, lambdas), start=1):
        mu, nu = lam * kernel.TAU_CORE_S, lam * kernel.TAU_LOOP_S
        A, I = kernel.loop_factor(mu, nu), mid(p200[REF], mu)
        groups.append({"group": i, "beta_pcm": 1e5 * b, "lambda_per_s": lam, "mu": mu, "nu": nu,
                       "A": A, "I": I, "F": 1 - A * I, "beta_flow_pcm": 1e5 * b * (1 - A * I)})

    def pair(profiles, integral):
        r = beta_flow(profiles[REF], betas, lambdas, integral)
        c = beta_flow(profiles[CASE], betas, lambdas, integral)
        return {"beta_flow_ref_pcm": r, "L_beta_case_pcm": r - c}

    conv = {"midpoint_200": pair(p200, mid), "exact_bin_200": pair(p200, exact_bin_integral),
            "midpoint_100": pair(p100, mid)}
    for K in (25, 50, 100, 200):
        def fourier(p, mu, K=K):
            return kernel.retention_integral_fourier(kernel.fourier_coefficients(p["x"], p["dx"], p["phi"], K), mu)
        conv[f"fourier_K{K}"] = pair(p200, fourier)

    out = {"beta_static_pcm": 1e5 * dd["beta_total"], "groups": groups,
           "beta_flow_ref_pcm": sum(g["beta_flow_pcm"] for g in groups), "convergence": conv}
    md = ["# Supplementary S1 (reproduced)\n",
          "| Group | beta_i [pcm] | lambda_i [1/s] | mu_i | nu_i | A_i | I_i | F_i | beta_i F_i [pcm] |",
          "|---|---|---|---|---|---|---|---|---|"]
    for g in groups:
        md.append(f"| {g['group']} | {g['beta_pcm']:.3f} | {g['lambda_per_s']:.5f} | {g['mu']:.4f} | {g['nu']:.4f} | "
                  f"{g['A']:.4f} | {g['I']:.4f} | {g['F']:.4f} | {g['beta_flow_pcm']:.3f} |")
    md.append(f"\nbeta_static = {out['beta_static_pcm']:.3f} pcm, beta_flow,ref = {out['beta_flow_ref_pcm']:.4f} pcm\n")
    md += ["| Method | beta_flow,ref [pcm] | L_beta of the test case [pcm] |", "|---|---|---|"]
    for k, v in conv.items():
        md.append(f"| {k} | {v['beta_flow_ref_pcm']:.4f} | {v['L_beta_case_pcm']:.4f} |")
    data.RESULTS.mkdir(exist_ok=True)
    (data.RESULTS / "supplementary_S1.md").write_text("\n".join(md) + "\n")
    (data.RESULTS / "supplementary_S1.json").write_text(json.dumps(out, indent=2, default=float))
    print("\n".join(md))
    assert math.isclose(conv["midpoint_200"]["L_beta_case_pcm"], 26.35897580118666, abs_tol=1e-8)


if __name__ == "__main__":
    main()
