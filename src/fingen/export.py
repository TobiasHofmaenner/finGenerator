"""Geometry export: STEP for CAD interchange, STL for slicing/3D printing.

Handedness: side fins are chiral (the flat/inner face looks toward the
board's centerline), so a twin or thruster set needs one fin of each hand.
The generator builds the RIGHT-hand blade (foil bulging toward +y);
`mirror_hand` returns its left-hand mirror image. Build and CHECK the
canonical right-hand solid first — the checker's flat-face conventions
assume it — then mirror for export.

Split halves: a symmetric center fin can be printed as two flat-faced
halves (each lies flat on the bed, no supports, clean surfaces) glued at
the section midplane. The two halves are a MIRROR PAIR, not two copies:
a physical flip is a rotation, and no rotation of one half produces its
mate. `split_halves` therefore returns both.

A cambered side fin splits into two flat-faced pieces as well (2026-12-17):
the fins have no twist, so the line from leading to trailing edge lies in
one plane at every height (y = 0, the chord plane), and both pieces lie flat
on their cut face without an overhang. They are not a pair: a thick OUTER
piece on the cambered side and a thin INNER one, a fifth to a third of the
blade. `split_fin` says how the fin has to be built for it (its tabs moved
onto the cut, so that they print flat, whole, on the outer piece) and
`split_pieces` cuts it.
"""

from __future__ import annotations

from pathlib import Path

from build123d import Box, Part, Plane, Pos, mirror
from build123d import export_step as _export_step
from build123d import export_stl as _export_stl

from fingen.params import (
    DEFAULT_SETTINGS,
    FinParams,
    FoilFamily,
    GenSettings,
    GrooveSurface,
    TabSystem,
)

_HALF = 3000.0  # half-space box size, mm — safely beyond any buildable fin


def mirror_hand(part: Part) -> Part:
    """The opposite-hand blade: mirror across the XZ plane (y → −y)."""
    return Part() + mirror(part, about=Plane.XZ)


def split_halves(part: Part) -> tuple[Part, Part]:
    """Cut the solid at the y = 0 midplane into (y ≥ 0 half, y ≤ 0 half).

    Meaningful for symmetric sections, where both cut faces are flat
    print-bed planes; the caller enforces the family restriction (flat-
    inside fins already print flat whole, cambered midplanes aren't flat).
    """
    upper = Pos(0.0, _HALF / 2.0, 0.0) * Box(2 * _HALF, _HALF, 2 * _HALF)
    lower = Pos(0.0, -_HALF / 2.0, 0.0) * Box(2 * _HALF, _HALF, 2 * _HALF)
    return Part() + (part & upper), Part() + (part & lower)


def split_fin(fin: FinParams, settings: GenSettings = DEFAULT_SETTINGS) -> FinParams:
    """The fin as it is built to be printed in two flat-faced pieces; ValueError, in
    words for whoever asked, where it cannot be.

    A symmetric fin is cut at its middle into a mirror pair and is returned as it is;
    its tabs must sit in the middle and grooves, if any, on both faces. A cambered fin
    is cut at its chord plane: its inner face must stay under that plane everywhere
    (a thin section with much camber rises over it toward the trailing edge, and the
    inner piece would fall apart there), and its tabs are moved across the thickness
    until their inner face lies in the cut (`TabParams.y_offset` of the fin returned),
    which they must be able to do inside the base section. A flat-inside fin prints
    flat whole."""
    from dataclasses import replace

    from fingen.foil import section_points
    from fingen.loft import _thickness_at
    from fingen.outline import chord_schedule
    from fingen.tabs import _base_mid_y, _tab_center_y, system_thickness

    family = fin.foil.family
    if family is FoilFamily.FLAT_INSIDE:
        raise ValueError("a flat-inside fin already prints flat whole: nothing to split")
    if fin.tabs.y_offset != 0.0:
        raise ValueError("the split needs tab offset (across) 0: a symmetric fin's tabs "
                         "are cut in the middle, a cambered fin's are placed on the cut")
    if family is FoilFamily.SYMMETRIC or fin.foil.camber_ratio <= 0.0:
        if fin.grooves.count and fin.grooves.surface is not GrooveSurface.BOTH:
            raise ValueError("split halves with grooves need them on both faces: "
                             "outer-face grooves make the halves asymmetric, not a "
                             "mirror pair")
        return fin
    for station in chord_schedule(fin.outline, settings):
        _, lower = section_points(fin.foil, station.chord,
                                  thickness_ratio=_thickness_at(fin, station.z),
                                  n_points=settings.n_foil_points)
        rise = float(lower[:, 1].max())
        if rise > 0.02:
            raise ValueError(
                f"the inner face rises {rise:.2f} mm over the line from leading to "
                f"trailing edge at {station.z:.0f} mm above the base (a thin section "
                "with this much camber): the inner piece would not be one flat-faced body")
    if fin.tabs.system is TabSystem.NONE:
        return fin
    thick = system_thickness(fin.tabs)
    onto_cut = thick / 2.0 - _base_mid_y(fin, settings)
    try:
        moved = replace(fin, tabs=replace(fin.tabs, y_offset=onto_cut))
        _tab_center_y(moved, settings, thick)
    except ValueError as exc:
        raise ValueError(f"the tabs cannot be moved onto the cut ({onto_cut:+.1f} mm "
                         f"across): {exc}") from exc
    return moved


def split_pieces(part: Part, fin: FinParams) -> list[tuple[str, Part]]:
    """(name, piece) of a fin built from what `split_fin` returned, cut at y = 0: the
    mirror pair "half-A" (y >= 0) and "half-B" of a symmetric fin, or "outer" (the
    cambered side, with the tabs) and "inner" of a cambered one. Right-hand as built;
    `mirror_hand` each piece for the other hand. ValueError where a piece is not one
    body."""
    upper, lower = split_halves(part)
    cambered = fin.foil.family is FoilFamily.CAMBERED and fin.foil.camber_ratio > 0.0
    pieces = ([("outer", upper), ("inner", lower)] if cambered
              else [("half-A", upper), ("half-B", lower)])
    for name, piece in pieces:
        if len(piece.solids()) != 1:
            raise ValueError(f"the split left the {name} piece in {len(piece.solids())} "
                             "bodies")
    return pieces


def to_step(part: Part, path: str | Path) -> Path:
    """Write the part to a STEP file (AP214), creating parent dirs as needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    _export_step(part, str(path))
    return path


def to_stl(part: Part, path: str | Path) -> Path:
    """Write the part to a binary STL, creating parent dirs as needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    _export_stl(part, str(path))
    return path
