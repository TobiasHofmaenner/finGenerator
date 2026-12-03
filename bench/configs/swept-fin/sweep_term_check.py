"""The sweep term (`lattice.sweep_suction_lost`) beside what it was fitted to and what it was not.

    uv run python bench/configs/swept-fin/sweep_term_check.py

Fitted (one exponent): the measured wings of [LG46], swept 0, 30, 45 and 60 deg, section NACA
23012 square to the leading edge. Here the lattice of each wing carries the measured lift and
the term's drag is printed beside the measured rise of the drag over the polar with all its
suction (the lattice's far-wake drag; `suction_measured.py`). The unswept wing's row is its
section's own rise, which the term leaves to the table.
Not fitted: [KB51]'s wing at a Mach number of 0.08; the two tapered wings of [PS47]
(`ps47-wings.csv`: NACA 23012 cut along the flow as a fin's sections are, aspect ratios 2.1 and
3, leading edges swept 59 and 41 deg), both ways round, solved as the fin model solves a fin;
and the three simulated fins, each at the simulation's lift (`sweep_drag.py`): the
simulation's drag over the lattice's without the term, and the term's.

The wings' sections square to the leading edge are the table's cambered family at 12 % with
the 23012's no-peak lift (0.30), and its symmetric 10 % section for [KB51]; the strips are
solved on that section (a swept wing's lift goes on past the limit of the thin section cut along
the flow), and what the term takes off as the section's own loss is that section's. Reynolds
numbers above the table's are read at its edge.
"""

from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import numpy as np

from fingen import bladehydro, lattice, sections
from fingen.optimize import fin_from_dict
from fingen.params import FoilFamily

HERE = Path(__file__).parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


measured = _load("suction_measured")
sweep_drag = _load("sweep_drag")
NU_AIR, IN = 1.46e-5, 0.0254
V_LG46 = 55.7          # m/s: 39.7 lb/ft2 in air at sea level


def wing_case(semi_in: float, chord_in: float, taper: float, sweep: float, family: FoilFamily,
              tc_square: float, cl_i_square: float, reynolds: float):
    """Lattice (as the fin model builds it), the strips' own sections and their nose limits
    for a wing whose section square to the leading edge is given."""
    c = math.cos(math.radians(sweep))
    z = np.linspace(0.0, semi_in, 451)
    blade = lattice.blade_from_planform(
        "w", z, z * math.tan(math.radians(sweep)), chord_in * (1.0 - (1.0 - taper) * z / semi_in),
        nz=bladehydro.NZ, nx=bladehydro.NX)
    camber = cl_i_square / lattice._ideal_per_camber(400)
    re = [reynolds * ch / blade.chord.mean() for ch in blade.chord]
    along = [sections.polar(family, tc_square * c, r, camber * c, "v1") for r in re]
    # the strips are solved on the section square to the edge: a swept wing's lift goes on
    # past the limit of the thin section cut along the flow, which the strip model would stop at
    square = [sections.polar(family, tc_square, r, camber, "v1") for r in re]
    return blade, square, lattice.nose_limits_of(along, blade.sweep_le, 0.4, "v1")


def term_at(blade, pol, nose, cl: float) -> float:
    """The term's drag coefficient with the wing's lattice carrying the lift `cl`."""
    def solve(a):
        return lattice.solve_viscous([blade], {"w": pol}, 10.0, a, mirror_strength=1.0,
                                     nose={"w": nose}).loads["w"]

    lo, hi = solve(0.0), solve(4.0)
    slope = (hi.cl - lo.cl) / 4.0
    a = (cl - lo.cl) / slope
    for _ in range(8):
        a += (cl - solve(a).cl) / slope
    return solve(a).cd_sweep


def main() -> None:
    print("## Measured wings: the drag's rise over the polar with all its suction, measured / "
          "the term (x 0.001)\n")
    data: dict[tuple, list] = {}
    for r in measured.rows(HERE / "lg46-wings.csv"):
        key = (float(r["sweep_deg"]), float(r["aspect_ratio"]), float(r["span_in"]),
               float(r["chord_in"]))
        data.setdefault(key, []).append((float(r["alpha_deg"]), float(r["cl"]), float(r["cd"])))
    errs = []
    for (sweep, ar, span, chord), pts in data.items():
        _, k = measured.slope_and_k(measured.wing(span / 2.0, chord, 1.0, sweep))
        _, cl, cd = (np.array(v) for v in zip(*pts, strict=True))
        rise = cd - cd.min() - k * cl * cl
        blade, pol, nose = wing_case(span / 2.0, chord, 1.0, sweep, FoilFamily.CAMBERED, 0.12,
                                     0.30, V_LG46 * chord * IN / NU_AIR)
        cells = []
        for ci, ri in zip(cl, rise, strict=True):
            if ci < 0.3:
                continue
            t = term_at(blade, pol, nose, ci)
            cells.append(f"{ci:.2f}: {1e3 * ri:.0f} / {1e3 * t:.0f}")
            if sweep > 0.0 and not (sweep == 45.0 and ci > 1.03):     # the fit's rows
                errs.append(t - ri)
        print(f"[LG46] swept {sweep:g}°, aspect ratio {ar:g}:  " + "  ".join(cells))
    print(f"rms over the swept wings' rows (the 45° wing's last, stalling, left out): "
          f"{1e3 * float(np.sqrt(np.mean(np.square(errs)))):.1f}")
    slope, k = measured.slope_and_k(measured.wing(112.5, 100.0, 0.5, 48.5))
    pts = [(float(r["cl"]), float(r["cd"]))
           for r in measured.rows(HERE / "kb51-drag-polar-m008.csv")]
    base = np.mean([c - k * lift * lift for lift, c in pts if 0.15 < lift < 0.35])
    blade, pol, nose = wing_case(112.5, 100.0, 0.5, 48.5, FoilFamily.SYMMETRIC, 0.10, 0.0, 4.0e6)
    print("[KB51] swept 48.5°, aspect ratio 3, Mach number 0.08:  " + "  ".join(
        f"{lift:.2f}: {1e3 * (c - base - k * lift * lift):.0f} / "
        f"{1e3 * term_at(blade, pol, nose, lift):.0f}" for lift, c in pts if lift > 0.3))

    print("\n## Wings of [PS47]: the same (the tapered ones, sections cut along the flow, both "
          "ways round)\n")
    ps = measured.rows(HERE / "ps47-wings.csv")
    for model in sorted({r["model"] for r in ps}):
        mine = [r for r in ps if r["model"] == model]
        ar, taper, le = (float(mine[0][k]) for k in ("aspect_ratio", "taper", "sweep_le_deg"))
        semi, root = 100.0 * ar / 2.0, 200.0 / (1.0 + taper)             # mean chord 100
        _, k = measured.slope_and_k(measured.wing(semi, root, taper, le))
        cl, cd = (np.array([float(r[key]) for r in mine]) for key in ("cl", "cd"))
        rise = cd - cd.min() - k * cl * cl
        if taper == 1.0:        # models 3 and 4: NACA 0015 square to the edge, as [LG46]'s are cut
            blade, pol, nose = wing_case(semi, root, 1.0, le, FoilFamily.SYMMETRIC, 0.15, 0.0,
                                         0.9e6)
            print(f"model {model}, swept {le:g}°, aspect ratio {ar:g}, untapered, NACA 0015 "
                  "square to the edge:  " + "  ".join(
                      f"{ci:+.2f}: {1e3 * ri:.0f} / {1e3 * term_at(blade, pol, nose, ci):.0f}"
                      for ci, ri in zip(cl, rise, strict=True) if ci > 0.14))
            continue
        z = np.linspace(0.0, semi, 451)
        blade = lattice.blade_from_planform(
            "w", z, z * math.tan(math.radians(le)), root * (1.0 - (1.0 - taper) * z / semi),
            nz=bladehydro.NZ, nx=bladehydro.NX)
        camber = 0.30 / lattice._ideal_per_camber(400)
        table = [sections.polar(FoilFamily.CAMBERED, 0.12, 0.9e6 * c / blade.chord.mean(), camber,
                                "v1") for c in blade.chord]
        nose = lattice.nose_limits_of(table, blade.sweep_le, 0.4, "v1")
        pol = lattice.suction_lost_below(table)
        print(f"model {model}, leading edge {le:g}°, aspect ratio {ar:g}, taper {taper:g}:  "
              + "  ".join(f"{ci:+.2f}: {1e3 * ri:.0f} / {1e3 * term_at(blade, pol, nose, ci):.0f}"
                          for ci, ri in zip(cl, rise, strict=True) if abs(ci) > 0.14))

    print("\n## Simulated fins, at the simulation's lift: drag over the lattice's without the "
          "term\n")
    for name, fin_file, res_file, speed in sweep_drag.CASES:
        d = json.loads(fin_file.read_text())
        fin = fin_from_dict(d.get("fin", d))
        v = next(iter(json.loads(res_file.read_text())["variants"].values()))
        blade = lattice.blade_from_fin("b", fin, nz=bladehydro.NZ, nx=bladehydro.NX)
        pol = lattice.strip_sections(fin, blade, speed, "v1")
        both = lattice.suction_lost_below(pol)
        nose = lattice.nose_limits(fin, blade, speed, "v1")
        print(f"### {name}\n")
        print("| angle ° | lift | simulation | the term |")
        print("|---|---|---|---|")
        for row in sorted(v["rows"], key=lambda r: r["alpha"]):
            a_eq, plain = sweep_drag.at_lift(blade, pol, speed, row["cl"], row["alpha"])
            used = both if row["alpha"] < 0 else pol
            L = lattice.solve_viscous([blade], {"b": used}, speed, a_eq, mirror_strength=1.0,
                                      nose={"b": nose}).loads["b"]
            print(f"| {row['alpha']:g} | {row['cl']:+.3f} | {row['cd'] / plain.cd - 1:+.0%} | "
                  f"{L.cd / plain.cd - 1:+.0%} |")
        print()


if __name__ == "__main__":
    main()
