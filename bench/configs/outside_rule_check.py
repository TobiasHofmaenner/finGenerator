"""The simulated thruster sets at equal side force, under each reading of the fin on the
outside of the turn.

    uv run python bench/configs/outside_rule_check.py

Per set: the level-5 set simulation, then the lattice set with that fin read
  on the table        the section table as it stands (`lattice.held_below`),
  blade               letting go as a whole at the knee criterion's mark and holding its
                      lift, as the simulated fins have it (`lattice.let_go_below`),
  sections, 0.70      strip by strip as measured sections, the measured share at every
                      camber,
  sections            the same with the share running to the table's limit at no camber
                      (`lattice.suction_lost_below`, what `fingen.sethydro` solves on),
  sections + sweep    the same with the sweep term (`lattice.sweep_suction_lost`), which is
                      `fingen.sethydro` since 2026-12-03.
Leeway and fins' drag at the working force (155 N) and at a hard turn's (250 N), 7.5 m/s,
perfect mirror as the simulation's wall has it. The simulation recipe loses the nose's
suction early on measured wings (bench/js37-wing), so its drag is an upper reading.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice, sethydro
from fingen.hydro import RHO_SEAWATER

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import set_check  # noqa: E402

SPEED = 7.5
FORCES = (155.0, 250.0)
LEEWAY = np.arange(0.0, 14.01, 0.5)


def main() -> None:
    print("| set | reading | " + " | ".join(f"{f:.0f} N: leeway °, drag N" for f in FORCES) + " |")
    print("|---|---|" + "---|" * len(FORCES))
    for plan_name, res_name in (("plan.json", "results.json"),
                                ("plan-round5.json", "results-round5.json"),
                                ("plan-round7.json", "results-round7.json"),
                                ("plan-round8.json", "results-round8.json"),
                                ("plan-round9.json", "results-round9.json"),
                                ("plan-round11.json", "results-round11.json")):
        pp = HERE / "set-sim" / plan_name
        plan = json.loads(pp.read_text())
        res = json.loads((pp.parent / res_name).read_text())["cases"]
        for case in plan["cases"]:
            if case["name"] not in res:           # planned, not run yet
                continue
            sp = set_check.set_of(plan, case, pp.parent)
            blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
            tab = {b.name: lattice.strip_sections(sethydro.fin_of(sp, b.name), b, SPEED, "v1")
                   for b in blades}
            readings = {
                "on the table": {n: lattice.held_below(ps) for n, ps in tab.items()},
                "blade": sethydro.solved_polars(blades, tab, SPEED, mirror_strength=1.0,
                                                rule="blade")[0],
                "sections, 0.70": {n: lattice.suction_lost_below(
                    ps, share=lattice.LOWER_SUCTION_SHARE) for n, ps in tab.items()},
                "sections": sethydro.solved_polars(blades, tab, SPEED, mirror_strength=1.0,
                                                   rule="sections")[0],
            }
            readings["sections + sweep"] = readings["sections"]
            nose = {b.name: lattice.nose_limits_of(
                tab[b.name], b.sweep_le, sethydro.fin_of(sp, b.name).foil.camber_position, "v1")
                for b in blades}
            qa = {b.name: 0.5 * RHO_SEAWATER * SPEED**2 * b.area for b in blades}
            rows = sorted(res[case["name"]]["rows"], key=lambda r: r["angle"])
            ang = [r["angle"] for r in rows]
            force = [sum(r["coeffs"][n]["cl"] * qa[n] for n in qa) for r in rows]
            drag = [sum(r["coeffs"][n]["cd"] * qa[n] for n in qa) for r in rows]
            if ang[0] > 0:   # no row going straight: the first two rows' line back to it
                d0 = drag[0] - (drag[1] - drag[0]) * ang[0] / (ang[1] - ang[0])
                ang, force, drag = [0.0, *ang], [0.0, *force], [d0, *drag]
            cells = " | ".join(f"{np.interp(f, force, ang):.1f}, {np.interp(f, force, drag):.1f}"
                               for f in FORCES)
            print(f"| {case['name']} | simulation, level 5 | {cells} |")
            for name, pol in readings.items():
                fm, dm = [], []
                for x in LEEWAY:
                    loads = lattice.solve_viscous(
                        blades, pol, SPEED, float(x), mirror_strength=1.0,
                        nose=nose if name.endswith("sweep") else None).loads
                    fm.append(sum(loads[k].cl * qa[k] for k in qa))
                    dm.append(sum(loads[k].cd * qa[k] for k in qa))
                fm = np.maximum.accumulate(np.array(fm))
                cells = " | ".join(
                    f"{np.interp(f, fm, LEEWAY):.1f}, {np.interp(f, fm, dm):.1f}"
                    if fm[-1] >= f else "not reached" for f in FORCES)
                print(f"| | {name} | {cells} |")


if __name__ == "__main__":
    main()
