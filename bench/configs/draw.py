"""Outlines of the fins of `fins/`: what the one-blade search makes for each setup, and what the
search scored on the set makes where it has been run.

    uv run python bench/configs/draw.py bench/configs/outlines.png

One panel per designed blade, all on one scale (mm; leading edge to the left, the base on the
board at the bottom). Blue, solid: the one-blade search. Orange, dashed: the search on the set.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from fingen.optimize import fin_from_dict  # noqa: E402
from fingen.outline import metrics, planform  # noqa: E402

HERE = Path(__file__).parent / "fins"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"       # categorical slots 1 and 2, validated as a pair
PANELS = (("thruster, side fin", "oneblade-thruster", "set-thruster-side"),
          ("thruster, centre fin", "ridden-centre", "set-thruster-centre"),
          ("twin", "oneblade-twin", "set-twin-upright"),
          ("quad, front and rear", "oneblade-quad", None),
          ("2 + 1, side fin", "oneblade-two_plus_one", None),
          ("single", "oneblade-single", None))


def load(name: str | None):
    if name is None or not (HERE / f"{name}.json").exists():
        return None
    d = json.loads((HERE / f"{name}.json").read_text())
    return fin_from_dict(d.get("fin", d))


def outline(ax, fin, colour: str, dashed: bool) -> None:
    z, x_le, chord = planform(fin.outline)
    x0 = x_le[0]                                   # both fins start at the front of the base
    ax.fill_betweenx(z, x_le - x0, x_le - x0 + chord, color=colour, alpha=0.10, lw=0)
    for x in (x_le - x0, x_le - x0 + chord):
        ax.plot(x, z, color=colour, lw=2, ls=(0, (5, 2)) if dashed else "-")


def describe(fin) -> str:
    o, f = fin.outline, fin.foil
    camber = f"camber {100 * f.camber_ratio:.1f} %, " if f.camber_ratio > 0 else ""
    return f"{metrics(o).area:,.0f} mm², {o.depth:.0f} deep\n{camber}t/c {f.thickness_ratio:.3f}"


def main() -> None:
    fig, axes = plt.subplots(1, len(PANELS), figsize=(3.3 * len(PANELS), 5.9), sharey=True)
    for ax, (title, one, on_set) in zip(axes, PANELS, strict=True):
        a, b = load(one), load(on_set)
        lines = []
        if a is not None:
            outline(ax, a, BLUE, dashed=False)
            lines.append(("one blade" if one.startswith("oneblade") else "as ridden", describe(a)))
        if b is not None:
            outline(ax, b, ORANGE, dashed=True)
            lines.append(("on the set", describe(b)))
        ax.plot([0, (a or b).outline.base], [0, 0], color=INK, lw=3, solid_capstyle="butt")
        ax.set_aspect("equal")
        ax.set_xlim(-25, 190)
        ax.set_ylim(-6, 190)
        ax.grid(color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=9)
        ax.set_title(title, fontsize=12, color=INK, loc="left", pad=8)
        for k, ((who, text), colour) in enumerate(zip(lines, (BLUE, ORANGE), strict=False)):
            y = -0.20 - 0.17 * k
            ax.plot([0.0, 0.09], [y + 0.045] * 2, color=colour, lw=2, transform=ax.transAxes,
                    ls=(0, (5, 2)) if colour == ORANGE else "-", clip_on=False)
            ax.text(0.12, y + 0.07, f"{who}: {text}", transform=ax.transAxes, fontsize=9,
                    color=INK2, va="top", linespacing=1.3)
    handles = [plt.Line2D([], [], color=BLUE, lw=2,
                          label="searched as one blade against an assumed share"),
               plt.Line2D([], [], color=ORANGE, lw=2, ls=(0, (5, 2)), label="searched on the set")]
    fig.legend(handles=handles, loc="upper right", ncol=2, frameon=False, fontsize=10,
               labelcolor=INK, bbox_to_anchor=(0.995, 0.995))
    fig.suptitle("What the search makes for each setup: 60 kg, 7.5 m/s, 48° of lean. Model output; "
                 "mm.", fontsize=12, color=INK, x=0.01, y=0.985, ha="left")
    fig.tight_layout(rect=(0, 0.20, 1, 0.94))
    fig.savefig(sys.argv[1], dpi=110, facecolor="white")
    print("ok")


if __name__ == "__main__":
    main()
