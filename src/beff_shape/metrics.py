"""Shape metrics: signed power-centroid shift (Delta z_P) and normalized L2 distortion (D_L2)."""

from __future__ import annotations

import math

import numpy as np


def centroid_cm(z_mid, dz, phi) -> float:
    """Power-weighted axial centroid z_P = Int z phi dz / Int phi dz."""
    w = phi * dz
    return float(np.dot(z_mid, w) / w.sum())


def centroid_shift_cm(profile, reference) -> float:
    return centroid_cm(profile["z_mid"], profile["dz"], profile["phi"]) - centroid_cm(
        reference["z_mid"], reference["dz"], reference["phi"])


def distortion_l2_percent(profile, reference) -> float:
    """D_L2 = 100 sqrt( Int (phi - phi_ref)^2 dx / Int phi_ref^2 dx )."""
    num = np.sum((profile["phi"] - reference["phi"]) ** 2 * profile["dx"])
    den = np.sum(reference["phi"] ** 2 * reference["dx"])
    return 100.0 * math.sqrt(num / den)


def upper_lower_shift_pp(profile, reference) -> float:
    """Change in (upper-half minus lower-half) power fraction, percentage points."""
    def diff(p):
        w = p["phi"] * p["dz"]
        return 100.0 * (w[p["z_mid"] > 0].sum() - w[p["z_mid"] < 0].sum()) / w.sum()
    return diff(profile) - diff(reference)


# ----------------------------------------------------------------------------- r-z maps
def rz_centroid_cm(rz) -> float:
    pf = rz["power_fraction"]
    return float(np.sum(pf * rz["z_mid"][None, :]) / pf.sum())


def rz_distortion_l2_percent(rz, reference) -> float:
    """D_L2 of the full r-z power-fraction map (marked * in the manuscript tables)."""
    a, b = rz["power_fraction"], reference["power_fraction"]
    return 100.0 * math.sqrt(float(np.sum((a - b) ** 2) / np.sum(b ** 2)))
