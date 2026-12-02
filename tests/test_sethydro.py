"""A placed set read at once (fingen.sethydro)."""

from __future__ import annotations

import dataclasses

import numpy as np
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
    # the outside fin of this section (4 % camber, t/c 0.08) is past its own mark on the
    # flat side within three degrees: nearly all the held force is the loaded fin's
    assert 0.0 <= k.lower_by_fin_deg["left"] < 3.0
    assert 0.85 < k.share["right"] < 1.1


def test_a_thruster_share_is_a_result():
    k = sethydro.knee(_set(FinConfig.THRUSTER), SPEED)
    assert set(k.share) == {"center", "right", "left"}
    assert sum(k.share.values()) == pytest.approx(1.0)
    assert k.share["right"] > k.share["center"] > k.share["left"]
    assert 0.15 < k.share["center"] < 0.45
    assert k.force_n == pytest.approx(sum(k.credited_n.values()))


def _thick_side() -> FinParams:
    # 3 % of camber on an 11 % section: attached the other way round to about -9 deg
    return dataclasses.replace(_side(camber=0.03), foil=dataclasses.replace(
        _side(camber=0.03).foil, thickness_ratio=0.11))


def test_the_other_way_round_a_section_has_a_limit_too():
    from fingen import sections
    re = 4e5
    sym = sections.polar(FoilFamily.SYMMETRIC, 0.10, re, table="v1")
    assert sym.cl_limit_lower == pytest.approx(-sym.cl_limit, rel=0.02)
    flat = sections.polar(FoilFamily.FLAT_INSIDE, 0.09, re, table="v1")
    thin = sections.polar(FoilFamily.CAMBERED, 0.07, re, camber_ratio=0.05, table="v1")
    thick = sections.polar(FoilFamily.CAMBERED, 0.11, re, camber_ratio=0.03, table="v1")
    assert -0.25 < flat.cl_limit_lower <= 0.0
    assert -0.1 < thin.cl_limit_lower <= 0.0
    assert thick.cl_limit_lower < -0.5


def test_an_outside_fin_is_credited_up_to_its_own_mark():
    thin = _set(FinConfig.TWIN)
    thick = dataclasses.replace(thin, side=_thick_side())
    a, b = sethydro.knee(thin, SPEED), sethydro.knee(thick, SPEED)
    # the thick, less cambered fin works on the outside of the turn: a later mark there
    # and a real part of the held force
    assert b.lower_by_fin_deg["left"] > a.lower_by_fin_deg["left"] + 1.5
    assert b.share["left"] > 0.15 > abs(a.share["left"])
    # and never more than it carries at its mark: the solve there has it at least that loaded
    at = min(b.lower_by_fin_deg["left"], b.leeway_deg)
    assert b.credited_n["left"] == pytest.approx(
        sethydro.point(thick, SPEED, at).force_n["left"], rel=0.05)
    # the line it is credited on is not followed past the mark
    f0 = sethydro.point(thick, SPEED, 0.0).force_n["left"]
    f1 = sethydro.point(thick, SPEED, bladehydro.TRIM_LEEWAY_DEG).force_n["left"]
    on_its_line_at_the_knee = f0 + (f1 - f0) * b.leeway_deg / bladehydro.TRIM_LEEWAY_DEG
    assert b.credited_n["left"] < 0.7 * on_its_line_at_the_knee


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


# --- the set-level model in the scoring (RiderSpec.hydro_model = "lattice-set") ---

def _rider(config: FinConfig, **kw):
    from fingen.optimize import RiderSpec
    from fingen.params import TabSystem
    return RiderSpec(weight_kg=60.0, config=config, material="ppa-cf", tabs=TabSystem.NONE,
                     bank_deg=48.0, speed_ms=SPEED, scoring="frontier",
                     hydro_model="lattice-set", side_foil="cambered", **kw)


def test_the_set_model_scores_the_set():
    from fingen import optimize as O
    from fingen import spider
    from fingen.sizing import turn_force_n
    rider = _rider(FinConfig.TWIN)
    fin = _side()
    e = O.evaluate(fin, rider)
    sp = O.set_with(fin, rider)
    k = sethydro.knee(sp, SPEED)
    assert e.margins["trim_drag_n"] == pytest.approx(sethydro.trim_drag_n(sp, SPEED))
    assert e.margins["set_knee_leeway_deg"] == pytest.approx(k.leeway_deg)
    # hold is the set's force at its knee over the turn's, less what flex takes
    assert e.margins["hold_ratio"] == pytest.approx(
        k.force_n / turn_force_n(60.0, 48.0), rel=0.03)
    assert e.margins["hold_ratio"] <= k.force_n / turn_force_n(60.0, 48.0) + 1e-9
    assert e.margins["set_share_at_knee"] == pytest.approx(k.share["right"])
    # the outside fin's drag is in the working drag
    f_work = spider.work_force_n(60.0) / O.SET_WORK_SHARE
    assert 0.0 < e.margins["set_drag_outside_n"] < e.margins["work_drag_n"] * 1.05
    assert e.margins["work_drag_n"] > 2.0 * O.evaluate(
        fin, dataclasses.replace(rider, hydro_model="lattice-knee")).margins["work_drag_n"]
    assert f_work > 0.0


def test_the_one_blade_model_is_untouched():
    from fingen import optimize as O
    rider = dataclasses.replace(_rider(FinConfig.THRUSTER), hydro_model="lattice-knee")
    e = O.evaluate(_side(), rider)
    assert not any(k.startswith("set_") for k in e.margins)
    assert rider.resolved_hold_min() == O.HOLD_FLOOR_KNEE
    assert _rider(FinConfig.THRUSTER).resolved_hold_min() == O.HOLD_FLOOR_SET
    assert _rider(FinConfig.THRUSTER).resolved_aspirations()["hold"] == O.HOLD_ASPIRATION_SET


def test_set_with_puts_the_blade_in_its_slot():
    from fingen import optimize as O
    ctx = _set(FinConfig.THRUSTER, toe=2.5)
    rider = _rider(FinConfig.THRUSTER, set_context=ctx)
    side, centre = _side(camber=0.03), _centre(tc=0.07)
    a = O.set_with(side, rider)
    assert a.side == side and a.center == ctx.center and a.toe == 2.5
    b = O.set_with(centre, rider, rear_member=True)
    assert b.center == centre and b.side == ctx.side
    single = O.set_with(centre, _rider(FinConfig.SINGLE))
    assert single.center == centre
    assert O.designed_slot(FinConfig.QUAD) == "front_right"
    assert O.designed_slot(FinConfig.THRUSTER, rear_member=True) == "center"


def test_a_centre_is_scored_by_what_it_does_for_the_set():
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER, set_context=_set(FinConfig.THRUSTER))
    thick = O.evaluate(_centre(tc=0.10), rider, rear_member=True)
    thin = O.evaluate(_centre(tc=0.05), rider, rear_member=True)
    # the thin centre reaches its mark first and takes the set's hold down
    assert thin.margins["hold_ratio"] < thick.margins["hold_ratio"]
    assert thin.margins["set_first_is_designed"] == 1.0


def test_the_set_context_goes_through_a_rider_file():
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER, set_context=_set(FinConfig.THRUSTER, toe=2.5))
    d = O._rider_to_dict(rider)
    assert d["set_context"]["toe"] == 2.5
    again = dataclasses.replace(rider, set_context=d["set_context"])
    assert again.set_context == rider.set_context
    with pytest.raises(ValueError):
        _rider(FinConfig.TWIN, set_context=_set(FinConfig.THRUSTER))


def test_the_drag_of_the_turn_is_a_good_on_the_set():
    from fingen import optimize as O
    from fingen.sizing import turn_force_n
    rider = _rider(FinConfig.TWIN)
    e = O.evaluate(_side(), rider)
    m = e.margins
    # more force than the working one, so more drag, and at more leeway
    assert m["turn_drag_n"] > m["work_drag_n"]
    assert m["set_leeway_turn_deg"] >= m["set_leeway_work_deg"]
    assert m["set_leeway_turn_deg"] <= m["set_knee_leeway_deg"] + 1e-3   # points are keyed in mdeg
    assert "shortfall_turn_drag" in m
    sp = O.set_with(_side(), rider)
    p = sethydro.point(sp, SPEED, m["set_leeway_turn_deg"])
    assert m["turn_drag_n"] == pytest.approx(
        turn_force_n(60.0, 48.0) * p.total_drag_n / p.total_force_n, rel=1e-6)
    # one blade is not asked
    one = O.evaluate(_side(), dataclasses.replace(rider, hydro_model="lattice-knee"))
    assert "turn_drag_n" not in one.margins and "shortfall_turn_drag" not in one.margins
    # and a rider may say what they aim for
    easy = dataclasses.replace(rider, aspirations={"turn_drag_frac": 0.9})
    assert O.evaluate(_side(), easy).margins["shortfall_turn_drag"] < m["shortfall_turn_drag"]


def test_a_section_outside_the_table_is_not_scored_as_if_it_were_inside():
    from fingen import optimize as O
    from fingen import sections
    lo, hi = sections.thickness_range(FoilFamily.CAMBERED, "v1")
    rider = _rider(FinConfig.TWIN)
    inside = dataclasses.replace(_side(), foil=dataclasses.replace(_side().foil,
                                                                   thickness_ratio=hi - 0.01),
                                 thickness_tip_factor=1.0)
    beyond = dataclasses.replace(inside, foil=dataclasses.replace(inside.foil,
                                                                  thickness_ratio=hi + 0.04))
    a, b = O.evaluate(inside, rider), O.evaluate(beyond, rider)
    assert "section_table" not in a.penalties
    assert b.penalties["section_table"] == pytest.approx(0.04 / hi, rel=1e-6)
    assert not b.feasible and any("section table" in i for i in b.issues)
    # the one-blade models keep their behaviour
    one = O.evaluate(beyond, dataclasses.replace(rider, hydro_model="lattice-knee"))
    assert "section_table" not in one.penalties


# --- a quad's rear pair as a blade of its own ---

def _rear() -> FinParams:
    return dataclasses.replace(_side(camber=0.03), outline=OutlineParams(
        depth=105.0, base=100.0, sweep=24.0))


def test_a_quad_rear_pair_can_be_its_own_blade():
    from fingen import lattice
    same = _set(FinConfig.QUAD)
    own = dataclasses.replace(same, rear=_rear())
    assert same.rear_blade == same.side and own.rear_blade == _rear()
    blades = {b.name: b for b in lattice.set_blades(own)}
    assert blades["rear_right"].area < blades["front_right"].area
    assert sethydro.fin_of(own, "rear_left") == _rear()
    assert sethydro.fin_of(own, "front_left") == own.side
    # smaller rear fins: less force at a given leeway, and the set says so
    a, b = sethydro.point(same, SPEED, 6.0), sethydro.point(own, SPEED, 6.0)
    assert b.force_n["rear_right"] < a.force_n["rear_right"]
    with pytest.raises(ValueError):
        dataclasses.replace(_set(FinConfig.THRUSTER), rear=_rear())


def test_a_quad_rear_is_searched_in_its_slot():
    from fingen import optimize as O
    rider = _rider(FinConfig.QUAD)
    front, rear = _side(), _rear()
    a = O.set_with(front, rider)
    assert a.side == front and a.rear is None
    ctx = dataclasses.replace(rider, set_context=a)
    b = O.set_with(rear, ctx, rear_member=True)
    assert b.side == front and b.rear == rear
    assert O.designed_slot(FinConfig.QUAD) == "front_right"
    assert O.designed_slot(FinConfig.QUAD, rear_member=True) == "rear_right"
    e = O.evaluate(rear, ctx, rear_member=True)
    assert e.margins["set_share_at_work"] == pytest.approx(
        sethydro.point(b, SPEED, e.margins["set_leeway_work_deg"]).share()["rear_right"])
    # the set goes through a file with its rear blade
    again = O.fin_set_from_dict(O.fin_set_to_dict(b))
    assert again == b


def test_at_force_brackets_a_set_whose_force_dips():
    # an outside fin that carries much and then lets go: the set's force is not monotone,
    # and the leeway asked for is still found below the dip, never at no leeway
    sp = dataclasses.replace(_set(FinConfig.TWIN), side=_thick_side())
    k = sethydro.knee(sp, SPEED)
    for part in (0.2, 0.5, 0.8):
        target = part * sethydro.point(sp, SPEED, k.leeway_deg).total_force_n
        p = sethydro.at_force(sp, SPEED, target, k.leeway_deg)
        assert p.leeway_deg > 0.0
        assert p.total_force_n == pytest.approx(target, rel=0.03)
    straight = sethydro.point(sp, SPEED, 0.0)
    assert set(straight.share().values()) == {0.0}


def test_a_solve_that_did_not_close_is_not_scored():
    from fingen import optimize as O
    rider = _rider(FinConfig.TWIN)
    good = O.evaluate(_side(), rider)
    assert good.margins["set_solve_residual"] <= O.SET_SOLVE_RESIDUAL_MAX
    assert "set_solve" not in good.penalties
    # the same fin with the bound pulled under what its solves reach
    real = O.SET_SOLVE_RESIDUAL_MAX
    try:
        O.SET_SOLVE_RESIDUAL_MAX = 0.5 * good.margins["set_solve_residual"] - 1e-12
        if O.SET_SOLVE_RESIDUAL_MAX > 0.0:
            bad = O.evaluate(_side(), rider)
            assert bad.penalties["set_solve"] == pytest.approx(good.margins["set_solve_residual"])
            assert not bad.feasible and any("no reading" in i for i in bad.issues)
    finally:
        O.SET_SOLVE_RESIDUAL_MAX = real


# --- a fin driven the other way round, as measured sections are ---

def test_a_section_driven_the_other_way_round_loses_its_suction_and_carries_on():
    from fingen import lattice, sections
    # the NACA 4409 and 4412 at the Reynolds number of the measured wings ([JS37])
    for tc, lost_by, kept_at in ((0.09, -7.0, -6.0), (0.12, -8.0, -7.0)):
        p = sections.polar(FoilFamily.CAMBERED, tc, 650e3, 0.04, "v1")
        q = lattice.suction_lost_below([p])[0]
        # before the mark the table, lift and drag
        assert float(q.cl_at(kept_at)) == pytest.approx(float(p.cl_at(kept_at)), rel=1e-9)
        assert float(q.cd_at(kept_at)) == pytest.approx(float(p.cd_at(kept_at)), rel=1e-9)
        # past it the lift is still on its line and the drag is the suction-lost one:
        # three to four times the attached drag, where the tunnels have 0.05 to 0.08
        assert float(q.cl_at(lost_by)) == pytest.approx(float(p.cl_at(lost_by)), rel=1e-9)
        assert 0.045 < float(q.cd_at(lost_by)) < 0.080
        assert float(q.cd_at(lost_by)) > 3.0 * float(p.cd_at(lost_by))
        # and the lift levels where the tunnels' does, not where the suction went
        level = float(q.cl_at(-12.0))
        assert -0.50 < level < -0.42
        assert level < float(q.cl_at(lost_by)) - 0.04
        assert float(q.cl_at(-14.0)) == pytest.approx(level, abs=1e-9)
    # the mark: the measured share from 2 % of camber up, the table's limit at none
    for camber in (0.02, 0.04, 0.06):
        assert lattice.lower_suction_share(camber) == pytest.approx(lattice.LOWER_SUCTION_SHARE)
    assert lattice.lower_suction_share(0.0) == pytest.approx(1.0)
    assert lattice.lower_suction_share(0.01) == pytest.approx(
        0.5 * (1.0 + lattice.LOWER_SUCTION_SHARE))
    # 2 % of camber on 12 %: most lift that way near the one measured relative's 0.72
    p = sections.polar(FoilFamily.CAMBERED, 0.12, 650e3, 0.02, "v1")
    q = lattice.suction_lost_below([p])[0]
    assert 0.68 < float(q.cl_at(-13.0)) / p.cl_limit_lower < 0.76
    # a flat inside face and a symmetric section are `held_below`'s
    for fam in (FoilFamily.FLAT_INSIDE, FoilFamily.SYMMETRIC):
        p = sections.polar(fam, 0.10, 650e3, 0.0, "v1")
        q, h = lattice.suction_lost_below([p])[0], lattice.held_below([p])[0]
        assert np.array_equal(q.cl, h.cl) and np.array_equal(q.cd, h.cd)


def test_the_other_way_round_has_no_step_and_no_wild_value_anywhere_in_the_table():
    # a tip strip is thin and at a low Reynolds number: attached the other way round for a
    # hundredth of a degree, or not at all. The line carried on behind such a lower end
    # once came out at a lift of -17.
    from fingen import lattice, sections
    for tc in (0.06, 0.07, 0.09, 0.12, 0.16):
        for camber in (0.0, 0.005, 0.02, 0.04, 0.05):
            for re in (1e5, 2e5, 6.5e5):
                p = sections.polar(FoilFamily.CAMBERED, tc, re, camber, "v1")
                q = lattice.suction_lost_below([p])[0]
                a = np.linspace(-22.0, p.alpha0_deg, 2201)
                cl, cd = q.cl_at(a), q.cd_at(a)
                assert np.abs(np.diff(cl)).max() < 0.01, (tc, camber, re)
                assert cl.min() > -1.4 and cl.min() >= min(p.cl_at(a).min(), -0.2) - 0.6
                assert cd.min() > 0.0 and cd.max() < 0.6, (tc, camber, re)


def test_the_two_readings_of_the_outside_fin_are_one_up_to_its_mark():
    from fingen import lattice
    sp = dataclasses.replace(_set(FinConfig.THRUSTER), side=_thick_side())
    assert sethydro.OUTSIDE_FIN_RULE == "sections"
    k = sethydro.knee(sp, SPEED)
    with sethydro.outside_fin_rule("blade"):
        kb = sethydro.knee(sp, SPEED)
        deep_b = sethydro.point(sp, SPEED, 12.0)
    deep = sethydro.point(sp, SPEED, 12.0)
    # the hold counts that fin up to the same mark under both; what is left between them
    # is the outside fin's wash on the loaded fins' lines
    assert kb.lower_by_fin_deg == pytest.approx(k.lower_by_fin_deg)
    assert kb.force_n == pytest.approx(k.force_n, rel=0.05)
    # deep in a turn they part, on the outside fin: strip by strip it carries more
    assert deep.converged and deep_b.converged
    assert abs(deep.force_n["left"]) > 1.1 * abs(deep_b.force_n["left"])
    assert deep.force_n["right"] == pytest.approx(deep_b.force_n["right"], rel=0.05)
    with pytest.raises(ValueError), sethydro.outside_fin_rule("table"):
        pass
    # and the switch is back
    assert sethydro.OUTSIDE_FIN_RULE == "sections"
    blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
    table = {b.name: lattice.strip_sections(sethydro.fin_of(sp, b.name), b, SPEED, "v1")
             for b in blades}
    with pytest.raises(ValueError):
        sethydro.solved_polars(blades, table, SPEED, rule="table")


# --- the second reading: the blade lets go as a whole at its mark and holds ---

def test_a_blade_driven_the_other_way_round_lets_go_as_a_whole():
    from fingen import lattice
    fin = _thick_side()
    blade = lattice.blade_from_fin("blade", fin, nz=bladehydro.NZ, nx=bladehydro.NX)
    table = lattice.strip_sections(fin, blade, SPEED, "v1")
    lower = sethydro.lower_limits(table)
    la, lb = (lattice.solve_viscous([blade], {"blade": table}, SPEED, a).loads["blade"].cl_local
              for a in (-3.5, -5.5))
    at, hold = lattice.hold_at_mark(la, lb, 3.5, 5.5, lower, bladehydro.KNEE_FRACTION)
    # the most loaded strip is at the mark there, every other strip under its own
    share = hold / lower
    assert share.max() == pytest.approx(bladehydro.KNEE_FRACTION, rel=1e-6)
    assert 6.0 < at < 11.0
    rule = lattice.let_go_below(table, hold)

    def cl_cd(pol, a):
        L = lattice.solve_viscous([blade], {"blade": pol}, SPEED, a).loads["blade"]
        return L.cl, L.cd

    # before the mark the two are one; past it the lift is held and the drag goes on
    assert cl_cd(rule, -at + 1.0) == pytest.approx(cl_cd(table, -at + 1.0), rel=1e-6)
    c1, d1 = cl_cd(rule, -at - 2.0)
    c2, d2 = cl_cd(rule, -at - 5.0)
    assert c2 == pytest.approx(c1, rel=0.03)
    assert d2 > d1 > cl_cd(table, -at - 2.0)[1]
    assert abs(cl_cd(table, -at - 2.0)[0]) > 1.15 * abs(c1)
    # a blade loaded on its working side has nothing to let go
    ua, ub = (lattice.solve_viscous([blade], {"blade": table}, SPEED, a).loads["blade"].cl_local
              for a in (2.0, 6.0))
    assert lattice.hold_at_mark(ua, ub, 2.0, 6.0, lower, bladehydro.KNEE_FRACTION) is None


def test_a_bubble_kind_of_section_keeps_its_table_the_other_way_round():
    # a flat inside face, 5 % of camber on a thin section: what they carry the other way
    # round is on the stalled branch, and the set is read as it was. As measured sections
    # are read, the few strips of the cambered one that do carry something attached go
    # on along their line: a little more lift, never less.
    from fingen import lattice
    for fin in (_side(camber=0.05),
                dataclasses.replace(_side(), foil=FoilParams(family=FoilFamily.FLAT_INSIDE,
                                                             thickness_ratio=0.09))):
        sp = dataclasses.replace(_set(FinConfig.TWIN), side=fin)
        blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
        table = {b.name: lattice.strip_sections(fin, b, SPEED, "v1") for b in blades}
        old = {n: lattice.held_below(ps) for n, ps in table.items()}
        for rule, more in (("blade", 0.12), ("sections", 0.20)):
            pol, _ = sethydro.solved_polars(blades, table, SPEED, rule=rule)
            for lee in (5.0, 9.0):
                a = lattice.solve_viscous(blades, pol, SPEED, lee,
                                          mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH).loads
                b = lattice.solve_viscous(blades, old, SPEED, lee,
                                          mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH).loads
                assert a["left"].cl == pytest.approx(b["left"].cl, rel=more, abs=0.02)
                assert abs(a["left"].cl) >= abs(b["left"].cl) - 0.02


def test_the_outside_fin_of_a_set_holds_past_its_mark_on_the_blade_reading():
    sp = dataclasses.replace(_set(FinConfig.TWIN), side=_thick_side())
    with sethydro.outside_fin_rule("blade"):
        k = sethydro.knee(sp, SPEED)
        at = k.lower_by_fin_deg["left"]
        assert 1.0 < at < k.leeway_deg
        f1 = sethydro.point(sp, SPEED, at + 1.5).force_n["left"]
        f2 = sethydro.point(sp, SPEED, at + 4.0).force_n["left"]
        assert f2 == pytest.approx(f1, rel=0.05)
        # and the solve at the knee has about what the fin is credited with
        assert sethydro.point(sp, SPEED, k.leeway_deg).force_n["left"] == pytest.approx(
            k.credited_n["left"], rel=0.10)
    # as measured sections are read the fin carries on past that mark, and the hold does
    # not count it: the credit is the same, the solve at the knee has more
    ks = sethydro.knee(sp, SPEED)
    assert ks.credited_n["left"] == pytest.approx(k.credited_n["left"], rel=0.05)
    assert abs(sethydro.point(sp, SPEED, ks.leeway_deg).force_n["left"]) \
        >= abs(ks.credited_n["left"]) * 0.95
