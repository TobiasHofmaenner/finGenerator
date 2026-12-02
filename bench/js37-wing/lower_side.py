"""Where a cambered section driven from its curved side loses its nose suction: three tunnels
beside the section table and the outside-fin rule's mark.

    uv run python bench/js37-wing/lower_side.py

Every measured point with a drag is put at its LIFT (the angle scales of the three tunnels are
not comparable): [JS37]'s wings at their lowest test angle (profile drag, the wing's lift),
[ON85]'s spanning blades (wake-survey drag, balance lift) and [Hof96]'s 4415 (wake drag, lift
from surface pressures). Beside each: the section table's drag at that lift on its attached
branch, the share of the table's limit the other way round the point is at, and whether it is
past the mark (`bladehydro.KNEE_FRACTION` of that limit). "lost" is a measured drag of more than
twice the table's attached one.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from fingen import bladehydro, sections
from fingen.params import FoilFamily

HERE = Path(__file__).parent
SECTIONS = {"4409": (0.09, 0.04), "4412": (0.12, 0.04), "4415": (0.15, 0.04), "4418": (0.18, 0.04),
            "2412": (0.12, 0.02)}


def rows(path: Path, **fixed):
    with path.open() as f:
        for r in csv.DictReader(line for line in f if not line.startswith("#")):
            yield {**r, **fixed}


def main() -> None:
    pts = []
    for r in rows(HERE / "js37-negative-drag.csv", src="[JS37] wing"):
        if 300000 <= float(r["re_test"]) <= 1300000:
            pts.append((r["section"], float(r["re_test"]), float(r["cl"]), float(r["cd0"]), r["src"]))
    for r in rows(HERE / "on85-negative-side.csv", src="[ON85] blade"):
        if r["cl"] and r["cd_wake"]:
            pts.append((r["section"], float(r["re"]), float(r["cl"]), float(r["cd_wake"]), r["src"]))
    for line in (HERE.parent / "ref-osu-naca4415-re0.75M.dat").read_text().splitlines():
        t = line.split()
        if len(t) == 3 and t[0].lstrip("-").replace(".", "").isdigit() and float(t[0]) < -5 and float(t[2]) > 0:
            pts.append(("4415", 750000.0, float(t[1]), float(t[2]), "[Hof96] section"))
    print("| section | source | Reynolds number | lift | drag measured | table, attached | share of the "
          "table's limit | past the mark | measured |")
    print("|---|---|---|---|---|---|---|---|---|")
    for sec, re, cl, cd, src in sorted(pts, key=lambda p: (p[0], -p[2], p[1])):
        tc, camber = SECTIONS[sec]
        pol = sections.polar(FoilFamily.CAMBERED, tc, re, camber, "v1")
        lo = pol.attached_deg[0]
        branch = np.linspace(lo, pol.alpha0_deg, 129)
        mono = np.maximum.accumulate(pol.cl_at(branch))
        share = cl / pol.cl_limit_lower
        if cl >= mono[0]:
            cd_att = f"{float(pol.cd_at(float(np.interp(cl, mono, branch)))):.4f}"
            lost = "lost" if cd > 2.0 * float(cd_att) else "kept"
        else:
            cd_att, lost = "beyond its limit", "lost" if cd > 0.03 else "kept"
        print(f"| {sec} | {src} | {re / 1e6:.2f} M | {cl:+.2f} | {cd:.4f} | {cd_att} | {share:.2f} | "
              f"{'yes' if share > bladehydro.KNEE_FRACTION else 'no'} | {lost} |")


if __name__ == "__main__":
    main()
