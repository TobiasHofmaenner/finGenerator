"""Outlines of what `design_job.py` ends in, one panel per result file.

    uv run python bench/configs/draw_range.py OUT.png FILE.json... [--title TEXT]

The side fin and the centre fin of each set on one scale (mm; leading edge to the left, the
base on the board at the bottom), with what the file records under it: the grip the set
holds (the floor is 0.64, the aim 0.74 unless the job says otherwise), the drag at the turn's
force, the tabs' safety factors, and whether the design is inside every gate. Reads stored
numbers only.
"""

from __future__ import annotations

import json
import sys
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import draw  # noqa: E402

from fingen.optimize import fin_from_dict  # noqa: E402

COLS = 5


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def main() -> None:
    args = sys.argv[1:]
    title = None
    if "--title" in args:
        k = args.index("--title")
        title = args[k + 1]
        del args[k:k + 2]
    out, files = Path(args[0]), [Path(a) for a in args[1:]]
    rows = -(-len(files) // COLS)
    cols = min(COLS, len(files))
    fig, axes = plt.subplots(rows, cols, figsize=(max(3.5 * cols, 7.0), 4.9 * rows),
                             sharex=True, sharey=True, squeeze=False)
    for ax in axes.flat[len(files):]:
        ax.set_visible(False)
    for ax, path in zip(axes.flat, files, strict=False):
        d = json.loads(path.read_text())
        job, m = d["design_job"], d["margins"]
        cm = (d.get("center") or {}).get("margins", {})
        side, centre = fin_from_dict(d["fin"]), fin_from_dict(d["center_fin"])
        draw.outline(ax, centre, draw.ORANGE)
        draw.outline(ax, side, draw.BLUE)
        ax.plot([0, max(side.outline.base, centre.outline.base)], [0, 0], color=draw.INK, lw=3,
                solid_capstyle="butt")
        ax.set_aspect("equal")
        ax.set_xlim(-20, 190)
        ax.set_ylim(-6, 150)
        ax.grid(color=draw.GRID, lw=0.8)
        ax.set_axisbelow(True)
        for edge in ("top", "right"):
            ax.spines[edge].set_visible(False)
        for edge in ("left", "bottom"):
            ax.spines[edge].set_color(draw.GRID)
        ax.tick_params(colors=draw.INK2, labelsize=8)
        inside = d["feasible"] and (d.get("center") or {}).get("feasible", True)
        pol = job["policy"]
        gate = (", peak tab gate" if pol.get("tab_sf_min") else
                f", tab {pol['tab_turn_sf_min']:g} in the turn" if pol.get("tab_turn_sf_min")
                else ", tab gate off")
        who = textwrap.fill(f"{path.stem}: {job['rider'].replace(' deg', '°')}{gate}", 46)
        ax.set_title(f"{who}\n{job['turn_force_n']:.0f} N in the turn", fontsize=8.5,
                     color=draw.INK, loc="left", pad=6)
        o, f, co = side.outline, side.foil, centre.outline
        tabs_line = (f"tabs hold {num(m.get('tab_turn_sf')):.1f} / "
                     f"{num(cm.get('tab_turn_sf')):.1f} times the turn's load"
                     if "tab_turn_sf" in m else
                     f"tabs {num(m.get('tab_sf')):.2f} / {num(cm.get('tab_sf')):.2f} "
                     "at the peak load")
        text = (f"side {o.depth:.0f} on {o.base:.0f}, swept {o.sweep:.0f}°, "
                f"{100 * f.camber_ratio:.1f} %, t/c {f.thickness_ratio:.3f}\n"
                f"centre {co.depth:.0f} on {co.base:.0f}, t/c "
                f"{centre.foil.thickness_ratio:.3f}\n"
                f"grip {num(m.get('hold_ratio')):.2f}, {num(m.get('turn_drag_n')):.1f} N at the "
                f"turn's force\n"
                + tabs_line + f", score {d['objective']:+.2f}\n"
                + ("inside every gate" if inside else "NOT inside every gate"))
        ax.text(0.0, -0.13, text, transform=ax.transAxes, fontsize=8, color=draw.INK2, va="top",
                linespacing=1.35)
    handles = [plt.Line2D([], [], color=draw.BLUE, lw=2, ls=draw.STYLE[draw.BLUE]),
               plt.Line2D([], [], color=draw.ORANGE, lw=2, ls=draw.STYLE[draw.ORANGE])]
    fig.legend(handles, ["side fin", "centre fin"], frameon=False, fontsize=9, ncols=2,
               loc="upper right" if cols > 2 else "lower right")   # clear of a long title
    fig.suptitle(title or "Thruster sets from design_job.py, one per rider", x=0.01, ha="left",
                 fontsize=11, color=draw.INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=7.5)
    fig.savefig(out, dpi=130, facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
