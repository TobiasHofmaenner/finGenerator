"""A set-simulation round in newtons: every row fin by fin, the outside fin against the line
through its first two rows, and leeway and drag at equal side force.

    uv run python bench/configs/set-sim/round_read.py PLAN.json RESULTS.json

Rows: the set's side force and drag, then centre / inside / outside fin (the outside fin is
"left" at positive leeway). Coefficients are turned into newtons with each blade's own area,
as `outside_rule_check.py` does. A row at the iteration cap is one sample of a swing: read
`hist_set.py` beside it.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice
from fingen.hydro import RHO_SEAWATER

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import set_check  # noqa: E402

FORCES = (155.0, 250.0, 300.0)


def main() -> None:
    pp = Path(sys.argv[1])
    plan = json.loads(pp.read_text())
    res = json.loads(Path(sys.argv[2]).read_text())["cases"]
    speed = plan["speed"]
    for case in plan["cases"]:
        if case["name"] not in res:
            continue
        sp = set_check.set_of(plan, case, HERE)
        blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
        qa = {b.name: 0.5 * RHO_SEAWATER * speed**2 * b.area for b in blades}
        ang, force, drag, out = [], [], [], []
        for r in sorted(res[case["name"]]["rows"], key=lambda r: r["angle"]):
            c = r["coeffs"]
            f = {n: c[n]["cl"] * qa[n] for n in qa}
            d = {n: c[n]["cd"] * qa[n] for n in qa}
            ang.append(r["angle"])
            force.append(sum(f.values()))
            drag.append(sum(d.values()))
            out.append(f["left"])
            print(f"{case['name']} {r['angle']:4.1f} deg: {force[-1]:5.0f} N for {drag[-1]:5.1f} N "
                  f"(force centre/inside/outside {f['center']:.0f} / {f['right']:.0f} / "
                  f"{f['left']:.0f}; drag {d['center']:.1f} / {d['right']:.1f} / {d['left']:.1f}; "
                  f"outside fin {c['left']['cl']:.3f} / {c['left']['cd']:.4f}), "
                  f"it {c['total']['iterations']:.0f}")
        if len(ang) >= 3:
            k = np.polyfit(ang[:2], out[:2], 1)
            print("   outside fin against its line through the first two rows: "
                  + ", ".join(f"{a:g} deg {o / np.polyval(k, a):.2f}"
                              for a, o in zip(ang[2:], out[2:], strict=True)))
        if ang[0] > 0 and len(ang) > 1:      # no row going straight: the line back to it
            d0 = drag[0] - (drag[1] - drag[0]) * ang[0] / (ang[1] - ang[0])
            ang, force, drag = [0.0, *ang], [0.0, *force], [d0, *drag]
        for target in FORCES:
            if force[-1] >= target:
                print(f"   at {target:.0f} N: {np.interp(target, force, ang):.1f} deg, "
                      f"{np.interp(target, force, drag):.1f} N")


if __name__ == "__main__":
    main()
