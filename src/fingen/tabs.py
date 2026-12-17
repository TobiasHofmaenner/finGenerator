"""Fin mounting tabs (docs/TAB-SYSTEMS.md).

Three proprietary systems, implemented from convergent community measurements
(no official drawings exist; see the doc for sources, confidence and the
patent/trademark situation — generic names are deliberate):

- DUAL_TAB   (FCS-compatible): two 20×14 mm rectangular tabs, 53 mm apart.
- SINGLE_TAB (Futures-compatible): one blade-length tab, angled front face.
- CLICK_TAB  (FCS II-compatible): 45+33 mm tabs, hook notch, a rounded bottom
  and leading end, and a shallow pocket in the side of each tab.
- BOX_TAB    (US-box-compatible, the longboard centre box): one tab as long
  as the base in a 9 mm slot, a cross pin at the rear that rides the box's
  track, a screw ear ahead of the leading edge for the screw and plate.

Tabs extend below the base plane (z < 0) and are fused onto the blade.
Thickness anchor: FLAT_INSIDE fins carry the tab's inner face flush with the
y = 0 flat plane (the whole fin prints flat on the bed, like commercial
flat-foiled fins — boxes have the lateral clearance for it); other families
center the tab on the base section's mid-thickness. TabParams.x_offset /
y_offset slide the set along the base / across the thickness from there. All dimensions carry a
`fit_offset` on thickness — printers vary, boxes are the ground truth; print
the test coupon (`fingen coupon`) before a full fin. v1 simplifications,
documented deliberately: no draft angles, sharp hook-notch root (R2 in the
reference models), no screw groove on the single tab (the grub screw bears
directly on the angled face, as most printed fins do).
"""

from __future__ import annotations

import contextlib
import math

import numpy as np
from build123d import Axis, Box, Cylinder, Part, Plane, Polygon, Pos, Rot, extrude, fillet

from fingen.foil import section_points
from fingen.params import (
    DEFAULT_SETTINGS,
    FinParams,
    FoilFamily,
    GenSettings,
    TabParams,
    TabSystem,
)
from fingen.sizing import (
    CLICK_NOTCH_DEEP_MM,
    CLICK_POCKET_BASE_RADIUS_MM,
    CLICK_POCKET_RIM_MM,
    CLICK_POCKET_TABS,
    TAB_FIT_SLACK_MM,
    click_pocket_faces,
)

# Nominal (slot-side) dimensions in mm from docs/TAB-SYSTEMS.md.
_DUAL_LEN, _DUAL_DEPTH, _DUAL_THICK, _DUAL_PITCH = 20.0, 14.0, 6.35, 53.0
_DUAL_CORNER = 2.0
_SINGLE_THICK, _SINGLE_DEPTH_SIDE, _SINGLE_MAXLEN = 7.19, 17.5, 110.0
_SINGLE_FRONT_ANGLE = 6.0  # deg, LOW confidence — single community source
# _CLICK_DEPTH was 14.0, the midpoint of the 13.5-14 mm the two reverse-
# engineered spec sources agree on (docs/TAB-SYSTEMS.md). FIT-TESTED DOWN TO
# 12.0 (2026-10-26): Bali coaches riding the first printed sets reported the
# tabs needed ~2 mm off. A measurement from a fin that actually went in a board
# outranks a figure triangulated from two secondary sources — the 15.9 mm plug
# hole left only 1.9 mm clearance at 14, so anything in the hole (resin pooling,
# a deep-set plug) bottoms the tab out before the fin seats. 12 leaves 3.9 mm.
# Depth is NOT a structural parameter: sizing._TAB_NECK_GEOM carries it as the
# unused `_depth_mm`, and tab stress is set by the tab LENGTHS (45+33) and
# thickness, so this changes the exported solid only — no re-search needed.
# DUAL_TAB keeps 14.0: that is the FCS1 box, a different standard, and no one
# has fit-tested one of ours.
_CLICK_FRONT, _CLICK_REAR, _CLICK_GAP, _CLICK_DEPTH, _CLICK_THICK = 45.0, 33.0, 20.0, 12.0, 6.35
_CLICK_SPAN = _CLICK_FRONT + _CLICK_GAP + _CLICK_REAR  # 98.0
_CLICK_TE_RAKE = 20.0  # deg
# Hook notch on the front tab's leading edge: 4 mm tall, 4-8 mm below surface.
_NOTCH_TOP, _NOTCH_BOTTOM, _NOTCH_DEEP = 4.0, 8.0, CLICK_NOTCH_DEEP_MM
# Three changes of 2026-12-17 (Tobias, from boards the fins go into and from the solid
# in his CAD):
# - The bottom is rounded: every bottom edge of a click tab at this radius, "rather
#   generous, not necessarily round but close to". Half the tab's thickness would be a
#   full round; 2.5 mm leaves a flat strip a good millimetre wide.
# - The front tab's leading end is rounded the same way: the upright edges of the lip
#   above the hook notch and of the nose below it, at the bottom's radius so that the
#   nose's lower corners are parts of a sphere. (A smaller radius than the bottom's
#   would need another corner there; the two are one number.)
# - A pocket in the side of each tab: the tab's outline seen from the side, 2 mm in
#   (`sizing.CLICK_POCKET_RIM_MM`), sunk `TabParams.click_indent_depth` (0.5 mm), its
#   corners rounded in the plane of the face and a fillet where wall meets floor. On
#   either face of a symmetric fin's tabs; on a flat-inside or cambered fin on the
#   cambered side only (`sizing.click_pocket_faces`), which is the +y face here. It
#   makes room for the spring barrel some plugs carry wherever that sits, and replaces
#   the rear tab's two 15 x 6 mm indents (their place is inside it but for the first
#   1.3 mm). The strength model reads the thinned section (`sizing.tab_neck_stress_mpa`).
_CLICK_BOTTOM_RADIUS = 2.5
_POCKET_CORNER = 1.0


# The box tab (US-box-compatible; docs/TAB-SYSTEMS.md for sources and confidence).
# Thickness and length are well agreed. Depth, pin height and ear height describe the
# BOX's pin track, differ between makes (US-made, Australian-made, the deeper windsurf
# standard) and rest on thin sources: TabParams.tab_depth / box_pin_depth /
# box_ear_height override them, and a fin that fits the board is the ground truth.
_BOX_THICK = 9.0            # surf boxes: 9 mm slot; the windsurf standard's base is 9.2
_BOX_DEPTH = 23.0           # measured surf bases 22.5-24; the channel is 1 in outside
_BOX_PIN_DIA = 4.8          # 3/16 in dowel pin, 5/8 in long: printed as a hole to ream
_BOX_PIN_DEPTH = 12.5       # pin centre below the base plane: 10.5 mm above the bottom
_BOX_PIN_FROM_REAR = 9.0    # pin centre ahead of the tab's rear end
_BOX_EAR_LEN = 19.2         # screw ear ahead of the leading edge
_BOX_EAR_HEIGHT = 10.0      # its underside below the base plane: the plate sits under it
_BOX_SCREW_DIA = 4.5        # clearance for the 10-32 (or M4) plate screw
_BOX_SCREW_FROM_FRONT = 9.6
_BOX_CORNER = 8.0           # rear bottom corner, rounded to rotate in pin first
# Fins Unlimited's 10.5 in channel takes bases up to 9.75 in, screw ear included.
_BOX_MAX_TAB_LEN = 9.75 * 25.4


def system_depth(tabs: TabParams) -> float:
    """How far the tabs extend below the base plane (0 for NONE)."""
    if tabs.system is TabSystem.NONE:
        return 0.0
    if tabs.tab_depth is not None:
        return tabs.tab_depth
    return {TabSystem.DUAL_TAB: _DUAL_DEPTH,
            TabSystem.SINGLE_TAB: _SINGLE_DEPTH_SIDE,
            TabSystem.CLICK_TAB: _CLICK_DEPTH,
            TabSystem.BOX_TAB: _BOX_DEPTH}[tabs.system]


def _click_x0(fin: FinParams) -> float:
    """Chordwise start of the FCS II (click) tab set, mm from the base LE.

    FCS II mounts NOSE-FIRST: the fin is tipped forward, the front tab's hook
    notch slides under the plug's internal bar, and the fin rotates down until
    the rear tab clicks. So the notch has to be reachable AHEAD of the blade. If
    the blade base overhangs it, the base strikes the board before the hook can
    engage and the fin cannot be fitted at all.

    It used to be CENTRED under the base like the other systems. On every base
    longer than the 98 mm set that parked the notch UNDER the blade — 3.0 to
    12.4 mm behind the leading edge across the first exported sets (two riders,
    six blades), none of which would have mounted. Caught by hand-fitting
    intuition, not by any check in this repo.

    PROVISIONAL RULE (2026-09-17), pending a caliper measurement of a
    commercial FCS II fin: the notch's INNER end sits flush with the blade's
    leading edge at the base, so the whole notch — and the nose below it —
    protrudes _NOTCH_DEEP ahead of the fin. `x_offset` still adjusts from there.
    """
    return -_NOTCH_DEEP + fin.tabs.x_offset


def base_max_for_tail(system: TabSystem, tail_max_mm: float) -> float:
    """Largest base chord whose trailing base corner sits no more than
    `tail_max_mm` behind the AFT END of the tab set, mm. inf for NONE.

    Why this exists: the blade behind the rear tab hangs over the board behind
    the box. The first gen-2 optimizer results grew the base to 131-149 mm to buy
    turn force, which on FCS II (set ends 93.5 mm behind the LE) left 38-55 mm
    of fin sticking out past the tail of the board. Spotted on a render by the
    user, 2026-10-27; no gate had ever bounded the base from ABOVE. x_offset is
    taken as 0 here — the sheet does not know the export-time offset, and 0 is
    what every shipped set has used.
    """
    if system is TabSystem.NONE:
        return math.inf
    if system is TabSystem.BOX_TAB:
        # The tab runs to the base's end, so nothing hangs behind it; what bounds the
        # base is the box: tab and screw ear together inside a 10.5 in channel.
        return _BOX_MAX_TAB_LEN - _BOX_EAR_LEN
    if system is TabSystem.CLICK_TAB:            # front-anchored: aft end is fixed
        return (-_NOTCH_DEEP + _CLICK_SPAN) + tail_max_mm
    if system is TabSystem.DUAL_TAB:             # centred: tail = (base - span)/2
        return (_DUAL_PITCH + _DUAL_LEN) + 2.0 * tail_max_mm
    # SINGLE: length = min(base - 12, 110), centred. Below base 122 the tail is
    # a fixed 6 mm; above it, tail = (base - 110)/2.
    return max(122.0, _SINGLE_MAXLEN + 2.0 * tail_max_mm)


def tab_span_x(fin: FinParams) -> tuple[float, float] | None:
    """(x_lo, x_hi) chordwise extent the tab set occupies, or None for NONE.

    Used to tell the tab-to-blade junction edges apart from the blade's own
    base outline — both lie in z = 0, only the first is a step."""
    tabs = fin.tabs
    if tabs.system is TabSystem.NONE:
        return None
    base = fin.outline.base
    if tabs.system is TabSystem.BOX_TAB:         # the tab is the base; the ear leads it
        return -_BOX_EAR_LEN, base
    if tabs.system is TabSystem.SINGLE_TAB:
        length = min(base - 12.0, _SINGLE_MAXLEN)
        x0 = (base - length) / 2.0 + tabs.x_offset
        return x0, x0 + length
    if tabs.system is TabSystem.CLICK_TAB:
        x0 = _click_x0(fin)
        return x0, x0 + _CLICK_SPAN
    span = _DUAL_PITCH + _DUAL_LEN
    x0 = (base - span) / 2.0 + tabs.x_offset
    return x0, x0 + span


def system_thickness(tabs: TabParams) -> float:
    """Nominal tab thickness as lofted, including the printed fit_offset."""
    if tabs.system is TabSystem.NONE:
        return 0.0
    nominal = {TabSystem.DUAL_TAB: _DUAL_THICK,
               TabSystem.SINGLE_TAB: _SINGLE_THICK,
               TabSystem.CLICK_TAB: _CLICK_THICK,
               TabSystem.BOX_TAB: _BOX_THICK}[tabs.system]
    return nominal + tabs.fit_offset


def _base_mid_y(fin: FinParams, settings: GenSettings) -> float:
    """Mid-thickness of the base section — the non-flat-family tab centerline."""
    upper, lower = section_points(fin.foil, fin.outline.base,
                                  n_points=settings.n_foil_points)
    return float((upper[:, 1].max() + lower[:, 1].min()) / 2.0)


def _tab_center_y(fin: FinParams, settings: GenSettings, thick: float) -> float:
    """Tab centerline in y for a tab of the given thickness: flush with the
    flat face on FLAT_INSIDE fins (printability anchor), mid-thickness
    elsewhere; TabParams.y_offset shifts from that anchor. Raises a clean
    ValueError (naming the parameter) when the tab would leave the base
    section's thickness envelope — the checker would refuse that geometry
    anyway, but only after a full loft+fuse and with a message that blames
    the blade instead of y_offset."""
    if fin.foil.family is FoilFamily.FLAT_INSIDE:
        y_c = thick / 2.0 + fin.tabs.y_offset
    else:
        y_c = _base_mid_y(fin, settings) + fin.tabs.y_offset
    upper, lower = section_points(fin.foil, fin.outline.base,
                                  n_points=settings.n_foil_points)
    y_max, y_min = float(upper[:, 1].max()), float(lower[:, 1].min())
    slack = TAB_FIT_SLACK_MM   # the search reads the same (sizing.tab_overhang_mm)
    if y_c + thick / 2.0 > y_max + slack or y_c - thick / 2.0 < y_min - slack:
        raise ValueError(
            f"tab (thickness {thick:.2f} mm at y_offset "
            f"{fin.tabs.y_offset:+.1f} mm) leaves the base section envelope "
            f"[{y_min:.2f}, {y_max:.2f}] mm — reduce |y_offset| or thicken "
            "the section")
    return y_c


def _require_engagement(intervals: list[tuple[float, float]], base: float,
                        x_offset: float, label: str) -> None:
    """Each tab must keep enough length engaged under the base footprint to
    fuse structurally — but tabs MAY overhang the base ends: click fins must
    carry the front hook notch ahead of the leading edge to mount (see
    _click_x0), and on small fins (base < set span) overhang is the only way
    the set fits at all.
    Engagement floor: half the tab's length, at least 8 mm."""
    for x_lo, x_hi in intervals:
        need = max(0.5 * (x_hi - x_lo), 8.0)
        got = min(x_hi, base) - max(x_lo, 0.0)
        if got < need:
            raise ValueError(
                f"tab x_offset {x_offset:+.1f} mm leaves a {label} tab at "
                f"[{x_lo:.1f}, {x_hi:.1f}] mm with only {max(got, 0.0):.1f} mm "
                f"engaged under the {base:.0f} mm base (needs {need:.1f} mm)")


def _raked_cut(x_face: float, angle_deg: float, side: str) -> Part:
    """Half-space cutter bounded by a raked plane through (x_face, z=0) whose
    BOTTOM edge leads (x decreases with z): x(z) = x_face + z·tan(angle).
    side="front" removes material forward of the plane, "aft" removes aft.
    Built as an exact extruded polygon — no rotation-sign pitfalls."""
    t = float(np.tan(np.radians(angle_deg)))
    z_top, z_bot = 60.0, -60.0
    x_top, x_bot = x_face + z_top * t, x_face + z_bot * t
    far = -300.0 if side == "front" else 300.0
    pts = [(x_top, z_top), (x_bot, z_bot), (x_bot + far, z_bot), (x_top + far, z_top)]
    return Part() + extrude(Plane.XZ * Polygon(*pts, align=None), amount=100.0, both=True)


def _edges_at_z(part: Part, z: float, tol: float = 0.01) -> list:
    """Edges lying whole in the plane at height z."""
    out = []
    for e in part.edges():
        bb = e.bounding_box()
        if abs(bb.min.Z - z) < tol and abs(bb.max.Z - z) < tol:
            out.append(e)
    return out


def _click_tab(x_lo: float, length: float, y_c: float, thick: float, depth: float,
               notch: bool, pocket: float, faces: int = 2) -> Part:
    """One click tab: a bar from x_lo, `length` long at the base plane, its rear face
    raked, its bottom rounded; with `notch` the hook notch in its leading edge and that
    end's upright edges rounded too; with `pocket` > 0 a pocket that deep on the +y
    face, and with `faces` = 2 on the other as well.

    Every blend is tried on its own and left out where the kernel declines it (an
    override of the depth can leave less material than a radius needs): the tab is
    then sharper there, never invalid."""
    x_hi = x_lo + length
    tab = Pos(x_lo + length / 2.0, y_c, -depth / 2.0) * Box(length, thick, depth)
    # Trailing-edge rake (bottom forward) eases the insertion rotation.
    tab = Part() + (tab - _raked_cut(x_hi, _CLICK_TE_RAKE, "aft"))

    # the rounded bottom, and on the hooked tab the leading end's two upright edges in
    # the same blend (before the notch is cut, which leaves them on lip and nose):
    # all of them, else the bottom's four, else its two long ones, else at half the radius
    bottom = _edges_at_z(tab, -depth)
    long_ones = [e for e in bottom if e.length > thick + 0.5]
    upright = [e for e in tab.edges()
               if abs(e.bounding_box().min.X - x_lo) < 0.01
               and abs(e.bounding_box().max.X - x_lo) < 0.01
               and e.length > depth - 0.01]
    radius = min(_CLICK_BOTTOM_RADIUS, thick / 2.0 - 0.3)
    tries = [(radius, bottom), (radius, long_ones),
             (radius / 2.0, bottom), (radius / 2.0, long_ones)]
    if notch:
        tries.insert(0, (radius, bottom + upright))
    for r, edges in tries:
        if not edges:
            continue
        try:
            rounded = Part() + fillet(edges, radius=r)
        except Exception:  # noqa: BLE001, S112 - the kernel declined this blend
            continue
        if rounded.is_valid and 0.0 < rounded.volume < tab.volume:
            tab = rounded
            break
    if notch:
        # Hook notch in the leading edge: the material below it is the nose that
        # slides under the plug's internal bar.
        tab = Part() + (tab - Pos(x_lo + _NOTCH_DEEP / 2.0, y_c,
                                  -(_NOTCH_TOP + _NOTCH_BOTTOM) / 2.0)
                        * Box(_NOTCH_DEEP, thick + 2.0, _NOTCH_BOTTOM - _NOTCH_TOP))

    if pocket <= 0.0:
        return tab
    # the pocket's outline: the tab's own, seen from the side, one rim in
    rim = CLICK_POCKET_RIM_MM
    rake = math.tan(math.radians(_CLICK_TE_RAKE))
    x_front = x_lo + (_NOTCH_DEEP if notch else 0.0) + rim
    x_back = x_hi - rim / math.cos(math.radians(_CLICK_TE_RAKE))   # at the base plane
    z_top, z_bot = -rim, -(depth - rim)
    if z_top - z_bot < 1.0 or x_back + z_bot * rake - x_front < 1.0:
        return tab                                  # no room for one inside the rim
    outline = Plane.XZ * Polygon((x_front, z_top), (x_front, z_bot),
                                 (x_back + z_bot * rake, z_bot),
                                 (x_back + z_top * rake, z_top), align=None)
    corner = min(_POCKET_CORNER, 0.45 * (z_top - z_bot))
    with contextlib.suppress(Exception):            # square corners then
        outline = fillet(outline.vertices(), radius=corner)
    # a cutter that enters through the face from half a millimetre outside it; it is
    # extruded toward -y, so its far end (the pocket's floor) is its lowest in y
    clear = 0.5
    cutter = Part() + extrude(outline, amount=pocket + clear)
    base_radius = min(CLICK_POCKET_BASE_RADIUS_MM, 0.6 * pocket)
    if base_radius >= 0.1:
        y_floor = cutter.bounding_box().min.Y
        floor = [e for e in cutter.edges()
                 if abs(e.bounding_box().min.Y - y_floor) < 1e-4
                 and abs(e.bounding_box().max.Y - y_floor) < 1e-4]
        with contextlib.suppress(Exception):        # a square pocket base then
            blended = Part() + fillet(floor, radius=base_radius)
            if blended.is_valid and blended.volume > 0.0:
                cutter = blended
    y_hi, y_lo = y_c + thick / 2.0, y_c - thick / 2.0
    tab -= Pos(0.0, y_hi + clear, 0.0) * cutter
    if faces == 2:
        tab -= Pos(0.0, y_lo - clear, 0.0) * cutter.mirror(Plane.XZ)
    return Part() + tab


def build_tabs(fin: FinParams, settings: GenSettings) -> Part | None:
    """Build the tab solid for the fin, or None for TabSystem.NONE.

    Raises ValueError when the fin base is too short for the system's span —
    a clean rejection, consistent with the generator's production contract.
    """
    tabs = fin.tabs
    if tabs.system is TabSystem.NONE:
        return None

    base = fin.outline.base
    depth = system_depth(tabs)

    if tabs.system is TabSystem.DUAL_TAB:
        thick = _DUAL_THICK + tabs.fit_offset
        y_c = _tab_center_y(fin, settings, thick)
        span = _DUAL_PITCH + _DUAL_LEN  # 73 mm outer span
        x0 = (base - span) / 2.0 + tabs.x_offset
        _require_engagement([(x0, x0 + _DUAL_LEN),
                             (x0 + _DUAL_PITCH, x0 + span)],
                            base, tabs.x_offset, "dual-tab")
        solid = None
        for cx in (x0 + _DUAL_LEN / 2.0, x0 + _DUAL_PITCH + _DUAL_LEN / 2.0):
            tab = Pos(cx, y_c, -depth / 2.0) * Box(_DUAL_LEN, thick, depth)
            bottom = tab.edges().filter_by(Axis.Y).group_by(Axis.Z)[0]
            tab = tab.fillet(_DUAL_CORNER, bottom)
            solid = tab if solid is None else solid + tab
        return Part() + solid

    if tabs.system is TabSystem.SINGLE_TAB:
        thick = _SINGLE_THICK + tabs.fit_offset
        y_c = _tab_center_y(fin, settings, thick)
        length = min(base - 12.0, _SINGLE_MAXLEN)
        if length < 50.0:
            raise ValueError(f"single-tab needs a base of at least 62 mm (got {base:.0f} mm)")
        x0 = (base - length) / 2.0 + tabs.x_offset
        _require_engagement([(x0, x0 + length)], base, tabs.x_offset, "single-tab")
        tab = Pos(x0 + length / 2.0, y_c, -depth / 2.0) * Box(length, thick, depth)
        # Angled front face, bottom edge leading: the fin hooks in nose-first.
        tab -= _raked_cut(x0 + depth * 0.06, _SINGLE_FRONT_ANGLE, "front")
        return Part() + tab

    if tabs.system is TabSystem.BOX_TAB:
        return _box_tab(fin, settings, depth)

    # CLICK_TAB
    thick = _CLICK_THICK + tabs.fit_offset
    y_c = _tab_center_y(fin, settings, thick)
    x0 = _click_x0(fin)  # nose-first mount: see _click_x0
    rear_span = (x0 + _CLICK_FRONT + _CLICK_GAP, x0 + _CLICK_SPAN)
    _require_engagement([(x0, x0 + _CLICK_FRONT), rear_span],
                        base, tabs.x_offset, "click-tab")
    pocket, faces = tabs.click_indent_depth, click_pocket_faces(fin)
    front = _click_tab(x0, _CLICK_FRONT, y_c, thick, depth, notch=True, faces=faces,
                       pocket=pocket if "front" in CLICK_POCKET_TABS else 0.0)
    rear = _click_tab(rear_span[0], _CLICK_REAR, y_c, thick, depth, notch=False, faces=faces,
                      pocket=pocket if "rear" in CLICK_POCKET_TABS else 0.0)
    return Part() + front + rear


def _box_tab(fin: FinParams, settings: GenSettings, depth: float) -> Part:
    """The box tab: a slab as long as the base and `depth` deep, a screw ear ahead of
    the leading edge (shallower: the plate rides the box's track under it), the rear
    bottom corner rounded, a cross hole for the pin near the rear end and a vertical
    hole for the plate screw through the ear. It mounts pin first: the pin drops into
    the track, the fin slides back and rotates down, the screw draws the plate up."""
    tabs, base = fin.tabs, fin.outline.base
    thick = _BOX_THICK + tabs.fit_offset
    y_c = _tab_center_y(fin, settings, thick)
    ear = _BOX_EAR_HEIGHT if tabs.box_ear_height is None else tabs.box_ear_height
    pin = _BOX_PIN_DEPTH if tabs.box_pin_depth is None else tabs.box_pin_depth
    if base < _BOX_PIN_FROM_REAR + 3.0 * _BOX_PIN_DIA:
        raise ValueError(f"box tab needs a base of at least 24 mm (got {base:.0f} mm)")
    if not ear + 2.0 <= depth:
        raise ValueError(f"box tab: the screw ear ({ear:.1f} mm) must be shallower than "
                         f"the tab ({depth:.1f} mm)")
    if not _BOX_PIN_DIA <= pin <= depth - _BOX_PIN_DIA:
        raise ValueError(f"box tab: pin depth {pin:.1f} mm leaves no material round the "
                         f"pin in a tab {depth:.1f} mm deep")
    r = min(_BOX_CORNER, depth / 2.0)
    arc = [(base - r + r * math.sin(a), -depth + r - r * math.cos(a))
           for a in np.linspace(0.0, math.pi / 2.0, 13)]      # rear bottom corner
    profile = [(-_BOX_EAR_LEN, 0.0), (-_BOX_EAR_LEN, -ear), (0.0, -ear), (0.0, -depth),
               *arc, (base, 0.0)]
    solid = Part() + extrude(Plane.XZ * Polygon(*profile, align=None),
                             amount=thick / 2.0, both=True)
    solid = Pos(0.0, y_c, 0.0) * solid
    # pin hole across the thickness; plate-screw hole down through the ear
    solid -= (Pos(base - _BOX_PIN_FROM_REAR, y_c, -pin) * Rot(90.0, 0.0, 0.0)
              * Cylinder(_BOX_PIN_DIA / 2.0, thick + 2.0))
    solid -= (Pos(-_BOX_EAR_LEN + _BOX_SCREW_FROM_FRONT, y_c, -ear / 2.0)
              * Cylinder(_BOX_SCREW_DIA / 2.0, ear + 2.0))
    return Part() + solid


def coupon_solid(tabs: TabParams, settings: GenSettings = DEFAULT_SETTINGS) -> Part:
    """Test-fit coupon: a small plate carrying just the tabs — minutes to
    print, so the fit_offset gets dialed against real boxes before a full fin."""
    if tabs.system is TabSystem.NONE:
        raise ValueError("coupon needs a tab system (dual/single/click/box)")
    from dataclasses import replace

    from fingen.params import FinParams, FoilParams

    # The coupon tests the box interface, not the placement — offsets zeroed.
    tabs = replace(tabs, x_offset=0.0, y_offset=0.0)

    span = {TabSystem.DUAL_TAB: 79.0, TabSystem.SINGLE_TAB: 92.0,
            TabSystem.CLICK_TAB: 104.0, TabSystem.BOX_TAB: 72.0}[tabs.system]
    base = max(span + 8.0, 80.0)
    # a section the tab fits in (the box tab is thicker than the default stub's)
    foil = FoilParams()
    foil = replace(foil, thickness_ratio=max(foil.thickness_ratio,
                                             (system_thickness(tabs) + 0.5) / base))
    stub = FinParams(outline=type(FinParams().outline)(base=base), foil=foil, tabs=tabs)
    tab_part = build_tabs(stub, settings)
    y_mid = _base_mid_y(stub, settings)
    plate = (Pos(stub.outline.base / 2.0, y_mid, 2.5)
             * Box(stub.outline.base, max(12.0, _SINGLE_THICK + 6.0), 5.0))
    return Part() + plate + tab_part
