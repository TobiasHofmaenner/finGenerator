"""The beam of `fingen.flex` against a 3-D finite-element model under a blade's own load.

`fingen.aeroelastic` turns the lattice's strips by the incidence change `fingen.flex` gives
under the lattice's strip loads and the sections' moments. The beam's twist had a sign check
and factors fitted on pure-couple and tip-load cases; this puts the SAME distributed load on a
CalculiX model of the blade and reads deflection and section rotation slab by slab.

Load per spanwise slab: the strip lift (N) acting at the quarter chord plus the section's
moment about it, as nodal y-forces F_i = L/n + k (x_i - xbar) on all the slab's nodes, with k
set so that their moment is the slab's. Statically equivalent slab by slab; the local stress
means nothing. Isotropic material (the card's modulus, `flex.POISSON`), root plane clamped,
no tabs. The beam is given exactly these loads (one way, no iteration), so the comparison is
of the structure alone.

Signs: lift toward +y (the curved face); a rotation phi about +z (x toward y) moves the
trailing edge toward +y, which is LESS incidence, so the incidence change is -phi.

Usage: uv run python scripts/flex_load_check.py <fin.json> <speed> <alpha_deg> <material> <workdir>
       FLEX_CL=1.8 (element size, mm) to refine.
"""

from __future__ import annotations

import dataclasses
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import torsion_anchor as ta  # noqa: E402

from fingen import aeroelastic, bladehydro, flex  # noqa: E402
from fingen.export import to_step  # noqa: E402
from fingen.femviz import parse_frd, read_inp  # noqa: E402
from fingen.hydro import RHO_SEAWATER  # noqa: E402
from fingen.loft import fin_solid  # noqa: E402
from fingen.materials import get_card  # noqa: E402
from fingen.optimize import fin_from_dict  # noqa: E402
from fingen.params import TabParams, TabSystem  # noqa: E402

N_LOAD_SLABS = 36
N_READ = 14
TIP_CUT = 0.975     # the mesher's surfaces cross in the last millimetres of a thin tip


def mesh_blade(fin, workdir: Path) -> Path:
    """`torsion_anchor.mesh_fin` with the outermost 2.5 % of the depth cut off: the two
    faces of a thin cambered tip come closer than a facet's sag there and the surface
    mesh fails. That part carries no load to speak of."""
    step = to_step(fin_solid(fin), workdir / "fin.step")
    z_cut = TIP_CUT * fin.outline.depth
    (workdir / "fin.geo").write_text(f"""\
SetFactory("OpenCASCADE");
Merge "{step.name}";
Box(1000) = {{-500, -200, -200, 1500, 400, {200 + z_cut}}};
BooleanIntersection{{ Volume{{1}}; Delete; }}{{ Volume{{1000}}; Delete; }}
Mesh.CharacteristicLengthMax = {ta.CL_MAX};
Mesh.CharacteristicLengthMin = {ta.CL_MIN};
Mesh.CharacteristicLengthFromCurvature = 1;
Mesh.MinimumCirclePoints = 12;
Mesh.ElementOrder = 2;
Mesh.Optimize = 1;
Mesh.SecondOrderLinear = 1;
""")
    inp = workdir / "fin-gmsh.inp"
    ta._run([ta.GMSH, "-3", "-order", "2", "-format", "inp", "-o", str(inp), "fin.geo"],
            workdir, "gmsh")
    return inp


def slab_loads(ids: np.ndarray, xyz: np.ndarray, z_strip: np.ndarray, w: np.ndarray,
               m0: np.ndarray) -> tuple[dict[int, float], float]:
    """Nodal y-forces statically equivalent, slab by slab, to a strip lift `w` (N per metre
    of span, at the quarter chord) and a couple `m0` (N·m per metre, nose-up positive),
    both given at `z_strip` (mm). Returns ({node: Fy}, total lift applied)."""
    z_tip = float(xyz[:, 2].max())
    edges = np.linspace(ta.BASE_Z_MM, z_tip + 1e-6, N_LOAD_SLABS + 1)
    loads: dict[int, float] = {}
    total, carry_l, carry_m = 0.0, 0.0, 0.0
    for lo, hi in zip(edges[:-1][::-1], edges[1:][::-1], strict=True):   # tip first
        zz = np.linspace(lo, hi, 9)
        lift = float(np.trapezoid(np.interp(zz, z_strip, w), zz)) * 1e-3 + carry_l       # N
        mom = float(np.trapezoid(np.interp(zz, z_strip, m0), zz)) + carry_m               # N·mm
        m = (xyz[:, 2] >= lo) & (xyz[:, 2] < hi)
        x = xyz[m, 0]
        if m.sum() < 12 or float(np.ptp(x)) < 4.0:
            carry_l, carry_m = lift, mom          # too little of a slab: hand it inboard
            continue
        carry_l = carry_m = 0.0
        x_c4 = x.min() + 0.25 * float(np.ptp(x))
        dx = x - x.mean()
        k = (lift * (x_c4 - x.mean()) - mom) / float(np.sum(dx**2))
        for n, f in zip(ids[m], lift / m.sum() + k * dx, strict=True):
            loads[int(n)] = loads.get(int(n), 0.0) + float(f)
        total += lift
    return loads, total


def read_slabs(coords: np.ndarray, disp: np.ndarray) -> np.ndarray:
    """Rows (z mm, mean lateral deflection mm, incidence change deg) per read slab."""
    z_tip = float(coords[:, 2].max())
    edges = np.linspace(0.04 * z_tip, 0.97 * z_tip, N_READ + 1)
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        m = (coords[:, 2] >= lo) & (coords[:, 2] < hi)
        if m.sum() < 12:
            continue
        x, y = coords[m, 0], coords[m, 1]
        xt, yt = x - x.mean(), y - y.mean()
        uxt, uyt = disp[m, 0] - disp[m, 0].mean(), disp[m, 1] - disp[m, 1].mean()
        phi = float(np.sum(xt * uyt - yt * uxt) / np.sum(xt**2 + yt**2))
        rows.append((0.5 * (lo + hi), float(disp[m, 1].mean()), -float(np.degrees(phi))))
    return np.array(rows)


def strip_loads(fin, speed: float, alpha: float, material: str):
    """(coupled point, strip stations mm, lift N/m, section couple N·m/m) of a blade."""
    p = aeroelastic.flexed_point(fin, speed, alpha, material=material)
    blade, polars = bladehydro._context(fin, round(speed * 1e3), "v1")
    q = 0.5 * RHO_SEAWATER * speed**2
    w = p.loads.cl_local * q * blade.chord
    cm = np.array([pp.cm_at(a) for pp, a in
                   zip(polars["blade"], p.loads.alpha_eff_deg, strict=True)])
    return p, blade.z_mid * 1e3, w, cm * q * blade.chord**2


def solve_fem(workdir: Path, model, base_ids: list[int], loads: dict[int, float]):
    """One CalculiX run in `workdir` (mesh already read as `model`); the .frd parsed."""
    workdir.mkdir(parents=True, exist_ok=True)
    job = ta.write_deck(workdir, model, base_ids, sorted(loads.items()))
    ta._run([ta.CCX, "-i", job.stem], workdir, "ccx")
    return parse_frd(workdir / "job.frd")


def main() -> None:
    fin_path, speed, alpha, material, root = sys.argv[1:6]
    speed, alpha = float(speed), float(alpha)
    raw = json.loads(Path(fin_path).read_text())
    fin = dataclasses.replace(fin_from_dict(raw.get("fin", raw)),
                              tabs=TabParams(system=TabSystem.NONE))
    ta.CL_MAX = float(os.environ.get("FLEX_CL", "2.4"))
    ta.E_MPA = get_card(material).e_mpa
    workdir = Path(root)
    workdir.mkdir(parents=True, exist_ok=True)

    p, z_strip, w, m0 = strip_loads(fin, speed, alpha, material)
    beam = flex.flex_inputs(fin, material).solve(
        p.force_n, speed, load_abs=lambda z: np.interp(z, z_strip, w),
        couple=lambda z: np.interp(z, z_strip, m0), **aeroelastic.BEAM)

    t0 = time.time()
    model = read_inp(mesh_blade(fin, workdir))
    ids = np.array(sorted(model.nodes))
    xyz = np.array([model.nodes[n] for n in ids])
    base_ids = sorted(int(n) for n, c in zip(ids, xyz, strict=True) if c[2] < ta.BASE_Z_MM)
    loads, total = slab_loads(ids, xyz, z_strip, w, m0)
    frd = solve_fem(workdir, model, base_ids, loads)
    z_tip = float(frd.coords[:, 2].max())
    print(f"{Path(fin_path).stem}, {material} (E {ta.E_MPA:.0f} MPa), {speed} m/s at "
          f"{alpha:.2f} deg: {p.force_n:.1f} N from the lattice, {total:.1f} N on "
          f"{len(loads)} nodes; {len(model.elements):,} elements of {ta.CL_MAX} mm, "
          f"{time.time() - t0:.0f} s")
    print("   z/depth   deflection mm: FEM  beam     incidence change deg: FEM   beam")
    rows = []
    for zc, defl, dalpha in read_slabs(frd.coords, frd.displacement):
        row = (zc / z_tip, defl, float(np.interp(zc, beam.z_mm, beam.deflection_mm)),
               dalpha, float(np.interp(zc, beam.z_mm, beam.twist_deg)))
        rows.append(row)
        print(f"    {row[0]:.2f}            {row[1]:7.3f} {row[2]:7.3f}"
              f"                         {row[3]:+7.3f} {row[4]:+7.3f}")
    (workdir / "check.json").write_text(json.dumps(
        {"fin": Path(fin_path).name, "material": material, "speed": speed, "alpha_deg": alpha,
         "force_n": p.force_n, "element_mm": ta.CL_MAX, "elements": len(model.elements),
         "rows": [dict(zip(("z_over_depth", "defl_fem_mm", "defl_beam_mm", "dalpha_fem_deg",
                            "dalpha_beam_deg"), r, strict=True)) for r in rows]}, indent=1))


if __name__ == "__main__":
    main()
