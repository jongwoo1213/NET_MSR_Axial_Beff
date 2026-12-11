"""Write the case-specific Serpent cards of the axially segmented external-drum campaigns.

Each case differs from the reference input only in (i) the axial segment planes,
(ii) the rotation of the B4C pad surface of every active drum in every segment, and
(iii) the random seed. This script emits those cards from data/case_matrix.csv.
The drum pad geometry itself (centre, radii and base angles of each pad surface) is
part of the withheld reference input and appears here as placeholders
<X_d> <Y_d> <R1_d> <R2_d> <A1_d> <A2_d>; the pad span is applied symmetrically about
the base-angle centre and every segment's pad angles are reduced by its rotation.
Surface numbers are illustrative.

Usage: python serpent/generate_case_cards.py <case_id> [<case_id> ...]
"""

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Z_BOTTOM, Z_TOP = -63.49, 63.49
ACTIVE_DRUMS = [d for d in range(1, 19) if d not in (1, 10)]  # 16 of 18 positions carry absorber
ZONE_SURFACE_BASE, PAD_SURFACE_BASE = 270000, 330000


def cards(case):
    n = int(case["zone_count"])
    angles = [float(case[f"Z{i}_rotation_deg"]) for i in range(1, n + 1)]
    span = case["pad_span_deg"] or "<base span>"
    dz = (Z_TOP - Z_BOTTOM) / n
    out = [f"% case {case['case_id']}: {n} axial segments, pad span {span} deg; 0 deg = all out, 180 deg = full in",
           f"set seed {case['seed']}"]
    out += [f"surf  {ZONE_SURFACE_BASE + k}  pz  {Z_BOTTOM + k * dz:.6f}" for k in range(1, n)]
    for d in ACTIVE_DRUMS:
        for k, a in enumerate(angles, start=1):
            out.append(f"surf  {PAD_SURFACE_BASE + 100 * d + k}  pad  <X_{d}> <Y_{d}> <R1_{d}> <R2_{d}>  "
                       f"<A1_{d}>-{a:g}  <A2_{d}>-{a:g}   % drum {d}, segment {k}, rotation {a:g} deg")
    return "\n".join(out)


def main(ids):
    with (ROOT / "data" / "case_matrix.csv").open() as fh:
        cases = {r["case_id"]: r for r in csv.DictReader(fh) if r["zone_count"]}
    for cid in ids or ["B2_span120_10zone_bottom_bank_N06_A180"]:
        print(cards(cases[cid]), end="\n\n")


if __name__ == "__main__":
    main(sys.argv[1:])
