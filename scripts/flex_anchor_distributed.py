"""Anchor the beam of `fingen.flex` on loads spread along the span, blade by blade.

The beam's two 3-D compliance factors were fitted on a uniform-pressure demo read at the
tip (bending) and on pure tip couples (torsion). `flex_load_check.py` showed the beam a
third too soft in bending under a lattice's load, and 1.8 times too large in twist on a
thin cambered blade. This runs two finite-element cases per blade on one mesh:

  A  the lattice's strip lift at 6 deg and 8.5 m/s, acting at the quarter chord;
  B  a couple alone, spread as q c(z)^2 times -0.1 (a section moment), no lift;

and reads, against the RAW beam (both factors 1):

  k_bend   FEM deflection over the beam's, case A;
  k_tors   FEM incidence change over the beam's torsion, case B;
  k_rake   what the beam's rake term (-slope x sin of the elastic axis's sweep) has to be
           multiplied by so that case A's incidence change comes out, torsion taken at
           k_tors. The beam assumes k_rake = k_bend.

Least squares over the slabs between 30 % and 95 % of the depth. Isotropic material, root
plane clamped, no tabs, the last 2.5 % of the depth cut off.

Usage: uv run python scripts/flex_anchor_distributed.py <workdir> [name ...]
       FLEX_CL=1.8 (element size, mm)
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
import flex_load_check as fc  # noqa: E402
import torsion_anchor as ta  # noqa: E402

from fingen import flex  # noqa: E402
from fingen.femviz import read_inp  # noqa: E402
from fingen.hydro import RHO_SEAWATER  # noqa: E402
from fingen.materials import get_card  # noqa: E402
from fingen.optimize import fin_from_dict  # noqa: E402
from fingen.params import (  # noqa: E402
    FinParams,
    FoilFamily,
    FoilParams,
    OutlineParams,
    TabParams,
    TabSystem,
)

REPO = Path(__file__).resolve().parent.parent
SPEED, ALPHA, MATERIAL = 8.5, 6.0, "ppa-cf"
CM_B = -0.1


def _json(rel: str) -> FinParams:
    raw = json.loads((REPO / rel).read_text())
    return fin_from_dict(raw.get("fin", raw))


def _made(depth: float, base: float, family: FoilFamily, tc: float = 0.09,
          camber: float = 0.0) -> FinParams:
    return FinParams(outline=OutlineParams(depth=depth, base=base),
                     foil=FoilParams(family=family, thickness_ratio=tc, camber_ratio=camber))


BLADES = {
    "gen2-side": lambda: _json("bench/foil-family/fins/side-shipped-gen2.json"),
    "gen3-side": lambda: _json("bench/design-points/cfd/fin-sliders.json"),
    "gen3-tip035": lambda: _json("bench/knee/one-degree/fin-gen3-tip035.json"),
    "gen3-sweep05": lambda: _json("bench/knee/one-degree/fin-gen3-sweep05.json"),
    "gen3-sweep40": lambda: _json("bench/knee/one-degree/fin-gen3-sweep40.json"),
    "bw04-replica": lambda: _json("bench/knee/one-degree/fin-bw04-replica.json"),
    "flat-cs040": lambda: _made(200.0, 80.0, FoilFamily.FLAT_INSIDE),
    "flat-cs063": lambda: _made(150.0, 95.0, FoilFamily.FLAT_INSIDE),
    "flat-cs096": lambda: _made(115.0, 110.0, FoilFamily.FLAT_INSIDE),
    "flat-cs125": lambda: _made(100.0, 125.0, FoilFamily.FLAT_INSIDE),
    "cambered-cs081": lambda: _made(130.0, 105.0, FoilFamily.CAMBERED, camber=0.04),
    "symmetric-cs081": lambda: _made(130.0, 105.0, FoilFamily.SYMMETRIC),
    "symmetric-cs096": lambda: _made(115.0, 110.0, FoilFamily.SYMMETRIC),
}


def _lsq(fem: np.ndarray, beam: np.ndarray) -> float:
    return float(np.sum(fem * beam) / np.sum(beam**2))


def run(name: str, root: Path) -> dict:
    fin = dataclasses.replace(BLADES[name](), tabs=TabParams(system=TabSystem.NONE))
    workdir = root / name
    workdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    p, z_strip, w, _ = fc.strip_loads(fin, SPEED, ALPHA, MATERIAL)
    q = 0.5 * RHO_SEAWATER * SPEED**2
    inp = flex.flex_inputs(fin, MATERIAL)
    chord_m = inp.chord_mm * 1e-3

    def load(z):
        return np.interp(z, z_strip, w)

    def couple_b(z):
        return CM_B * q * np.interp(z, inp.z_mm, chord_m) ** 2

    raw = inp.solve(p.force_n, SPEED, load_abs=load, root_factor=1.0, torsion_factor=1.0)
    rake = inp.solve(p.force_n, SPEED, load_abs=load, root_factor=1.0, torsion_factor=1e-9)
    tors_b = inp.solve(1.0, SPEED, load_abs=lambda z: 1e-12 * load(z), couple=couple_b,
                       root_factor=1.0, torsion_factor=1.0)

    model = read_inp(fc.mesh_blade(fin, workdir))
    ids = np.array(sorted(model.nodes))
    xyz = np.array([model.nodes[n] for n in ids])
    base = sorted(int(n) for n, c in zip(ids, xyz, strict=True) if c[2] < ta.BASE_Z_MM)
    loads_a, total = fc.slab_loads(ids, xyz, z_strip, w, np.zeros_like(w))
    zs = inp.z_mm
    loads_b, _ = fc.slab_loads(ids, xyz, zs, np.zeros_like(zs), couple_b(zs))
    a = fc.read_slabs(*_cd(fc.solve_fem(workdir / "a", model, base, loads_a)))
    b = fc.read_slabs(*_cd(fc.solve_fem(workdir / "b", model, base, loads_b)))

    z_tip = float(xyz[:, 2].max())
    band = (a[:, 0] > 0.30 * z_tip) & (a[:, 0] < 0.95 * z_tip)
    z = a[band, 0]

    def at(rep, what):
        return np.interp(z, rep.z_mm, getattr(rep, what))

    k_bend = _lsq(a[band, 1], at(raw, "deflection_mm"))
    k_tors = _lsq(b[band, 2], at(tors_b, "twist_deg"))
    rake_raw = at(rake, "twist_deg")
    tors_a = at(raw, "twist_deg") - rake_raw
    k_rake = _lsq(a[band, 2] - k_tors * tors_a, rake_raw)
    span = float(inp.z_mm[-1] - inp.z_mm[0])
    out = {
        "name": name, "family": fin.foil.family.value, "t_over_c": fin.foil.thickness_ratio,
        "c_over_s": float(inp.chord_mm[0] / span), "sweep": fin.outline.sweep,
        "elements": len(model.elements), "force_n": p.force_n, "applied_n": total,
        "k_bend": k_bend, "k_tors": k_tors, "k_rake": k_rake,
        "old_bend": 1.0 + flex.ROOT_COMPLIANCE_SLOPE * float(inp.chord_mm[0] / span),
        "old_tors": flex.torsion_compliance_factor(float(chord_m[0]), span * 1e-3),
        "tip": {
            "defl_a_fem": float(a[-1, 1]),
            "defl_a_raw": float(np.interp(a[-1, 0], raw.z_mm, raw.deflection_mm)),
            "dalpha_a_fem": float(a[-1, 2]),
            "rake_raw": float(np.interp(a[-1, 0], rake.z_mm, rake.twist_deg)),
            "tors_a_raw": float(np.interp(a[-1, 0], raw.z_mm, raw.twist_deg)
                                - np.interp(a[-1, 0], rake.z_mm, rake.twist_deg)),
            "dalpha_b_fem": float(b[-1, 2]),
            "tors_b_raw": float(np.interp(b[-1, 0], tors_b.z_mm, tors_b.twist_deg)),
            "defl_b_fem": float(b[-1, 1]),
        },
        "seconds": time.time() - t0,
    }
    print(f"{name:16s} c/s {out['c_over_s']:.2f}  k_bend {k_bend:.3f} "
          f"(was {out['old_bend']:.2f})  k_tors {k_tors:.3f} (was {out['old_tors']:.2f})  "
          f"k_rake {k_rake:.3f}   {out['elements']:,} el, {out['seconds']:.0f} s", flush=True)
    return out


def _cd(frd):
    return frd.coords, frd.displacement


def main() -> None:
    root = Path(sys.argv[1])
    ta.CL_MAX = float(os.environ.get("FLEX_CL", "1.8"))
    ta.E_MPA = get_card(MATERIAL).e_mpa
    names = sys.argv[2:] or list(BLADES)
    res_path = root / "anchor-distributed.json"
    results = json.loads(res_path.read_text()) if res_path.exists() else {}
    root.mkdir(parents=True, exist_ok=True)
    for name in names:
        try:
            results[name] = run(name, root)
        except Exception as exc:  # noqa: BLE001  one blade's mesher failing must not end the sweep
            print(f"{name:16s} FAILED: {str(exc)[:160]}", flush=True)
            continue
        res_path.write_text(json.dumps(results, indent=1))
    print(f"results: {res_path}")


if __name__ == "__main__":
    main()
