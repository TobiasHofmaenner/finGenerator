"""The side and the centre fin of sets `design_job.py` ended in, drawn over each other:
what a feel setting does to the outlines.

    uv run python bench/configs/feel_draw.py OUT.png LABEL=FILE.json [LABEL=FILE.json ...]

Two panels on one scale (mm; leading edge to the left, the base on the board at the
bottom): the side fins, the centre fins. At most four sets; the first is drawn solid.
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

COLOURS = (draw.BLUE, draw.ORANGE, draw.AQUA, "#8e5bd0")
STYLES = ("-", (0, (5, 2)), (0, (1.5, 1.5)), (0, (6, 2, 1.5, 2)))


def main() -> None:
    out, pairs = sys.argv[1], [a.split("=", 1) for a in sys.argv[2:]]
    if not 1 <= len(pairs) <= len(COLOURS):
        raise SystemExit(__doc__)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.2), sharey=True)
    for (label, path), colour, style in zip(pairs, COLOURS, STYLES, strict=False):
        d = json.loads(Path(path).read_text())
        for ax, key in zip(axes, ("fin", "center_fin"), strict=True):
            fin = fin_from_dict(d[key])
            draw.STYLE[colour] = style
            draw.outline(ax, fin, colour)
            ax.lines[-1].set_label(f"{label}: {draw.describe(fin)}")
    for ax, title in zip(axes, ("side fin", "centre fin"), strict=True):
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlabel("mm")
        ax.grid(color="#e6e6e6", linewidth=0.6)
        ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.14), frameon=False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("mm above the board")
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    print(out)


if __name__ == "__main__":
    main()
