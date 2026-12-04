"""Outlines of what the searches of `set_search.py` end in (`set-search/`).

    uv run python bench/configs/draw_search.py bench/configs/set-search/outlines.png
    uv run python bench/configs/draw_search.py bench/configs/set-search-sweep40/outlines.png \
        set-search-sweep40

Side fins only, all on one scale (mm; leading edge to the left, the base on the board at the
bottom), one panel per kind of fin the two batches of 2026-12-02 ended in; the second call
draws the what-if with sweep held to 40 deg; `thruster-sweepterm`, `twin-sweepterm`,
`single-sweepterm` and `quad-sweepterm` (front and rear fin of a seed in one panel) draw the
searches of 2026-12-03 with the sweep term (`set-search-sweepterm/`).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import draw  # noqa: E402

from fingen.optimize import fin_from_dict  # noqa: E402

ROOT = Path(__file__).parent
B, O_, A = draw.BLUE, draw.ORANGE, draw.AQUA
PANELS = {"set-search": (   # title, then (label, result file, colour)
    ("measured sections: 5 of 8 seeds", (("seed 0", "thruster-sections-0", B),
                                         ("seed 1", "thruster-sections-1", O_))),
    ("measured sections: 2 seeds, upright stance", (("seed 3", "thruster-sections-3", B),
                                                     ("seed 4", "thruster-sections-4", O_))),
    ("whole blade: 3 of 8 seeds", (("seed 7", "thruster-blade-7", B),
                                   ("seed 2", "thruster-blade-2", O_))),
    ("whole blade: 5 of 8 seeds", (("seed 0", "thruster-blade-0", B),
                                   ("seed 6", "thruster-blade-6", O_))),
    ("measured sections: 1 seed, thick", (("seed 5", "thruster-sections-5", B),)),
), "set-search-sweep40": (
    ("measured sections: 3 seeds at 40°", (("seed 0", "thruster40-sections-0", B),
                                           ("seed 6", "thruster40-sections-6", O_))),
    ("measured sections: 2 seeds, 0.7 %", (("seed 3", "thruster40-sections-3", B),
                                           ("seed 4", "thruster40-sections-4", O_))),
    ("measured sections: 2 seeds, 1.5 %", (("seed 2", "thruster40-sections-2", B),
                                           ("seed 5", "thruster40-sections-5", O_))),
    ("measured sections: 1 seed, upright stance", (("seed 7", "thruster40-sections-7", B),)),
    ("whole blade: 8 of 8 seeds", (("seed 1", "thruster40-blade-1", B),
                                   ("seed 3", "thruster40-blade-3", O_))),
), "thruster-sweepterm": (
    ("measured sections: 7 of 8 seeds", (("seed 0", "thruster-sections-0", B),
                                         ("seed 3", "thruster-sections-3", O_))),
    ("measured sections: 1 seed, thick", (("seed 5", "thruster-sections-5", B),)),
    ("whole blade: 7 of 8 seeds", (("seed 0", "thruster-blade-0", B),
                                   ("seed 1", "thruster-blade-1", O_))),
    ("whole blade: 1 seed, low", (("seed 7", "thruster-blade-7", B),)),
), "camber2": (
    ("thruster: 6 of 8 seeds", (("seed 7", "thruster-camber2-7", B),
                                ("seed 1", "thruster-camber2-1", O_))),
    ("thruster: 2 seeds, thick", (("seed 4", "thruster-camber2-4", B),)),
    ("twin: 2 seeds, wide tip", (("seed 4", "twin-camber2-4", B),
                                 ("seed 5", "twin-camber2-5", O_))),
    ("twin: 4 seeds, tall", (("seed 1", "twin-camber2-1", B),
                             ("seed 7", "twin-camber2-7", O_))),
    ("twin: 2 seeds, thick", (("seed 3", "twin-camber2-3", B),)),
), "single-sweepterm": (
    ("8 of 8 seeds: the narrowest and the widest base", (("seed 4", "single-4", B),
                                                          ("seed 7", "single-7", O_))),
    ("two more", (("seed 0", "single-0", B), ("seed 1", "single-1", O_))),
), "twin-sweepterm": (
    ("measured sections: 7 of 8 seeds", (("seed 3", "twin-sections-3", B),
                                         ("seed 4", "twin-sections-4", O_))),
    ("measured sections: 1 seed, thick", (("seed 5", "twin-sections-5", B),)),
), "print-sections": (   # "file:center_fin" draws a result's centre fin
    ("mid turn, 8 of 8 seeds:\nside and centre of seed 1",
     (("side", "thruster-mid-1", B), ("centre", "thruster-mid-1:center_fin", O_))),
    ("small turn, 8 of 8 seeds:\nside and centre of seed 3",
     (("side", "thruster-small-3", B), ("centre", "thruster-small-3:center_fin", O_))),
    ("big turn, 4 of 8 seeds, small:\nside and centre of seed 0",
     (("side", "thruster-big-0", B), ("centre", "thruster-big-0:center_fin", O_))),
    ("big turn, 4 of 8 seeds, taller:\nside and centre of seed 3",
     (("side", "thruster-big-3", B), ("centre", "thruster-big-3:center_fin", O_))),
), "print-worse": (
    ("mid turn, 7 of 8 seeds, upright:\nside and centre of seed 1",
     (("side", "thruster-mid-1", B), ("centre", "thruster-mid-1:center_fin", O_))),
    ("mid turn, a set on file that scores\nbetter (low-98), found by no seed",
     (("side", "../set-search-sweepterm/thruster-blade-7", B),
      ("centre", "../set-search-sweepterm/thruster-blade-7:center_fin", O_))),
    ("small turn, 4 of 8 seeds, low:\nside and centre of seed 5",
     (("side", "thruster-small-5", B), ("centre", "thruster-small-5:center_fin", O_))),
    ("small turn, 4 of 8 seeds, upright:\nside and centre of seed 3",
     (("side", "thruster-small-3", B), ("centre", "thruster-small-3:center_fin", O_))),
    ("big turn, 3 of 8 seeds, low:\nside and centre of seed 4",
     (("side", "thruster-big-4", B), ("centre", "thruster-big-4:center_fin", O_))),
    ("big turn, 4 of 8 seeds, upright:\nside and centre of seed 5",
     (("side", "thruster-big-5", B), ("centre", "thruster-big-5:center_fin", O_))),
), "print-worse2": (
    ("mid turn again, started at two sets:\n6 of 16 seeds low, the best (from the\n"
     "\"sections\" set, seed 3)",
     (("side", "thruster-mid-sections-3", B),
      ("centre", "thruster-mid-sections-3:center_fin", O_))),
    ("the next (from the \"sections\" set,\nseed 0)",
     (("side", "thruster-mid-sections-0", B),
      ("centre", "thruster-mid-sections-0:center_fin", O_))),
    ("the set it is measured against\n(low-98, simulated as a set)",
     (("side", "../set-search-sweepterm/thruster-blade-7", B),
      ("centre", "../set-search-sweepterm/thruster-blade-7:center_fin", O_))),
    ("10 of 16 seeds upright:\nfrom low-98, seed 2",
     (("side", "thruster-mid-low98-2", B), ("centre", "thruster-mid-low98-2:center_fin", O_))),
), "twin-worse": (
    ("1 of 8 seeds: large, 2.4 % camber", (("seed 3", "twin-worse-3", B),)),
    ("7 of 8 seeds: tall, 4.7 to 5 % camber", (("seed 4", "twin-worse-4", B),
                                              ("seed 0", "twin-worse-0", O_))),
    ("two more of the seven", (("seed 5", "twin-worse-5", B), ("seed 2", "twin-worse-2", O_))),
), "quad-worse": (
    ("low front, small rear:\nfront and rear of seed 0",
     (("front", "quad-worse-0", B), ("rear", "quad-worse-0:rear_fin", O_))),
    ("low front, tall rear:\nfront and rear of seed 2",
     (("front", "quad-worse-2", B), ("rear", "quad-worse-2:rear_fin", O_))),
    ("6 of 8 seeds upright, 3.7 to 5 %:\nfront and rear of seed 4",
     (("front", "quad-worse-4", B), ("rear", "quad-worse-4:rear_fin", O_))),
    ("front and rear of seed 3",
     (("front", "quad-worse-3", B), ("rear", "quad-worse-3:rear_fin", O_))),
    ("fronts of seeds 7 and 6\n(seed 7's rear fin was not written)",
     (("seed 7", "quad-worse-7", B), ("seed 6", "quad-worse-6", O_))),
), "single-box": (
    ("tab gate off, 4 of 4 seeds:\nseeds 0 and 3", (("seed 0", "single-gateoff-0", B),
                                                  ("seed 3", "single-gateoff-3", O_))),
    ("tab gate on at 1.0, 4 of 4 seeds:\nseeds 0 and 1", (("seed 0", "single-gateon-0", B),
                                                        ("seed 1", "single-gateon-1", O_))),
), "quad-worse-run8": (
    ("the best: low front, tall rear:\nfront and rear of seed 3",
     (("front", "quad-worse-3", B), ("rear", "quad-worse-3:rear_fin", O_))),
    ("low front of 17° sweep:\nfront and rear of seed 0",
     (("front", "quad-worse-0", B), ("rear", "quad-worse-0:rear_fin", O_))),
    ("6 of 8 seeds upright, 3.7 to 4.8 %:\nfront and rear of seed 7",
     (("front", "quad-worse-7", B), ("rear", "quad-worse-7:rear_fin", O_))),
    ("front and rear of seed 4",
     (("front", "quad-worse-4", B), ("rear", "quad-worse-4:rear_fin", O_))),
    ("front and rear of seed 6",
     (("front", "quad-worse-6", B), ("rear", "quad-worse-6:rear_fin", O_))),
), "quad-sweepterm": (   # "file:rear_fin" draws a result's rear fin
    ("measured sections, 8 of 8:\nfront and rear of seed 0",
     (("front", "quad-sections-0", B), ("rear", "quad-sections-0:rear_fin", O_))),
    ("measured sections:\nfront and rear of seed 5",
     (("front", "quad-sections-5", B), ("rear", "quad-sections-5:rear_fin", O_))),
    ("whole blade, 3 of 8, swept fronts:\nfront and rear of seed 7",
     (("front", "quad-blade-7", B), ("rear", "quad-blade-7:rear_fin", O_))),
    ("whole blade, 2 of 8, upright 4 %:\nfront and rear of seed 0",
     (("front", "quad-blade-0", B), ("rear", "quad-blade-0:rear_fin", O_))),
    ("whole blade, 3 of 8, large:\nfront and rear of seed 1",
     (("front", "quad-blade-1", B), ("rear", "quad-blade-1:rear_fin", O_))),
)}
DIRS = {"twin-sweepterm": "set-search-sweepterm", "thruster-sweepterm": "set-search-sweepterm",
        "single-sweepterm": "set-search-sweepterm", "quad-sweepterm": "set-search-sweepterm",
        "camber2": "set-search-camber2", "print-sections": "set-search-print-sections",
        "print-worse": "set-search-print-worse", "print-worse2": "set-search-print-worse2",
        "twin-worse": "set-search-worse", "quad-worse": "set-search-worse",
        "quad-worse-run8": "set-search-worse-run8", "single-box": "set-search-single-box"}


def main() -> None:
    which = sys.argv[2] if len(sys.argv) > 2 else "set-search"
    panels, here = PANELS[which], ROOT / DIRS.get(which, which)
    fig, axes = plt.subplots(1, len(panels), figsize=(max(3.3 * len(panels), 9.0), 6.0),
                             sharey=True)
    for ax, (title, entries) in zip(axes, panels, strict=True):
        lines, longest = [], 0.0
        for who, name, colour in entries:
            name, _, key = name.partition(":")
            fin = fin_from_dict(json.loads((here / f"{name}.json").read_text())[key or "fin"])
            draw.outline(ax, fin, colour)
            lines.append((who, f"{draw.describe(fin)}, swept {fin.outline.sweep:.0f}°", colour))
            longest = max(longest, fin.outline.base)
        ax.plot([0, longest], [0, 0], color=draw.INK, lw=3, solid_capstyle="butt")
        ax.set_aspect("equal")
        ax.set_xlim(-25, 250)
        ax.set_ylim(-6, 250 if which.startswith("single") else 160)
        ax.grid(color=draw.GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(draw.GRID)
        ax.tick_params(colors=draw.INK2, labelsize=9)
        ax.set_title(title, fontsize=10, color=draw.INK, loc="left", pad=8)
        for k, (who, text, colour) in enumerate(lines):
            y = -0.30 - 0.30 * k
            ax.plot([0.0, 0.09], [y + 0.045] * 2, color=colour, lw=2, transform=ax.transAxes,
                    ls=draw.STYLE[colour], clip_on=False)
            ax.text(0.12, y + 0.09, f"{who}: {text}", transform=ax.transAxes, fontsize=9,
                    color=draw.INK2, va="top", linespacing=1.3)
    what = (" A what-if: sweep held to 40°." if which.endswith("sweep40")
            else " With the sweep term." if which.endswith(("sweepterm", "-worse", "-run8"))
            else "")
    setup = ("Twin" if which.startswith("twin") else "Single" if which.startswith("single")
             else "Quad" if which.startswith("quad") else "Thruster side")
    head = ("Single fins on the box tab of a centre box, the tab gate off and on:"
            if which == "single-box" else
            f"{setup} fins the search ends in:" if which.startswith("single") else
            f"{setup} fins the search ends in, each good at the worse of the two readings of "
            "the outside fin (camber from 2 %):" if which.endswith(("-worse", "-run8")) else
            f"{setup} fins the search ends in, by how the outside fin is read:"
            if which != "camber2" else
            "Side fins the search ends in with camber held to 2 % and up (a what-if; measured "
            "sections, the sweep term):")
    rider = "60 kg, 7.5 m/s, 48° of lean."
    if which.startswith("print"):
        reading = ("the outside fin as measured sections" if which.endswith("sections")
                   else "each good at the worse of the two readings of the outside fin")
        head = (f"Thruster sets searched at three design turns, {reading} "
                "(two rounds, camber from 2 %):")
        rider = ("60 kg; mid 7.5 m/s at 48° of lean, small 6.5 m/s at 40°, big 8.5 m/s "
                 "at 55°.")
        if which == "print-worse2":
            head = "Thruster sets at the mid turn, the search started at two sets on file:"
            rider = (f"{reading[0].upper()}{reading[1:]}; two rounds, camber from 2 %.\n"
                     "60 kg, 7.5 m/s at 48° of lean.")
        what = " With the sweep term."
    fig.suptitle(f"{head}\n{rider} Model output; mm.{what}", fontsize=12,
                 color=draw.INK, x=0.01, y=0.985, ha="left", va="top")
    fig.tight_layout(rect=(0, 0.22, 1, 0.90))
    fig.savefig(sys.argv[1], dpi=110, facecolor="white")


if __name__ == "__main__":
    main()
