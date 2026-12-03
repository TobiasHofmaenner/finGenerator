"""The knee criterion beside the measured camber series of [Dov05].

    uv run python bench/tunnel-camber-series/knee_check.py

Per fin: the lift at which the lattice's most loaded strip is at KNEE_FRACTION of what its
section carries attached (the knee the set model credits a fin up to), and at the whole of
it, beside the measured maximum lift (read by eye off Figures 9 and 17 to 20, 0.02). Board
mirror, a Reynolds number of 0.6 million on the base.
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

# fin: (family, t/c, camber the model runs, measured maximum lift and its angle)
FINS = {
    "006, flat inside": (FoilFamily.FLAT_INSIDE, 0.090, 0.0, 1.14, 22),
    "007, 2 %": (FoilFamily.CAMBERED, 0.090, 0.02, 0.99, 24),
    "008, 4 %": (FoilFamily.CAMBERED, 0.098, 0.04, 1.11, 22),
    "012, 6 % (the model at the table's 5 %)": (FoilFamily.CAMBERED, 0.082, 0.05, 1.19, 23),
}


def main() -> None:
    blade = check.blade_of()
    print("| fin | knee by the criterion: angle °, lift | most loaded strip at its limit: "
          "angle °, lift | measured maximum lift (at °) | criterion's lift / measured |")
    print("|---|---|---|---|---|")
    a, b = 2.0, 6.0
    for name, (family, tc, camber, cl_max, at) in FINS.items():
        table = [sections.polar(family, tc, check.RE_ROOT * c * 1e3 / check.ROOT_MM, camber,
                                "v1") for c in blade.chord]
        lo, hi = (lattice.solve_viscous(
            [blade], {"w": lattice.held_below(table)}, 6.0, x,
            mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH).loads["w"] for x in (a, b))
        rate = (hi.cl_local - lo.cl_local) / (b - a)
        limit = np.array([p.cl_limit for p in table])
        cells = []
        for share in (bladehydro.KNEE_FRACTION, 1.0):
            angle = float((a + (share * limit - lo.cl_local) / rate).min())
            cells.append((angle, lo.cl + (hi.cl - lo.cl) * (angle - a) / (b - a)))
        print(f"| SHI {name} | {cells[0][0]:.1f}, {cells[0][1]:.2f} | {cells[1][0]:.1f}, "
              f"{cells[1][1]:.2f} | {cl_max:.2f} ({at}) | {cells[0][1] / cl_max:.2f} |")


if __name__ == "__main__":
    main()
