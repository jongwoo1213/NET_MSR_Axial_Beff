"""Recompute every case-level quantity of the manuscript from the CSV data."""

from __future__ import annotations

from . import data, kernel, metrics

PCM = 1.0e5
FOURIER_K = {"temperature_gradient": 100, "drum_asymmetry_rz": 60}  # 200 elsewhere


def _axial(case, profiles, dd):
    key = (case["campaign"], case["case_id"])
    ref_key = (case["reference_campaign"], case["reference_case_id"])
    p, pr = profiles[key], profiles[ref_key]
    own, ref = dd[key], dd[ref_key]
    k = FOURIER_K.get(case["campaign"], 200)

    def bf(prof, d, method="direct"):
        return kernel.beta_flow(prof["x"], prof["dx"], prof["phi"], d["betas"], d["lambdas"], method=method, k_max=k)

    return {
        "centroid_shift_cm": metrics.centroid_shift_cm(p, pr),
        "distortion_L2_percent": metrics.distortion_l2_percent(p, pr),
        "upper_minus_lower_shift_percentage_points": metrics.upper_lower_shift_pp(p, pr),
        "beta_flow_direct_pcm": PCM * bf(p, own),
        "beta_flow_fourier_pcm": PCM * bf(p, own, "fourier"),
        "shape_beff_loss_pcm": -PCM * (bf(p, ref) - bf(pr, ref)),
        "shape_beta_change_fourier_pcm": PCM * (bf(p, ref, "fourier") - bf(pr, ref, "fourier")),
        "total_flow_beta_change_pcm": PCM * (bf(p, own) - bf(pr, ref)),
    }


def _rz(case, maps, dd):
    key = (case["campaign"], case["case_id"])
    ref_key = (case["reference_campaign"], case["reference_case_id"])
    m, mr = maps[case["case_id"]], maps[case["reference_case_id"]]
    own, ref = dd[key], dd[ref_key]
    k = FOURIER_K["drum_asymmetry_rz"]

    def bf(mp, d, method="direct"):
        return kernel.beta_flow_annular(data.annuli(mp), d["betas"], d["lambdas"], method=method, k_max=k)

    p, pr = data.collapsed_profile(m), data.collapsed_profile(mr)
    return {
        "centroid_shift_cm": metrics.rz_centroid_cm(m) - metrics.rz_centroid_cm(mr),
        "distortion_L2_percent": metrics.rz_distortion_l2_percent(m, mr),
        "upper_minus_lower_shift_percentage_points": metrics.upper_lower_shift_pp(p, pr),
        "beta_flow_direct_pcm": PCM * bf(m, own),
        "beta_flow_fourier_pcm": PCM * bf(m, own, "fourier"),
        "shape_beff_loss_pcm": -PCM * (bf(m, ref) - bf(mr, ref)),
        "shape_beta_change_fourier_pcm": PCM * (bf(m, ref, "fourier") - bf(mr, ref, "fourier")),
        "total_flow_beta_change_pcm": PCM * (bf(m, own) - bf(mr, ref)),
    }


def compute_all():
    cases = data.case_matrix()
    dd = data.delayed_data()
    profiles = data.axial_profiles()
    maps = data.rz_maps()
    rows = []
    for key, case in cases.items():
        r = _rz(case, maps, dd) if case["campaign"] == "drum_asymmetry_rz" else _axial(case, profiles, dd)
        static = PCM * dd[key]["beta_total"]
        r.update({
            "campaign": case["campaign"], "case_id": case["case_id"], "family": case["family"],
            "reference_case_id": case["reference_case_id"], "in_regression_set": int(case["in_regression_set"]),
            "zone_count": case["zone_count"],
            "keff": dd[key]["keff"], "static_beta_eff_pcm": static,
            "static_beta_sigma_pcm": static * dd[key]["beta_total_relerr"],
            "circulation_loss_pcm": static - r["beta_flow_direct_pcm"],
        })
        rows.append(r)
    return rows
