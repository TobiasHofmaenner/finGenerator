"""Rigid against flexed: the knee and the lift line of a blade in equilibrium with its load.

    uv run python bench/flex-coupled/coupled_knee.py <fin.json> <speed m/s> [material ...]

`fingen.aeroelastic`: the lattice's strip loads and the sections' moments drive the beam
(`fingen.flex`), the beam's incidence change turns the strips, to agreement. The beam's
twist has a sign check only; these are its readings, not measurements.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from fingen import aeroelastic, bladehydro
from fingen.optimize import fin_from_dict


def main() -> None:
    raw = json.loads(Path(sys.argv[1]).read_text())
    fin = fin_from_dict(raw.get("fin", raw))
    speed = float(sys.argv[2])
    qa = bladehydro._q_area(fin, speed)
    a, cl = bladehydro.knee(fin, speed, "v1")
    lo, _ = bladehydro.point(fin, speed, 2.0, "v1")
    hi, _ = bladehydro.point(fin, speed, 6.0, "v1")
    print(f"{Path(sys.argv[1]).stem} at {speed} m/s")
    print(f"  rigid            knee {a:5.2f} deg, {cl * qa:5.0f} N   "
          f"line {(hi.cl - lo.cl) / 4 * qa:5.1f} N/deg")
    for material in sys.argv[3:] or ["ppa-cf", "pet-cf"]:
        t0 = time.perf_counter()
        af, clf = aeroelastic.knee(fin, speed, material=material)
        dt = time.perf_counter() - t0
        p2 = aeroelastic.flexed_point(fin, speed, 2.0, material=material)
        p6 = aeroelastic.flexed_point(fin, speed, 6.0, material=material)
        pk = aeroelastic.flexed_point(fin, speed, af, material=material)
        tw = " ".join(f"{x:+.2f}" for x in pk.twist_deg)
        print(f"  flexed, {material:7s}  knee {af:5.2f} deg, {clf * qa:5.0f} N   "
              f"line {(p6.force_n - p2.force_n) / 4:5.1f} N/deg   ({dt:.2f} s, "
              f"{p2.iterations}+{p6.iterations} passes, converged {p2.converged and p6.converged})")
        print(f"     at the knee: {pk.force_n:.0f} N, tip {pk.report.tip_deflection_mm:.1f} mm, "
              f"twist per strip root to tip, deg: {tw}")


if __name__ == "__main__":
    main()
