"""Simulated fins beside the lattice the right way round, by sweep: how much of the suction at
the leading edge the simulation has lost at each row.

    uv run python bench/configs/swept-fin/sweep_drag.py

The gen-3 side with its outline sweep set to 5 and to 40 deg (`bench/knee/one-degree`, level 8,
8.5 m/s) and the set-searched thruster side swept 60 deg (`results-L6.json`, level 6, 7.5 m/s).
The lattice's drag is read as a constant plus k CL^2 through its own first rows; "suction lost"
puts a row's drag between that (0) and the same constant plus CL tan(incidence), the resultant
square to the chord (1). Perfect mirror, the simulation's wall.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from fingen import bladehydro, lattice
from fingen.optimize import fin_from_dict
from fingen.outline import metrics

HERE = Path(__file__).parent
KNEE = HERE.parents[1] / "knee" / "one-degree"
CASES = (
    ("outline sweep 5°", KNEE / "fin-gen3-sweep05.json",
     KNEE / "results-exact-L8y-gen3-sweep05.json", 8.5),
    ("outline sweep 40°", KNEE / "fin-gen3-sweep40.json",
     KNEE / "results-exact-L8y-gen3-sweep40.json", 8.5),
    ("outline sweep 60°, set-searched", HERE.parent / "fins" / "set6-thruster-swept-side.json",
     HERE / "results-L6.json", 7.5),
)


def main() -> None:
    for name, fin_file, res_file, speed in CASES:
        d = json.loads(fin_file.read_text())
        fin = fin_from_dict(d.get("fin", d))
        v = next(iter(json.loads(res_file.read_text())["variants"].values()))
        blade = lattice.blade_from_fin("b", fin, nz=bladehydro.NZ, nx=bladehydro.NX)
        pol = lattice.strip_sections(fin, blade, speed, "v1")
        rows = sorted((r["alpha"], r["cl"], r["cd"]) for r in v["rows"] if r["alpha"] > 0)
        lat = {a: lattice.solve_viscous([blade], {"b": pol}, speed, a,
                                        mirror_strength=1.0).loads["b"] for a, _, _ in rows}
        a_lo, a_hi = rows[0][0], rows[min(2, len(rows) - 1)][0]
        k = (lat[a_hi].cd - lat[a_lo].cd) / (lat[a_hi].cl ** 2 - lat[a_lo].cl ** 2)
        cd0 = lat[a_lo].cd - k * lat[a_lo].cl ** 2
        m, f = metrics(fin.outline), fin.foil
        print(f"\n### {name}: {m.area:,.0f} mm², aspect ratio {m.aspect_ratio:.2f}, camber "
              f"{100 * f.camber_ratio:.1f} %, t/c {f.thickness_ratio:.3f}\n")
        print("| angle ° | simulation: lift, drag | lattice | drag over the lattice's | "
              "suction lost |")
        print("|---|---|---|---|---|")
        for a, cl, cd in rows:
            full, zero = k * cl * cl, cl * math.tan(math.radians(a))
            lost = (cd - cd0 - full) / (zero - full)
            print(f"| {a:g} | {cl:+.3f}, {cd:.4f} | {lat[a].cl:+.3f}, {lat[a].cd:.4f} | "
                  f"{cd / lat[a].cd - 1:+.0%} | {lost:+.0%} |")


if __name__ == "__main__":
    main()
