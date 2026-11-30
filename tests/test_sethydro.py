"""A placed set read at once (fingen.sethydro)."""

from __future__ import annotations

import dataclasses

import pytest

from fingen import bladehydro, sethydro
from fingen.params import FinConfig, FinParams, FinSetParams, FoilFamily, FoilParams, OutlineParams

SPEED = 7.5


def _side(camber: float = 0.04) -> FinParams:
    return FinParams(outline=OutlineParams(depth=130.0, base=105.0, sweep=26.0),
                     foil=FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=0.08,
                                     camber_ratio=camber))


def _centre(tc: float = 0.10) -> FinParams:
    return FinParams(outline=OutlineParams(depth=110.0, base=105.0, sweep=28.0),
                     foil=FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=tc))


def _set(config: FinConfig, **kw) -> FinSetParams:
    return FinSetParams(config=config, side=_side(), center=_centre(), **kw)


def test_a_single_is_the_blade_alone():
    # one fin on the centreline: the set's reading is bladehydro's, limit above the floor
    fin = _centre()
    sp = FinSetParams(config=FinConfig.SINGLE, center=fin, side=None)
    a, cl = bladehydro.knee(fin, SPEED, "v1")
    k = sethydro.knee(sp, SPEED)
    assert k.first == "center"
    assert k.leeway_deg == pytest.approx(a, abs=1e-6)
    assert k.force_n == pytest.approx(cl * bladehydro._q_area(fin, SPEED), rel=1e-6)
    one = bladehydro.point(fin, SPEED, bladehydro.TRIM_LEEWAY_DEG, "v1")[0]
    assert sethydro.trim_drag_n(sp, SPEED) == pytest.approx(
        one.cd * bladehydro._q_area(fin, SPEED), rel=1e-6)


def test_going_straight_the_side_fins_cancel():
    p = sethydro.point(_set(FinConfig.THRUSTER), SPEED, 0.0)
    # to the strip iteration's tolerance
    assert p.force_n["right"] == pytest.approx(-p.force_n["left"], rel=2e-3)
    assert abs(p.force_n["center"]) < 0.5      # N; the tolerance on a strip's lift
    assert p.drag_n["right"] == pytest.approx(p.drag_n["left"], rel=2e-3)


def test_the_set_is_the_same_on_either_tack():
    sp = _set(FinConfig.THRUSTER)
    a, b = sethydro.point(sp, SPEED, 6.0), sethydro.point(sp, SPEED, -6.0)
    assert a.total_force_n == pytest.approx(-b.total_force_n, rel=1e-3)
    assert a.force_n["right"] == pytest.approx(-b.force_n["left"], rel=1e-3)
    assert a.total_drag_n == pytest.approx(b.total_drag_n, rel=1e-3)


def test_both_side_fins_push_the_turn_and_the_outside_one_drags_more():
    # the fin on the outside of the turn is past its lower end: it still pushes the right
    # way, carries less than the loaded one and costs more drag
    p = sethydro.point(_set(FinConfig.TWIN), SPEED, 7.0)
    assert p.force_n["right"] > p.force_n["left"] > 0.0
    assert p.drag_n["left"] > 1.5 * p.drag_n["right"]
    assert sum(p.share().values()) == pytest.approx(1.0)


def test_a_twin_knee_is_the_loaded_fin_s():
    sp = _set(FinConfig.TWIN)
    k = sethydro.knee(sp, SPEED)
    assert k.first == "right"
    # two fins that hardly feel each other: the loaded one's knee is the blade's own, at
    # leeway less toe, within the cant's cosine and what the other fin's wash adds
    own, _ = bladehydro.knee(sp.side, SPEED, "v1")
    assert k.leeway_deg - sp.toe == pytest.approx(own, abs=0.6)
    assert 0.5 < k.share["right"] < 0.85


def test_a_thruster_share_is_a_result():
    k = sethydro.knee(_set(FinConfig.THRUSTER), SPEED)
    assert set(k.share) == {"center", "right", "left"}
    assert sum(k.share.values()) == pytest.approx(1.0)
    assert k.share["right"] > k.share["left"] > 0.0
    assert 0.1 < k.share["center"] < 0.4


def test_a_thin_centre_gives_before_a_thick_one():
    thick = _set(FinConfig.THRUSTER)
    thin = dataclasses.replace(thick, center=_centre(tc=0.05))
    a, b = sethydro.knee(thick, SPEED), sethydro.knee(thin, SPEED)
    assert b.by_fin_deg["center"] < a.by_fin_deg["center"]
    # the side fin's own knee is the same fin in nearly the same wash
    assert b.by_fin_deg["right"] == pytest.approx(a.by_fin_deg["right"], abs=0.3)


def test_the_thin_section_limit_holds_the_mark_at_the_kink():
    # a thin symmetric single: the criterion's share of the table's kink would put the
    # knee near 5 deg; with the limit no lower than the measured top it is later
    fin = _centre(tc=0.05)
    sp = FinSetParams(config=FinConfig.SINGLE, center=fin, side=None)
    early, _ = bladehydro.knee(fin, SPEED, "v1")
    k = sethydro.knee(sp, SPEED)
    blade, polars = bladehydro._context(fin, round(SPEED * 1e3), "v1")
    assert max(p.cl_limit for p in polars["blade"]) < sethydro.THIN_SECTION_LIMIT
    assert k.leeway_deg >= early


def test_at_force_finds_the_force():
    sp = _set(FinConfig.THRUSTER)
    k = sethydro.knee(sp, SPEED)
    for share in (0.25, 0.6):
        p = sethydro.at_force(sp, SPEED, share * k.force_n, k.leeway_deg)
        assert p.total_force_n == pytest.approx(share * k.force_n, rel=0.02)
        assert 0.0 < p.leeway_deg < k.leeway_deg


def test_at_force_stops_at_the_cap():
    sp = _set(FinConfig.TWIN)
    k = sethydro.knee(sp, SPEED)
    p = sethydro.at_force(sp, SPEED, 3.0 * k.force_n, k.leeway_deg)
    assert p.leeway_deg == pytest.approx(k.leeway_deg, abs=1e-3)   # points are keyed in mdeg


def test_a_quad_reads_four_fins():
    k = sethydro.knee(_set(FinConfig.QUAD), SPEED)
    assert set(k.share) == {"front_right", "front_left", "rear_right", "rear_left"}
    assert k.first in ("front_right", "rear_right")
