"""The measured wings of [JS37] the other way round: the tunnel's lowest test angle beside the
simulation recipe and the lattice on the section table, on the blade reading of the
outside-fin rule (`lattice.let_go_below`) and as measured sections are read
(`lattice.suction_lost_below`, what the set model solves on).

    uv run python bench/js37-wing/neg_check.py [results-neg-4409-L6.json ...]

Per wing: lift on the blade's own area (chord x semi-span) and profile drag, the wing's drag
less 1.049 CL^2 / (6 pi) as the report reduces it. The simulation's rows are filed on the
sizing outline's area and are put on the blade's here. The lattice is the half wing on a
perfect mirror at the test's Reynolds number (8.48 m/s on 80 mm).
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice, sections, sethydro
from fingen.hydro import NU_SEAWATER
from fingen.params import FoilFamily

HERE = Path(__file__).parent
CHORD, SPAN, SPEED = 80.0, 240.0, 8.48
WINGS = {"4409": (0.09, 0.04), "4412": (0.12, 0.04), "2412": (0.12, 0.02), "4415": (0.15, 0.04)}


def profile(cl: float, cd: float) -> float:
    return cd - 1.049 * cl * cl / (6.0 * math.pi)


def lattice_wing(tc: float, camber: float):
    z = np.linspace(0.0, SPAN, 241)
    blade = lattice.blade_from_planform("blade", z, np.zeros_like(z), np.full_like(z, CHORD),
                                        nz=bladehydro.NZ, nx=bladehydro.NX)
    pol = sections.polar(FoilFamily.CAMBERED, tc, SPEED * CHORD * 1e-3 / NU_SEAWATER, camber, "v1")
    table = [pol] * len(blade.z_mid)
    a, b = pol.alpha0_deg - 1.0, pol.alpha0_deg - 2.0
    la, lb = (lattice.solve_viscous([blade], {"blade": table}, SPEED, x,
                                    mirror_strength=1.0).loads["blade"].cl_local for x in (a, b))
    found = lattice.hold_at_mark(la, lb, -a, -b, sethydro.lower_limits(table),
                                 bladehydro.KNEE_FRACTION)
    rule = lattice.let_go_below(table, found[1]) if found else table
    readings = (table, rule, lattice.suction_lost_below(table))
    return blade, pol, readings, (-found[0] if found else None)


def main() -> None:
    measured: dict[str, list[dict]] = {}
    with (HERE / "js37-negative-drag.csv").open() as f:
        for row in csv.DictReader(line for line in f if not line.startswith("#")):
            measured.setdefault(row["section"], []).append(row)
    sims: dict[str, dict[float, tuple[float, float]]] = {}
    for path in map(Path, sys.argv[1:]):
        d = json.loads(path.read_text())
        scale = 1.0
        for name, v in d["variants"].items():
            wing = next(w for w in WINGS if w in name)
            scale = v["area_mm2"] / (CHORD * SPAN)
            sims.setdefault(wing, {}).update(
                {r["alpha"]: (r["cl"] * scale, r["cd"] * scale) for r in v["rows"]})
    for wing, (tc, camber) in WINGS.items():
        blade, pol, readings, mark = lattice_wing(tc, camber)
        m = min(measured[wing], key=lambda r: abs(float(r["re_test"]) - 646000.0))
        print(f"\n### NACA {wing}\n")
        print(f"measured at a test Reynolds number of {int(m['re_test']):,} and -8 deg (free air "
              f"{-8 + 0.38 * float(m['cl']):.1f} deg): lift {float(m['cl']):+.2f}, profile drag "
              f"{float(m['cd0']):.4f}" + (f" ({float(m['cd0_zero_lift']):.4f} by zero lift)"
                                         if m["cd0_zero_lift"] else ""))
        print(f"section on the table: zero lift at {pol.alpha0_deg:+.2f} deg, lower end of the "
              f"attached range {pol.attached_deg[0]:+.2f} deg, limit {pol.cl_limit_lower:+.3f}; "
              + (f"the blade reading lets the wing go at {mark:+.2f} deg"
                 if mark is not None else "no mark")
              + f"; suction share {lattice.lower_suction_share(camber):.2f}")
        print("\n| angle ° | simulation: lift, profile drag | lattice on the table | "
              "blade reading | as measured sections |")
        print("|---|---|---|---|---|")
        sim = sims.get(wing, {})
        for a in sorted(set(sim) | {-4.0, -6.1, -8.1, -10.0, -12.0}, reverse=True):
            cells = [f"{sim[a][0]:+.3f}, {profile(*sim[a]):.4f}" if a in sim else ""]
            for p in readings:
                L = lattice.solve_viscous([blade], {"blade": p}, SPEED, a,
                                          mirror_strength=1.0).loads["blade"]
                cells.append(f"{L.cl:+.3f}, {profile(L.cl, L.cd):.4f}")
            print(f"| {a:g} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
