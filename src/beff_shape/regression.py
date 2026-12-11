"""Origin-constrained correlation L_beta = a Delta z_P + b D_L2 and its validation tests."""

from __future__ import annotations

import math

import numpy as np

T975_DF116 = 1.980  # Student t quantile used for the 95% interval (n = 118, p = 2)
BOOTSTRAP_SEED = 20261211


def fit(dz, d2, y):
    X = np.column_stack([dz, d2])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return coef


def scores(y, pred):
    e = y - pred
    return {"rmse": math.sqrt(float(np.mean(e ** 2))), "max_abs_error": float(np.max(np.abs(e))),
            "r2": 1.0 - float(np.sum(e ** 2) / np.sum((y - y.mean()) ** 2))}


def predict(coef, dz, d2):
    return coef[0] * dz + coef[1] * d2


def validation_table(dz, d2, y, segments, arrangement):
    """Rows of manuscript Table 5.

    segments: number of axial drum segments of each case ('5' or '10'); the 74 five-segment
    cases include 28 cases of the extended campaign, the 44 ten-segment cases are all from it.
    arrangement: axial absorber-arrangement type (family) used for the holdout folds.
    """
    rows = []
    c = fit(dz, d2, y)
    rows.append({"evaluation": "Integrated-data reproduction", "split": "all 118 cases",
                 "n": f"{len(y)}/{len(y)}", "a": c[0], "b": c[1], **scores(y, predict(c, dz, d2))})
    for train, test, label in (("10", "5", "Five-segment resolution test"), ("5", "10", "Ten-segment resolution test")):
        tr, te = segments == train, segments == test
        c = fit(dz[tr], d2[tr], y[tr])
        rows.append({"evaluation": label, "split": f"train {train}-segment cases, test {test}-segment cases",
                     "n": f"{tr.sum()}/{te.sum()}", "a": c[0], "b": c[1],
                     **scores(y[te], predict(c, dz[te], d2[te]))})
    pred = np.zeros_like(y)
    groups = np.unique(arrangement)
    for g in groups:
        m = arrangement == g
        c = fit(dz[~m], d2[~m], y[~m])
        pred[m] = predict(c, dz[m], d2[m])
    rows.append({"evaluation": "Arrangement-type holdout", "split": f"leave one of {len(groups)} arrangement types out",
                 "n": f"variable/{len(y)}", "a": float("nan"), "b": float("nan"), **scores(y, pred)})
    return rows


def uncertainty(dz, d2, y, n_boot=5000, seed=BOOTSTRAP_SEED):
    """Classical and case-bootstrap 95% intervals of a and b (response to R1-13)."""
    X = np.column_stack([dz, d2])
    coef = fit(dz, d2, y)
    res = y - X @ coef
    n, p = X.shape
    cov = (res @ res / (n - p)) * np.linalg.inv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    rng = np.random.default_rng(seed)
    boot = np.array([fit(dz[i], d2[i], y[i]) for i in (rng.integers(0, n, n) for _ in range(n_boot))])
    return {"a": coef[0], "b": coef[1], "se_a": se[0], "se_b": se[1],
            "ci95_a": [coef[0] - T975_DF116 * se[0], coef[0] + T975_DF116 * se[0]],
            "ci95_b": [coef[1] - T975_DF116 * se[1], coef[1] + T975_DF116 * se[1]],
            "bootstrap_ci95_a": list(np.percentile(boot[:, 0], [2.5, 97.5])),
            "bootstrap_ci95_b": list(np.percentile(boot[:, 1], [2.5, 97.5])),
            "corr_ab": cov[0, 1] / (se[0] * se[1])}
