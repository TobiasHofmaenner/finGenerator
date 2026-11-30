"""The separated branch: one closed form against measured fins and wings past stall.

Once a wing has let go, its force is close to normal to the chord and its size is set by
the angle and the aspect ratio. The form is Hoerner's as printed by Lindenburg (ECN-C--03-025,
p. 14-15), with the drag of the surface held square to the stream, Cd90, as its one input:

    Cn = Cd90 * sin(a) / (0.56 + 0.44 sin(a)),   CL = Cn cos(a),   CD = Cn sin(a)

Cd90 from Lindenburg's fit to plates, 2.0 - 0.82 (1 - exp(-17 / AR)), AR counted with the
mirror image: 1.18-1.20 for aspect ratios 2 to 5.

Measured: fins under a ground board in a towing tank at Re 150 000, no trips (Lewandowski
1994, Davidson Laboratory R-2598, Tables 2a-7a; the NACA 0015 A = 2 rows checked against
the scan); the NACA 4409 wing of aspect ratio 6 at Re 500 000 (Ostowari & Naik 1985,
SERI/STR-217-2559, read off its figures to about 0.02).

With fin files as arguments it prints, for each, what the knee rule gives and what the
separated branch carries at that angle and beyond: the most a fin can lose by letting go.

Usage: uv run python bench/post-stall/separated_branch.py [fin.json speed_m_s] ...
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path


def cd90(ar: float) -> float:
    return 2.0 - 0.82 * (1.0 - math.exp(-17.0 / ar))


def separated(alpha_deg: float, ar: float,
              cd_square: float | None = None) -> tuple[float, float]:
    """(CL, CD) on the separated branch at `alpha_deg`."""
    s = math.sin(math.radians(alpha_deg))
    cn = (cd_square or cd90(ar)) * s / (0.56 + 0.44 * s)
    return cn * math.cos(math.radians(alpha_deg)), cn * s


# name, aspect ratio with the image, maximum lift, {angle: (CL, CD)}
LEWANDOWSKI = [
    ("NACA 0015, A = 2", 4.0, 0.661,
     {24.6: (0.555, 0.313), 29.6: (0.543, 0.384), 34.6: (0.570, 0.473)}),
    ("NACA 0015, A = 1.5", 3.0, 0.656,
     {25: (0.637, 0.337), 30: (0.557, 0.386), 35: (0.553, 0.461)}),
    ("NACA 0015, A = 1", 2.0, 0.721,
     {25: (0.697, 0.344), 30: (0.518, 0.379), 35: (0.567, 0.471)}),
    ("plate, A = 2", 4.0, 0.745, {25: (0.588, 0.326), 30: (0.599, 0.405), 35: (0.601, 0.492)}),
    ("plate, A = 1.5", 3.0, 0.801, {25: (0.737, 0.378), 30: (0.610, 0.393), 35: (0.599, 0.455)}),
    ("plate, A = 1", 2.0, 0.796, {25: (0.661, 0.322), 30: (0.649, 0.386), 35: (0.641, 0.472)}),
]
OSTOWARI_4409_AR6 = ("NACA 4409 wing", 6.0, 1.12, {25: (0.80, 0.35), 30: (0.80, 0.45),
                                                    35: (0.81, 0.54), 45: (0.82, 0.78)})


def table() -> None:
    print("measured CL / CD against the separated branch (form with the plate fit's Cd90)")
    for name, ar, clmax, rows in [*LEWANDOWSKI, OSTOWARI_4409_AR6]:
        print(f"  {name:20s} aspect ratio {ar:.0f}, Cd90 {cd90(ar):.2f}, maximum lift {clmax:.2f}")
        for a, (cl, cd) in rows.items():
            fl, fd = separated(a, ar)
            print(f"     {a:5.1f} deg  CL {cl:.3f} (form {fl:.3f}, {fl / cl - 1:+5.0%})   "
                  f"CD {cd:.3f} (form {fd:.3f}, {fd / cd - 1:+5.0%})   "
                  f"kept {cl / clmax:.2f} of the maximum")
    fl, fd = separated(25, 6.0, 1.45)
    print(f"  the wing with its own measured Cd90 of 1.45: form CL {fl:.3f}, CD {fd:.3f} at 25 deg")


def fins(args: list[str]) -> None:
    from fingen import bladehydro
    from fingen.optimize import fin_from_dict
    from fingen.outline import metrics, planform

    print("\nfins: the knee rule's point, and the separated branch at the same own incidence")
    for path, speed in zip(args[::2], args[1::2], strict=True):
        d = json.loads(Path(path).read_text())
        fin = fin_from_dict(d.get("fin", d))
        z, _, _ = planform(fin.outline)
        ar = 2.0 * z[-1] ** 2 / metrics(fin.outline).area
        a_knee, cl_knee = bladehydro.knee(fin, float(speed), "v1")
        _, a0, _ = bladehydro.lift_curve(fin, float(speed), "v1")
        line = (f"  {Path(path).stem:22s} AR {ar:.1f}  zero lift {a0:+.1f} deg  "
                f"knee {a_knee:4.1f} deg at CL {cl_knee:.2f};")
        for da in (0.0, 5.0, 10.0):
            lo = separated(a_knee + da, ar)[0]
            hi = separated(a_knee + da - a0, ar)[0]
            line += f"  +{da:.0f} deg: {lo:.2f}-{hi:.2f}"
        print(line)
    print("  (range: the form at the own incidence, and at the incidence above zero lift)")


if __name__ == "__main__":
    table()
    if len(sys.argv) > 2:
        fins(sys.argv[1:])
