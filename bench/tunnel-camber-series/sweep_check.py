"""The sweep term beside the measured sweep series of [Dov05] (three flat-inside fins, sheared).

    uv run python bench/tunnel-camber-series/sweep_check.py

Drag at equal lift, each fin beside the lattice with and without the sweep term
(`lattice.sweep_suction_lost`), then the more and the less swept fin less the middle one
(SHI 006, the fin of [BW04]): what sweep costs, measured and modelled. Board mirror, a
Reynolds number of 0.4 million on the base. The tips above 100 mm are SHI 006's, sheared
with each leading edge.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice, sections
from fingen.params import FoilFamily

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("camber_check", HERE / "check.py")
check = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check)

LE = {"022": (0.0, 4.5, 10.8, 19.4, 31.0, 47.2), "006": (0.0, 10.3, 22.4, 36.8, 54.1, 76.2),
      "021": (0.0, 17.7, 37.4, 59.2, 84.0, 113.5)}
RE_ROOT, ROOT_MM = 0.4e6, 102.0
ANGLES = np.arange(-4.0, 24.01, 0.5)
AT = (0.6, 0.7, 0.8, 0.9, 1.0, 1.05)


def blade_of(name: str) -> lattice.Blade:
    p = check.rows_of(HERE / "planform.csv")
    z0 = np.array([float(r["z_mm"]) for r in p])
    le6 = np.array([float(r["x_le_mm"]) for r in p])
    chord = np.array([float(r["chord_mm"]) for r in p])
    le = np.array(LE[name])
    shear = (le[5] - le[4]) / 20.0 - (le6[5] - le6[4]) / 20.0
    le_all = np.concatenate([le, le[5] + (le6[6:] - le6[5]) + (z0[6:] - 100.0) * shear])
    z = np.linspace(0.0, z0[-1], 481)
    return lattice.blade_from_planform("w", z, np.interp(z, z0, le_all),
                                       np.interp(z, z0, chord),
                                       nz=bladehydro.NZ, nx=bladehydro.NX)


def polar(blade, term: bool) -> tuple[np.ndarray, np.ndarray]:
    table = [sections.polar(FoilFamily.FLAT_INSIDE, 0.09, RE_ROOT * c * 1e3 / ROOT_MM, 0.0,
                            "v1") for c in blade.chord]
    nose = {"w": lattice.nose_limits_of(table, blade.sweep_le, 0.4, "v1")} if term else None
    loads = [lattice.solve_viscous([blade], {"w": lattice.held_below(table)}, 4.0, float(a),
                                   mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH,
                                   nose=nose).loads["w"] for a in ANGLES]
    return (np.maximum.accumulate([x.cl for x in loads]), np.array([x.cd for x in loads]))


def main() -> None:
    rows = check.rows_of(HERE / "sweep-series.csv")
    meas = {n: ([float(r["cl"]) for r in rows if r["fin"] == n],
                [float(r["cd"]) for r in rows if r["fin"] == n]) for n in LE}
    model = {}
    print("| fin | leading edge, base to 100 mm | lift: measured drag / lattice with the term "
          "/ without |")
    print("|---|---|---|")
    for name in LE:
        blade = blade_of(name)
        model[name] = {t: polar(blade, t) for t in (True, False)}
        sweep = np.degrees(blade.sweep_le)
        cells = "; ".join(
            f"{c:.2f}: {d:.3f} / {np.interp(c, *model[name][True]):.3f} / "
            f"{np.interp(c, *model[name][False]):.3f}" for c, d in zip(*meas[name], strict=True))
        print(f"| SHI {name} | {sweep[0]:.0f}° to {sweep[5]:.0f}° | {cells} |")
    for other in ("021", "022"):
        print(f"\nSHI {other} less SHI 006 at equal lift: measured / with the term / without\n")
        print("| lift | " + " | ".join(f"{c:g}" for c in AT) + " |")
        print("|---|" + "---|" * len(AT))
        line = []
        for c in AT:
            m = np.interp(c, *meas[other]) - np.interp(c, *meas["006"])
            t, n = (np.interp(c, *model[other][k]) - np.interp(c, *model["006"][k])
                    for k in (True, False))
            line.append(f"{m:+.3f} / {t:+.3f} / {n:+.3f}")
        print("| drag | " + " | ".join(line) + " |")


if __name__ == "__main__":
    main()
