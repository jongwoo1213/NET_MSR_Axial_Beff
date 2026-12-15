"""Monte Carlo seed and detector-bin sensitivity of the correlation (Section 3.3, response to R1-07).

S0 is the seed of the main data set. S1 and S2 repeat a common reference and eight drum
configurations with two further seeds; within each seed the states are measured against the
reference of the same seed, with that reference's beta_i and lambda_i.

1. Seed-to-seed spread of Delta z_P, D_L2, L_beta and the Eq. (11) residual (mean, SD and
   95% interval of the mean, t with 2 degrees of freedom).
2. Refit of the 118 cases with the repeated cases replaced by S1 or S2.
3. Refit after merging adjacent detector bins, 200 -> 100 -> 50.

Output: results/seed_sensitivity.csv, results/seed_and_bin_fits.csv, results/seed_and_bin_sensitivity.md
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, kernel, metrics, regression  # noqa: E402

A_EQ11, B_EQ11 = 3.1449, 0.1469
T975_DF2 = 4.30265273
METRICS = ("centroid_shift_cm", "distortion_L2_percent", "shape_beff_loss_pcm", "residual_pcm")


def measure(p, ref, d):
    def flow(q):
        return kernel.beta_flow(q["x"], q["dx"], q["phi"], d["betas"], d["lambdas"])
    dz, d2 = metrics.centroid_shift_cm(p, ref), metrics.distortion_l2_percent(p, ref)
    loss = 1e5 * (flow(ref) - flow(p))
    return [dz, d2, loss, loss - A_EQ11 * dz - B_EQ11 * d2]


def merge(p, n):
    """Merge adjacent bins so that n bins remain."""
    def grp(key):
        return p[key].reshape(n, -1)
    dz = grp("dz").sum(1)
    zm = grp("z_mid").mean(1)
    return {"z_mid": zm, "dz": dz, "x": (zm - data.Z_BOTTOM_CM) / data.H_CM, "dx": dz / data.H_CM,
            "phi": (grp("phi") * grp("dz")).sum(1) / dz}


def write(name, rows):
    with (data.RESULTS / name).open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    data.RESULTS.mkdir(exist_ok=True)
    cases, profiles, delayed = data.case_matrix(), data.axial_profiles(), data.delayed_data()
    keys = [k for k, c in cases.items() if c["in_regression_set"] == "1"]
    ref_of = {k: (cases[k]["reference_campaign"], cases[k]["reference_case_id"]) for k in keys}

    def regression_set(prof):
        return np.array([measure(prof[k], prof[ref_of[k]], delayed[ref_of[k]])[:3] for k in keys])

    base = regression_set(profiles)
    published = data.published_metrics()
    assert np.allclose(base, [[float(published[k][m]) for m in METRICS[:3]] for k in keys], atol=1e-6, rtol=0)

    rep_cases, rep_profiles, rep_delayed = data.seed_replicates()
    ids = [cid for (rep, cid), r in rep_cases.items() if rep == "S1" and r["role"] == "state"]
    ref_id = next(cid for (rep, cid), r in rep_cases.items() if rep == "S1" and r["role"] == "reference")
    main_key = {cid: (rep_cases[("S1", cid)]["main_campaign"], cid) for cid in ids + [ref_id]}

    runs = {"S0": np.array([measure(profiles[main_key[c]], profiles[main_key[ref_id]], delayed[main_key[ref_id]])
                            for c in ids])}
    for rep in ("S1", "S2"):
        ref, d = rep_profiles[(rep, ref_id)], rep_delayed[(rep, ref_id)]
        runs[rep] = np.array([measure(rep_profiles[(rep, c)], ref, d) for c in ids])

    stats = []
    for j, cid in enumerate(ids):
        for m, metric in enumerate(METRICS):
            y = np.array([runs[s][j, m] for s in ("S0", "S1", "S2")])
            mean, sd = y.mean(), y.std(ddof=1)
            half = T975_DF2 * sd / np.sqrt(3)
            stats.append({"case_id": cid, "metric": metric, "S0": y[0], "S1": y[1], "S2": y[2],
                          "mean": mean, "sd": sd, "low95": mean - half, "high95": mean + half})
    write("seed_sensitivity.csv", stats)

    fits = []

    def fit(label, values):
        dz, d2, y = values.T
        a, b = regression.fit(dz, d2, y)
        fits.append({"test": label, "a": a, "b": b, **regression.scores(y, a * dz + b * d2)})

    for n in (200, 100, 50):
        fit(f"bins_{n}", regression_set({k: merge(p, n) for k, p in profiles.items() if len(p["phi"]) == 200}))
    index = [keys.index(main_key[c]) for c in ids]
    for rep in ("S0", "S1", "S2"):
        values = base.copy()
        values[index] = runs[rep][:, :3]
        fit(f"replace_{rep}", values)
    write("seed_and_bin_fits.csv", fits)

    a0, b0 = fits[0]["a"], fits[0]["b"]

    def change(rows):
        return max(max(abs(r["a"] / a0 - 1), abs(r["b"] / b0 - 1)) for r in rows) * 100

    sd = {m: [r["sd"] for r in stats if r["metric"] == m] for m in METRICS}
    notch = next(r for r in stats if r["case_id"] == "center_notch_060" and r["metric"] == "residual_pcm")
    lines = ["# Seed and detector-bin sensitivity (Section 3.3)", "",
             f"States repeated with three seeds: {len(ids)} configurations and their common reference.", "",
             "Seed-to-seed standard deviation over the configurations:",
             f"- Δz_P {min(sd[METRICS[0]]):.3f}–{max(sd[METRICS[0]]):.3f} cm",
             f"- D_L2 {min(sd[METRICS[1]]):.3f}–{max(sd[METRICS[1]]):.3f} percentage points",
             f"- L_β {min(sd[METRICS[2]]):.3f}–{max(sd[METRICS[2]]):.3f} pcm",
             f"Residual of the central-suppression case (center_notch_060) over three seeds: "
             f"{min(notch['S0'], notch['S1'], notch['S2']):+.3f} to {max(notch['S0'], notch['S1'], notch['S2']):+.3f} pcm", "",
             f"Largest change of a or b when the repeated cases are replaced by S1 or S2: {change(fits[4:]):.3f}%",
             f"Largest change of a or b when merging bins 200 -> 100 -> 50: {change(fits[1:3]):.3f}%", "",
             "| Test | a [pcm/cm] | b [pcm/%] | RMSE [pcm] | R² |", "|---|---|---|---|---|"]
    lines += [f"| {r['test']} | {r['a']:.4f} | {r['b']:.4f} | {r['rmse']:.3f} | {r['r2']:.4f} |" for r in fits]
    (data.RESULTS / "seed_and_bin_sensitivity.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
