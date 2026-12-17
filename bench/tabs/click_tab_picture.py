"""The click tab as `fingen.tabs` builds it, drawn: from the side, from below, and cut across.

    uv run python bench/tabs/click_tab_picture.py OUT.png [--pocket MM] [--fit MM]
                                                  [--family symmetric|flat_inside|cambered]

Three panels: both tabs seen from the side (the base plane on top, leading edge to the left),
the same from below at an angle, and the front tab cut across at its middle with its
dimensions read off the solid (its thickness at the rim, the web at the pocket). A
symmetric fin's tabs carry a pocket on either face, the others on the cambered side only,
which is the one drawn toward the viewer. Reads nothing but the library.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from build123d import Box, Plane, Pos  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

from fingen import sizing  # noqa: E402
from fingen.params import (  # noqa: E402
    DEFAULT_SETTINGS,
    FinParams,
    FoilFamily,
    FoilParams,
    OutlineParams,
    TabParams,
    TabSystem,
)
from fingen.tabs import (  # noqa: E402
    _CLICK_BOTTOM_RADIUS,
    build_tabs,
    system_depth,
    system_thickness,
)

BLUE = np.array([0.42, 0.58, 0.80])


def shaded(ax, part, turn_deg: float, tilt_deg: float, light=(-0.35, -0.75, 0.55)) -> None:
    """The part in a plain 2-D axes, drawn far to near: seen from -y with x to the right
    and z up, after turning it by `turn_deg` about z and tilting it by `tilt_deg` about
    the screen's horizontal (positive shows its underside)."""
    verts, tris = part.tessellate(0.02, 0.1)
    v = np.array([(q.X, q.Y, q.Z) for q in verts])
    v = v - (v.min(0) + v.max(0)) / 2.0
    t, e = np.radians(turn_deg), -np.radians(tilt_deg)
    rz = np.array([[np.cos(t), -np.sin(t), 0.0], [np.sin(t), np.cos(t), 0.0], [0.0, 0.0, 1.0]])
    rx = np.array([[1.0, 0.0, 0.0], [0.0, np.cos(e), -np.sin(e)], [0.0, np.sin(e), np.cos(e)]])
    tri = (v @ (rx @ rz).T)[np.array(tris)]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    seen = n[:, 1] < 0.0                         # the faces turned to the viewer
    tri, n = tri[seen], n[seen]
    lit = np.array(light) / np.linalg.norm(light)
    shade = 0.30 + 0.70 * np.clip(n @ lit, 0.0, 1.0)
    order = np.argsort(-tri[:, :, 1].mean(axis=1))                 # far first
    ax.add_collection(PolyCollection(tri[order][:, :, [0, 2]],
                                     facecolors=np.clip(np.outer(shade[order], BLUE * 1.25),
                                                        0, 1),
                                     edgecolors="face", linewidths=0.2))
    lo, hi = tri[:, :, [0, 2]].min((0, 1)), tri[:, :, [0, 2]].max((0, 1))
    pad = 0.04 * (hi - lo).max()
    ax.set_xlim(lo[0] - pad, hi[0] + pad)
    ax.set_ylim(lo[1] - pad, hi[1] + pad)
    ax.set_aspect("equal")
    ax.set_axis_off()


def cut_across(part, x: float, depth: float, step: float = 0.05):
    """(z, y_low, y_high) of the part's section at chordwise station x."""
    rows = []
    for z in np.arange(-depth + step / 2.0, 0.0, step):
        piece = part & (Pos(x, 0.0, z) * Box(0.2, 40.0, step))
        if piece.volume > 1e-9:
            bb = piece.bounding_box()
            rows.append((z, bb.min.Y, bb.max.Y))
    return np.array(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--pocket", type=float, default=TabParams().click_indent_depth)
    ap.add_argument("--fit", type=float, default=TabParams().fit_offset)
    ap.add_argument("--family", default="symmetric",
                    choices=[f.value for f in FoilFamily])
    a = ap.parse_args()
    family = FoilFamily(a.family)
    tabs_p = TabParams(system=TabSystem.CLICK_TAB, click_indent_depth=a.pocket,
                       fit_offset=a.fit)
    fin = FinParams(outline=OutlineParams(base=115.0),
                    foil=FoilParams(family=family, thickness_ratio=0.12,
                                    camber_ratio=0.04 if family is FoilFamily.CAMBERED
                                    else 0.0), tabs=tabs_p)
    part = build_tabs(fin, DEFAULT_SETTINGS)
    faces = sizing.click_pocket_faces(fin)
    if faces == 1:
        part = part.mirror(Plane.XZ)             # the cambered side toward the viewer
    depth, thick = system_depth(tabs_p), system_thickness(tabs_p)

    fig = plt.figure(figsize=(15.0, 8.6))
    grid = fig.add_gridspec(3, 2, width_ratios=(2.2, 1.0), height_ratios=(0.5, 1.0, 1.0),
                            left=0.02, right=0.98, top=0.88, bottom=0.05,
                            wspace=0.04, hspace=0.12)
    ax = fig.add_subplot(grid[0, 0])
    shaded(ax, part, 0.0, 0.0)
    ax.set_title("from the side: base plane on top, leading edge to the left", fontsize=11)
    ax = fig.add_subplot(grid[1, 0])
    shaded(ax, part, 25.0, 40.0)
    ax.set_title("from below and ahead: the hook notch, the rounded bottom", fontsize=11)
    ax = fig.add_subplot(grid[2, 0])
    shaded(ax, part, -25.0, 40.0)
    ax.set_title("from below and behind: the raked rear faces", fontsize=11)

    ax = fig.add_subplot(grid[:, 1])
    x_mid = -sizing.CLICK_NOTCH_DEEP_MM + 22.0
    rows = cut_across(part, x_mid, depth)
    y0 = rows[:, 1].min()
    ax.fill_betweenx(rows[:, 0], rows[:, 1] - y0, rows[:, 2] - y0, color=BLUE, alpha=0.55,
                     linewidth=0)
    ax.plot(rows[:, 1] - y0, rows[:, 0], color="#1f3b63", lw=1.4)
    ax.plot(rows[:, 2] - y0, rows[:, 0], color="#1f3b63", lw=1.4)
    ax.plot([rows[0, 1] - y0, rows[0, 2] - y0], [rows[0, 0]] * 2, color="#1f3b63", lw=1.4)
    ax.axhline(0.0, color="0.3", lw=1.0)
    web = float((rows[:, 2] - rows[:, 1])[np.argmin(np.abs(rows[:, 0] + depth / 2.0))])
    full = rows[np.isclose(rows[:, 2] - rows[:, 1], thick, atol=0.02), 0]
    notes = [(-0.9, f"rim: {thick:.2f} mm, the tab's thickness"),
             (-depth / 2.0, (f"web between the pockets: {web:.2f} mm" if faces == 2
                             else f"at the pocket: {web:.2f} mm")),
             (-depth + 0.9, f"bottom edges rounded at {_CLICK_BOTTOM_RADIUS:g} mm")]
    for z, text in notes:
        ax.annotate(text, xy=(thick, z), xytext=(thick + 1.2, z), fontsize=9.5, va="center",
                    arrowprops={"arrowstyle": "-", "color": "0.4", "lw": 0.8})
    ax.text(thick / 2.0, 0.35, "base plane (board surface)", ha="center", fontsize=9,
            color="0.3")
    ax.set_xlim(-1.0, thick + 11.5)
    ax.set_ylim(-depth - 0.8, 1.4)
    ax.set_aspect("equal")
    ax.set_xlabel("across the tab, mm")
    ax.set_ylabel("below the base plane, mm")
    ax.set_title("the front tab cut across at its middle", fontsize=11)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    lowest_full = f"{-full.min():.1f}" if len(full) else "?"
    fig.suptitle(
        f"Click tab of a {family.value.replace('_', '-')} fin: bottom and leading end rounded, "
        f"a pocket {a.pocket:g} mm deep on "
        f"{'either face' if faces == 2 else 'the cambered side'} inside "
        f"a {sizing.CLICK_POCKET_RIM_MM:g} mm rim, a fillet at its base\n"
        f"(tab {thick:.2f} mm thick and {depth:g} mm deep; full thickness down to "
        f"{lowest_full} mm at the ends of a tab)", fontsize=12)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=130)
    print(a.out)


if __name__ == "__main__":
    main()
