"""The sweep term beside what it was fitted to and what it was not, drawn.

    uv run --with matplotlib python bench/configs/swept-fin/draw_term.py [out.png]

Left: the measured wings of [LG46], the drag's rise over the polar with all its suction against
lift (points) and the term's drag (lines); one number of the term is fitted to the three swept
ones. Right: the three simulated fins, drag over the lattice's without the term at the
simulation's lift (points) and the term's (lines); nothing fitted. The figures are those of
`sweep_term_check.py`.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from fingen import bladehydro, lattice  # noqa: E402
from fingen.optimize import fin_from_dict  # noqa: E402
from fingen.params import FoilFamily  # noqa: E402

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("check", HERE / "sweep_term_check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

# one hue, light to dark with the sweep (an ordered quantity); validated as an ordinal ramp
RAMP = {0.0: "#84b9f3", 30.0: "#338ced", 45.0: "#1b64be", 60.0: "#0e3d7e"}
FIN_RAMP = {"outline sweep 5°": "#84b9f3", "outline sweep 40°": "#1b64be",
            "outline sweep 60°, set-searched": "#0e3d7e"}
INK, MUTED, GRID = "#1f2328", "#59636e", "#e6e8eb"


def _legend(ax, points: str) -> None:
    from matplotlib.lines import Line2D

    ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=6.5, color=MUTED, mec="white",
                              mew=1.4, label=points),
                       Line2D([], [], color=MUTED, lw=2.0, label="the sweep term")],
              loc="upper left", frameon=False, fontsize=9.5, labelcolor=INK, handlelength=1.6)


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "sweep-term.png"
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                         "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.6), dpi=160)

    data: dict[tuple, list] = {}
    for r in check.measured.rows(HERE / "lg46-wings.csv"):
        key = (float(r["sweep_deg"]), float(r["aspect_ratio"]), float(r["span_in"]),
               float(r["chord_in"]))
        data.setdefault(key, []).append((float(r["cl"]), float(r["cd"])))
    for (sweep, _, span, chord), pts in sorted(data.items()):
        _, k = check.measured.slope_and_k(check.measured.wing(span / 2.0, chord, 1.0, sweep))
        cl, cd = (np.array(v) for v in zip(*pts, strict=True))
        keep = (cl > 0.25) & ~((sweep == 45.0) & (cl > 1.03))
        rise = (cd - cd.min() - k * cl * cl)[keep]
        blade, pol, nose = check.wing_case(span / 2.0, chord, 1.0, sweep, FoilFamily.CAMBERED,
                                           0.12, 0.30, check.V_LG46 * chord * check.IN
                                           / check.NU_AIR)
        grid = np.linspace(0.25, float(cl[keep].max()), 24)
        term = np.array([check.term_at(blade, pol, nose, float(c)) for c in grid])
        colour = RAMP[sweep]
        ax1.plot(grid, 1e3 * term, color=colour, lw=2.0, solid_capstyle="round")
        ax1.plot(cl[keep], 1e3 * rise, "o", ms=6.5, color=colour, mec="white", mew=1.4)
        ax1.annotate(f"{sweep:g}°", (grid[-1], 1e3 * max(term[-1], rise[-1])),
                     xytext=(6, 2), textcoords="offset points", color=INK, fontsize=10)
    ax1.set_xlabel("lift coefficient")
    ax1.set_ylabel("drag over the polar with all its suction, × 0.001")
    ax1.set_title("Measured wings, by leading-edge sweep", loc="left", fontsize=10.5, color=INK)
    _legend(ax1, "measured")

    for name, fin_file, res_file, speed in check.sweep_drag.CASES:
        d = json.loads(fin_file.read_text())
        fin = fin_from_dict(d.get("fin", d))
        v = next(iter(json.loads(res_file.read_text())["variants"].values()))
        blade = lattice.blade_from_fin("b", fin, nz=bladehydro.NZ, nx=bladehydro.NX)
        pol = lattice.strip_sections(fin, blade, speed, "v1")
        nose = lattice.nose_limits(fin, blade, speed, "v1")
        rows = sorted((r["alpha"], r["cl"], r["cd"]) for r in v["rows"] if 0 < r["alpha"] < 15.5
                      and not (name.endswith("5°") and r["alpha"] > 13.5))
        xs, sim, term = [], [], []
        for a, cl, cd in rows:
            a_eq, plain = check.sweep_drag.at_lift(blade, pol, speed, cl, a)
            L = lattice.solve_viscous([blade], {"b": pol}, speed, a_eq, mirror_strength=1.0,
                                      nose={"b": nose}).loads["b"]
            xs.append(a)
            sim.append(100.0 * (cd / plain.cd - 1.0))
            term.append(100.0 * (L.cd / plain.cd - 1.0))
        colour = FIN_RAMP[name]
        ax2.plot(xs, term, color=colour, lw=2.0, solid_capstyle="round")
        ax2.plot(xs, sim, "o", ms=6.5, color=colour, mec="white", mew=1.4)
        ax2.annotate(name.split(",")[0].replace("outline sweep ", ""), (xs[-1], term[-1]),
                     xytext=(6, -3), textcoords="offset points", color=INK, fontsize=10)
    ax2.axhline(0.0, color=GRID, lw=1.0, zorder=0)
    ax2.set_xlabel("fin's angle to the flow, °")
    ax2.set_ylabel("drag over the model's without the term, %")
    ax2.set_title("Simulated fins, by outline sweep", loc="left", fontsize=10.5, color=INK)
    _legend(ax2, "simulated")
    for ax in (ax1, ax2):
        ax.grid(True, color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.margins(x=0.08)
    fig.tight_layout(w_pad=2.5)
    fig.savefig(out, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
