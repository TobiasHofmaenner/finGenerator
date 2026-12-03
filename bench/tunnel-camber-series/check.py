"""The lattice beside the measured camber series of [Dov05] (the tunnel campaign of [BW04]).

    uv run python bench/tunnel-camber-series/check.py

Per fin: lift at each measured angle, then drag at the MEASURED lift (never at equal angle),
for the lattice with the mirror the library gives a board (0.85, which is also what puts
the lift slope on the tunnel's) and with a perfect one. The fins of 6 and 8 % of camber
are outside the section table (5 %) and are run at its edge: their rows say how the
readings of a fin driven the other way round behave, not what the model has for that fin.
Readings of the lower side: "table" (`lattice.held_below`), "sections"
(`lattice.suction_lost_below`, what `fingen.sethydro` solves on) and "blade"
(`lattice.let_go_below` from the knee criterion's mark).
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice, sections
from fingen.params import FoilFamily

HERE = Path(__file__).parent
RE_ROOT, ROOT_MM = 0.6e6, 102.0
ANGLES = np.arange(-12.0, 20.01, 0.5)


def rows_of(path: Path) -> list[dict]:
    lines = [ln for ln in path.read_text().splitlines() if not ln.startswith("#")]
    return list(csv.DictReader(lines))


def blade_of() -> lattice.Blade:
    p = rows_of(HERE / "planform.csv")
    z = np.linspace(0.0, float(p[-1]["z_mm"]), 481)
    sta = [float(r["z_mm"]) for r in p]
    return lattice.blade_from_planform(
        "w", z, np.interp(z, sta, [float(r["x_le_mm"]) for r in p]),
        np.interp(z, sta, [float(r["chord_mm"]) for r in p]),
        nz=bladehydro.NZ, nx=bladehydro.NX)


def readings(blade, family: FoilFamily, tc: float, camber: float, mirror: float) -> dict:
    """{reading: (lift, drag) over ANGLES}, and the angle at which "blade" lets go."""
    table = [sections.polar(family, tc, RE_ROOT * c * 1e3 / ROOT_MM, camber, "v1")
             for c in blade.chord]
    nose = {"w": lattice.nose_limits_of(table, blade.sweep_le, 0.4, "v1")}

    def solve(pol, a):
        return lattice.solve_viscous([blade], {"w": pol}, 6.0, float(a),
                                     mirror_strength=mirror, nose=nose).loads["w"]

    held = lattice.held_below(table)
    pols = {"table": held}
    mark = None
    if family is FoilFamily.CAMBERED:
        pols["sections"] = lattice.suction_lost_below(table)
        found = lattice.hold_at_mark(
            solve(held, 0.0).cl_local, solve(held, -4.0).cl_local, 0.0, 4.0,
            np.array([p.cl_limit_lower for p in table]), bladehydro.KNEE_FRACTION)
        if found is not None:
            mark = -found[0]
            pols["blade"] = lattice.let_go_below(table, found[1])
    out = {}
    for name, pol in pols.items():
        loads = [solve(pol, a) for a in ANGLES]
        out[name] = (np.array([x.cl for x in loads]), np.array([x.cd for x in loads]))
    return out, mark


def main() -> None:
    blade = blade_of()
    measured = rows_of(HERE / "polars-re06.csv")
    cmax = sections.camber_range("v1")[1]
    print(f"planform {blade.area * 1e6:.0f} mm², aspect ratio 2 s²/A "
          f"{2 * 0.12**2 / blade.area:.2f}, Reynolds number {RE_ROOT:.1e} on the base\n")
    for fin in dict.fromkeys(r["fin"] for r in measured):
        rows = [r for r in measured if r["fin"] == fin]
        flat = rows[0]["camber_pct"] == "flat inside"
        camber = 0.0 if flat else float(rows[0]["camber_pct"]) / 100.0
        tc = float(rows[0]["tc_pct"]) / 100.0
        family = FoilFamily.FLAT_INSIDE if flat else FoilFamily.CAMBERED
        note = (f" (model at the table's edge, {100 * cmax:.0f} %)"
                if camber > cmax + 1e-9 else "")
        print(f"### SHI {fin}: {rows[0]['camber_pct']}{'' if flat else ' % camber'}, "
              f"t/c {tc:.3f}{note}\n")
        for mirror in (bladehydro.BOARD_MIRROR_STRENGTH, 1.0):
            res, mark = readings(blade, family, tc, min(camber, cmax), mirror)
            names = list(res)
            says = "" if mark is None else f'; "blade" lets go at {mark:+.1f}°'
            print(f"mirror {mirror:g}{says}\n")
            print("| angle ° | measured lift, drag | " + " | ".join(
                f"{n}: lift at the angle, drag at the measured lift" for n in names) + " |")
            print("|---|---|" + "---|" * len(names))
            for r in rows:
                a, cl, cd = float(r["alpha_deg"]), float(r["cl"]), float(r["cd"])
                cells = []
                for n in names:
                    lift, drag = res[n]
                    mono = np.maximum.accumulate(lift)
                    at = (f"{np.interp(cl, mono, drag):.4f}"
                          if mono[0] <= cl <= mono[-1] else "not reached")
                    cells.append(f"{np.interp(a, ANGLES, lift):+.3f}, {at}")
                print(f"| {a:+.0f} | {cl:+.3f}, {cd:.4f} | " + " | ".join(cells) + " |")
            print()


if __name__ == "__main__":
    main()
