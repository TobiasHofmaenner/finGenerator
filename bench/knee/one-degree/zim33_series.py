"""The knee rule's planform term against a measured aspect-ratio series ([Zim33], NACA TR 431).

The rule has no planform term of its own: one strip limit, and the lattice's load
distribution decides which strip gets there first. On a wing of one section the wing
lift at which the most loaded strip reaches any fixed strip lift is that limit divided
by (peak strip lift / wing lift), so its trend with the planform is the lattice's alone.
[Zim33] measured the maximum lift of Clark Y wings from aspect ratio 6 down to 0.5 in
one tunnel with three tips: cut square, a rounded edge on the same rectangle ("faired"),
and round in plan ("semicircular"). Table IX, read from the scan and checked against its
CLmax/CDmin column. The aspect-ratio-6 wing ran at 609 000, the short ones at 860 000.

Usage: uv run python bench/knee/one-degree/zim33_series.py
"""

from __future__ import annotations

import math

import numpy as np

from fingen import lattice

STANDARD = 1.240    # rectangular, aspect ratio 6
SQUARE = {6.0: 1.240, 3.0: 1.198, 2.0: 1.156, 1.5: 1.120, 1.25: 1.130, 1.0: 1.320,
          0.75: 1.372, 0.5: 1.281}
FAIRED = {3.15: 1.139, 2.15: 1.078, 1.65: 1.010, 1.40: 0.984, 1.15: 1.045, 0.90: 1.218,
          0.65: 0.968}
ROUND = {3.23: 1.225, 2.24: 1.188, 1.74: 1.176, 1.51: 1.520, 1.27: 1.850}
CHORD = 100.0


def shares(z, chord, x_le, nz, nx):
    """(strip lift / wing lift per strip, strip stations as a share of the semi-span)."""
    b = lattice.blade_from_planform("w", z, x_le, chord, nz=nz, nx=nx)
    lo, hi = (lattice.solve([b], 7.0, a)["w"] for a in (2.0, 6.0))
    return (hi.cl_local - lo.cl_local) / (hi.cl - lo.cl), b.z_mid / b.depth


def rectangle(ar: float):
    z = np.linspace(0.0, 0.5 * ar * CHORD, 400)
    return z, np.full_like(z, CHORD), np.zeros_like(z)


def round_tipped(ar: float):
    """A rectangle of span L with a half disc of the chord's diameter on each end."""
    k = ar - 2.0
    span = 0.5 * CHORD * (k + math.sqrt(max(k * k - 4.0 * (1.0 - 0.25 * math.pi * ar), 0.0)))
    z = np.linspace(0.0, 0.5 * (span + CHORD), 2000)
    r = np.clip(z - 0.5 * span, 0.0, None)
    chord = 2.0 * np.sqrt(np.clip((0.5 * CHORD) ** 2 - r**2, 0.0, None))
    return z, chord, 0.5 * CHORD - 0.5 * chord


def row(ar: float, count: float, cl: float) -> str:
    measured = cl / STANDARD
    return (f"  aspect ratio {ar:4.2f}   {count:8.3f}   {measured:8.3f}   "
            f"{count / measured - 1:+7.1%}")


def main() -> None:
    base = shares(*rectangle(6.0), 12, 3)[0].max()
    print(f"rectangle, aspect ratio 6: root strip / wing {base:.4f}  (40 x 6: "
          f"{shares(*rectangle(6.0), 40, 6)[0].max():.4f})\n")
    print("square tips                 count    measured   count over measured")
    for ar, cl in SQUARE.items():
        print(row(ar, base / shares(*rectangle(ar), 12, 3)[0].max(), cl))
    print("rounded edge, same rectangle (the count is the rectangle's)")
    for ar, cl in FAIRED.items():
        print(row(ar, base / shares(*rectangle(ar), 12, 3)[0].max(), cl))
    print("round in plan: count by the root strip; the last strip on 12, 24, 40 strips")
    for ar, cl in ROUND.items():
        r, _ = shares(*round_tipped(ar), 12, 3)
        tips = [shares(*round_tipped(ar), nz, nx)[0][-1] for nz, nx in ((12, 3), (24, 4), (40, 6))]
        print(row(ar, base / r[0], cl)
              + f"   root {r[0]:.3f}, last strip " + " ".join(f"{t:.2f}" for t in tips))


if __name__ == "__main__":
    main()
