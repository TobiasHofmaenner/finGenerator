"""Mounting-tab geometry (docs/TAB-SYSTEMS.md)."""

import pytest
from build123d import Box, Pos

from fingen.check import check_solid
from fingen.loft import fin_solid
from fingen.params import (
    FinConfig,
    FinParams,
    FoilFamily,
    FoilParams,
    GenSettings,
    OutlineParams,
    TabParams,
    TabSystem,
)
from fingen.tabs import build_tabs, coupon_solid, system_depth

COARSE = GenSettings(n_stations=11, n_foil_points=60)


def _fin(system, **tab_kw):
    return FinParams(tabs=TabParams(system=system, **tab_kw))


@pytest.mark.parametrize("system,depth", [
    (TabSystem.DUAL_TAB, 14.0),
    (TabSystem.SINGLE_TAB, 17.5),
    (TabSystem.CLICK_TAB, 12.0),   # fit-tested 2026-10-26; see _CLICK_DEPTH
])
def test_tabbed_fin_builds_checks_and_reaches_depth(system, depth):
    fin = _fin(system)
    part = fin_solid(fin, COARSE)
    report = check_solid(part, fin, COARSE)
    assert report.ok, report.issues
    assert pytest.approx(-depth, abs=0.05) == part.bounding_box().min.Z
    assert system_depth(fin.tabs) == depth


def test_none_means_flat_base():
    fin = FinParams()
    assert build_tabs(fin, COARSE) is None
    assert pytest.approx(0.0, abs=0.2) == fin_solid(fin, COARSE).bounding_box().min.Z


def test_dual_tab_geometry():
    tabs = build_tabs(_fin(TabSystem.DUAL_TAB), COARSE)
    slab = tabs & (Pos(55, 0, -7) * Box(400, 100, 1))
    assert len(slab.solids()) == 2  # two separate tabs
    bb = tabs.bounding_box()
    assert pytest.approx(73.0, abs=0.1) == bb.max.X - bb.min.X  # 53 pitch + 20 tab


def test_single_tab_front_hooks_forward():
    tabs = build_tabs(_fin(TabSystem.SINGLE_TAB), COARSE)
    top = tabs & (Pos(55, 0, -0.5) * Box(400, 100, 1))
    bot = tabs & (Pos(55, 0, -17.0) * Box(400, 100, 1))
    assert bot.bounding_box().min.X < top.bounding_box().min.X  # bottom edge leads


def test_click_tab_trailing_rake_and_notch():
    tabs = build_tabs(_fin(TabSystem.CLICK_TAB), COARSE)
    top = tabs & (Pos(55, 0, -0.5) * Box(400, 100, 1))
    bot = tabs & (Pos(55, 0, -13.5) * Box(400, 100, 1))
    assert bot.bounding_box().max.X < top.bounding_box().max.X  # raked TE
    # Hook notch: a slab through 4-8 mm below surface is shorter at the front.
    notch = tabs & (Pos(55, 0, -6) * Box(400, 100, 1))
    assert notch.bounding_box().min.X > top.bounding_box().min.X


def test_fit_offset_changes_thickness():
    loose = build_tabs(_fin(TabSystem.SINGLE_TAB, fit_offset=-0.4), COARSE)
    tight = build_tabs(_fin(TabSystem.SINGLE_TAB, fit_offset=0.2), COARSE)
    def dy(p):
        return p.bounding_box().max.Y - p.bounding_box().min.Y

    assert dy(tight) - dy(loose) == pytest.approx(0.6, abs=0.05)


def test_small_base_rejected_cleanly():
    # base 70 with dual tabs is LEGAL under the engagement rule (1.5 mm
    # overhang per end, 18.5 mm engaged — real grom fins do this); a base
    # where a tab cannot reach its engagement floor still rejects cleanly.
    fin = FinParams(outline=OutlineParams(depth=90.0, base=70.0),
                    tabs=TabParams(system=TabSystem.DUAL_TAB))
    fin_solid(fin, COARSE)  # builds
    tiny = FinParams(outline=OutlineParams(depth=90.0, base=45.0),
                     tabs=TabParams(system=TabSystem.DUAL_TAB))
    # (the y-envelope guard fires first here — a 6.15 mm tab can't fit a
    # ±2.1 mm section; either way: clean rejection, never a corrupt build)
    with pytest.raises(ValueError):
        fin_solid(tiny, COARSE)


def _box_fin(**tab_kw):
    # a centre-box fin: long base, a section thick enough for the 9 mm tab
    return FinParams(outline=OutlineParams(depth=200.0, base=160.0, sweep=30.0),
                     foil=FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=0.08),
                     tabs=TabParams(system=TabSystem.BOX_TAB, **tab_kw))


def test_box_tab_is_the_base_with_a_pin_and_a_screw_ear():
    # US-box-compatible (docs/TAB-SYSTEMS.md): one tab as long as the base in a 9 mm slot,
    # a screw ear ahead of the leading edge, a cross pin near the rear end
    fin = _box_fin()
    assert system_depth(fin.tabs) == 23.0
    tabs = build_tabs(fin, COARSE)
    bb = tabs.bounding_box()
    assert pytest.approx(-19.2, abs=0.05) == bb.min.X and pytest.approx(160.0, abs=0.05) == bb.max.X
    assert pytest.approx(-23.0, abs=0.05) == bb.min.Z
    assert pytest.approx(9.0 - 0.2, abs=0.05) == bb.max.Y - bb.min.Y     # fit_offset -0.2
    y_c = (bb.max.Y + bb.min.Y) / 2.0
    # under the ear's 10 mm there is nothing ahead of the leading edge: the plate's room
    deep = tabs & (Pos(70, y_c, -15) * Box(400, 100, 1))
    assert pytest.approx(0.0, abs=0.05) == deep.bounding_box().min.X
    # the pin hole (12.5 mm down, 9 mm from the rear end) and the plate screw's hole
    assert (tabs & (Pos(151.0, y_c, -12.5) * Box(1, 1, 1))).volume < 1e-6
    assert (tabs & (Pos(-9.6, y_c, -5.0) * Box(1, 1, 1))).volume < 1e-6
    assert (tabs & (Pos(140.0, y_c, -12.5) * Box(1, 1, 1))).volume == pytest.approx(1.0, abs=1e-3)
    # the rear bottom corner is rounded: the fin rotates in pin first
    assert (tabs & (Pos(159.5, y_c, -22.5) * Box(0.5, 1, 0.5))).volume < 1e-6
    # the pin track's height is the box's: both heights are parameters
    moved = build_tabs(_box_fin(box_pin_depth=16.4, box_ear_height=13.0, tab_depth=25.0), COARSE)
    assert pytest.approx(-25.0, abs=0.05) == moved.bounding_box().min.Z
    assert (moved & (Pos(151.0, y_c, -16.4) * Box(1, 1, 1))).volume < 1e-6
    with pytest.raises(ValueError):
        build_tabs(_box_fin(box_pin_depth=21.0), COARSE)        # no material under the pin
    # too thin a base section for the tab: a clean rejection, as for the other systems
    thin = FinParams(outline=OutlineParams(depth=200.0, base=160.0),
                     foil=FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=0.04),
                     tabs=TabParams(system=TabSystem.BOX_TAB))
    with pytest.raises(ValueError):
        build_tabs(thin, COARSE)


def test_box_tab_fin_is_one_checked_solid():
    fin = _box_fin()
    part = fin_solid(fin, COARSE)
    report = check_solid(part, fin, COARSE)
    assert report.ok, report.issues
    assert pytest.approx(-23.0, abs=0.05) == part.bounding_box().min.Z


def test_box_tab_carries_the_root_moment_on_the_whole_base():
    import dataclasses

    from fingen.sizing import anchor, tab_neck_stress_mpa, tab_overhang_mm
    from fingen.tabs import base_max_for_tail
    fin = _box_fin()
    # sigma = Kt M / S with S = base * t^2 / 6, t the tab as printed (9.0 - 0.2)
    s_mm3 = 160.0 * 8.8**2 / 6.0
    assert tab_neck_stress_mpa(fin, 50.0, 0.0) == pytest.approx(2.5 * 50.0e3 / s_mm3, rel=1e-6)
    # the same blade on the long single tab (7.19 mm, at most 110 mm): 2.2 times the stress
    other = dataclasses.replace(fin, tabs=TabParams(system=TabSystem.SINGLE_TAB))
    assert tab_neck_stress_mpa(other, 50.0, 0.0) / tab_neck_stress_mpa(fin, 50.0, 0.0) == (
        pytest.approx(s_mm3 / (110.0 * 6.99**2 / 6.0), rel=1e-6))
    assert tab_overhang_mm(fin) < 0.0                       # a 12.8 mm section takes it
    # a 10.5 in channel takes 9.75 in of base, screw ear included
    assert base_max_for_tail(TabSystem.BOX_TAB, 30.0) == pytest.approx(9.75 * 25.4 - 19.2)
    sheet = anchor(75.0, config=FinConfig.SINGLE, tabs=TabSystem.BOX_TAB)
    assert sheet.base_min_mm == 80.0 and sheet.base_max_mm == pytest.approx(228.45)


def test_coupons_build():
    for system in (TabSystem.DUAL_TAB, TabSystem.SINGLE_TAB, TabSystem.CLICK_TAB,
                   TabSystem.BOX_TAB):
        part = coupon_solid(TabParams(system=system))
        assert len(part.solids()) == 1
        assert part.volume > 4000
    with pytest.raises(ValueError):
        coupon_solid(TabParams())


def test_flat_fin_tabs_flush_with_flat_side():
    # FLAT_INSIDE anchors the tab's inner face at y=0: fin + tabs print
    # flat on the bed together. Symmetric fins keep the centered anchor.
    flat = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                     tabs=TabParams(system=TabSystem.DUAL_TAB))
    part = build_tabs(flat, COARSE)
    assert abs(part.bounding_box().min.Y) < 1e-6
    sym = FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC),
                    tabs=TabParams(system=TabSystem.DUAL_TAB))
    part = build_tabs(sym, COARSE)
    assert part.bounding_box().min.Y < -2.0  # centered: crosses the midline


def test_tab_offsets_move_the_set():
    base = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                     tabs=TabParams(system=TabSystem.DUAL_TAB))
    moved = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                      tabs=TabParams(system=TabSystem.DUAL_TAB,
                                     x_offset=8.0, y_offset=1.5))
    bb0 = build_tabs(base, COARSE).bounding_box()
    bb1 = build_tabs(moved, COARSE).bounding_box()
    assert abs((bb1.min.X - bb0.min.X) - 8.0) < 1e-6
    assert abs((bb1.min.Y - bb0.min.Y) - 1.5) < 1e-6


def test_flat_fin_with_tabs_is_one_checked_solid():
    # The anchor change altered the union topology: pin it at whole-fin
    # level for the common side-fin case.
    fin = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                    tabs=TabParams(system=TabSystem.DUAL_TAB))
    part = fin_solid(fin, COARSE)
    report = check_solid(part, fin, COARSE)
    assert report.ok, report.issues
    assert part.bounding_box().min.Y > -1e-6  # nothing below the flat plane


def test_symmetric_y_offset_sign():
    # A sign flip in the y_offset application must not survive the suite.
    lo = FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC),
                   tabs=TabParams(system=TabSystem.DUAL_TAB, y_offset=-1.5))
    hi = FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC),
                   tabs=TabParams(system=TabSystem.DUAL_TAB, y_offset=1.5))
    shift = (build_tabs(hi, COARSE).bounding_box().min.Y
             - build_tabs(lo, COARSE).bounding_box().min.Y)
    assert shift == pytest.approx(3.0)


def test_tab_leaving_section_envelope_rejected():
    # Thin blade + full positive y travel: clean ValueError naming the
    # parameter, not a post-loft checker refusal.
    fin = FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC,
                                    thickness_ratio=0.04),
                    tabs=TabParams(system=TabSystem.DUAL_TAB, y_offset=3.0))
    with pytest.raises(ValueError, match="envelope"):
        build_tabs(fin, COARSE)


def test_tab_overhang_allowed_but_engagement_required():
    # A rear tab overhanging the aft base corner is legal as long as each tab
    # stays engaged. Click tabs are front-anchored (notch 4.5 mm ahead of the
    # LE), so the 98 mm set ends at 93.5 mm; +20 pushes it past the 110 mm base.
    over = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                     tabs=TabParams(system=TabSystem.CLICK_TAB, x_offset=20.0))
    bb = build_tabs(over, COARSE).bounding_box()
    overhang = bb.max.X - over.outline.base
    assert overhang > 0  # genuinely past the aft base corner
    # But an unengaged tab is refused, naming the shortfall.
    off = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                    tabs=TabParams(system=TabSystem.DUAL_TAB, x_offset=35.0))
    with pytest.raises(ValueError, match="engaged"):
        build_tabs(off, COARSE)


def test_click_tabs_fit_small_base_via_overhang():
    # base 96 < click span 98: impossible under the old containment rule,
    # normal on commercial small fins. Whole-fin build + check must pass.
    fin = FinParams(outline=OutlineParams(base=96.0),
                    foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                    tabs=TabParams(system=TabSystem.CLICK_TAB))
    part = fin_solid(fin, COARSE)
    report = check_solid(part, fin, COARSE)
    assert report.ok, report.issues


# --- FCS II mountability: the hook notch must lead the blade ------------------

@pytest.mark.parametrize("base", [104.0, 117.3, 133.3])
def test_click_tab_notch_protrudes_ahead_of_the_leading_edge(base):
    """FCS II mounts nose-first, so the front tab's hook notch must be reachable
    ahead of the blade. Centred placement parked it 3-12 mm UNDER the blade on
    every exported set — unmountable. Pinned at every base length because the
    old rule was base-dependent and looked fine at exactly the 98 mm span."""
    from fingen.params import DEFAULT_SETTINGS, OutlineParams, TabParams, TabSystem
    from fingen.tabs import _NOTCH_DEEP, build_tabs, tab_span_x

    fin = FinParams(outline=OutlineParams(base=base),
                    foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                    tabs=TabParams(system=TabSystem.CLICK_TAB))
    tabs = build_tabs(fin, DEFAULT_SETTINGS)
    x_lo = tabs.bounding_box().min.X
    # the nose (and the notch above it) leads the blade LE (x = 0) by exactly the notch depth
    assert x_lo == pytest.approx(-_NOTCH_DEEP, abs=1e-6)
    # the extent the fillet logic uses must be the extent actually built
    assert tab_span_x(fin)[0] == pytest.approx(x_lo, abs=1e-6)


def test_click_tab_depth_is_the_fit_tested_12mm():
    """Fit-tested against real FCS II plugs (2026-10-26), not the 13.5-14 mm the
    spec sources give. Pinned because it is export-only geometry that no
    structural test would catch if it drifted back."""
    from fingen.params import TabParams, TabSystem
    from fingen.tabs import system_depth

    assert system_depth(TabParams(system=TabSystem.CLICK_TAB)) == pytest.approx(12.0)
    # FCS1 is a different box and has not been fit-tested; it must NOT follow.
    assert system_depth(TabParams(system=TabSystem.DUAL_TAB)) == pytest.approx(14.0)


def _across(part, x: float, z: float, side: float = 0.0, y_c: float = 0.0) -> float:
    """How thick the part is across y at (x, z), mm (a 0.2 mm probe); with `side` +1 or
    -1 only what lies on that side of y_c."""
    probe = (Pos(x, 0.0, z) * Box(0.2, 40.0, 0.2) if side == 0.0
             else Pos(x, y_c + side * 10.0, z) * Box(0.2, 20.0, 0.2))
    return (part & probe).volume / 0.04


def _click_fin(family=FoilFamily.SYMMETRIC, **tab_kw):
    foil = FoilParams(family=family, thickness_ratio=0.12,
                      camber_ratio=0.04 if family is FoilFamily.CAMBERED else 0.0)
    return FinParams(outline=OutlineParams(base=115.0), foil=foil,
                     tabs=TabParams(system=TabSystem.CLICK_TAB, **tab_kw))


def test_a_click_tab_has_a_rounded_bottom_and_a_pocket_in_its_side():
    """2026-12-17, from the boards the fins go into: the bottom of a click tab is
    rounded (2.5 mm on every bottom edge: close to round, not round), and each tab
    carries a pocket half a millimetre deep that follows its outline 2 mm in, with a
    fillet at its base, for the spring barrel some plugs have. Here on a symmetric
    fin, which has one on either face."""
    from fingen.tabs import _CLICK_BOTTOM_RADIUS, _NOTCH_DEEP

    fin = _click_fin()
    assert fin.tabs.click_indent_depth == 0.5
    tabs = build_tabs(fin, COARSE)
    assert tabs.is_valid and len(tabs.solids()) == 2
    thick, depth, x0, p = 6.35 - 0.2, 12.0, -_NOTCH_DEEP, 0.5
    front_mid, rear_mid = x0 + 22.0, x0 + 65.0 + 16.0
    # the web between the two pockets of a tab, on both tabs
    for x in (front_mid, rear_mid):
        assert _across(tabs, x, -6.0) == pytest.approx(thick - 2.0 * p, abs=0.02)
    # the rim: full thickness 1 mm under the base plane, 1 mm inside the rear tab's
    # leading end and around the hook notch
    for x, z in ((front_mid, -1.0), (rear_mid, -1.0), (x0 + 65.0 + 1.0, -6.0),
                 (x0 + _NOTCH_DEEP + 1.0, -2.0)):
        assert _across(tabs, x, z) == pytest.approx(thick, abs=0.02)
    # the pocket starts one rim in: plain face 1.5 mm in, pocket 3.5 mm in (its corners
    # are rounded, so probe at mid height)
    assert _across(tabs, x0 + 65.0 + 1.5, -6.0) == pytest.approx(thick, abs=0.02)
    assert _across(tabs, x0 + 65.0 + 3.5, -6.0) == pytest.approx(thick - 2.0 * p, abs=0.02)
    # its base is filleted (0.3 mm on a pocket this deep): a tenth of a millimetre past
    # the wall the floor is not reached yet (a square pocket would read the web here)
    edge = _across(tabs, x0 + 65.0 + 2.0 + 0.1, -6.0)
    assert edge > thick - 2.0 * p + 0.05
    assert edge < thick - 0.05
    # the rounded bottom: 0.3 mm above it the tab is far narrower than its thickness,
    # by the circle's own number, and it still reaches its depth
    r = _CLICK_BOTTOM_RADIUS
    chord = thick - 2.0 * (r - (r**2 - (r - 0.3) ** 2) ** 0.5)
    assert _across(tabs, front_mid, -depth + 0.3) == pytest.approx(chord, abs=0.05)
    assert chord < 0.6 * thick
    assert pytest.approx(-depth, abs=1e-6) == tabs.bounding_box().min.Z
    # the ends are rounded too, seen from the side: the tab is shorter at its bottom
    # than a millimetre above the rounding
    low = tabs & (Pos(55, 0, -depth + 0.25) * Box(400, 100, 0.1))
    mid = tabs & (Pos(55, 0, -depth + r + 0.5) * Box(400, 100, 0.1))
    assert low.bounding_box().min.X > mid.bounding_box().min.X + 1.0

    # no pocket asked: plain faces, the bottom still rounded
    plain = build_tabs(_click_fin(click_indent_depth=0.0), COARSE)
    for x in (front_mid, rear_mid):
        assert _across(plain, x, -6.0) == pytest.approx(thick, abs=0.02)
    assert _across(plain, front_mid, -depth + 0.3) == pytest.approx(chord, abs=0.05)
    # four pockets of about 8 mm by 36.5 and 29 mm, half a millimetre deep
    assert plain.volume - tabs.volume == pytest.approx(2 * 8.0 * (36.5 + 29.0) * p, rel=0.12)


@pytest.mark.parametrize("family", [FoilFamily.FLAT_INSIDE, FoilFamily.CAMBERED])
def test_a_side_fin_s_click_tab_has_its_pocket_on_the_cambered_side_only(family):
    """Tobias, 2026-12-17: on a side fin the indentation only has to be on the side
    that is not flat. A fin with a flat or less curved inside face keeps that face of
    its tabs plain; the pocket is on the +y face, the cambered side's."""
    from fingen.sizing import click_pocket_faces
    from fingen.tabs import _NOTCH_DEEP, _tab_center_y

    fin = _click_fin(family)
    assert click_pocket_faces(fin) == 1 and click_pocket_faces(_click_fin()) == 2
    thick = 6.35 - 0.2
    y_c = _tab_center_y(fin, COARSE, thick)
    tabs = build_tabs(fin, COARSE)
    assert tabs.is_valid and len(tabs.solids()) == 2
    for x in (-_NOTCH_DEEP + 22.0, -_NOTCH_DEEP + 65.0 + 16.0):
        assert _across(tabs, x, -6.0, 1.0, y_c) == pytest.approx(thick / 2.0 - 0.5, abs=0.02)
        assert _across(tabs, x, -6.0, -1.0, y_c) == pytest.approx(thick / 2.0, abs=0.02)
    # the other hand is the mirror image: its pocket is on its own cambered side
    from fingen.export import mirror_hand
    other = mirror_hand(tabs)
    x = -_NOTCH_DEEP + 22.0
    assert _across(other, x, -6.0, -1.0, -y_c) == pytest.approx(thick / 2.0 - 0.5, abs=0.02)
    assert _across(other, x, -6.0, 1.0, -y_c) == pytest.approx(thick / 2.0, abs=0.02)


def test_the_hooked_tab_s_leading_end_is_rounded():
    """Tobias, 2026-12-17, marked on the solid: the upright edges of the lip above the
    hook notch and of the nose below it are rounded, at the bottom's radius; the rear
    tab's leading end stays square."""
    from fingen.tabs import _CLICK_BOTTOM_RADIUS, _NOTCH_DEEP

    tabs = build_tabs(_click_fin(), COARSE)
    thick, x0, r = 6.35 - 0.2, -_NOTCH_DEEP, _CLICK_BOTTOM_RADIUS
    chord = thick - 2.0 * (r - (r**2 - (r - 0.3) ** 2) ** 0.5)
    for z in (-2.0, -9.0):                                   # the lip, the nose
        assert _across(tabs, x0 + 0.3, z) == pytest.approx(chord, abs=0.05)
        assert _across(tabs, x0 + r + 0.2, z) == pytest.approx(thick, abs=0.02)
    assert _across(tabs, x0 + 65.0 + 0.3, -6.0) == pytest.approx(thick, abs=0.02)
    # the notch still reaches its depth and the nose still leads the tab
    assert pytest.approx(x0, abs=1e-6) == tabs.bounding_box().min.X
    assert _across(tabs, x0 + _NOTCH_DEEP - 0.3, -6.0) == pytest.approx(0.0, abs=1e-6)
    assert _across(tabs, x0 + _NOTCH_DEEP + 0.3, -6.0) == pytest.approx(thick, abs=0.02)


@pytest.mark.parametrize("tab_kw", [
    {"tab_depth": 8.0}, {"tab_depth": 20.0}, {"fit_offset": -0.6, "click_indent_depth": 1.5},
    {"fit_offset": 0.4}, {"click_indent_depth": 0.05}])
def test_a_click_tab_builds_across_what_its_parameters_allow(tab_kw):
    for family in (FoilFamily.SYMMETRIC, FoilFamily.FLAT_INSIDE):
        tabs = build_tabs(_click_fin(family, **tab_kw), COARSE)
        assert tabs.is_valid and len(tabs.solids()) == 2 and tabs.volume > 0.0


def test_the_click_tab_s_strength_is_read_on_the_pocketed_section_too():
    """The pockets thin the tab from 2 mm under the base plane. That section is taken
    to carry the whole root moment like the base plane's (the box's reactions are not
    modelled); rim and web bend about one axis; the stress is the largest of the base
    plane's (KT_TAB), the pocket floor's at its fillet (KT_TAB_POCKET) and a plain
    face's."""
    from fingen import sizing

    t, m_nm = 6.35 - 0.2, 10.0
    root = sizing.KT_TAB * m_nm * 1e3 / ((45.0 + 33.0) * t**2 / 6.0)
    assert sizing.KT_TAB_POCKET == 2.0

    def stress(pocket, family=FoilFamily.SYMMETRIC):
        return sizing.tab_neck_stress_mpa(_click_fin(family, click_indent_depth=pocket),
                                          m_nm, 0.0)

    assert stress(0.0) == pytest.approx(root, rel=1e-9)
    # both faces (a symmetric fin). The front tab's pocket is 45 - 4.5 (the notch)
    # - 2 x 2 mm long, the rear's 33 - 4
    def floor_both(p):
        inertia = ((36.5 + 29.0) * (t - 2.0 * p) ** 3 + (8.5 + 4.0) * t**3) / 12.0
        return (sizing.KT_TAB_POCKET * m_nm * 1e3 * (t / 2.0 - p) / inertia,
                m_nm * 1e3 * (t / 2.0) / inertia)

    assert stress(0.5) == pytest.approx(floor_both(0.5)[0], rel=1e-9)
    assert stress(0.5) / root == pytest.approx(1.025, abs=0.002)      # the default depth
    assert stress(1.0) / root == pytest.approx(1.291, abs=0.002)
    # deeper, the rim's plain outer fibre closes in on the floor's (0.98 of it at 1.5 mm)
    assert stress(1.5) == pytest.approx(max(floor_both(1.5)), rel=1e-9)
    assert floor_both(1.5)[1] / floor_both(1.5)[0] == pytest.approx(0.976, abs=0.002)
    # one face (a side fin): the neutral axis moves toward the plain face and the base
    # plane stays the weakest section up to a millimetre
    for family in (FoilFamily.FLAT_INSIDE, FoilFamily.CAMBERED):
        assert stress(0.5, family) == pytest.approx(root, rel=1e-9)
        assert stress(1.0, family) == pytest.approx(root, rel=1e-9)
    p = 1.5
    bars = [(36.5 + 29.0, 0.0, t - p), (8.5 + 4.0, 0.0, t)]
    area = sum(n * (hi - lo) for n, lo, hi in bars)
    axis = sum(n * (hi - lo) * (hi + lo) / 2.0 for n, lo, hi in bars) / area
    inertia = sum(n * (hi - lo) ** 3 / 12.0 + n * (hi - lo) * ((hi + lo) / 2.0 - axis) ** 2
                  for n, lo, hi in bars)
    assert axis < t / 2.0
    assert stress(p, FoilFamily.FLAT_INSIDE) == pytest.approx(
        sizing.KT_TAB_POCKET * m_nm * 1e3 * (t - p - axis) / inertia, rel=1e-9)
    # the other systems carry no pocket
    dual = FinParams(outline=OutlineParams(base=115.0),
                     foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                     tabs=TabParams(system=TabSystem.DUAL_TAB))
    assert sizing.tab_neck_stress_mpa(dual, m_nm, 0.0) == pytest.approx(
        sizing.KT_TAB * m_nm * 1e3 / (40.0 * t**2 / 6.0), rel=1e-9)
