"""Reproduce manuscript Tables 3-6 and the correlation statistics quoted in the text.

Output: results/tables.md, results/tables.json
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, pipeline, regression  # noqa: E402

DATASETS = (("Axially segmented external drums", ("external_drum_5zone", "external_drum_high_distortion")),
            ("Temperature gradient", ("temperature_gradient",)),
            ("Radially asymmetric external drums (D_L2 of the r-z map)", ("drum_asymmetry_rz",)))


def arr(rows, key):
    return np.array([r[key] for r in rows], dtype=float if key not in ("campaign", "family") else object)


def main():
    rows = pipeline.compute_all()
    out, md = {}, ["# Reproduced manuscript tables\n"]

    # ---------------------------------------------------------------- Table 3
    md += ["## Table 3 Integrated calculation campaign and metric ranges\n",
           "| Dataset | n | Delta z_P [cm] | Maximum D_L2 [%] | L_beta [pcm] |", "|---|---|---|---|---|"]
    out["table3"] = []
    for name, camps in DATASETS:
        s = [r for r in rows if r["campaign"] in camps]
        dz, d2, L = arr(s, "centroid_shift_cm"), arr(s, "distortion_L2_percent"), arr(s, "shape_beff_loss_pcm")
        row = {"dataset": name, "n": len(s), "dz_min": dz.min(), "dz_max": dz.max(), "d2_max": d2.max(),
               "L_min": L.min(), "L_max": L.max()}
        out["table3"].append(row)
        md.append(f"| {name} | {len(s)} | {dz.min():+.3f} to {dz.max():+.3f} | {d2.max():.3f} | "
                  f"{L.min():+.3f} to {L.max():+.3f} |")

    # ---------------------------------------------------------------- Table 4
    ext = [r for r in rows if r["in_regression_set"]]
    temp = [r for r in rows if r["campaign"] == "temperature_gradient"]
    rz = [r for r in rows if r["campaign"] == "drum_asymmetry_rz"]
    near_zero = [r for r in ext if abs(r["centroid_shift_cm"]) < 0.1]
    picks = (("Largest upper/outlet-side loss", max(ext, key=lambda r: r["shape_beff_loss_pcm"])),
             ("Largest lower/inlet-side gain", min(ext, key=lambda r: r["shape_beff_loss_pcm"])),
             ("Nearly symmetric central suppression", max(near_zero, key=lambda r: r["shape_beff_loss_pcm"])),
             ("Largest temperature-gradient loss", max(temp, key=lambda r: r["shape_beff_loss_pcm"])),
             ("Radially asymmetric arrangement", max(rz, key=lambda r: r["shape_beff_loss_pcm"])))
    md += ["\n## Table 4 Representative power shapes and direct-integration results\n",
           "| Representative shape | Case | Delta z_P [cm] | Upper-lower change [pp] | D_L2 [%] | L_beta [pcm] |",
           "|---|---|---|---|---|---|"]
    out["table4"] = []
    for label, r in picks:
        ul = "-" if r["campaign"] == "drum_asymmetry_rz" else f"{r['upper_minus_lower_shift_percentage_points']:+.3f}"
        md.append(f"| {label} | {r['case_id']} | {r['centroid_shift_cm']:+.3f} | {ul} | "
                  f"{r['distortion_L2_percent']:.3f} | {r['shape_beff_loss_pcm']:+.3f} |")
        out["table4"].append({"shape": label, **{k: r[k] for k in ("case_id", "centroid_shift_cm",
                              "upper_minus_lower_shift_percentage_points", "distortion_L2_percent",
                              "shape_beff_loss_pcm")}})

    # ---------------------------------------------------------------- Table 5
    dz, d2, y = arr(ext, "centroid_shift_cm"), arr(ext, "distortion_L2_percent"), arr(ext, "shape_beff_loss_pcm")
    t5 = regression.validation_table(dz, d2, y, np.array([r["zone_count"] for r in ext]), arr(ext, "family"))
    out["table5"] = t5
    md += ["\n## Table 5 Fitting and holdout-validation performance of the reduced-order correlation\n",
           "| Evaluation | Split | Training/test n | a [pcm/cm] | b [pcm/%] | RMSE [pcm] | Maximum error [pcm] | R^2 |",
           "|---|---|---|---|---|---|---|---|"]
    for r in t5:
        a = "fitted in each fold" if np.isnan(r["a"]) else f"{r['a']:.4f}"
        b = "fitted in each fold" if np.isnan(r["b"]) else f"{r['b']:.4f}"
        md.append(f"| {r['evaluation']} | {r['split']} | {r['n']} | {a} | {b} | {r['rmse']:.3f} | "
                  f"{r['max_abs_error']:.3f} | {r['r2']:.4f} |")

    # ---------------------------------------------------------------- statistics quoted in the text
    a0 = float(np.dot(dz, y) / np.dot(dz, dz))
    e0 = y - a0 * dz
    up, lo = dz > 0.1, dz < -0.1
    unc = regression.uncertainty(dz, d2, y)
    fourier_gap = max(abs(-r["shape_beff_loss_pcm"] - r["shape_beta_change_fourier_pcm"]) for r in ext)
    fourier_gap_all = max(abs(-r["shape_beff_loss_pcm"] - r["shape_beta_change_fourier_pcm"]) for r in rows)
    absolute_gap = max(abs(r["beta_flow_direct_pcm"] - r["beta_flow_fourier_pcm"]) for r in rows)
    out["text"] = {
        "a_exact": unc["a"], "b_exact": unc["b"],
        "dz_only_slope": a0, "dz_only_rmse": float(np.sqrt(np.mean(e0 ** 2))),
        "dz_only_r2": 1 - float(np.sum(e0 ** 2) / np.sum((y - y.mean()) ** 2)),
        "upper_slope": float(np.dot(dz[up], y[up]) / np.dot(dz[up], dz[up])),
        "lower_slope": float(np.dot(dz[lo], y[lo]) / np.dot(dz[lo], dz[lo])),
        "max_direct_minus_fourier_shape_change_pcm_regression_set": fourier_gap,
        "max_direct_minus_fourier_shape_change_pcm_all": fourier_gap_all,
        "max_direct_minus_fourier_absolute_pcm": absolute_gap,
        "uncertainty": unc,
        "reference_circulation_loss_pcm": sorted({round(r["circulation_loss_pcm"], 3) for r in ext
                                                  if r["case_id"] == r["reference_case_id"]}),
    }
    t = out["text"]
    md += ["\n## Statistics quoted in the text\n",
           f"- a = {t['a_exact']:.9f} pcm/cm, b = {t['b_exact']:.9f} pcm/%",
           f"- 95% CI (t): a {unc['ci95_a'][0]:.3f}-{unc['ci95_a'][1]:.3f}, b {unc['ci95_b'][0]:.3f}-{unc['ci95_b'][1]:.3f}; "
           f"bootstrap: a {unc['bootstrap_ci95_a'][0]:.3f}-{unc['bootstrap_ci95_a'][1]:.3f}, "
           f"b {unc['bootstrap_ci95_b'][0]:.3f}-{unc['bootstrap_ci95_b'][1]:.3f}; corr(a,b) = {unc['corr_ab']:.3f}",
           f"- Delta z_P-only fit: slope {t['dz_only_slope']:.3f} pcm/cm, RMSE {t['dz_only_rmse']:.3f} pcm, "
           f"R^2 {t['dz_only_r2']:.4f}; upper {t['upper_slope']:.3f}, lower {t['lower_slope']:.3f} pcm/cm",
           f"- Maximum direct-Fourier difference of the shape change: {fourier_gap:.3f} pcm (118 cases), "
           f"{fourier_gap_all:.3f} pcm (148 cases); of absolute beta_flow: {absolute_gap:.3f} pcm"]

    # ---------------------------------------------------------------- Table 6 (Simulink example)
    with (data.DATA / "simulink_summary.csv").open() as fh:
        s = {k: float(v) for k, v in next(csv.DictReader(fh)).items()}
    out["table6"] = s
    md += ["\n## Table 6 Principal results of the Simulink example\n", "| Item | Final or extreme value |", "|---|---|",
           f"| Delta z_P | {s['delta_zP_final_cm']:+.4f} cm |", f"| D_L2 | {s['D_L2_final_percent']:.4f}% |",
           f"| L_beta (correlation) | {s['beff_loss_final_pcm']:.4f} pcm |",
           f"| beta_flow | {s['beff_reference_pcm']:.4f} -> {s['beff_final_pcm']:.4f} pcm |",
           f"| P/P0 | minimum {s['power_min']:.4f}; final {s['power_final_shape_on']:.4f} |",
           f"| rho_thermal | {s['rho_thermal_final_pcm']:+.4f} pcm |",
           f"| rho_effective | {s['rho_effective_final_pcm']:+.4f} pcm |",
           f"| T_core | {s['T_core_final_C']:.2f} C |", f"| Q_load | {s['Q_load_final_MW']:.2f} MW |"]

    data.RESULTS.mkdir(exist_ok=True)
    (data.RESULTS / "tables.md").write_text("\n".join(md) + "\n")
    (data.RESULTS / "tables.json").write_text(json.dumps(out, indent=2, default=float))
    print("\n".join(md))


if __name__ == "__main__":
    main()
