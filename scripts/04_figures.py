"""Re-plot the data of manuscript Figures 4-8 (styling differs from the typeset figures).

Output: results/figure4.png ... results/figure8.png
"""

import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, pipeline, regression  # noqa: E402

# Figures 5 and 6 group the external-drum cases by their number of axial segments (74 five-segment,
# 44 ten-segment), not by the calculation campaign; the extended campaign holds 28 five-segment cases.
COLORS = {"5": "#2D6A9F", "10": "#C66A2B", "temperature_gradient": "#6C7A89"}
LABELS = {"5": "External drums, five segments", "10": "External drums, ten segments",
          "temperature_gradient": "Temperature gradient"}


def group(r):
    return r["zone_count"] if r["in_regression_set"] else r["campaign"]


def label(g, rows):
    return f"{LABELS[g]} ({sum(group(r) == g for r in rows)})"


def save(fig, name):
    fig.tight_layout()
    fig.savefig(data.RESULTS / name, dpi=200)
    plt.close(fig)


def figure4(rows, profiles, cases):
    ext = [r for r in rows if r["in_regression_set"]]
    picks = (("(a) largest upper/outlet-side loss", max(ext, key=lambda r: r["shape_beff_loss_pcm"])),
             ("(b) largest lower/inlet-side gain", min(ext, key=lambda r: r["shape_beff_loss_pcm"])),
             ("(c) nearly symmetric central suppression",
              max([r for r in ext if abs(r["centroid_shift_cm"]) < 0.1], key=lambda r: r["shape_beff_loss_pcm"])))
    fig, axes = plt.subplots(1, 3, figsize=(12, 4), sharey=True)
    for ax, (title, r) in zip(axes, picks):
        c = cases[(r["campaign"], r["case_id"])]
        p, pr = profiles[(r["campaign"], r["case_id"])], profiles[(c["reference_campaign"], c["reference_case_id"])]
        ax.plot(pr["phi"], pr["z_mid"], color="0.5", label="reference")
        ax.plot(p["phi"], p["z_mid"], color="#B5532E", label="state")
        ax.set_title(f"{title}\nΔz_P = {r['centroid_shift_cm']:+.3f} cm, L_β = {r['shape_beff_loss_pcm']:+.3f} pcm",
                     fontsize=9)
        ax.set_xlabel("φ(z) [-]")
    axes[0].set_ylabel("z [cm] (inlet at bottom)")
    axes[0].legend(frameon=False)
    save(fig, "figure4.png")


def figure5(rows):
    axial = [r for r in rows if r["campaign"] != "drum_asymmetry_rz"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for g in ("temperature_gradient", "5", "10"):
        s = [r for r in axial if group(r) == g]
        L = [r["shape_beff_loss_pcm"] for r in s]
        axes[0].scatter([r["distortion_L2_percent"] for r in s], L, s=14, color=COLORS[g], label=label(g, axial))
        axes[1].scatter([r["upper_minus_lower_shift_percentage_points"] for r in s], L, s=14, color=COLORS[g])
    axes[0].set_xlabel("D_L2 [%]")
    axes[1].set_xlabel("Upper-minus-lower power shift [percentage points]")
    axes[0].set_ylabel("L_β [pcm] (positive = loss)")
    axes[0].legend(frameon=False, fontsize=8)
    for ax in axes:
        ax.axhline(0, color="0.8", lw=0.8)
    save(fig, "figure5.png")


def figure6(rows):
    ext = [r for r in rows if r["in_regression_set"]]
    dz = np.array([r["centroid_shift_cm"] for r in ext])
    d2 = np.array([r["distortion_L2_percent"] for r in ext])
    y = np.array([r["shape_beff_loss_pcm"] for r in ext])
    c = regression.fit(dz, d2, y)
    pred = regression.predict(c, dz, d2)
    fig, ax = plt.subplots(figsize=(5, 5))
    for g in ("5", "10"):
        m = np.array([group(r) == g for r in ext])
        ax.scatter(y[m], pred[m], s=14, color=COLORS[g], label=label(g, ext))
    lim = [min(y.min(), pred.min()) - 1, max(y.max(), pred.max()) + 1]
    ax.plot(lim, lim, color="0.4", lw=0.8)
    s = regression.scores(y, pred)
    ax.set_title(f"L_β = {c[0]:.4f} Δz_P + {c[1]:.4f} D_L2\nRMSE {s['rmse']:.3f} pcm, R² {s['r2']:.4f}", fontsize=9)
    ax.set_xlabel("Direct integration L_β [pcm]")
    ax.set_ylabel("Correlation L_β [pcm]")
    ax.legend(frameon=False, fontsize=8)
    save(fig, "figure6.png")


def figure7(rows):
    groups = (("External drums (118)", ("external_drum_5zone", "external_drum_high_distortion")),
              ("Temperature gradient (20)", ("temperature_gradient",)),
              ("Radially asymmetric drums (10)", ("drum_asymmetry_rz",)))
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.2))
    for i, (name, camps) in enumerate(groups):
        s = [r for r in rows if r["campaign"] in camps]
        for ax, key in zip(axes, ("centroid_shift_cm", "shape_beff_loss_pcm")):
            v = [r[key] for r in s]
            ax.plot([min(v), max(v)], [i, i], lw=6, color="#2D6A9F", solid_capstyle="butt")
            ax.scatter(v, [i] * len(v), s=6, color="k", zorder=3)
    for ax, lab in zip(axes, ("(a) Δz_P [cm]", "(b) L_β [pcm]")):
        ax.set_yticks(range(len(groups)), [g[0] for g in groups])
        ax.axvline(0, color="0.7", lw=0.8)
        ax.set_xlabel(lab)
        ax.invert_yaxis()
    save(fig, "figure7.png")


def figure8():
    with (data.DATA / "simulink_time_history.csv").open() as fh:
        rows = list(csv.DictReader(fh))
    col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}
    t = col["time_s"]
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.5), sharex=True)
    axes[0, 0].plot(t, col["power_norm"]); axes[0, 0].set_ylabel("P/P0 [-]")
    axes[0, 1].plot(t, col["beff_loss_pcm"]); axes[0, 1].set_ylabel("L_β [pcm]")
    for k, lab in (("rho_shape_pcm", "ρ_shape (diagnostic)"), ("rho_thermal_pcm", "ρ_thermal"),
                   ("rho_effective_pcm", "ρ_effective")):
        axes[1, 0].plot(t, col[k], label=lab)
    axes[1, 0].set_ylabel("Reactivity [pcm]"); axes[1, 0].legend(frameon=False, fontsize=8)
    for k in ("T_core_C", "T_primary_C", "T_secondary_C"):
        axes[1, 1].plot(t, col[k], label=k.replace("_C", ""))
    axes[1, 1].set_ylabel("Temperature [°C]"); axes[1, 1].legend(frameon=False, fontsize=8)
    for ax in axes[1]:
        ax.set_xlabel("Time [s]")
    save(fig, "figure8.png")


def main():
    data.RESULTS.mkdir(exist_ok=True)
    rows = pipeline.compute_all()
    figure4(rows, data.axial_profiles(), data.case_matrix())
    figure5(rows)
    figure6(rows)
    figure7(rows)
    figure8()
    print("figures written to results/figure4.png ... figure8.png")


if __name__ == "__main__":
    main()
