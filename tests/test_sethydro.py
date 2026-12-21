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
    assert "shortfall_turn_drag" in m
    sp = O.set_with(_side(), rider)
    p = sethydro.point(sp, SPEED, m["set_leeway_turn_deg"])
    assert m["turn_drag_n"] == pytest.approx(
        turn_force_n(60.0, 48.0) * p.total_drag_n / p.total_force_n, rel=1e-6)
    # The turn's force is solved WHERE THE SET MAKES IT: past its knee for a set that holds
    # under 1, as far as a loaded strip is inside its section's attached range. Until
    # 2026-12-07 the cap was the knee: a set that held under 1 was priced at its knee's lift
    # over drag, and every search parked the outside fin's let-go just behind it.
    k = sethydro.knee(sp, SPEED)
    assert k.limit_leeway_deg > k.leeway_deg
    assert m["set_leeway_turn_deg"] <= k.limit_leeway_deg + 1e-3   # points are keyed in mdeg
    assert m["hold_ratio"] < 1.0 and m["set_leeway_turn_deg"] > k.leeway_deg
    # ... the force itself where the set makes it by then, else the set at that cap
    assert (p.total_force_n == pytest.approx(turn_force_n(60.0, 48.0), rel=0.011)
            or m["set_leeway_turn_deg"] == pytest.approx(k.limit_leeway_deg, abs=2e-3))
    at_knee = sethydro.point(sp, SPEED, k.leeway_deg)
    old_price = turn_force_n(60.0, 48.0) * at_knee.total_drag_n / at_knee.total_force_n
    assert m["turn_drag_n"] > old_price
    # the strip that sets the knee is at KNEE_FRACTION of its limit there and at the whole
    # of it at the cap: along one line, so the two leeways are in that proportion from where
    # the strip carries nothing
    assert k.limit_leeway_deg < k.leeway_deg / bladehydro.KNEE_FRACTION + 6.0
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


def test_a_search_handed_a_set_starts_at_its_fins_and_keeps_what_it_cannot_better(monkeypatch):
    # A search that goes round on its own result (bench/configs/set_search.py): the side
    # fin starts with its camber, the centre search starts at the set's centre, and a
    # centre that serves the set worse than the one handed in is not taken.
    from fingen import optimize as O
    side, centre = _side(camber=0.025), _centre()
    rider = _rider(FinConfig.THRUSTER,
                   set_context=FinSetParams(config=FinConfig.THRUSTER, center=centre))
    lo, hi = O._CAMBER_BOUNDS
    assert O.start_from(side)[:-1] == O._fin_to_sliders(side)
    assert O.start_from(side)[-1] == pytest.approx((0.025 - lo) / (hi - lo))
    starts: list = []

    def stub(rider, x0, sigma0, **kw):
        starts.append((kw.get("rear_member", False), list(x0)))
        x = np.asarray(x0, dtype=float)
        if kw.get("rear_member"):
            x = np.full(len(x0), 0.02)           # a sliver of a centre fin
        return x, 0.0, [0.0], 1

    monkeypatch.setattr(O, "_run_cma", stub)
    out = O.optimize(rider, budget_evals=9, seed=0, workers=1, x0=O.start_from(side))
    assert starts[0] == (False, O.start_from(side))          # camber where the start has it
    assert starts[1] == (True, O._fin_to_sliders(centre))    # the set's own centre
    assert out.center == centre and out.fin_set.center == centre
    with_it = O.evaluate(out.fin, dataclasses.replace(rider, set_context=out.fin_set))
    assert out.result.objective == pytest.approx(with_it.objective)
    with pytest.raises(ValueError):
        O.optimize(rider, budget_evals=9, x0=[0.5] * 5)


def test_a_built_fin_s_two_settings_travel_with_the_rider():
    # a worker's policy for a quiz job: the least camber the search may take and how the
    # outside fin is read. Fields of the rider, so that a process pool has them too.
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    held = dataclasses.replace(rider, camber_min=0.02)
    assert O.camber_range(rider) == (0.0, 0.05) and O.camber_range(held) == (0.02, 0.05)
    assert O.camber_range(held, FoilFamily.SYMMETRIC) is False       # the centre has no gene
    x = np.array([*O._x0_sliders(FinConfig.THRUSTER), 0.0])
    low = O._decode(x, FinConfig.THRUSTER, use_offsets=False, use_grooves=False,
                    camber=O.camber_range(held))
    assert low.foil.camber_ratio == pytest.approx(0.02)
    fin = _side(camber=0.035)
    assert O.start_from(fin, held)[-1] == pytest.approx((0.035 - 0.02) / 0.03)
    assert O.start_from(fin, rider)[-1] == pytest.approx(0.035 / 0.05)
    assert O.start_from(fin)[-1] == pytest.approx(0.035 / 0.05)
    # the reading: each good at the worse of the two, without the environment
    assert sethydro.readings("worse") == sethydro.OUTSIDE_FIN_RULES
    assert sethydro.readings("blade") == ("blade",)
    both = O.evaluate(fin, dataclasses.replace(rider, outside_fin_rule="worse"))
    one = {r: O.evaluate(fin, dataclasses.replace(rider, outside_fin_rule=r))
           for r in sethydro.OUTSIDE_FIN_RULES}
    assert both.margins["turn_drag_n"] == pytest.approx(
        max(e.margins["turn_drag_n"] for e in one.values()))
    assert both.objective >= max(e.objective for e in one.values()) - 1e-9
    assert O.evaluate(fin, rider).objective == pytest.approx(one["sections"].objective)
    for bad in ({"camber_min": 0.06}, {"outside_fin_rule": "strips"}):
        with pytest.raises(ValueError):
            dataclasses.replace(rider, **bad)


def test_a_set_is_designed_from_the_rider_alone(monkeypatch):
    # a quiz job has no result file to start a search from: design_set carries its own
    # starts (the template side fin at two depths and two cambers, a deep template centre),
    # searches each, and refines the two best with both fins at once
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    starts = O.cold_starts(rider)
    assert [(s.outline.depth, round(s.foil.camber_ratio, 3)) for _, s, _ in starts] == [
        (115.0, 0.03), (100.0, 0.022), (100.0, 0.042), (135.0, 0.022), (135.0, 0.042)]
    assert all(c.outline.depth == 140.0 and c.foil.family is FoilFamily.SYMMETRIC
               for _, _, c in starts)
    calls: list = []
    scores = iter([0.6, 0.5, -0.2, 0.1, 0.3])

    def fake_optimize(r, budget_evals, seed, workers, x0, sigma, progress):
        calls.append(("start", r.set_context.center.outline.depth, x0[-1], sigma, budget_evals))
        side = O._decode(np.asarray(x0), r.config, use_offsets=False, use_grooves=False,
                         tabs=r.tabs, camber=True)
        res = O.evaluate(side, r)
        res = dataclasses.replace(res, objective=next(scores), feasible=True)
        centre = r.set_context.center
        return O.OptimizationResult(
            fin=side, result=res, rider=r, history=[], stage_boundary=0, n_evals=1, seed=seed,
            grooves_enabled=False, center=centre, center_result=res,
            fin_set=O.set_with(side, r))

    def fake_joint(r, budget_evals, seed, workers, start, sigma, progress=None):
        calls.append(("refine", start[0].outline.depth, start[0].foil.camber_ratio, sigma))
        res = dataclasses.replace(O.evaluate(start[0], r), objective=-0.25, feasible=True)
        return O.OptimizationResult(
            fin=start[0], result=res, rider=r, history=[], stage_boundary=0, n_evals=1,
            seed=seed, grooves_enabled=False, center=start[1], center_result=res,
            fin_set=O.set_with(start[0], r))

    monkeypatch.setattr(O, "optimize", fake_optimize)
    monkeypatch.setattr(O, "optimize_joint", fake_joint)
    seen: list = []
    out = O.design_set(rider, budget_evals=10, seed=0, workers=1, progress=seen.append,
                       level_within=0.0)
    assert O.REFINE_STARTS == 2
    assert [c[0] for c in calls] == ["start"] * 5 + ["refine"] * 3
    assert out.alternative is None and out.kinds is None
    assert all(c[1] == 140.0 and c[3] == O.COLD_START_SIGMA and c[4] == 10 for c in calls[:5])
    # the third start scored best (-0.2): it is refined first, at the narrow width
    assert calls[5][1] == pytest.approx(100.0, abs=0.5) and calls[5][3] == O.REFINE_SIGMA
    assert calls[5][2] == pytest.approx(0.042, abs=1e-3)
    # then the second best (the fourth, 0.1); its refinement gained more than a tenth of a
    # felt step, so it is run again
    assert all(c[1] == pytest.approx(135.0, abs=0.5) and c[3] == O.REFINE_SIGMA
               and c[2] == pytest.approx(0.022, abs=1e-3) for c in calls[6:])
    assert out.best.result.objective == -0.25
    assert [round(row["objective"], 2) for row in out.ledger] == [
        0.6, 0.5, -0.2, 0.1, 0.3, -0.25, -0.25, -0.25]
    assert [row["start"] for row in out.ledger[5:]] == [
        "the best, both fins at once", "the second best, both fins at once",
        "the second best, both fins at once, again"]
    assert all(row["n_evals"] == 1 and row["wall_s"] >= 0.0 for row in out.ledger)
    for config in (FinConfig.TWIN, FinConfig.QUAD, FinConfig.SINGLE):
        with pytest.raises(ValueError):
            O.design_set(_rider(config), budget_evals=10)

    # a refinement is run again while it still moves the design: by more than a tenth of
    # a felt step, or from outside the gates to inside them; never more than REFINE_MOST
    # (read here on one refined start)
    def run(passes, start_inside=True):
        scores2, n = iter([0.6, 0.5, 0.4, 0.1, 0.3]), {"k": 0}

        def start(r, budget_evals, seed, workers, x0, sigma, progress):
            out = fake_optimize(r, budget_evals, seed, workers, x0, sigma, progress)
            res = dataclasses.replace(out.result, objective=next(scores2),
                                      feasible=start_inside)
            return dataclasses.replace(out, result=res, center_result=res)

        def joint(r, budget_evals, seed, workers, start, sigma, progress=None):
            out = fake_joint(r, budget_evals, seed, workers, start, sigma)
            score, inside = passes[min(n["k"], len(passes) - 1)]
            n["k"] += 1
            res = dataclasses.replace(out.result, objective=score, feasible=inside)
            return dataclasses.replace(out, result=res, center_result=res)

        monkeypatch.setattr(O, "optimize", start)
        monkeypatch.setattr(O, "optimize_joint", joint)
        d = O.design_set(rider, budget_evals=10, seed=0, workers=1, level_within=0.0,
                         refine_starts=1)
        return n["k"], d.best.result.objective, [row["start"] for row in d.ledger[5:]]

    scores = iter(lambda: 0.6, None)       # fake_optimize's own scores, replaced in `start`
    # a gain under a tenth: one refinement
    assert run([(0.05, True)])[:2] == (1, 0.05)
    # 0.3 gained, then 0.2, then 0.03: three, and the last one's design is kept
    assert run([(-0.2, True), (-0.4, True), (-0.43, True)])[:2] == (3, -0.43)
    assert run([(-0.2, True), (-0.4, True), (-0.43, True)])[2] == [
        "the best, both fins at once", "the best, both fins at once, again",
        "the best, both fins at once, again"]
    # from outside the gates to inside them counts as moving, whatever the score; a small
    # gain that stays outside does not
    assert run([(0.3, True), (0.28, True)], start_inside=False)[:2] == (2, 0.28)
    assert run([(0.05, False)], start_inside=False)[:2] == (1, 0.05)
    # a design that keeps moving is stopped
    assert run([(-k, True) for k in range(1, 9)])[0] == O.REFINE_MOST
    # a refinement that ends worse is not kept and ends the run
    assert run([(0.3, True)])[:2] == (1, 0.1)


def test_the_recipe_s_last_start_is_the_largest_side_fin_the_board_takes():
    # a rider whose turn asks for more fin than the board takes has most starts end outside
    # their gates; the 90 kg rider's job was refined from a place 0.7 to 0.8 of a felt step
    # behind a set on file until it had one start that ends inside its gates on both size
    # limits (bench/gates/README.md; bench/configs/forecast.txt, 2026-12-19 and 12-20)
    from fingen import optimize as O
    from fingen.params import TabSystem
    from fingen.sizing import anchor
    bare = _rider(FinConfig.THRUSTER)
    rider = dataclasses.replace(bare, tabs=TabSystem.CLICK_TAB)
    starts = O.cold_starts(rider)
    # it comes last: the five before it keep their seeds (seed + place in the list) and
    # end where they ended without it
    assert [n for n, _, _ in starts[:5]] == [n for n, _, _ in O.cold_starts(bare)]
    assert [(s.outline, s.foil) for _, s, _ in starts[:5]] == [
        (s.outline, s.foil) for _, s, _ in O.cold_starts(bare)]
    name, largest, centre = starts[5]
    assert len(starts) == 6 and name == O.LARGEST_START
    sheet = anchor(rider.weight_kg, rider.config, design_speed=rider.speed_ms,
                   bank_deg=rider.bank_deg, tabs=rider.tabs)
    assert largest.outline.depth == 140.0
    assert largest.outline.base == sheet.base_max_mm == pytest.approx(123.5)
    assert largest.outline.tip_width_ratio == 0.6
    assert largest.foil.camber_ratio == O.COLD_START_CAMBERS[0]
    assert centre == starts[0][2]
    assert O.size_limits(largest, rider) == ["depth", "base"]
    # a fin without tabs has no board-fit limit, so no largest fin either
    assert len(O.cold_starts(bare)) == 5


def test_of_two_level_kinds_of_set_the_more_direct_is_the_design(monkeypatch):
    # decided 2026-12-17: a low and a tall side fin end within a tenth of a felt step for
    # the test rider, and which a job returned was the luck of its starts. Two sets are of
    # two kinds where a rider would feel one as the more direct: ahead by more than
    # KIND_APART in the response or in the roll damping as placed, not behind by as much
    # in the other. Where the job found a set of the more direct kind than the design it
    # would return, not far behind it, that set is refined too, held to its kind; it is
    # the design where the two end within KIND_LEVEL, and the other is kept beside it
    # (the rule is read here with one start refined; with two, below)
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    low, tall = (34.0, 1.0), (42.0, 1.5)

    def run(starts, refined, **kw):
        ends, calls = iter(starts), []

        def with_(out, score, feel, inside=True):
            res = dataclasses.replace(out.result, objective=score, feasible=inside, margins={
                **out.result.margins, **dict(zip(O.SET_TASTES, feel, strict=True))})
            return dataclasses.replace(out, result=res, center_result=res)

        def start(r, budget_evals, seed, workers, x0, sigma, progress):
            side = O._decode(np.asarray(x0), r.config, use_offsets=False, use_grooves=False,
                             tabs=r.tabs, camber=True)
            out = O.OptimizationResult(
                fin=side, result=O.evaluate(side, r), rider=r, history=[], stage_boundary=0,
                n_evals=1, seed=seed, grooves_enabled=False, center=r.set_context.center,
                fin_set=O.set_with(side, r))
            return with_(out, *next(ends))

        def joint(r, budget_evals, seed, workers, start, sigma, progress=None):
            depth = round(start[0].outline.depth)
            calls.append(depth)
            out = O.OptimizationResult(
                fin=start[0], result=O.evaluate(start[0], r), rider=r, history=[],
                stage_boundary=0, n_evals=1, seed=seed, grooves_enabled=False,
                center=start[1], fin_set=O.set_with(start[0], r))
            return with_(out, *refined[depth])

        monkeypatch.setattr(O, "optimize", start)
        monkeypatch.setattr(O, "optimize_joint", joint)
        return O.design_set(rider, budget_evals=10, seed=0, workers=1,
                            **{"refine_starts": 1, **kw}), calls

    # the starts: the template (115 mm), 100 mm twice, 135 mm twice. The low fin scores
    # best (0.04); three tall ones are more direct and not far behind. Refined, the tall
    # one answers less directly than its start did and is still the tall kind (its roll)
    starts = [(0.30, (41.0, 1.5)), (0.04, low), (0.25, (35.0, 1.0)), (0.18, tall),
              (0.22, (41.5, 1.5))]
    d, calls = run(starts, {100: (0.04, low), 135: (0.10, (38.0, 1.5))})
    assert calls == [100, 135]                # the best, then the best of the tall kind
    assert d.best.fin.outline.depth == pytest.approx(135.0, abs=0.5)
    assert d.best.result.objective == 0.10
    assert d.alternative.result.objective == 0.04
    assert d.kinds["level"] and d.kinds["chosen"] == "the more direct kind"
    assert d.kinds["apart"] == O.KIND_APART
    assert d.kinds["best"]["response_n_per_deg"] == 34.0
    assert d.kinds["more_direct"] == {
        "score": 0.10, "response_n_per_deg": 38.0, "set_roll_damping_nm_s": 1.5,
        "side_depth_mm": pytest.approx(135.0, abs=0.5),
        "side_camber": pytest.approx(0.022, abs=1e-3), "as_found": False}
    assert [row["start"] for row in d.ledger[5:]] == [
        "the best, both fins at once", "the more direct kind, both fins at once"]
    assert [row["response_n_per_deg"] for row in d.ledger] == [
        41.0, 34.0, 35.0, 42.0, 41.5, 34.0, 38.0]
    assert [row["set_roll_damping_nm_s"] for row in d.ledger] == [
        1.5, 1.0, 1.0, 1.5, 1.5, 1.0, 1.5]
    # refined, the tall one ends more than a quarter of a felt step behind: not level,
    # the better score is the design and the tall one is the alternative
    behind = [(0.50, (41.0, 1.5)), (0.04, low), (0.25, (35.0, 1.0)), (0.45, tall),
              (0.52, (41.5, 1.5))]
    d, calls = run(behind, {100: (0.04, low), 135: (0.31, tall)})
    assert calls == [100, 135, 135] and d.best.result.objective == 0.04
    assert not d.kinds["level"] and d.kinds["chosen"] == "the best"
    assert d.alternative.result.objective == 0.31
    # a refinement that ends worse than its start leaves the start, which is level here
    d, calls = run(starts, {100: (0.04, low), 135: (0.31, tall)})
    assert calls == [100, 135] and d.best.result.objective == 0.18 and d.kinds["level"]
    # the more direct one ends better outright
    d, _ = run(starts, {100: (0.04, low), 135: (-0.05, tall)})
    assert d.best.result.objective == -0.05 and d.kinds["level"]
    # the more direct one's refinement leaves its kind (a better score, at the low fin):
    # in the ledger, not taken; the set stands as its start found it
    d, calls = run(starts, {100: (0.04, low), 135: (0.02, (34.5, 1.0))})
    assert calls == [100, 135] and d.ledger[-1]["left_its_kind"]
    assert d.best.result.objective == 0.18 and d.kinds["level"]
    assert d.alternative.result.objective == 0.04
    # the rule is read on the design, not on the best start. The best start is a tall
    # set and its refinement ends at the low kind: the start is the more direct set the
    # job found, level with what it was refined to, and stands as it was found
    tall_first = [(0.30, (41.0, 1.5)), (0.50, low), (0.55, (35.0, 1.0)), (0.18, tall),
                  (0.32, (41.5, 1.5))]
    d, calls = run(tall_first, {135: (0.05, low)})
    assert calls == [135, 135]                # the gain was worth a second refinement
    assert d.best.result.objective == 0.18 and d.kinds["more_direct"]["as_found"]
    assert d.kinds["level"] and d.alternative.result.objective == 0.05
    assert [row["start"] for row in d.ledger[5:]] == [
        "the best, both fins at once", "the best, both fins at once, again"]
    # ... and where that start is not level with it, the refined design is the job's
    far_first = [(0.60, (41.0, 1.5)), (0.70, low), (0.75, (35.0, 1.0)), (0.45, tall),
                 (0.62, (41.5, 1.5))]
    d, _ = run(far_first, {135: (0.05, low)})
    assert d.best.result.objective == 0.05 and not d.kinds["level"]
    assert d.kinds["more_direct"]["as_found"] and d.alternative.result.objective == 0.45
    # the best's refinement ends at the more direct kind itself: nothing is left to weigh
    d, calls = run(starts, {100: (0.03, (41.0, 1.5)), 135: (0.10, tall)})
    assert calls == [100] and d.best.result.objective == 0.03 and d.kinds is None
    # a refinement never trades a design inside its gates for one outside them, so both
    # are inside here; the choice itself still ranks the gates first
    d, _ = run(starts, {100: (0.04, low), 135: (0.10, tall)})
    outside = dataclasses.replace(d.alternative, result=dataclasses.replace(
        d.alternative.result, objective=-1.0, feasible=False))
    assert O._level_choice(d.best, outside, O.KIND_LEVEL) == (d.best, False)
    assert O._level_choice(outside, d.best, O.KIND_LEVEL) == (d.best, False)
    # nothing more direct than the best; or only far behind it; or sets a rider would
    # not tell apart (the tall sets of three seeds: 11 % in response, 5 % in roll); or
    # one more direct in the tail and as much quicker in roll (no such pair was decided
    # on); or the more direct ones outside their gates: one refinement, as before
    for ends in ([(0.30, (41.0, 1.5)), (0.24, low), (0.25, (35.0, 1.0)), (0.04, tall),
                  (0.22, (41.5, 1.5))],
                 [(0.60, (41.0, 1.5)), (0.04, low), (0.25, (35.0, 1.0)), (0.58, tall),
                  (0.62, (41.5, 1.5))],
                 [(0.30, (36.0, 1.05)), (0.04, low), (0.25, (35.0, 1.0)), (0.18, (37.7, 1.05)),
                  (0.22, (36.0, 1.1))],
                 [(0.30, (42.0, 0.85)), (0.04, low), (0.25, (35.0, 1.0)), (0.18, (42.0, 0.8)),
                  (0.22, (41.5, 0.8))],
                 [(0.30, (41.0, 1.5), False), (0.04, low), (0.25, (35.0, 1.0)),
                  (0.18, tall, False), (0.22, (41.5, 1.5), False)]):
        d, calls = run(ends, {100: (0.04, low), 135: (0.04, tall)})
        assert len(calls) == 1 and d.alternative is None and d.kinds is None
    # the rule switched off: the best score alone
    d, calls = run(starts, {100: (0.04, low), 135: (0.10, tall)}, level_within=0.0)
    assert calls == [100] and d.best.result.objective == 0.04 and d.kinds is None

    # --- the two best starts refined (REFINE_STARTS, 2026-12-21) ---
    # which start is the best as found is decided by little, and what a refinement
    # gains is not: the 75 kg rider's job (bench/configs/forecast.txt, run 27) had a
    # start ahead by 0.013 whose refinement did not move, and behind it the template
    # start, whose refinement gains a quarter of a felt step. Both are refined; the
    # better end is the design.
    close = [(1.466, tall), (1.470, tall), (2.146, tall), (1.453, (42.0, 1.5)),
             (1.558, tall)]
    d, calls = run(close, {135: (1.453, tall), 115: (1.215, tall)}, refine_starts=2)
    assert calls == [135, 115, 115]           # the second one moved: run again
    assert d.best.result.objective == 1.215 and d.kinds is None
    assert d.best.fin.outline.depth == pytest.approx(115.0, abs=0.5)
    assert [row["start"] for row in d.ledger[5:]] == [
        "the best, both fins at once", "the second best, both fins at once",
        "the second best, both fins at once, again"]
    d, calls = run(close, {135: (1.453, tall), 115: (1.215, tall)}, refine_starts=1)
    assert calls == [135] and d.best.result.objective == 1.453
    # a start outside its gates is refined after every start inside them
    gated = [(0.30, tall, False), (0.60, tall), (0.90, tall), (0.20, tall, False),
             (0.70, tall)]
    d, calls = run(gated, {100: (0.55, tall), 135: (0.65, tall)}, refine_starts=2)
    assert calls == [100, 135] and d.best.result.objective == 0.55
    # with the two-kinds rule: the second refined set is one the job found. Where it is
    # of the more direct kind and level with the design, it is the design as it stands
    # (no third refinement of a set that was refined already) ...
    d, calls = run(starts, {100: (0.04, low), 135: (0.10, (38.0, 1.5))}, refine_starts=2)
    assert calls == [100, 135]
    assert d.best.result.objective == 0.10 and d.kinds["chosen"] == "the more direct kind"
    assert not d.kinds["more_direct"]["as_found"] and d.alternative.result.objective == 0.04
    # ... and where its refinement left the more direct kind, the start it began from
    # stands as it was found, as the best's own start does
    d, calls = run(starts, {100: (0.04, low), 135: (0.02, (34.5, 1.0))}, refine_starts=2)
    assert calls == [100, 135, 135]           # free, it gained 0.16: run again
    assert d.best.result.objective == 0.18 and d.kinds["more_direct"]["as_found"]
    assert d.alternative.result.objective == 0.02
    # a more direct set that was not among the two refined is refined held to its kind
    third = [(0.30, (41.0, 1.5)), (0.04, low), (0.06, (35.0, 1.0)), (0.18, tall),
             (0.22, (41.5, 1.5))]
    d, calls = run(third, {100: (0.04, low), 135: (0.10, tall)}, refine_starts=2)
    assert calls == [100, 100, 135] and d.best.result.objective == 0.10
    assert [row["start"] for row in d.ledger[5:]] == [
        "the best, both fins at once", "the second best, both fins at once",
        "the more direct kind, both fins at once"]


def test_the_response_of_a_set_is_read_where_it_answers_less_directly():
    # found 2026-12-17: on both readings of the outside fin the working point came with
    # the reading that had the larger drag at the TURN's force, so one set's response read
    # 37.8 or 42.0 N per degree as its two turn drags differed by 0.01 N either way. A
    # cambered side fin on a short base passes its lower mark on the outside of the turn
    # before the working force; there the readings are apart and the response is the
    # lesser of the two, with both on file
    from fingen import optimize as O
    side = FinParams(
        outline=OutlineParams(depth=138.4, base=107.2, sweep=13.6, tip_width_ratio=0.295,
                              le_fullness=0.83, te_shape=-0.10),
        foil=FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=0.148,
                        camber_ratio=0.0405), thickness_tip_factor=0.78)
    centre = FinParams(
        outline=OutlineParams(depth=139.9, base=104.0, sweep=20.6, tip_width_ratio=0.47,
                              le_fullness=0.73, te_shape=0.02),
        foil=FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=0.087),
        thickness_tip_factor=0.88)
    rider = _rider(FinConfig.THRUSTER,
                   set_context=FinSetParams(config=FinConfig.THRUSTER, center=centre))
    one = {r: O.evaluate(side, dataclasses.replace(rider, outside_fin_rule=r)).margins
           for r in sethydro.OUTSIDE_FIN_RULES}
    answers = {r: m["response_n_per_deg"] for r, m in one.items()}
    assert max(answers.values()) > 1.05 * min(answers.values())   # or this says nothing
    both = O.evaluate(side, dataclasses.replace(rider, outside_fin_rule="worse")).margins
    assert both["response_n_per_deg"] == pytest.approx(min(answers.values()))
    assert both["set_leeway_work_deg"] == pytest.approx(
        max(m["set_leeway_work_deg"] for m in one.values()))
    for rule, v in answers.items():
        assert both[f"response_{rule}_n_per_deg"] == pytest.approx(v)
    # a band is held on both readings: "at most" by the most direct, "at least" by the
    # least. (Held on the one reported number, a search asked for a looser tail found
    # sets loose on one reading and stiffer than the balanced set on the other.)
    built = dataclasses.replace(rider, outside_fin_rule="worse")
    plain = O.evaluate(side, built).objective
    least, most = min(answers.values()), max(answers.values())
    middle = 0.5 * (least + most)
    at_most = O.evaluate(side, dataclasses.replace(built, taste_bands={
        "response_n_per_deg": (1e-6, middle)})).objective
    at_least = O.evaluate(side, dataclasses.replace(built, taste_bands={
        "response_n_per_deg": (middle, 1e6)})).objective
    assert at_most - plain == pytest.approx((most - middle) / middle / O.TASTE_STEP, rel=1e-6)
    assert at_least - plain == pytest.approx((middle - least) / middle / O.TASTE_STEP, rel=1e-6)
    inside = O.evaluate(side, dataclasses.replace(built, taste_bands={
        "response_n_per_deg": (0.99 * least, 1.01 * most)})).objective
    assert inside == pytest.approx(plain)
    # ... and so is what a result says was reached: this set is not "at most" its own
    # reported response, and the multiple it reports for a looser tail is the stiffer one
    res = O.OptimizationResult(
        fin=side, result=O.evaluate(side, built), rider=built, history=[], stage_boundary=0,
        n_evals=1, seed=0, grooves_enabled=False, center=centre,
        fin_set=O.set_with(side, built))
    ref = res.result.margins["response_n_per_deg"]
    achieved, reached = O.set_feel(res, res, {"response_n_per_deg": (1e-6 * ref, ref)})
    assert not reached["response_n_per_deg"]
    assert achieved["response_n_per_deg"] == pytest.approx(most / least)
    achieved, reached = O.set_feel(res, res, {"response_n_per_deg": (ref, 1e6 * ref)})
    assert reached["response_n_per_deg"] and achieved["response_n_per_deg"] == 1.0
    assert O.set_feel(res, res, {})[1] == {"response_n_per_deg": True,
                                           "set_roll_damping_nm_s": True}


def test_the_blade_is_read_in_the_rider_s_own_hardest_turn():
    # decided 2026-12-17, the tab's treatment for the blade: the bending gate takes the
    # same peak-event load the tab gate took. What the blade has to carry is the riding:
    # the load the tab is read at, against the print's wet strength with no factor in it.
    from fingen import optimize as O
    from fingen import sizing
    from fingen.params import TabParams, TabSystem
    tabs = TabParams(system=TabSystem.CLICK_TAB)
    side = dataclasses.replace(_side(camber=0.025), tabs=tabs, outline=OutlineParams(
        depth=100.0, base=112.0, sweep=22.0, tip_width_ratio=0.5))
    centre = dataclasses.replace(_centre(), tabs=tabs, outline=OutlineParams(
        depth=130.0, base=110.0, sweep=24.0, tip_width_ratio=0.4))
    rider = dataclasses.replace(_rider(FinConfig.THRUSTER), tabs=TabSystem.CLICK_TAB,
                                tab_sf_min=None)
    _, a, b, _ = O.joint_results(side, centre, rider)
    wet = sizing._MATERIAL_ALLOW_MPA["ppa-cf"] * sizing.STRUCTURAL_SF
    for res, fin in ((a, side), (b, centre)):
        m, fl = res.margins, res.flex
        load = m["tab_turn_load_n"]
        stress = max(sizing.base_bending_stress_mpa(fin, load),
                     fl.stress_max_roll_mpa * load / fl.root_shear_roll_n)
        assert m["blade_turn_sf"] == pytest.approx(wet / stress)
        assert m["blade_break_load_n"] == pytest.approx(load * m["blade_turn_sf"])
        # the peak-load reading is in the margins as the gate takes it; the turn's own
        # has no factor of 2 and a smaller load
        assert m["stress_sf_worst"] <= min(m["stress_sf"], m["stress_sf_roll"]) + 1e-9
        assert m["blade_turn_sf"] > 2.0 * m["stress_sf_worst"]
        # the tab is the fuse: it lets go before the blade
        assert m["blade_turn_sf"] > m["tab_turn_sf"]
        assert "blade_turn_sf" not in res.penalties
    ask = a.margins["blade_turn_sf"] * 1.25
    held = dataclasses.replace(rider, blade_turn_sf_min=ask)
    _, a2, b2, _ = O.joint_results(side, centre, held)
    assert a2.penalties["blade_turn_sf"] == pytest.approx(0.2) and not a2.feasible
    assert any("the blade holds" in line for line in a2.issues)
    assert ("blade_turn_sf" in b2.penalties) == (b.margins["blade_turn_sf"] < ask)
    assert "blade_turn_sf" not in O._SET_PENALTIES
    # the peak-load gate can be reported without gating, as the tab's
    thin = dataclasses.replace(side, foil=dataclasses.replace(side.foil, thickness_ratio=0.05))
    peak = dataclasses.replace(rider, stress_sf_min=a.margins["stress_sf_worst"] * 4.0)
    assert "stress" in O.joint_results(thin, centre, peak)[1].penalties
    free = O.joint_results(thin, centre, dataclasses.replace(peak, stress_sf_min=None))[1]
    assert "stress" not in free.penalties
    assert not any("bending SF" in line for line in free.issues)
    for bad in ({"blade_turn_sf_min": 0.0}, {"stress_sf_min": 0.0}):
        with pytest.raises(ValueError):
            dataclasses.replace(rider, **bad)


def test_the_set_s_response_is_a_taste_a_rider_can_be_held_to():
    # side force per degree of slip at the working force: read on the placed set, banded
    # like the other tastes, one felt step per 30 % outside the band
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    fin = _side()
    e = O.evaluate(fin, rider)
    resp = e.margins["response_n_per_deg"]
    slip = e.margins["set_leeway_work_deg"]
    assert resp == pytest.approx(
        sethydro.point(O.set_with(fin, rider), SPEED, slip).total_force_n / slip, rel=1e-6)
    assert 15.0 < resp < 80.0
    inside = O.evaluate(fin, dataclasses.replace(
        rider, taste_bands={"response_n_per_deg": (0.9 * resp, 1.1 * resp)}))
    assert inside.objective == pytest.approx(e.objective)
    above = O.evaluate(fin, dataclasses.replace(
        rider, taste_bands={"response_n_per_deg": (1.3 * resp, 2.0 * resp)}))
    assert above.objective - e.objective == pytest.approx(
        (1.3 - 1.0) / 1.3 / O.TASTE_STEP, rel=1e-6)
    # a taste of the set: a one-blade model has no slip to read it at
    with pytest.raises(ValueError):
        O.evaluate(fin, dataclasses.replace(rider, hydro_model="lattice-knee",
                                            taste_bands={"response_n_per_deg": (30.0, 40.0)}))
    with pytest.raises(ValueError):
        dataclasses.replace(rider, taste_bands={"snap": (1.0, 2.0)})


def test_the_quiz_s_feel_on_the_placed_set_is_relative_to_the_balanced_set(monkeypatch):
    # decided 2026-12-17: the balanced set is the direct kind, and a looser tail or a
    # quicker roll is asked relative to it. On the set the tail is the side force per
    # degree of slip, the roll the damping of the set as placed; the recipe runs for the
    # rider, then again held to the bands the multiples make of the first run's set
    from fingen import optimize as O
    from fingen.roll import roll_set_report
    rider = _rider(FinConfig.THRUSTER)
    fin, centre = _side(), _centre()
    in_set = dataclasses.replace(rider, set_context=O.set_with(centre, rider, rear_member=True))
    e = O.evaluate(fin, in_set)
    placed = roll_set_report(O.set_with(fin, in_set), SPEED).roll_damping_nm_s
    assert e.margins["set_roll_damping_nm_s"] == pytest.approx(placed)
    # the set as placed, not the side blade with the template's centre
    other = dataclasses.replace(centre, outline=dataclasses.replace(centre.outline, depth=140.0))
    deeper = O.evaluate(fin, dataclasses.replace(rider, set_context=O.set_with(
        other, rider, rear_member=True)))
    assert deeper.margins["set_roll_damping_nm_s"] > 1.05 * placed
    assert deeper.margins["roll_set_damping_nm_s"] == pytest.approx(
        e.margins["roll_set_damping_nm_s"])
    assert O.SET_TASTES == ("response_n_per_deg", "set_roll_damping_nm_s")
    held = O.evaluate(fin, dataclasses.replace(in_set, taste_bands={
        "set_roll_damping_nm_s": (1e-6, 0.8 * placed)}))
    assert held.objective - e.objective == pytest.approx(0.25 / O.TASTE_STEP, rel=1e-6)

    runs: list = []

    def result(response, roll, score):
        res = dataclasses.replace(e, objective=score, feasible=True, margins={
            **e.margins, "response_n_per_deg": response, "set_roll_damping_nm_s": roll})
        return O.OptimizationResult(
            fin=fin, result=res, rider=in_set, history=[], stage_boundary=0, n_evals=1,
            seed=0, grooves_enabled=False, center=centre, center_result=res,
            fin_set=O.set_with(fin, in_set))

    levels: list = []

    extra: list = []

    def fake_design_set(r, budget_evals, seed, workers, progress, between,
                        level_within=O.KIND_LEVEL, starts=None, start_depth_max=None):
        runs.append(r.taste_bands)
        levels.append(level_within)
        extra.append((None if starts is None else [n for n, _, _ in starts],
                      start_depth_max))
        if progress is not None:
            progress(O.OptimizeProgress(stage="start 1 of 5: outline", evals_done=60,
                                        evals_budget=180, best_objective=0.5, best_fin=fin))
        best = result(42.0, 1.5, 0.1) if r.taste_bands is None else result(34.5, 1.2, 0.3)
        return O.SetDesign(best=best, ledger=[])

    monkeypatch.setattr(O, "design_set", fake_design_set)
    seen: list = []
    out = O.design_set_with_tastes(rider, {"response_n_per_deg": 0.85,
                                           "set_roll_damping_nm_s": 0.7},
                                   budget_evals=30, progress=seen.append)
    assert runs[0] is None
    # the more direct of two level kinds is the balanced set's rule; a feel that was asked
    # for is searched on the score alone, or the rule would pull against a looser tail
    assert levels == [O.KIND_LEVEL, 0.0]
    # looser or quicker is the low kind's side: the second run has one start more, with
    # the low fin's proportions, held under the middle between the start depths while it
    # is searched
    assert extra[0] == (None, None)
    names, held = extra[1]
    assert names[:5] == [n for n, _, _ in O.cold_starts(rider)]
    assert names[5:] == ["100 mm, full outline, held low"]
    assert held == {"100 mm, full outline, held low": 117.5}
    assert runs[1]["response_n_per_deg"][1] == pytest.approx(0.85 * 42.0)     # at most
    assert runs[1]["set_roll_damping_nm_s"][1] == pytest.approx(0.7 * 1.5)
    assert out.reference == {"response_n_per_deg": 42.0, "set_roll_damping_nm_s": 1.5}
    assert out.chosen is out.tasted and out.tasted.best.result.objective == 0.3
    assert out.achieved["response_n_per_deg"] == pytest.approx(34.5 / 42.0)
    # the tail reached its band, the roll (0.8 of the balanced set's on 0.7 asked) did not
    assert out.reached == {"response_n_per_deg": True, "set_roll_damping_nm_s": False}
    assert [(p.stage.split(":")[0], p.evals_done, p.evals_budget) for p in seen] == [
        ("the balanced set", 60, 360), ("the feel asked for", 240, 360)]
    # nothing asked: one run, the balanced set
    runs.clear()
    seen.clear()
    plain = O.design_set_with_tastes(rider, {"response_n_per_deg": 1.01}, progress=seen.append)
    assert runs == [None] and plain.tasted is None and plain.chosen is plain.balanced
    assert plain.bands == {} and all(plain.reached.values()) and seen[0].evals_budget == 180
    # stiffer is "at least", and has the library's own starts
    extra.clear()
    stiff = O.design_set_with_tastes(rider, {"response_n_per_deg": 1.2})
    assert stiff.bands["response_n_per_deg"][0] == pytest.approx(1.2 * 42.0)
    assert extra[1] == (None, None)
    with pytest.raises(ValueError):
        O.design_set_with_tastes(rider, {"yaw_stiffness_nm_rad": 0.8})
    with pytest.raises(ValueError):
        O.design_set_with_tastes(dataclasses.replace(rider, taste_bands={
            "response_n_per_deg": (30.0, 40.0)}), {"response_n_per_deg": 0.8})


def test_a_given_centre_that_breaks_its_own_gate_is_not_kept(monkeypatch):
    # the centre handed in is kept where nothing found serves the set better, but its own
    # gates count: a tall centre whose tab does not carry it gives way to one that does
    from fingen import optimize as O
    from fingen.params import TabParams, TabSystem
    tabs = TabParams(system=TabSystem.CLICK_TAB)
    tall = dataclasses.replace(_centre(), tabs=tabs, outline=OutlineParams(
        depth=140.0, base=105.0, sweep=24.0, tip_width_ratio=0.59))
    short = dataclasses.replace(_centre(), tabs=tabs, outline=OutlineParams(
        depth=105.0, base=115.0, sweep=24.0, tip_width_ratio=0.45))
    rider = dataclasses.replace(
        _rider(FinConfig.THRUSTER), tabs=TabSystem.CLICK_TAB, tab_sf_min=1.0,
        set_context=FinSetParams(config=FinConfig.THRUSTER, center=tall))
    side = dataclasses.replace(_side(camber=0.025), tabs=tabs, outline=OutlineParams(
        depth=100.0, base=110.0, sweep=25.0, tip_width_ratio=0.6))
    in_set = dataclasses.replace(rider, set_context=O.set_with(side, rider))
    gate = {name: O.evaluate(c, in_set, rear_member=True) for name, c in
            (("tall", tall), ("short", short))}
    assert "tab_sf" in gate["tall"].penalties and "tab_sf" not in gate["short"].penalties
    assert O._own_penalty(gate["tall"]) > 1.0 and O._own_penalty(gate["short"]) == 0.0

    def stub(rider, x0, sigma0, **kw):
        x = np.asarray(O._fin_to_sliders(short) if kw.get("rear_member") else x0, dtype=float)
        return x, 0.0, [0.0], 1

    monkeypatch.setattr(O, "_run_cma", stub)
    out = O.optimize(rider, budget_evals=9, seed=0, workers=1, x0=O.start_from(side, rider))
    assert out.center.outline.depth == pytest.approx(105.0, abs=0.5)
    assert out.center_result.feasible or "tab_sf" not in out.center_result.penalties


def test_both_fins_of_a_set_can_be_searched_at_once(monkeypatch):
    # optimize() searches the side fin in a set that still has a template centre; where the
    # score has two basins that order decides (bench/configs/README.md, the mid turn on the
    # worse reading). optimize_joint scores every candidate as the set both blades make.
    from fingen import optimize as O
    side, centre = _side(camber=0.025), _centre()
    rider = _rider(FinConfig.THRUSTER)
    score, a, b, fin_set = O.joint_results(side, centre, rider)
    assert fin_set.side == side and fin_set.center == centre
    in_set = dataclasses.replace(rider, set_context=fin_set)
    assert a.objective == pytest.approx(O.evaluate(side, in_set).objective)
    own = sum(v for k, v in b.penalties.items() if k not in O._SET_PENALTIES)
    assert score == pytest.approx(a.objective + O.PENALTY_WEIGHT * own)
    seen: list = []

    def stub(rider, x0, sigma0, **kw):
        seen.append((list(x0), kw["joint_first"], sigma0))
        return np.full(len(x0), 0.02), O.DECODE_PENALTY, [O.DECODE_PENALTY], 1

    monkeypatch.setattr(O, "_run_cma", stub)
    out = O.optimize_joint(rider, budget_evals=5, seed=0, workers=1, start=(side, centre),
                           sigma=0.08)
    # nine genes for the cambered side fin, eight for the symmetric centre, the start's own,
    # at the width asked for (the library's quarter of the box otherwise)
    assert seen == [([*O.start_from(side), *O._fin_to_sliders(centre)], 9, 0.08)]
    # nothing found better: the start is what the search ends at, scored as the set it makes
    assert out.fin.outline.depth == pytest.approx(side.outline.depth)
    assert out.fin.foil.camber_ratio == pytest.approx(0.025)
    assert out.center.outline.depth == pytest.approx(centre.outline.depth)
    assert out.fin_set.side == out.fin and out.fin_set.center == out.center
    assert out.result.objective == pytest.approx(a.objective, abs=1e-6)
    assert "center_fin" in O.result_to_dict(out)
    # a quad: front and rear, both cambered
    seen.clear()
    quad = O.optimize_joint(_rider(FinConfig.QUAD), budget_evals=5, start=(side, _rear()))
    assert seen[0][1] == 9 and len(seen[0][0]) == 18 and seen[0][2] == O._SIGMA_A
    assert quad.rear is not None and quad.fin_set.rear == quad.rear and quad.center is None
    for config in (FinConfig.TWIN, FinConfig.SINGLE):
        with pytest.raises(ValueError):
            O.optimize_joint(_rider(config), budget_evals=5)


def test_a_design_inside_its_gates_goes_before_a_better_score_a_hair_outside(monkeypatch):
    # a gate is a slope in the score, so a search that ends on one ends a hair outside it as
    # readily as inside (the 75 kg rider of the range check: hold 0.639996 under a floor of
    # 0.64, "no feasible fin"). The stage a design is returned from hands back the best
    # candidate inside every gate where it scored one.
    from fingen import optimize as O

    def scored(payload):       # best score at 0.2, the gate at 0.5, a shallow slope outside
        x = float(np.asarray(payload[0])[0])
        return (x - 0.2) ** 2 + 1e-3 * max(0.5 - x, 0.0), x >= 0.5

    monkeypatch.setattr(O, "_scored_joint", scored)
    kw = dict(use_offsets=False, use_grooves=False, budget=400, seed=0, workers=1,
              joint_first=1)
    x_any, f_any, _, _ = O._run_cma(None, [0.6, 0.5], 0.2, **kw)
    x_in, f_in, hist, _ = O._run_cma(None, [0.6, 0.5], 0.2, feasible_first=True, **kw)
    assert x_any[0] == pytest.approx(0.2, abs=0.02) and f_any < 1e-3
    assert 0.5 <= x_in[0] < 0.6 and f_in == pytest.approx((x_in[0] - 0.2) ** 2)
    assert hist[-1] == pytest.approx(f_any)          # the curve is still the best score
    # no candidate inside: the best score, as before
    monkeypatch.setattr(O, "_scored_joint", lambda p: (scored(p)[0], False))
    x_none, _, _, _ = O._run_cma(None, [0.6, 0.5], 0.2, feasible_first=True, **kw)
    assert x_none[0] == pytest.approx(0.2, abs=0.02)


def test_the_joint_search_ranks_its_start_and_its_find_gates_first(monkeypatch):
    from fingen import optimize as O
    side, centre = _side(camber=0.025), _centre()
    deeper = dataclasses.replace(side, outline=dataclasses.replace(
        side.outline, depth=side.outline.depth + 6.0))
    rider = _rider(FinConfig.THRUSTER)
    x_start = [*O.start_from(side, rider), *O._fin_to_sliders(centre)]
    x_found = [*O.start_from(deeper, rider), *O._fin_to_sliders(centre)]

    def run(start_inside, found_inside):
        def scored(payload):   # the start scores better than what the search finds
            at_start = np.allclose(payload[0], x_start)
            return (0.10, start_inside) if at_start else (0.11, found_inside)

        monkeypatch.setattr(O, "_scored_joint", scored)
        monkeypatch.setattr(O, "_run_cma", lambda rider, x0, sigma0, **kw: (
            np.asarray(x_found), 0.11, [0.10], 1))
        return O.optimize_joint(rider, budget_evals=5, workers=1, start=(side, centre))

    kept = run(start_inside=True, found_inside=True).fin.outline.depth
    assert kept == pytest.approx(side.outline.depth, abs=0.01)
    swapped = run(start_inside=False, found_inside=True).fin.outline.depth
    assert swapped == pytest.approx(deeper.outline.depth, abs=0.01)
    neither = run(start_inside=False, found_inside=False).fin.outline.depth
    assert neither == pytest.approx(side.outline.depth, abs=0.01)


def test_the_tab_is_read_in_the_rider_s_own_hardest_turn():
    # D13, 2026-12-05: the tab gate takes a peak-event load (the one-blade share with a roll
    # transient, against an allowable holding a factor of 2). What a tab has to carry is the
    # riding: the whole of the turn's force at the designed fin's share in the set's own
    # solve, against the print's wet strength with no factor in it. Reported always, a
    # floor where the rider asks for one.
    from fingen import optimize as O
    from fingen import sizing
    from fingen.params import TabParams, TabSystem
    tabs = TabParams(system=TabSystem.CLICK_TAB)
    side = dataclasses.replace(_side(camber=0.025), tabs=tabs, outline=OutlineParams(
        depth=100.0, base=112.0, sweep=22.0, tip_width_ratio=0.5))
    centre = dataclasses.replace(_centre(), tabs=tabs, outline=OutlineParams(
        depth=130.0, base=110.0, sweep=24.0, tip_width_ratio=0.4))
    rider = dataclasses.replace(_rider(FinConfig.THRUSTER), tabs=TabSystem.CLICK_TAB,
                                tab_sf_min=None)
    _, a, b, fin_set = O.joint_results(side, centre, rider)
    f_turn = sizing.turn_force_n(60.0, 48.0)
    from fingen import spider
    table = spider.SECTION_TABLE["lattice-set"]
    at_turn = sethydro.at_force(
        fin_set, SPEED, f_turn, sethydro.knee(fin_set, SPEED, table).limit_leeway_deg,
        table).share()
    for res, fin, slots in ((a, side, ("right", "left")), (b, centre, ("center",))):
        m = res.margins
        # the load: the turn's whole force at the more loaded hand's share, under the
        # one-blade share the gate takes (0.60 and 0.45 of the same force)
        assert m["tab_turn_load_n"] == pytest.approx(
            f_turn * max(abs(at_turn[n]) for n in slots), rel=1e-6)
        assert 0.2 * f_turn < m["tab_turn_load_n"] < 0.5 * f_turn
        fl = res.flex
        k = m["tab_turn_load_n"] / fl.root_shear_roll_n
        stress = sizing.tab_neck_stress_mpa(fin, fl.root_moment_roll_nm * k,
                                            m["tab_turn_load_n"])
        wet = sizing._MATERIAL_ALLOW_MPA["ppa-cf"] * sizing.STRUCTURAL_SF
        assert m["tab_turn_sf"] == pytest.approx(wet / stress)
        assert m["tab_break_load_n"] == pytest.approx(m["tab_turn_load_n"] * m["tab_turn_sf"])
        # more in hand than the gate's reading: no factor of 2, and a smaller load
        assert m["tab_turn_sf"] > 2.0 * m["tab_sf"]
        assert "tab_turn_sf" not in res.penalties
    assert O._both_hands("right") == ("right", "left")
    assert O._both_hands("front_right") == ("front_right", "front_left")
    assert O._both_hands("center") == ("center",)
    # a floor above what the tab holds is a graded gate of the blade's own, with a line
    # a rider can read; the centre's is its own
    ask = a.margins["tab_turn_sf"] * 1.25
    held = dataclasses.replace(rider, tab_turn_sf_min=ask)
    _, a2, b2, _ = O.joint_results(side, centre, held)
    assert a2.penalties["tab_turn_sf"] == pytest.approx(0.2) and not a2.feasible
    assert any("hardest turn" in line for line in a2.issues)
    assert a2.objective == pytest.approx(a.objective + O.PENALTY_WEIGHT * 0.2)
    assert ("tab_turn_sf" in b2.penalties) == (b.margins["tab_turn_sf"] < ask)
    assert "tab_turn_sf" not in O._SET_PENALTIES
    with pytest.raises(ValueError):
        dataclasses.replace(rider, tab_turn_sf_min=0.0)
    # no tabs, nothing to read
    bare = O.evaluate(_side(camber=0.025), dataclasses.replace(
        _rider(FinConfig.THRUSTER), tab_turn_sf_min=1.5))
    assert bare.margins["tab_turn_sf"] == float("inf") and "tab_turn_sf" not in bare.penalties


def test_a_quad_result_goes_on_file_with_the_rear_pair_it_was_scored_with():
    # the second round of a quad search may find no rear blade better than the first
    # round's: the result then has no rear of its own, and the file still has to say
    # which rear pair the front fin's numbers were read with
    from fingen import optimize as O
    rider = _rider(FinConfig.QUAD)
    front, rear = _side(), _rear()
    fin_set = O.set_with(rear, dataclasses.replace(rider, set_context=O.set_with(front, rider)),
                         rear_member=True)
    r = dataclasses.replace(rider, set_context=fin_set)
    res = O.OptimizationResult(fin=front, result=O.evaluate(front, r), rider=r, history=[],
                               stage_boundary=0, n_evals=1, seed=0, grooves_enabled=False,
                               fin_set=fin_set)
    d = O.result_to_dict(res)
    assert O.fin_from_dict(d["rear_fin"]) == rear
    assert O.fin_set_from_dict(d["set"]["fin_set"]) == fin_set
    plain = dataclasses.replace(res, fin_set=O.set_with(front, rider))
    d = O.result_to_dict(plain)
    assert "rear_fin" not in d and d["set"]["fin_set"]["rear"] is None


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


def test_a_search_on_the_worse_of_both_readings_scores_each_good_at_the_worse_one(monkeypatch):
    from fingen import optimize as O
    rider = _rider(FinConfig.TWIN)
    fin = _thick_side()
    one = {}
    for rule in sethydro.OUTSIDE_FIN_RULES:
        with sethydro.outside_fin_rule(rule):
            one[rule] = O.evaluate(fin, rider)
    # a fin the two readings part on at the turn's force, or this says nothing
    drags = {r: e.margins["turn_drag_n"] for r, e in one.items()}
    assert max(drags.values()) > 1.05 * min(drags.values())
    monkeypatch.setattr(sethydro, "OUTSIDE_FIN_RULE", sethydro.WORSE_OF_BOTH)
    assert sethydro.readings() == sethydro.OUTSIDE_FIN_RULES
    both = O.evaluate(fin, rider)
    m = both.margins
    for good in ("trim_drag_n", "work_drag_n", "turn_drag_n"):
        assert m[good] == pytest.approx(max(e.margins[good] for e in one.values()))
    assert m["hold_ratio"] == pytest.approx(min(e.margins["hold_ratio"] for e in one.values()))
    for rule, drag in drags.items():
        assert m[f"turn_drag_{rule}_n"] == pytest.approx(drag)
    # each good at its worse reading: never a better score than either reading gives
    assert both.objective >= max(e.objective for e in one.values()) - 1e-9
    # the setting is the search's: the set model itself is read on one reading at a time
    with pytest.raises(ValueError):
        sethydro.point(O.set_with(fin, rider), SPEED, 3.0)
    assert sethydro.OUTSIDE_FIN_RULE == sethydro.WORSE_OF_BOTH   # evaluate put it back


# --- what sweep does to the suction at the leading edge (lattice.sweep_suction_lost) ---

def _strip_scan(family, tc, camber, reynolds, sweep_deg, alphas):
    """(lift, section drag, the sweep term) of one strip along `alphas`, on the polars the
    set model solves on."""
    import math

    from fingen import lattice, sections

    p = sections.polar(family, tc, reynolds, camber, "v1")
    used = lattice.suction_lost_below([p])[0]
    one = lattice.nose_limits_of([p], np.array([math.radians(sweep_deg)]), 0.4, "v1")
    n = len(alphas)
    nose = lattice.NoseLimits(*(np.full(n, float(getattr(one, f)[0]))
                                for f in ("shift", "upper", "lower", "cos_sweep")))
    cl, cd = used.cl_at(alphas), used.cd_at(alphas)
    return cl, cd, lattice.sweep_suction_lost(nose, [used] * n, cl, alphas), nose


_SCAN = [(FoilFamily.CAMBERED, tc, camber) for tc in (0.05, 0.08, 0.11, 0.135, 0.16)
         for camber in (0.0, 0.007, 0.015, 0.02, 0.03, 0.05)] + \
        [(FoilFamily.SYMMETRIC, tc, 0.0) for tc in (0.05, 0.10, 0.16)] + \
        [(FoilFamily.FLAT_INSIDE, tc, 0.0) for tc in (0.07, 0.10, 0.16)]


def test_the_sweep_term_is_nothing_on_a_strip_that_is_not_swept():
    # the table has all an unswept section loses: at no sweep the term adds nothing, at any
    # angle, for every section of the table
    alphas = np.arange(-16.0, 18.01, 0.25)
    for family, tc, camber in _SCAN:
        for reynolds in (2e5, 5e5, 1e6):
            for sweep in (0.0, 3.0):
                _, _, term, _ = _strip_scan(family, tc, camber, reynolds, sweep, alphas)
                assert term.max() < 1e-9, (family, tc, camber, reynolds, sweep)


def test_the_sweep_term_has_no_wild_value_and_the_drag_does_not_come_back():
    import math

    alphas = np.arange(-16.0, 18.01, 0.25)
    for family, tc, camber in _SCAN:
        for reynolds in (2e5, 1e6):
            _, cd0, _, _ = _strip_scan(family, tc, camber, reynolds, 0.0, alphas)
            k = int(np.argmin(cd0))
            own_fall = max(float(-np.diff(cd0[k:]).min(initial=0.0)),
                           float(np.diff(cd0[:k + 1]).max(initial=0.0)))
            before = np.zeros(len(alphas))
            for sweep in (15.0, 30.0, 45.0, 60.0):
                key = (family, tc, camber, reynolds, sweep)
                cl, cd, term, nose = _strip_scan(family, tc, camber, reynolds, sweep, alphas)
                assert np.all(np.isfinite(term)) and np.all(term >= 0.0), key
                # never more than the thrust the strip's nose carries
                a = np.maximum(np.abs(cl), np.abs(cl - nose.shift)) + 2.0
                assert np.all(term <= a * a / (2.0 * math.pi * nose.cos_sweep)), key
                # more sweep never costs less
                assert np.all(term >= before - 1e-9), key
                before = term
                # going away from the least drag, the strip's drag with the term falls by no
                # more than the section's own does in the table
                total = cd + term
                fall = max(float(-np.diff(total[k:]).min(initial=0.0)),
                           float(np.diff(total[:k + 1]).max(initial=0.0)))
                assert fall <= own_fall + 0.02, key


def _measured_wing(sweep_deg: float, semi_in: float, chord_in: float):
    """An untapered wing of [LG46]: section square to the leading edge 12 % thick with the
    NACA 23012's no-peak lift (0.30), Reynolds number at the table's edge."""
    import math

    from fingen import lattice, sections

    c = math.cos(math.radians(sweep_deg))
    z = np.linspace(0.0, semi_in, 301)
    blade = lattice.blade_from_planform("w", z, z * math.tan(math.radians(sweep_deg)),
                                        np.full_like(z, chord_in), nz=bladehydro.NZ,
                                        nx=bladehydro.NX)
    camber = 0.30 / lattice._ideal_per_camber(400)
    n = len(blade.z_mid)
    along = [sections.polar(FoilFamily.CAMBERED, 0.12 * c, 1e6, camber * c, "v1")] * n
    square = [sections.polar(FoilFamily.CAMBERED, 0.12, 1e6, camber, "v1")] * n
    return blade, square, lattice.nose_limits_of(along, blade.sweep_le, 0.4, "v1")


def _term_at_lift(blade, pol, nose, cl: float) -> float:
    from fingen import lattice

    def solve(a):
        return lattice.solve_viscous([blade], {"w": pol}, 10.0, a, mirror_strength=1.0,
                                     nose={"w": nose}).loads["w"]

    lo, hi = solve(0.0), solve(4.0)
    slope = (hi.cl - lo.cl) / 4.0
    a = (cl - lo.cl) / slope
    for _ in range(6):
        a += (cl - solve(a).cl) / slope
    return solve(a).cd_sweep


def test_the_sweep_term_is_on_the_measured_swept_wings():
    # [LG46], bench/configs/swept-fin: the drag's rise over the polar with all its suction.
    # Swept 60 deg: 0.004, 0.011, 0.032, 0.071 at lifts of 0.41, 0.53, 0.64, 0.77.
    wing = _measured_wing(60.0, 25.0, 19.82)
    for cl, rise in ((0.41, 0.004), (0.526, 0.011), (0.643, 0.032), (0.771, 0.071)):
        assert _term_at_lift(*wing, cl) == pytest.approx(rise, abs=0.008)
    assert _term_at_lift(*wing, 0.30) < 0.001                   # nothing up to a lift of 0.3
    # 45 deg: 0.012 at 0.84 and 0.033 at 1.0, nothing to 0.7
    wing = _measured_wing(45.0, 29.0, 14.04)
    assert _term_at_lift(*wing, 0.70) < 0.002
    assert _term_at_lift(*wing, 0.843) == pytest.approx(0.012, abs=0.006)
    assert _term_at_lift(*wing, 0.996) == pytest.approx(0.033, abs=0.008)
    # 30 deg: its rise is the unswept wing's own (0.006 to 0.011 at 0.95 to 1.06)
    wing = _measured_wing(30.0, 25.0, 11.45)
    assert _term_at_lift(*wing, 1.06) < 0.003


def test_the_sweep_term_is_on_a_measured_tapered_wing_it_was_not_fitted_to():
    # [PS47] model 7: leading edge swept 59 deg, aspect ratio 2.1, root over tip chord 2.5,
    # NACA 23012 cut along the flow as a fin's sections are; solved as a fin is. The drag's
    # rise over the polar with all its suction, both ways round (reading error 0.002).
    import math

    from fingen import lattice, sections

    semi, root, taper, le = 105.0, 200.0 / 1.4, 0.4, 59.3
    z = np.linspace(0.0, semi, 301)
    blade = lattice.blade_from_planform("w", z, z * math.tan(math.radians(le)),
                                        root * (1.0 - (1.0 - taper) * z / semi),
                                        nz=bladehydro.NZ, nx=bladehydro.NX)
    camber = 0.30 / lattice._ideal_per_camber(400)
    table = [sections.polar(FoilFamily.CAMBERED, 0.12, 0.9e6 * c / blade.chord.mean(), camber,
                            "v1") for c in blade.chord]
    wing = blade, lattice.suction_lost_below(table), lattice.nose_limits_of(
        table, blade.sweep_le, 0.4, "v1")
    for cl, rise in ((0.388, 0.003), (0.475, 0.007), (0.566, 0.014), (0.669, 0.022),
                     (-0.148, 0.002), (-0.230, 0.009), (-0.328, 0.018)):
        assert _term_at_lift(*wing, cl) == pytest.approx(rise, abs=0.008), cl


def _swept_side(sweep: float) -> FinParams:
    return FinParams(outline=OutlineParams(depth=115.0, base=104.0, sweep=sweep,
                                           tip_width_ratio=0.5),
                     foil=FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=0.12,
                                     camber_ratio=0.02))


def test_a_swept_set_pays_for_its_sweep_and_an_upright_one_does_not():
    upright = FinSetParams(config=FinConfig.TWIN, side=_swept_side(8.0), center=_centre())
    raked = FinSetParams(config=FinConfig.TWIN, side=_swept_side(58.0), center=_centre())
    for sp, least, most in ((upright, 0.0, 0.03), (raked, 0.15, 1.0)):
        with sethydro.sweep_term(False):
            off = sethydro.point(sp, SPEED, 9.0)
        on = sethydro.point(sp, SPEED, 9.0)
        # the lift is not touched
        assert on.total_force_n == pytest.approx(off.total_force_n, rel=1e-9)
        gain = on.total_drag_n / off.total_drag_n - 1.0
        assert least <= gain <= most, (sp.side.outline.sweep, gain)
    # the fin driven the other way round (the outside of the turn) pays first and most: its
    # camber loads its nose that way
    on = sethydro.point(raked, SPEED, 9.0)
    assert on.loads["left"].cd_sweep > 0.015 > on.loads["right"].cd_sweep > 0.0


def test_a_blade_knows_the_sweep_of_its_leading_edge():
    from fingen import lattice

    b = lattice.blade_from_fin("b", _swept_side(58.0), nz=bladehydro.NZ, nx=bladehydro.NX)
    assert b.sweep_le.shape == b.z_mid.shape
    assert np.degrees(b.sweep_le[3:7]).min() > 45.0
    left = lattice.blade_from_fin("b", _swept_side(58.0), nz=bladehydro.NZ, nx=bladehydro.NX,
                                  hand="left", toe_deg=3.0, cant_deg=6.0)
    assert np.allclose(left.sweep_le, b.sweep_le)               # in the blade's own plane


# --- one fin's wake through another fin (a quad's front fin over its rear fin) ---

def test_a_fin_in_the_wake_of_another_has_no_wild_drag():
    # At the leeway that lines a quad's front fin up with its rear fin (about 10 deg with
    # the default boxes) the front fin's wake runs through the rear fin. A search found
    # -7 800 N of drag on one fin there, off a bare vortex line (2026-12-03): the lines of
    # another blade now have a core of half their strip's width.
    sp = dataclasses.replace(_set(FinConfig.QUAD), rear=_rear())
    force, drag = [], []
    for leeway in np.arange(6.0, 14.01, 0.25):
        p = sethydro.point(sp, SPEED, float(leeway))
        assert all(d > 0.0 for d in p.drag_n.values()), (leeway, p.drag_n)
        assert all(ld.cd_induced > -0.002 for ld in p.loads.values()), leeway
        force.append(p.total_force_n)
        drag.append(p.total_drag_n)
    force, drag = np.array(force), np.array(drag)
    assert np.diff(force).min() > -3.0                # the set's force does not dip
    assert np.abs(np.diff(drag)).max() < 8.0          # nor does its drag jump (N per 0.25 deg)
    assert drag.min() > 10.0


def test_the_quad_a_search_found_at_minus_7_800_newtons_reads_a_drag():
    # the two blades of that set (bench/configs/set-search-sweepterm/quad-singular-wake-seed7.json)
    front = FinParams(
        outline=OutlineParams(depth=114.644, base=104.002, sweep=10.945, tip_width_ratio=0.487,
                              le_fullness=0.991, te_shape=-0.654),
        foil=FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=0.1185,
                        camber_ratio=0.0009), thickness_tip_factor=0.867)
    rear = FinParams(
        outline=OutlineParams(depth=125.946, base=109.165, sweep=12.8, tip_width_ratio=0.436,
                              le_fullness=1.0, te_shape=-0.543),
        foil=FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=0.1468,
                        camber_ratio=0.0216), thickness_tip_factor=1.041)
    sp = FinSetParams(config=FinConfig.QUAD, side=front, rear=rear)
    for leeway in (10.75, 11.0, 11.27, 11.5):
        p = sethydro.point(sp, SPEED, leeway)
        assert all(2.0 < d < 40.0 for d in p.drag_n.values()), (leeway, p.drag_n)
        assert 30.0 < p.total_drag_n < 70.0


def test_the_core_is_for_other_blades_only():
    from fingen import lattice

    one = lattice.blade_from_fin("a", _side(), nz=bladehydro.NZ, nx=bladehydro.NX)
    assert np.all(lattice._other_blade_core([one]) == 0.0)
    pair = lattice.set_blades(_set(FinConfig.TWIN), nz=bladehydro.NZ, nx=bladehydro.NX)
    core = lattice._other_blade_core(pair)
    n = pair[0].n_panels
    assert np.all(core[:n, :n] == 0.0) and np.all(core[:n, n:] > 0.0)
    # a thruster's fins are a hand's width apart: the core does not move them
    sp = _set(FinConfig.THRUSTER)
    with_core = sethydro.point(sp, SPEED, 6.0)
    was = lattice._other_blade_core
    try:
        lattice._other_blade_core = lambda blades: np.zeros((sum(b.n_panels for b in blades),) * 2)
        sethydro._context.cache_clear()
        sethydro._point.cache_clear()
        bare = sethydro.point(sp, SPEED, 6.0)
    finally:
        lattice._other_blade_core = was
        sethydro._context.cache_clear()
        sethydro._point.cache_clear()
    assert with_core.total_force_n == pytest.approx(bare.total_force_n, rel=0.01)
    assert with_core.total_drag_n == pytest.approx(bare.total_drag_n, rel=0.01)


def test_a_start_can_be_held_to_its_family_of_depths():
    # 2026-12-17: the starts that begin at 100 mm end at 140 mm (the sliders run over
    # 260 mm of depth and a start's width is a tenth of that), so the low kind of set was
    # found by luck. A start can be searched with its side fin held under a depth; the
    # hold is graded like the corridor's upper end, is the side fin's alone, and is gone
    # from what the start hands on.
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    held = dataclasses.replace(rider, start_depth_max_mm=117.5)
    low = dataclasses.replace(_side(), outline=OutlineParams(depth=100.0))
    tall = dataclasses.replace(_side(), outline=OutlineParams(depth=135.0))
    assert "depth_high" not in O.evaluate(low, held).penalties
    assert O.evaluate(low, held).objective == pytest.approx(O.evaluate(low, rider).objective)
    over = O.evaluate(tall, held)
    assert over.penalties["depth_high"] == pytest.approx((135.0 - 117.5) / 117.5)
    assert not over.feasible and "depth_high" not in O.evaluate(tall, rider).penalties
    centre = dataclasses.replace(_centre(), outline=OutlineParams(depth=138.0))
    assert "depth_high" not in O.evaluate(centre, held, rear_member=True).penalties
    with pytest.raises(ValueError):
        dataclasses.replace(rider, start_depth_max_mm=0.0)
    # the low kind's start: not the template made shallow but the low fin's proportions
    # (a wide tip, full edges, less sweep, a thicker section), on the template's centre
    starts, hold = O.held_low_starts(rider)
    (name, side, centre), = starts
    assert name == "100 mm, full outline, held low" and hold == {name: 117.5}
    o = side.outline
    assert (o.depth, o.tip_width_ratio, o.le_fullness, o.te_shape, o.sweep) == (
        100.0, 0.55, 0.9, 0.6, 20.0)
    assert o.base == OutlineParams().base and side.foil.thickness_ratio == 0.12
    assert side.foil.camber_ratio == O.COLD_START_CAMBERS[0]
    assert centre == O.cold_starts(rider)[0][2]
    back = O._decode(np.asarray(O.start_from(side, rider)), rider.config, use_offsets=False,
                     use_grooves=False, tabs=rider.tabs, camber=True)
    assert back.outline.tip_width_ratio == pytest.approx(0.55)      # a search starts there
    assert back.foil.thickness_ratio == pytest.approx(0.12)


def test_a_held_start_is_scored_and_handed_on_without_its_hold(monkeypatch):
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    seen = []

    def start(r, budget_evals, seed, workers, x0, sigma, progress):
        seen.append(r.start_depth_max_mm)
        side = O._decode(np.asarray(x0), r.config, use_offsets=False, use_grooves=False,
                         tabs=r.tabs, camber=True)
        res = O.evaluate(side, r)
        return O.OptimizationResult(
            fin=side, result=res, rider=r, history=[], stage_boundary=0, n_evals=1, seed=seed,
            grooves_enabled=False, center=r.set_context.center, center_result=res,
            fin_set=O.set_with(side, r))

    def joint(r, budget_evals, seed, workers, start, sigma, progress=None):
        seen.append(("refined under", r.start_depth_max_mm))
        raise RuntimeError("stop here")

    monkeypatch.setattr(O, "optimize", start)
    monkeypatch.setattr(O, "optimize_joint", joint)
    low, hold = O.held_low_starts(rider)
    with pytest.raises(RuntimeError, match="stop here"):
        O.design_set(rider, budget_evals=10, seed=0, workers=1,
                     starts=[*O.cold_starts(rider), *low], start_depth_max=hold)
    # five free starts, the held one, and the refinement free again
    assert seen == [None] * 5 + [117.5, ("refined under", None)]


def test_the_set_model_s_flex_gates_read_the_beam_anchored_on_spread_loads():
    """Tip deflection and washout gate a set-model fin on the beam whose three factors are
    anchored on loads spread along the span (aeroelastic.BEAM, checked on finite-element
    models), not on flex's own, which came from tip-read cases and read a fin's tip
    deflection about a third too large. The one-blade model keeps flex's own, and what
    the blade and the tab carry is the same on both: the moments are equilibrium's."""
    from fingen import aeroelastic, flex
    from fingen import optimize as O
    from fingen.sizing import anchor
    rider = _rider(FinConfig.THRUSTER)
    fin = _side()
    on_set = O.evaluate(fin, rider).margins
    one_blade = O.evaluate(fin, dataclasses.replace(rider, hydro_model="lattice-knee")).margins
    sheet = anchor(60.0, rider.skill, design_speed=SPEED, config=rider.config,
                   material="ppa-cf", tabs=rider.tabs, bank_deg=48.0)
    inputs = flex.flex_inputs(fin, "ppa-cf")
    roll = O.design_roll_rate_rad_s(rider.bank)
    anchored = inputs.solve(sheet.force_peak_n, SPEED, p_design_rad_s=roll, **aeroelastic.BEAM)
    own = inputs.solve(sheet.force_peak_n, SPEED, p_design_rad_s=roll)
    assert on_set["tip_deflection_mm"] == pytest.approx(anchored.tip_deflection_mm)
    assert on_set["washout_pct"] == pytest.approx(100.0 * anchored.lift_knockdown)
    assert one_blade["tip_deflection_mm"] == pytest.approx(own.tip_deflection_mm)
    # a quarter to a third less tip deflection than flex's own factors give this fin
    assert 0.60 < anchored.tip_deflection_mm / own.tip_deflection_mm < 0.80
    assert abs(anchored.lift_knockdown) < abs(own.lift_knockdown)
    for key in ("stress_sf", "stress_sf_roll", "stress_sf_worst"):
        assert on_set[key] == pytest.approx(one_blade[key])


def test_the_more_direct_kind_goes_first_only_where_it_holds_the_asked_grip():
    """Decided 2026-12-19 after the gates review: of two level kinds of set the more
    direct is the design only where it holds the rider's grip as well, within the same
    quarter of a felt step that makes two sets level. A job had returned a start a fifth
    of a step behind its best set because it was 16 % calmer, with grip at 0.67 where
    0.74 was asked and the best set had it."""
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    fin = _side()
    e = O.evaluate(fin, rider)

    def a_set(score, response, roll, hold_short):
        res = dataclasses.replace(e, objective=score, feasible=True, margins={
            **e.margins, "response_n_per_deg": response, "set_roll_damping_nm_s": roll,
            "shortfall_hold": hold_short})
        return O.OptimizationResult(
            fin=fin, result=res, rider=rider, history=[], stage_boundary=0, n_evals=1,
            seed=0, grooves_enabled=False, center=_centre(), center_result=res,
            fin_set=O.set_with(fin, rider))

    best = a_set(0.14, 34.0, 1.00, 0.0)
    # more direct (the tall kind beside the low one: half as much roll damping again),
    # level in the score, grip as asked: it is the design
    direct = a_set(0.30, 42.0, 1.50, 0.0)
    assert O._level_choice(best, direct, O.KIND_LEVEL) == (direct, True)
    # a sixth of a felt step under in grip is still "as well" (the tall PET-CF set of 12-17)
    sixth = O._level_choice(best, a_set(0.30, 42.0, 1.50, 0.16), O.KIND_LEVEL)[0]
    assert sixth.result.objective == 0.30
    # 0.38 of a step under (grip 0.67 on an aim of 0.74): the best set stays the design
    short = a_set(0.352, 42.0, 1.50, 0.38)
    assert O._holds_as_well(direct, best, O.KIND_LEVEL)
    assert not O._holds_as_well(short, best, O.KIND_LEVEL)
    assert O._level_choice(best, short, O.KIND_LEVEL) == (best, False)
    # grip over its aim is paid no further, so it does not buy the other set a pass
    assert not O._holds_as_well(short, a_set(0.14, 34.0, 1.00, -0.5), O.KIND_LEVEL)
    # and the same the other way round: a best set that is the more direct one
    assert O._level_choice(direct, a_set(0.20, 34.0, 1.00, 0.0), O.KIND_LEVEL) == (direct, True)
    # two kinds are a whole felt step apart (KIND_APART). Tall sets of one job differ by
    # up to 17 % in roll damping: that is one kind, and the better score is the design.
    # At half a step three jobs took a start as found, 0.14 to 0.21 behind their best.
    assert O.KIND_APART == O.TASTE_STEP == 0.30 and O.FEEL_FELT == 0.15
    refined, as_found = a_set(0.112, 40.8, 1.45, 0.0), a_set(0.249, 43.4, 1.69, 0.0)
    assert not O._the_more_direct_kind(as_found, refined)
    assert O._level_choice(refined, as_found, O.KIND_LEVEL) == (refined, False)
    assert O._more_direct(refined, [as_found], O.KIND_LEVEL) is None


def test_a_feel_that_moved_less_than_a_rider_would_tell_returns_the_balanced_set(monkeypatch):
    """Decided 2026-12-19: where the second run's set moved under FEEL_FELT toward what
    was asked, the balanced set is the rider's and the other is kept beside it. A rider
    whose fins are on their size limits asked for "calmer" and was handed a set 9 %
    calmer and a sixth of a felt step worse."""
    from fingen import optimize as O
    rider = _rider(FinConfig.THRUSTER)
    fin, centre = _side(), _centre()
    in_set = dataclasses.replace(rider, set_context=FinSetParams(
        config=FinConfig.THRUSTER, center=centre))
    e = O.evaluate(fin, in_set)

    def result(response, roll, score):
        res = dataclasses.replace(e, objective=score, feasible=True, margins={
            **e.margins, "response_n_per_deg": response, "set_roll_damping_nm_s": roll})
        return O.OptimizationResult(
            fin=fin, result=res, rider=in_set, history=[], stage_boundary=0, n_evals=1,
            seed=0, grooves_enabled=False, center=centre, center_result=res,
            fin_set=O.set_with(fin, in_set))

    ends = {}

    def fake_design_set(r, budget_evals, seed, workers, progress, between,
                        level_within=O.KIND_LEVEL, starts=None, start_depth_max=None):
        return O.SetDesign(best=result(37.5, 1.91, -0.3) if r.taste_bands is None
                           else result(*ends["tasted"]), ledger=[])

    monkeypatch.setattr(O, "design_set", fake_design_set)
    roll = "set_roll_damping_nm_s"
    # asked 20 % calmer, got 9 %: not felt, the balanced set is the rider's
    ends["tasted"] = (40.1, 2.08, -0.13)
    out = O.design_set_with_tastes(rider, {roll: 1.20})
    assert out.achieved[roll] == pytest.approx(2.08 / 1.91) and not out.reached[roll]
    assert not out.felt and out.chosen is out.balanced and out.tasted is not None
    # asked 30 %, got 18 %: short of the request and still felt, so it is returned
    ends["tasted"] = (41.0, 2.26, -0.05)
    out = O.design_set_with_tastes(rider, {roll: 1.30})
    assert not out.reached[roll] and out.felt and out.chosen is out.tasted
    # quicker: 30 % reached; and a set that went the WRONG way is not a feel either
    ends["tasted"] = (32.5, 1.34, -0.15)
    assert O.design_set_with_tastes(rider, {roll: 0.70}).chosen.best.result.objective == -0.15
    ends["tasted"] = (39.0, 2.10, -0.2)
    wrong = O.design_set_with_tastes(rider, {roll: 0.70})
    assert not wrong.felt and wrong.chosen is wrong.balanced
    # nothing asked: felt has nothing to say
    plain = O.design_set_with_tastes(rider, {roll: 1.0})
    assert plain.tasted is None and plain.felt and plain.chosen is plain.balanced


def test_the_capacity_gate_is_one_blade_s_and_not_the_set_s():
    """One blade's force at its break against an assumed share of the turn gated every
    model. Under the set models the shares are the set's own and the floor on hold is
    the set's, so it is read and not gated there (decided 2026-12-19)."""
    from fingen import optimize as O
    rider = dataclasses.replace(_rider(FinConfig.THRUSTER), weight_kg=110.0, bank_deg=55.0)
    small = dataclasses.replace(
        _side(), outline=OutlineParams(depth=95.0, base=80.0, sweep=26.0))
    on_set = O.evaluate(small, rider)
    one = O.evaluate(small, dataclasses.replace(rider, hydro_model="lattice-knee"))
    assert on_set.margins["capacity_n"] < on_set.margins["capacity_req_n"]
    assert "capacity" not in on_set.penalties and "capacity" in one.penalties
    assert one.margins["capacity_n"] < one.margins["capacity_req_n"]


def test_a_fin_on_its_size_limits_is_named():
    """The depth corridor's upper end and the longest base the board takes are the two
    walls on a fin's size; a result says when a set sits on them."""
    from fingen import optimize as O
    from fingen.params import TabParams, TabSystem
    rider = dataclasses.replace(_rider(FinConfig.THRUSTER), tabs=TabSystem.CLICK_TAB)
    tabs = TabParams(system=TabSystem.CLICK_TAB)

    def fin(depth, base):
        return dataclasses.replace(_side(), tabs=tabs,
                                   outline=OutlineParams(depth=depth, base=base, sweep=26.0))

    assert O.size_limits(fin(120.0, 110.0), rider) == []
    assert O.size_limits(fin(140.0, 110.0), rider) == ["depth"]
    assert O.size_limits(fin(138.0, 123.0), rider) == ["depth", "base"]
    assert O.size_limits(fin(100.0, 123.5), rider) == ["base"]
    centre = dataclasses.replace(_centre(), tabs=tabs,
                                 outline=OutlineParams(depth=140.0, base=105.0, sweep=28.0))
    assert O.size_limits(centre, rider, rear_member=True) == ["depth"]
    # a fin glassed on has no box to stick out of
    assert O.size_limits(fin(140.0, 200.0), _rider(FinConfig.THRUSTER)) == ["depth"]
