"""A side fin alone, driven the other way round: the simulation beside the lattice on the
section table as it is, on the blade reading of the outside-fin rule
(`lattice.let_go_below`) and as measured sections are read (`lattice.suction_lost_below`,
what the set model solves on).

    uv run python bench/configs/outside-fin/polar_check.py [--plan plan.json] [results.json ...]

The plan names the fin (default plan-L6.json, the first set-searched side fin). Without
results it prints the lattice at the plan's angles: the forecast to write down before a
run. Lift and drag on the fin's area; perfect mirror, the simulation's wall.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from fingen import bladehydro, lattice, sethydro
from fingen.optimize import fin_from_dict

HERE = Path(__file__).parent


def main() -> None:
    args = sys.argv[1:]
    plan_path = HERE / "plan-L6.json"
    if args[:1] == ["--plan"]:
        plan_path, args = Path(args[1]), args[2:]
    files = [Path(a) for a in args]
    if not files and plan_path == HERE / "plan-L6.json":
        files = [HERE / "results-L6.json"]
    plan = json.loads(plan_path.read_text())
    d = json.loads((plan_path.parent / plan["fin"]).read_text())
    fin = fin_from_dict(d.get("fin", d))
    speed = float(plan["speed"])
    blade = lattice.blade_from_fin("blade", fin, nz=bladehydro.NZ, nx=bladehydro.NX)
    table = lattice.strip_sections(fin, blade, speed, "v1")
    # the blade lets go where its most loaded strip is at the mark, read on its own line
    a, b = -3.5, -5.5
    la, lb = (lattice.solve_viscous([blade], {"blade": table}, speed, x,
                                    mirror_strength=1.0).loads["blade"].cl_local for x in (a, b))
    # hold_at_mark wants its two points in rising order of what is turned: turn the sign
    at, hold = lattice.hold_at_mark(la, lb, -a, -b, sethydro.lower_limits(table),
                                    bladehydro.KNEE_FRACTION)
    print(f"the blade reading has the blade let go at {-at:.2f} deg, its strips holding "
          f"{hold.min():.2f} to {hold.max():.2f}\n")
    rule = lattice.let_go_below(table, hold)
    sect = lattice.suction_lost_below(table)
    sims = {}
    for f in files:
        v = next(iter(json.loads(f.read_text())["variants"].values()))
        sims[f.stem] = {r["alpha"]: (r["cl"], r["cd"]) for r in v["rows"]}
    angles = sorted({a for s in sims.values() for a in s}
                    or {a for v in plan["variants"] for a in v["angles"]}, reverse=True)
    print("| angle ° | " + " | ".join(f"{n}: lift, drag" for n in sims)
          + " | lattice on the table | blade reading | as measured sections |")
    print("|---|" + "---|" * (len(sims) + 3))
    for a in angles:
        cells = [f"{s[a][0]:+.3f}, {s[a][1]:.4f}" if a in s else "" for s in sims.values()]
        for pol in (table, rule, sect):
            L = lattice.solve_viscous([blade], {"blade": pol}, speed, a,
                                      mirror_strength=1.0).loads["blade"]
            cells.append(f"{L.cl:+.3f}, {L.cd:.4f}")
        print(f"| {a:g} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
