"""The lattice set beside the one thruster set simulation on file, fin by fin.

    uv run python bench/configs/thruster_set_check.py

The simulation: the shipped gen-2 side fins with the ridden gen-1 centre at the default
placement on a flat wall, 8.5 m/s, leeway 0/5/10/20 deg, mesh level 2 (`bench/mount/`,
2026-11-13; a coarse mesh, read for the split between the fins, not for absolute drag).
The lattice: the same set on section table v1 with a perfect mirror (the wall), the outside
fin let go at its mark (`lattice.let_go_below`), as `fingen.sethydro` solves it.
Forces in N per fin; the last column is the outside fin's part of the set's drag.
"""

from __future__ import annotations

import json
from pathlib import Path

from set_reading import load_set

from fingen import bladehydro, lattice, sethydro
from fingen.hydro import RHO_SEAWATER

HERE = Path(__file__).parent
SPEED = 8.5


def main() -> None:
    sim = json.loads((HERE / "../mount/results.json").read_text())["cases"]["baseline"]["rows"]
    sp = load_set(HERE / "thruster-gen2.json")
    blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
    pol, _ = sethydro.solved_polars(
        blades, {b.name: lattice.strip_sections(sethydro.fin_of(sp, b.name), b, SPEED, "v1")
                 for b in blades}, SPEED, mirror_strength=1.0)
    qa = {b.name: 0.5 * RHO_SEAWATER * SPEED**2 * b.area for b in blades}
    print("| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |")
    print("|---|---|---|---|")
    for row in sim:
        lee = row["angle"]
        if lee > 10.5:
            continue          # past every fin's knee: neither is a referee there
        lat = lattice.solve_viscous(blades, pol, SPEED, lee, mirror_strength=1.0).loads
        tot = {"lf": 0.0, "sf": 0.0, "ld": 0.0, "sd": 0.0}
        for n in ("right", "left", "center"):
            c = row["coeffs"][n]
            lf, sf, ld, sd = lat[n].cl * qa[n], c["cl"] * qa[n], lat[n].cd * qa[n], c["cd"] * qa[n]
            for key, v in zip(tot, (lf, sf, ld, sd), strict=True):
                tot[key] += v
            print(f"| {lee:g} | {n} | {lf:+.1f} / {sf:+.1f} | {ld:.1f} / {sd:.1f} |")
        out_l = lat["left"].cd * qa["left"] / tot["ld"]
        out_s = row["coeffs"]["left"]["cd"] * qa["left"] / tot["sd"]
        print(f"| {lee:g} | **set** | {tot['lf']:+.1f} / {tot['sf']:+.1f} | {tot['ld']:.1f} / "
              f"{tot['sd']:.1f}; the outside fin's part {out_l:.2f} / {out_s:.2f} |")


if __name__ == "__main__":
    main()
