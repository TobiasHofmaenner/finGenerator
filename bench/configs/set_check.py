"""The lattice set beside a thruster set simulation, fin by fin, for every case of a plan of
finGenerator-cfd `scripts/mount_sensitivity.py`.

    uv run python bench/configs/set_check.py <plan.json> [results.json]

Without results it prints what the lattice has for the plan's cases and angles: the forecast
to write down before the run. The lattice is solved as `fingen.sethydro` solves it (section
table v1, a fin driven the other way round let go at its mark) but on a perfect mirror, the
simulation's wall. Forces in N per fin on its own area; "left" is the fin on the outside of
the turn. The last column of a set's line is the outside fin's part of the set's drag.
"""

from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

from fingen import bladehydro, lattice, sethydro
from fingen.hydro import RHO_SEAWATER
from fingen.optimize import fin_from_dict
from fingen.params import FinConfig, FinSetParams

SLOTS = ("right", "left", "center")
PLACEMENT = ("toe", "cant", "side_x", "side_y")


def _patch(d: dict, patch: dict) -> dict:
    out = copy.deepcopy(d)
    for k, v in patch.items():
        out[k] = _patch(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def set_of(plan: dict, case: dict, root: Path) -> FinSetParams:
    def blade(slot: str):
        d = json.loads((root / case.get(slot, plan[slot])).read_text())
        return fin_from_dict(_patch(d.get("fin", d), case.get(f"{slot}_patch", {})))
    return FinSetParams(config=FinConfig.THRUSTER, side=blade("side"), center=blade("center"),
                        **{k: float(case.get(k, plan[k])) for k in PLACEMENT})


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    plan_path = Path(sys.argv[1])
    plan = json.loads(plan_path.read_text())
    sim = json.loads(Path(sys.argv[2]).read_text())["cases"] if len(sys.argv) > 2 else {}
    speed = float(plan["speed"])
    for case in plan["cases"]:
        sp = set_of(plan, case, plan_path.parent)
        blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
        pol, _ = sethydro.solved_polars(
            blades, {b.name: lattice.strip_sections(sethydro.fin_of(sp, b.name), b, speed, "v1")
                     for b in blades}, speed, mirror_strength=1.0)
        qa = {b.name: 0.5 * RHO_SEAWATER * speed**2 * b.area for b in blades}
        rows = {r["angle"]: r["coeffs"] for r in sim.get(case["name"], {}).get("rows", [])}
        print(f"\n### {case['name']}\n")
        print("| leeway ° | fin | side force N: lattice / simulation | "
              "drag N: lattice / simulation |")
        print("|---|---|---|---|")
        for lee in sorted(float(a) for a in plan["angles"]):
            lat = lattice.solve_viscous(blades, pol, speed, lee, mirror_strength=1.0).loads
            c = rows.get(lee)
            tot = [0.0, 0.0, 0.0, 0.0]
            for n in SLOTS:
                lf, ld = lat[n].cl * qa[n], lat[n].cd * qa[n]
                sf, sd = (c[n]["cl"] * qa[n], c[n]["cd"] * qa[n]) if c else (None, None)
                tot[0] += lf
                tot[1] += ld
                if c:
                    tot[2] += sf
                    tot[3] += sd
                print(f"| {lee:g} | {n} | {lf:+.1f} / " + (f"{sf:+.1f}" if c else "")
                      + f" | {ld:.1f} / " + (f"{sd:.1f}" if c else "") + " |")
            out = f"{lat['left'].cd * qa['left'] / tot[1]:.2f}"
            if c:
                out += f" / {c['left']['cd'] * qa['left'] / tot[3]:.2f}"
            print(f"| {lee:g} | **set** | {tot[0]:+.1f} / " + (f"{tot[2]:+.1f}" if c else "")
                  + f" | {tot[1]:.1f} / " + (f"{tot[3]:.1f}" if c else "")
                  + f"; the outside fin's part {out} |")


if __name__ == "__main__":
    main()
