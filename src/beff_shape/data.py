"""Readers for the CSV files in data/ (no Serpent output is needed)."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
Z_BOTTOM_CM, Z_TOP_CM = -63.49, 63.49
H_CM = Z_TOP_CM - Z_BOTTOM_CM  # active-core height, 126.98 cm


def read_csv(name: str):
    with (DATA / name).open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def num(value, default=float("nan")):
    return float(value) if value not in (None, "") else default


def case_matrix():
    return {(r["campaign"], r["case_id"]): r for r in read_csv("case_matrix.csv")}


def delayed_data(name="delayed_neutron_data.csv", key=("campaign", "case_id")):
    """(campaign, case_id) -> dict(betas[6], lambdas[6], beta_total, keff)."""
    out = {}
    for r in read_csv(name):
        out[tuple(r[k] for k in key)] = {
            "beta_total": num(r["beta_total"]),
            "beta_total_relerr": num(r["beta_total_relerr"]),
            "betas": np.array([num(r[f"beta_{i}"]) for i in range(1, 7)]),
            "lambdas": np.array([num(r[f"lambda_{i}_per_s"]) for i in range(1, 7)]),
            "keff": num(r["keff"]),
        }
    return out


def axial_profiles(name="axial_profiles.csv", key=("campaign", "case_id")):
    """(campaign, case_id) -> dict of numpy arrays z_mid, dz, x, dx, phi, relerr."""
    rows = defaultdict(list)
    for r in read_csv(name):
        rows[tuple(r[k] for k in key)].append(r)
    out = {}
    for key, bins in rows.items():
        bins.sort(key=lambda b: int(b["bin"]))
        z0 = np.array([num(b["z_min_cm"]) for b in bins])
        z1 = np.array([num(b["z_max_cm"]) for b in bins])
        zm = np.array([num(b["z_mid_cm"]) for b in bins])
        out[key] = {"z_mid": zm, "dz": z1 - z0, "x": (zm - Z_BOTTOM_CM) / H_CM, "dx": (z1 - z0) / H_CM,
                    "phi": np.array([num(b["phi"]) for b in bins]),
                    "relerr": np.array([num(b["relerr"]) for b in bins])}
    return out


def rz_maps():
    """case_id -> dict(power_fraction[nr, nz], z_mid[nz], x[nz], dx[nz])."""
    rows = defaultdict(list)
    for r in read_csv("rz_power_maps.csv"):
        rows[r["case_id"]].append(r)
    out = {}
    for cid, cells in rows.items():
        nr = max(int(c["r_index"]) for c in cells)
        nz = max(int(c["z_index"]) for c in cells)
        pf = np.zeros((nr, nz))
        zmid = np.zeros(nz)
        for c in cells:
            pf[int(c["r_index"]) - 1, int(c["z_index"]) - 1] = num(c["power_fraction"])
            zmid[int(c["z_index"]) - 1] = num(c["z_mid_cm"])
        dx = np.full(nz, 1.0 / nz)
        out[cid] = {"power_fraction": pf, "z_mid": zmid, "x": (zmid - Z_BOTTOM_CM) / H_CM, "dx": dx}
    return out


def annuli(rz):
    """Annular axial profiles (unit mean) and power fractions from an r-z map."""
    pf = rz["power_fraction"]
    total = pf.sum()
    out = []
    for row in pf:
        s = row.sum()
        if s > 0:
            out.append((s / total, (rz["x"], rz["dx"], row / (s * rz["dx"]))))
    return out


def collapsed_profile(rz):
    """Radially collapsed axial profile of an r-z map, in the axial-profile format."""
    col = rz["power_fraction"].sum(axis=0)
    phi = col / (col.sum() * rz["dx"])
    return {"z_mid": rz["z_mid"], "dz": rz["dx"] * H_CM, "x": rz["x"], "dx": rz["dx"], "phi": phi}


def seed_replicates():
    """Extra seeds of R1-07: (cases, profiles, delayed), keyed by (replicate, case_id)."""
    key = ("replicate", "case_id")
    cases = {tuple(r[k] for k in key): r for r in read_csv("seed_replicate_cases.csv")}
    return (cases, axial_profiles("seed_replicate_axial_profiles.csv", key),
            delayed_data("seed_replicate_delayed_neutron_data.csv", key))


def importance_weights():
    """R1-09: case_id -> weights of the 20 equal active-core layers, bottom (inlet) to top."""
    rows = defaultdict(list)
    for r in read_csv("importance_weights.csv"):
        rows[r["case_id"]].append(r)
    return {cid: np.array([num(r["weight"]) for r in sorted(v, key=lambda r: int(r["layer"]))])
            for cid, v in rows.items()}


def published_metrics():
    return {(r["campaign"], r["case_id"]): r for r in read_csv("case_metrics_published.csv")}
