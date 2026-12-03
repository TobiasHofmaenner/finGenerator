"""How much of the leading-edge suction measured swept wings have lost, lift by lift.

    uv run python bench/configs/swept-fin/suction_measured.py

[LG46] (lg46-wings.csv: untapered wings swept 0, 30, 45 and 60 deg, NACA 23012, Reynolds numbers
1 to 2 million) and [KB51] at its lowest Mach number (kb51-drag-polar-m008.csv: 48.5 deg, NACA
64A010, 4 million). Per row the drag's rise from the polar's lowest point is put between the
wing's induced drag with all its suction (the lattice's far-wake drag, 0) and the lift times the
tangent of the angle from zero lift, the resultant square to the chord (1). The rise includes
what the section's own drag does with lift, a few percent of the scale at the top; the report of
[LG46] took no tares, so its level is not read.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import numpy as np

from fingen import lattice
from fingen.hydro import RHO_SEAWATER

HERE = Path(__file__).parent


def wing(semi: float, root: float, taper: float, sweep_le: float, nz: int = 24, nx: int = 8):
    z = np.linspace(0.0, semi, 451)
    return lattice.blade_from_planform(
        "w", z, z * math.tan(math.radians(sweep_le)), root * (1.0 - (1.0 - taper) * z / semi),
        nz=nz, nx=nx)


def slope_and_k(blade) -> tuple[float, float]:
    """Lift slope per radian and far-wake induced drag over lift squared, on the mirror."""
    beta = math.radians(4.0)
    d = np.array([math.cos(beta), math.sin(beta), 0.0])
    P = blade.CP[:, None, :]
    m = lattice._MIRROR
    v = (lattice._horseshoe(P, blade.A[None], blade.B[None], blade.ATE[None], blade.BTE[None], d)
         + lattice._horseshoe(P, (blade.B * m)[None], (blade.A * m)[None],
                              (blade.BTE * m)[None], (blade.ATE * m)[None], d))
    g = np.linalg.solve((v * blade.normal[:, None, :]).sum(-1), -(blade.normal @ d))
    cl = lattice.solve([blade], 1.0, 4.0)["w"].cl
    cdi = float(lattice.far_wake_drag(g, blade.ATE, blade.BTE, d, blade.cp_frac[blade.strip]).sum()
                ) / (0.5 * RHO_SEAWATER * blade.area)
    return cl / beta, cdi / cl**2


def rows(path: Path):
    with path.open() as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def lost(cl, cd, alpha, k, cd_low, alpha0):
    full = k * cl * cl
    zero = cl * math.tan(math.radians(alpha - alpha0))
    return (cd - cd_low - full) / (zero - full)


def main() -> None:
    data: dict[tuple, list] = {}
    for r in rows(HERE / "lg46-wings.csv"):
        key = (float(r["sweep_deg"]), float(r["aspect_ratio"]), float(r["span_in"]),
               float(r["chord_in"]))
        data.setdefault(key, []).append((float(r["alpha_deg"]), float(r["cl"]), float(r["cd"])))
    for (sweep, ar, span, chord), pts in data.items():
        b = wing(span / 2.0, chord, 1.0, sweep)
        slope, k = slope_and_k(b)
        a, cl, cd = (np.array(v) for v in zip(*pts, strict=True))
        low = int(np.argmin(cd))
        fit = (cl > -0.2) & (cl < 0.5)
        s_meas, c0 = np.polyfit(a[fit], cl[fit], 1)
        alpha0 = -c0 / s_meas
        print(f"\n### [LG46] swept {sweep:g}°, aspect ratio {ar:g}: lift slope {s_meas:.4f} per "
              f"degree measured, {math.radians(slope):.4f} lattice; zero lift at {alpha0:+.1f}°; "
              f"induced drag over lift squared {k:.4f}; lowest drag {cd[low]:.4f} at a lift of "
              f"{cl[low]:+.2f}\n")
        print("| lift | angle ° | drag's rise | with all its suction | with none | suction lost |")
        print("|---|---|---|---|---|---|")
        for ai, ci, di in zip(a, cl, cd, strict=True):
            if abs(ci - cl[low]) < 0.12:
                continue
            f = lost(ci, di, ai, k, cd[low], alpha0)
            print(f"| {ci:+.3f} | {ai:g} | {di - cd[low]:.4f} | {k * ci * ci:.4f} | "
                  f"{ci * math.tan(math.radians(ai - alpha0)):.4f} | {f:+.0%} |")
    kb = HERE / "kb51-drag-polar-m008.csv"
    if kb.exists():
        b = wing(112.5, 100.0, 0.5, 48.5)
        slope, k = slope_and_k(b)
        pts = [(float(r["cl"]), float(r["cd"])) for r in rows(kb)]
        base = np.mean([c - k * lift * lift for lift, c in pts if 0.15 < lift < 0.35])
        print(f"\n### [KB51] swept 48.5°, aspect ratio 3, Mach number 0.08: lattice lift slope "
              f"{math.radians(slope):.4f} per degree (measured 0.049), induced drag over lift "
              f"squared {k:.4f}; constant {base:.4f} from the rows at a lift of 0.2 to 0.3\n")
        print("| lift | drag | with all its suction | with none | suction lost |")
        print("|---|---|---|---|---|")
        for lift, c in pts:
            if lift < 0.15:
                continue
            full, zero = base + k * lift * lift, base + lift * math.tan(lift / slope)
            print(f"| {lift:.3f} | {c:.4f} | {full:.4f} | {zero:.4f} | "
                  f"{(c - full) / (zero - full):+.0%} |")


if __name__ == "__main__":
    main()
