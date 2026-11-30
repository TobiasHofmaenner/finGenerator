"""The strip criterion on every stored polar of a symmetric blade: on the table's own section
limits (`bladehydro.knee` until 2026-11-30) and with a section's limit counted as no less
than `bladehydro.THIN_SECTION_LIMIT` (since).

    uv run python bench/configs/symmetric_limit.py

The blades and polars are those of `scripts/knee_survey.py` (wall-function RANS: rows up to
the knee are evidence, a thin nose on mesh levels 5 and 6 a lower reading). Perfect mirror,
as the simulations' wall.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import knee_survey  # noqa: E402


def knee(fin, speed: float, floor: float) -> tuple[float, float]:
    """(criterion angle, lowest section limit of the blade's strips in the table)."""
    blade = lattice.blade_from_fin("blade", fin, nz=bladehydro.NZ, nx=bladehydro.NX)
    pol = lattice.strip_sections(fin, blade, speed, "v1")
    lo, hi = (lattice.solve_viscous([blade], {"blade": pol}, speed, a,
                                    mirror_strength=1.0).loads["blade"] for a in (2.0, 6.0))
    table = np.array([p.cl_limit for p in pol])
    rate = (hi.cl_local - lo.cl_local) / 4.0
    mark = bladehydro.KNEE_FRACTION * np.maximum(table, floor)
    reach = np.where(rate > 1e-6, 2.0 + (mark - lo.cl_local) / np.maximum(rate, 1e-6), np.inf)
    return float(reach.min()), float(table.min())


def main() -> None:
    print("| blade | lowest section limit in the table | polar: 2 % below its line ° | "
          "5 % below ° | criterion on the table's own limits ° | with the limit at "
          f"{bladehydro.THIN_SECTION_LIMIT:g} ° |")
    print("|---|---|---|---|---|---|")
    for name, fin, speed, (a, cl) in knee_survey.cases():
        if fin.foil.family.value != "symmetric":
            continue
        b2, _ = knee_survey.polar_knee(a, cl, 0.02)
        b5, _ = knee_survey.polar_knee(a, cl, 0.05)
        k0, low = knee(fin, speed, 0.0)
        k1, _ = knee(fin, speed, bladehydro.THIN_SECTION_LIMIT)
        print(f"| {name} | {low:.2f} | {b2} | {b5} | {k0:.1f} | {k1:.1f} |")


if __name__ == "__main__":
    main()
