"""Recompute the 148 case-level metrics and compare them with the published values.

Output: results/case_metrics.csv
"""

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from beff_shape import data, pipeline  # noqa: E402

COLUMNS = ["campaign", "case_id", "family", "reference_case_id", "in_regression_set",
           "centroid_shift_cm", "distortion_L2_percent", "upper_minus_lower_shift_percentage_points",
           "keff", "static_beta_eff_pcm", "static_beta_sigma_pcm", "beta_flow_direct_pcm",
           "beta_flow_fourier_pcm", "circulation_loss_pcm", "shape_beff_loss_pcm",
           "shape_beta_change_fourier_pcm", "total_flow_beta_change_pcm"]
CHECK = COLUMNS[5:8] + COLUMNS[9:]


def main():
    rows = pipeline.compute_all()
    data.RESULTS.mkdir(exist_ok=True)
    with (data.RESULTS / "case_metrics.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.10g}" if isinstance(v, float) else v) for k, v in r.items()})
    published = data.published_metrics()
    print(f"{len(rows)} cases recomputed -> results/case_metrics.csv")
    print("maximum |recomputed - published| per quantity:")
    worst = 0.0
    for col in CHECK:
        diffs = [abs(r[col] - data.num(published[(r["campaign"], r["case_id"])][col])) for r in rows
                 if not (r["campaign"] == "drum_asymmetry_rz" and col.startswith("upper"))]
        print(f"  {col:45s} {max(diffs):.3e}")
        worst = max(worst, max(diffs))
    status = "OK" if worst < 1e-6 else "CHECK"
    print(f"{status}: largest difference {worst:.3e}")
    return 0 if status == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
