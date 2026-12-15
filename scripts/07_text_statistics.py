"""Statistics quoted in the text of the revised manuscript that are not in a table.

- Section 3.2: correlation of Delta z_P with L_beta and sign agreement outside |Delta z_P| <= 0.1 cm
- Section 3.3: residuals of Eq. (11) and the effect of rounding its coefficients to four decimals
- Section 3.5 and 4.2: temperature-gradient cases, which were not used in the fit, predicted by Eq. (11)
- Section 4.1: sign exceptions of Eq. (11) near zero shift, and the mirrored-perturbation test of
  the two extreme cases (odd and even parts, and the kernel replaced by its tangent at the mid-plane)

Output: results/text_statistics.md
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, kernel, pipeline, regression  # noqa: E402

A4, B4 = 3.1449, 0.1469  # Eq. (11)
NOMINAL_DT = 80.0  # nominal core temperature rise, 540 to 620 C


def loss_pcm(x, dx, phi_ref, delta, d):
    def flow(phi):
        return kernel.beta_flow(x, dx, phi, d["betas"], d["lambdas"])
    return 1e5 * (flow(phi_ref) - flow(phi_ref + delta))


def tangent_loss_pcm(x, dx, delta, d):
    """L_beta with exp(-mu (1 - x)) replaced by its tangent at x = 1/2 (linear kernel)."""
    total = 0.0
    for b, lam in zip(d["betas"], d["lambdas"]):
        mu, nu = lam * kernel.TAU_CORE_S, lam * kernel.TAU_LOOP_S
        total += b * kernel.loop_factor(mu, nu) * np.sum(delta * np.exp(-mu / 2) * (1 + mu * (x - 0.5)) * dx)
    return 1e5 * total


def main():
    data.RESULTS.mkdir(exist_ok=True)
    rows = pipeline.compute_all()
    cases, profiles, delayed = data.case_matrix(), data.axial_profiles(), data.delayed_data()
    ext = [r for r in rows if r["in_regression_set"]]
    dz = np.array([r["centroid_shift_cm"] for r in ext])
    d2 = np.array([r["distortion_L2_percent"] for r in ext])
    y = np.array([r["shape_beff_loss_pcm"] for r in ext])
    coef = regression.fit(dz, d2, y)
    pred = regression.predict(coef, dz, d2)
    res = y - pred
    out = ["# Statistics quoted in the text", ""]

    # Section 3.2 -----------------------------------------------------------------------
    refs = np.array([r["case_id"] == r["reference_case_id"] for r in ext])
    outside = np.abs(dz) > 0.1
    inner = ~outside & ~refs
    out += ["## Section 3.2", f"- Pearson r(Δz_P, L_β) = {np.corrcoef(dz, y)[0, 1]:.4f} (n = {len(y)})",
            f"- Δz_P > 0.1 cm: {(dz > 0.1).sum()} cases; Δz_P < −0.1 cm: {(dz < -0.1).sum()} cases; "
            f"same sign of L_β and Δz_P in {(np.sign(y[outside]) == np.sign(dz[outside])).sum()} of {outside.sum()}",
            f"- remaining {(~outside).sum()} cases: {refs.sum()} matched references; signs differ in "
            f"{(np.sign(y[inner]) != np.sign(dz[inner])).sum()} of the other {inner.sum()}", ""]

    # Section 3.3 -----------------------------------------------------------------------
    worst = int(np.argmax(np.abs(res)))
    out += ["## Section 3.3", f"- median absolute residual {np.median(np.abs(res)):.3f} pcm; largest "
            f"{np.abs(res).max():.3f} pcm ({ext[worst]['case_id']})",
            f"- rounding a and b to four decimals changes the prediction by at most "
            f"{np.abs(pred - (A4 * dz + B4 * d2)).max():.4f} pcm", ""]

    # Sections 3.5 and 4.2 --------------------------------------------------------------
    temp = [r for r in rows if r["campaign"] == "temperature_gradient"]
    dt = {r["case_id"]: float(cases[(r["campaign"], r["case_id"])]["temperature_gradient_C"]) for r in temp}
    temp.sort(key=lambda r: dt[r["case_id"]])
    t_dt = np.array([dt[r["case_id"]] for r in temp])
    t_y = np.array([r["shape_beff_loss_pcm"] for r in temp])
    t_e = t_y - (A4 * np.array([r["centroid_shift_cm"] for r in temp])
                 + B4 * np.array([r["distortion_L2_percent"] for r in temp]))
    interp = np.abs(t_y[1:-1] - 0.5 * (t_y[:-2] + t_y[2:]))  # 10 C steps: midpoint of the neighbours
    nominal = temp[int(np.argmin(np.abs(t_dt - NOMINAL_DT)))]
    out += ["## Sections 3.5 and 4.2 (temperature gradients, not used in the fit)",
            f"- ΔT from {t_dt.min():+.0f} to {t_dt.max():+.0f} °C; max |L_β| {np.abs(t_y).max():.3f} pcm; "
            f"L_β monotonic in ΔT: {bool(np.all(np.diff(t_y) < 0) or np.all(np.diff(t_y) > 0))}",
            f"- nominal ΔT = {NOMINAL_DT:.0f} °C: Δz_P = {nominal['centroid_shift_cm']:+.3f} cm, "
            f"L_β = {nominal['shape_beff_loss_pcm']:+.3f} pcm",
            f"- Eq. (11): RMSE {np.sqrt(np.mean(t_e ** 2)):.3f} pcm, largest error {np.abs(t_e).max():.3f} pcm",
            f"- linear interpolation between neighbouring cases: largest error {interp.max():.3f} pcm", ""]

    # Section 4.1 -----------------------------------------------------------------------
    wrong = [i for i in range(len(y)) if np.sign(pred[i]) != np.sign(y[i]) and not refs[i]]
    out += ["## Section 4.1", f"- Eq. (11) predicts the wrong sign in {len(wrong)} cases:"]
    out += [f"  - {ext[i]['case_id']}: Δz_P = {dz[i]:+.3f} cm, direct {y[i]:+.3f} pcm, Eq. (11) "
            f"{A4 * dz[i] + B4 * d2[i]:+.3f} pcm" for i in wrong]
    out += ["- mirrored perturbations δ(1 − x) of the two extreme cases (reference β_i, λ_i of the matched reference):",
            "", "| Case | Δz_P [cm] | L_β [pcm] | mirrored Δz_P [cm] | mirrored L_β [pcm] | odd part [pcm] | "
            "even part [pcm] | tangent kernel [pcm] |", "|---|---|---|---|---|---|---|---|"]
    for pick in (int(np.argmax(y)), int(np.argmin(y))):
        r = ext[pick]
        key, ref = (r["campaign"], r["case_id"]), (cases[(r["campaign"], r["case_id"])]["reference_campaign"],
                                                   r["reference_case_id"])
        p, pr, d = profiles[key], profiles[ref], delayed[ref]
        x, dx = pr["x"], pr["dx"]
        assert np.allclose(p["x"], x) and np.allclose(dx, dx[0])  # uniform bins: mirror = reversed order
        delta = p["phi"] - pr["phi"]
        mirror = delta[::-1]

        def shift(dd):
            return data.H_CM * np.sum(dd * x * dx)
        out.append(f"| {r['case_id']} | {shift(delta):+.3f} | {loss_pcm(x, dx, pr['phi'], delta, d):+.3f} | "
                   f"{shift(mirror):+.3f} | {loss_pcm(x, dx, pr['phi'], mirror, d):+.3f} | "
                   f"±{abs(loss_pcm(x, dx, pr['phi'], (delta - mirror) / 2, d)):.3f} | "
                   f"{loss_pcm(x, dx, pr['phi'], (delta + mirror) / 2, d):+.3f} | "
                   f"{tangent_loss_pcm(x, dx, delta, d):+.3f} / {tangent_loss_pcm(x, dx, mirror, d):+.3f} |")
    (data.RESULTS / "text_statistics.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
