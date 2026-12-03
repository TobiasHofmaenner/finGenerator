"""The optimizer: objective correctness, graded penalties, and a seeded
micro-search that must improve on the default fin and yield a buildable solid.

These are fast tests (tier-0 analytic evaluate is milliseconds; the search is
seconds). Exactly one OCCT build is allowed — the buildability check on the
micro-optimization winner.
"""

import json
import time

import pytest

from fingen.check import check_solid
from fingen.loft import fin_solid
from fingen.optimize import (
    DECODE_PENALTY,
    RiderSpec,
    default_spider_targets,
    evaluate,
    fin_from_dict,
    interference_factor,
    optimize,
    render_result_card,
    result_to_dict,
    write_result_json,
)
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
from fingen.sizing import Skill
from fingen.spider import AXES

COARSE = GenSettings(n_stations=11, n_foil_points=60)


def _side_default() -> FinParams:
    return FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE))


def test_evaluate_is_fast_and_deterministic():
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE, config=FinConfig.THRUSTER)
    fin = _side_default()
    r1 = evaluate(fin, rider)  # warm the fleet-normalization cache
    # CPU time, not wall clock: the budget guards how much WORK evaluate does
    # (a few-thousand-evaluation search has to stay seconds), and wall clock on
    # a shared CI runner under `pytest -n auto` also counts the time this
    # process sits descheduled while sibling workers run. That noise failed the
    # gate at 51.3 ms for a call that costs ~15 ms of actual CPU.
    best_ms = float("inf")
    for _ in range(5):
        t0 = time.process_time()
        evaluate(fin, rider)
        best_ms = min(best_ms, (time.process_time() - t0) * 1000.0)
    assert best_ms < 50.0, f"evaluate took {best_ms:.1f} ms CPU (budget 50 ms)"
    r2 = evaluate(fin, rider)
    assert r1.objective == r2.objective
    assert r1.spider_predicted == r2.spider_predicted
    assert set(r1.spider_predicted) == set(AXES)


def test_penalties_are_graded_and_trigger():
    # Anchor gate: a light rider on a SINGLE (one fin carries everything, so it
    # must be big) — the default side-fin-sized blade is undersized, firing an
    # area/capacity penalty. Penalties are fractional margins, not a cliff.
    single = RiderSpec(weight_kg=45.0, skill=Skill.CRUISER, config=FinConfig.SINGLE)
    res = evaluate(FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC)), single)
    assert not res.feasible
    assert any(k in res.penalties for k in ("area_low", "area_high", "capacity"))
    assert all(v > 0.0 for v in res.penalties.values())
    assert res.objective > 10.0  # penalty dominates the feasible distance scale

    # Structural gate: an absurdly thin section under a heavy aggressive rider
    # overstresses -> stress penalty (bending SF < 1).
    heavy = RiderSpec(weight_kg=95.0, skill=Skill.PRO, config=FinConfig.THRUSTER)
    thin = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE,
                                     thickness_ratio=0.04, te_thickness=0.4))
    res2 = evaluate(thin, heavy)
    assert "stress" in res2.penalties and res2.penalties["stress"] > 0.0
    assert res2.margins["stress_sf"] < 1.0


def test_interference_factor_thruster_vs_isolated():
    # A thruster's fin operates in the set's downwash: the measured environment
    # factor is below 1; an isolated single fin runs at 1.
    assert interference_factor(FinConfig.SINGLE, 10.0) == 1.0
    env = interference_factor(FinConfig.THRUSTER, 10.0)
    assert 0.5 < env < 1.0


def test_targets_follow_rider():
    # The documented rider->targets mapping: heavier/more-skilled weight
    # drive+hold; beginners weight forgiveness.
    beginner = default_spider_targets(60.0, Skill.CRUISER)
    pro = default_spider_targets(95.0, Skill.PRO)
    assert pro["hold"] > beginner["hold"]
    assert pro["drive"] > beginner["drive"]
    assert beginner["forgiveness"] > pro["forgiveness"]
    for t in (beginner, pro):
        assert set(t) == set(AXES)
        assert all(0.05 <= v <= 0.95 for v in t.values())


def test_micro_optimization_improves_and_builds():
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE, config=FinConfig.THRUSTER)
    default_obj = evaluate(_side_default(), rider).objective

    # Budget 800: the seven-axis objective (the stability/roll axis was added on
    # top of the original six) makes the tuned template start a harder point to
    # beat, so the micro-search needs a few hundred evals — not the old 150 — to
    # clear it. It was 400 until the fingen.safety injury constraints landed:
    # those do not change where the search ENDS (8 seeds at 800 evals: median
    # objective 0.0946 with them, 0.0949 without, 8/8 feasible both ways) but
    # they slow the EARLY phase, because a random start lands in forbidden
    # outlines often (35% hook, 25% sharp tip across the search box) — at 400,
    # 7/8 feasible and median 0.158 against 8/8 and 0.125 without, seed 0
    # stopping 2 mm2 under the area minimum. 800 clears that transient.
    budget = 800
    result = optimize(rider, budget_evals=budget, seed=0)
    assert result.result.objective < default_obj, (
        f"opt {result.result.objective:.3f} did not beat default {default_obj:.3f}")
    assert result.result.feasible
    assert result.history[-1] <= result.history[0]
    assert 0 < result.stage_boundary < len(result.history)

    # Deterministic under seed.
    again = optimize(rider, budget_evals=budget, seed=0)
    assert again.result.objective == result.result.objective
    assert again.fin == result.fin

    # The winner must be a buildable, self-consistent solid (one OCCT build).
    part = fin_solid(result.fin, COARSE)
    report = check_solid(part, result.fin, COARSE)
    assert report.ok, f"winner failed check_solid: {report.issues}"


def test_rider_tab_system_gates_the_base_chord():
    """The rider's BOARD mounting system must reach the gates: FCS II tabs span
    98 mm, so a blade with too short a base cannot mount. Without this the
    optimizer happily ships an unmountable fin (it did)."""
    from fingen.params import TabSystem

    short_base = FinParams(
        outline=OutlineParams(depth=124.0, base=99.0, sweep=29.0),
        foil=FoilParams(family=FoilFamily.FLAT_INSIDE))

    glass = RiderSpec(weight_kg=46.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER)
    fcs2 = RiderSpec(weight_kg=46.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER,
                     tabs=TabSystem.CLICK_TAB)

    assert "base_min" not in evaluate(short_base, glass).penalties
    res = evaluate(short_base, fcs2).penalties
    assert res["base_min"] > 0.0  # graded fractional margin, not a cliff

    # And the search must then DESIGN a mountable blade.
    result = optimize(fcs2, budget_evals=400, seed=0)
    assert result.fin.tabs.system is TabSystem.CLICK_TAB
    assert result.fin.outline.base >= 104.0, result.fin.outline.base
    assert result.center is not None and result.center.tabs.system is TabSystem.CLICK_TAB
    assert result.center.outline.base >= 104.0, result.center.outline.base


def test_thruster_center_is_designed_not_the_template_default():
    """A thruster rider gets a CO-DESIGNED symmetric center, not the stock
    _default_center() (an adult 115x110 blade) — the whole point of the set
    stage. The center is scored as the aft member (Falk downwash), so its
    reported env_factor must be below 1."""
    rider = RiderSpec(weight_kg=46.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER)
    result = optimize(rider, budget_evals=400, seed=0)

    assert result.center is not None and result.center_result is not None
    # Symmetric 50/50 section: a center fin works both ways off the stringer.
    assert result.center.foil.family is FoilFamily.SYMMETRIC
    # Not the template default blade.
    default_center = FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC))
    assert result.center.outline != default_center.outline
    # Scored in the set's downwash, not as an isolated fin.
    assert 0.5 < result.center_result.margins["env_factor"] < 1.0
    # The set is assembled and ready for placement/export.
    assert result.fin_set is not None
    assert result.fin_set.center is result.center
    assert result.fin_set.side is result.fin

    # Deterministic under seed, like the side path.
    again = optimize(rider, budget_evals=400, seed=0)
    assert again.center == result.center


def test_center_design_respects_the_eval_budget():
    """The center search is carved OUT of budget_evals, not spent on top of it:
    a co-designed thruster must not silently cost 1.5x the requested budget.
    (CMA spends whole generations, so allow one population of slack.)"""
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE, config=FinConfig.THRUSTER)
    result = optimize(rider, budget_evals=300, seed=0)
    assert result.n_evals <= 300 * 1.15, f"budget blown: {result.n_evals} for 300"


def test_non_center_configs_are_unchanged():
    """Only center-design configs (thruster) grow a center; single/twin/quad
    keep the single-blade contract exactly as before."""
    for config in (FinConfig.SINGLE, FinConfig.TWIN, FinConfig.QUAD):
        rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE, config=config)
        result = optimize(rider, budget_evals=150, seed=0)
        assert result.center is None
        assert result.center_result is None
        assert result.fin_set is None
        assert "center_fin" not in result_to_dict(result)


def test_set_report_carries_penalties_and_feasibility():
    """The reported set objective must be penalty-INCLUSIVE (like every other
    reported objective) so an infeasible member can never read as a healthy
    set, and feasibility must be surfaced explicitly."""
    rider = RiderSpec(weight_kg=46.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER)
    d = result_to_dict(optimize(rider, budget_evals=300, seed=0))

    assert {"objective", "distance", "feasible"} <= set(d["set"])
    # Penalty-inclusive: never below the pure spider blend.
    assert d["set"]["objective"] >= d["set"]["distance"] - 1e-9
    assert d["set"]["feasible"] == (d["feasible"] and d["center"]["feasible"])
    assert "center_fin" in d


def test_cli_optimize_parse_round_trip():
    from fingen.cli import _build_parser

    args = _build_parser().parse_args(
        ["optimize", "--weight", "78", "--skill", "pro", "--config", "quad",
         "--material", "paht-cf", "--budget", "250", "--seed", "7", "--out", "o"])
    assert args.command == "optimize"
    assert args.weight == 78.0
    assert args.skill == "pro"
    assert args.config == "quad"
    assert args.material == "paht-cf"
    assert args.budget == 250
    assert args.seed == 7
    assert args.hand == "both"


def test_result_card_and_json_render(tmp_path):
    rider = RiderSpec(weight_kg=72.0, skill=Skill.INTERMEDIATE, config=FinConfig.THRUSTER)
    result = optimize(rider, budget_evals=60, seed=0)

    card = render_result_card(result, tmp_path / "card.png")
    assert card.exists() and card.stat().st_size > 1000

    js = write_result_json(result, tmp_path / "result.json")
    data = json.loads(js.read_text())
    assert set(data["spider_predicted"]) == set(AXES)
    assert set(data["spider_target"]) == set(AXES)
    assert "history" in data["search"] and data["search"]["seed"] == 0
    # The serialized fin round-trips back to the winning params.
    assert fin_from_dict(data["fin"]) == result.fin


def test_rider_speed_and_target_override():
    # speed defaults from skill; an explicit override wins and merges partial
    # spider-target overrides over the derived defaults.
    rider = RiderSpec(weight_kg=70.0, skill=Skill.ADVANCED)
    assert rider.speed == pytest.approx(7.5)
    over = RiderSpec(weight_kg=70.0, skill=Skill.ADVANCED, speed_ms=6.0,
                     spider_targets={"hold": 0.9})
    assert over.speed == pytest.approx(6.0)
    assert over.resolved_targets()["hold"] == pytest.approx(0.9)
    # untouched axes keep their derived values
    assert over.resolved_targets()["drive"] == default_spider_targets(
        70.0, Skill.ADVANCED)["drive"]
    with pytest.raises(ValueError):
        RiderSpec(weight_kg=70.0, spider_targets={"nonsense": 0.5})
    with pytest.raises(ValueError):
        RiderSpec(weight_kg=10.0)


def test_absurd_thin_fin_via_outline_is_infeasible():
    # A tiny, thin fin for a heavy rider stacks anchor + stress penalties;
    # the objective must sit far above any feasible score.
    heavy = RiderSpec(weight_kg=95.0, skill=Skill.PRO, config=FinConfig.THRUSTER)
    tiny = FinParams(outline=OutlineParams(depth=60.0, base=55.0),
                     foil=FoilParams(family=FoilFamily.FLAT_INSIDE,
                                     thickness_ratio=0.045, te_thickness=0.4))
    res = evaluate(tiny, heavy)
    assert not res.feasible
    assert res.objective > 10.0
    assert len(res.penalties) >= 2


def test_formerly_crashing_seeds_now_complete():
    # Review finding: chord_schedule ValueErrors beyond _decode aborted the
    # whole search (75kg/thruster/seed 8 crashed deterministically).
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER)
    result = optimize(rider, budget_evals=300, seed=8)
    assert result.result.objective < DECODE_PENALTY


def test_winner_is_a_plausible_fin():
    # Review finding: pancakes (base 3.5x depth) and 165mm-deep "side fins"
    # shipped as feasible. The practical corridor must keep winners saleable.
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER)
    result = optimize(rider, budget_evals=250, seed=0)
    out = result.fin.outline
    assert out.depth <= 150.0, out.depth          # corridor 90-140 + slack
    assert out.depth >= 80.0, out.depth
    from fingen.outline import metrics
    ar = metrics(out).aspect_ratio
    assert 0.95 <= ar <= 2.8, ar                   # no pancakes, no needles


def test_dominant_blade_carries_no_rear_deficit():
    # Review finding: the measured rear-fin deficit was applied to the front
    # blade the optimizer builds. env is 1.0 for the dominant blade now.
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER)
    res = evaluate(FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE)),
                   rider)
    assert res.margins["env_factor"] == 1.0


def test_roll_metrics_reported_but_not_in_objective(monkeypatch):
    # The roll REPORT MARGINS stay report-only. evaluate() surfaces the blade's
    # damping/inertia/tau/agility and the set-level damping on margins via
    # opt.roll_report/opt.roll_set_report; those numbers must NOT feed the
    # objective. (This is DISTINCT from the stability spider axis, which enters
    # the objective through spider.raw_scores -> spider.roll_report — a separate
    # import path this patch deliberately does not touch; the stability axis is
    # pinned separately in test_stability_axis_*.) A deeper blade must read more
    # roll damping and less agility, and the thruster set damps more than the
    # lone blade.
    import dataclasses

    import fingen.optimize as opt

    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER)
    side = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    res = evaluate(side, rider)
    for key in ("roll_damping_nm_s", "roll_inertia_kgm2", "roll_tau_ms",
                "roll_agility", "roll_set_damping_nm_s"):
        assert key in res.margins and res.margins[key] > 0.0
    # Set (center + side pair) damps more than the single dominant blade.
    assert res.margins["roll_set_damping_nm_s"] > res.margins["roll_damping_nm_s"]
    deep = FinParams(outline=OutlineParams(depth=135, base=95, sweep=33,
                                           tip_width_ratio=0.35),
                     foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    res_deep = evaluate(deep, rider)
    assert res_deep.margins["roll_damping_nm_s"] > res.margins["roll_damping_nm_s"]
    assert res_deep.margins["roll_agility"] < res.margins["roll_agility"]

    # The report-must-not-leak pin. Patch the roll reports evaluate() consumes
    # for its MARGINS (opt.roll_report/opt.roll_set_report) so the damping/inertia
    # they hand back are scaled by a huge factor. If any of those REPORT numbers
    # leaked into the objective, that ×137 swing would move the scored outputs.
    # They must stay BITWISE identical while the roll MARGINS move by exactly the
    # injected factor. (The stability axis rides spider.roll_report, untouched
    # here, so the objective legitimately still depends on roll through THAT path
    # — see test_stability_axis_in_objective.)
    K = 137.0
    real_report = opt.roll_report
    real_set = opt.roll_set_report

    def scaled_report(*a, **k):
        rep = real_report(*a, **k)
        return dataclasses.replace(rep, l_p=rep.l_p * K,
                                   added_inertia_kgm2=rep.added_inertia_kgm2 * K)

    def scaled_set(*a, **k):
        rep = real_set(*a, **k)
        return dataclasses.replace(
            rep, roll_damping_nm_s=rep.roll_damping_nm_s * K,
            added_inertia_kgm2=rep.added_inertia_kgm2 * K)

    monkeypatch.setattr(opt, "roll_report", scaled_report)
    monkeypatch.setattr(opt, "roll_set_report", scaled_set)
    patched = evaluate(side, rider)

    # Scored outputs: byte-for-byte identical (roll never enters them).
    assert patched.objective == res.objective
    assert patched.distance == res.distance
    assert patched.penalty == res.penalty
    assert patched.spider_predicted == res.spider_predicted
    # Report-only margins: moved by exactly the injected factor (proves the
    # patched reports really are the ones evaluate() read).
    assert patched.margins["roll_damping_nm_s"] == pytest.approx(
        K * res.margins["roll_damping_nm_s"])
    assert patched.margins["roll_inertia_kgm2"] == pytest.approx(
        K * res.margins["roll_inertia_kgm2"])
    assert patched.margins["roll_set_damping_nm_s"] == pytest.approx(
        K * res.margins["roll_set_damping_nm_s"])


def test_washout_actually_reaches_the_score(monkeypatch):
    # Review finding: dropping the washout multiplication would survive the
    # suite. Pin: a larger flex knockdown must lower hold/drive.
    import fingen.optimize as opt

    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER)
    fin = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    base = evaluate(fin, rider).spider_predicted

    real = opt.flex_report

    def soft(*a, **k):
        rep = real(*a, **k)
        object.__setattr__(rep, "lift_knockdown", -0.5)
        return rep

    monkeypatch.setattr(opt, "flex_report", soft)
    softer = evaluate(fin, rider).spider_predicted
    assert softer["hold"] < base["hold"]
    assert softer["drive"] < base["drive"]


def test_hold_is_requirement_relative_not_fleet_ranked(monkeypatch):
    # The light-rider fix: hold measures side-force headroom over F_req
    # (spider.hold_score), not Newtons ranked against the adult reference fleet.
    # Two pins: (1) a 45 kg rider's adequately-sized fin clears the old
    # fleet-rank hold ceiling (~35, which made its hold target structurally
    # unreachable); (2) inflating F_req alone LOWERS hold — impossible for a
    # fleet-ranked axis, which never sees F_req.
    import fingen.optimize as opt

    rider = RiderSpec(weight_kg=45.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER)
    fin = FinParams(outline=OutlineParams(depth=130.0, base=118.0, sweep=22.0,
                                          tip_width_ratio=0.30, le_fullness=0.07,
                                          te_shape=-0.34),
                    foil=FoilParams(family=FoilFamily.FLAT_INSIDE,
                                    thickness_ratio=0.14))
    res = evaluate(fin, rider)
    assert res.margins["capacity_n"] > res.margins["capacity_req_n"]  # has headroom
    assert res.spider_predicted["hold"] > 52.0  # clears the old ~35 fleet ceiling

    # (2) under the PEAK-referenced hold (spider.raw_scores): the reference is
    # now sheet.force_peak_n, the turn load, not the sustained F_req — so
    # inflate THAT. Hold stays requirement-relative; the requirement moved to
    # the one a rider actually feels.
    import dataclasses
    real_anchor = opt.anchor

    def inflated(*args, **kwargs):
        sheet = real_anchor(*args, **kwargs)
        return dataclasses.replace(sheet, force_peak_n=sheet.force_peak_n * 4.0)

    monkeypatch.setattr(opt, "anchor", inflated)
    harder = evaluate(fin, rider)
    assert harder.spider_predicted["hold"] < res.spider_predicted["hold"] - 10.0


def test_stage_b_decode_applies_offsets():
    # Review finding: a no-op stage B passed every test. Pin the decode:
    # nonzero offset entries must reach the FinParams, bounded vs the
    # DECODED base (the 0.3*base coupling).
    import numpy as np

    import fingen.optimize as opt

    x = np.full(opt._N_SLIDERS + 12, 0.5)
    x[opt._N_SLIDERS] = 0.9         # first le_dx entry, well off center
    fin = opt._decode(x, FinConfig.THRUSTER, use_offsets=True,
                      use_grooves=False)
    assert abs(fin.outline.le_dx[0]) > 1.0
    assert abs(fin.outline.le_dx[0]) <= 0.3 * fin.outline.base + 1e-6


def test_objective_guard_covers_evaluate(monkeypatch):
    # The first guard patch silently no-opped (str.replace mismatch) and its
    # test passed by trajectory luck. This one cannot be dodged: evaluate()
    # itself raises, and the search must still complete.
    import fingen.optimize as opt

    real_evaluate = opt.evaluate
    calls = {"n": 0}

    def sometimes_raises(fin, rider, **kwargs):
        calls["n"] += 1
        if calls["n"] % 3 == 0:
            raise ValueError("synthetic deep-rejection")
        return real_evaluate(fin, rider, **kwargs)

    monkeypatch.setattr(opt, "evaluate", sometimes_raises)
    rider = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER)
    result = optimize(rider, budget_evals=60, seed=3)
    assert result.result.objective < DECODE_PENALTY


def test_evaluate_scores_track_rider_weight_not_wref():
    # Review finding: evaluate()'s raw_scores call must pass rider.weight_kg —
    # substituting the W_REF default (spider.raw_scores(fin, speed)) passed the
    # entire suite. The drive/forgiveness working point is a fixed side FORCE that
    # scales with rider mass (spider.work_force_n), so on the IDENTICAL fin at a
    # FIXED speed a lighter rider loads a smaller work force -> smaller cl_work,
    # which gives (a) a smaller working angle and thus a LARGER stall margin
    # (higher forgiveness), and (b) operation further below the induced-drag rise
    # and thus a HIGHER L/D-at-load (higher drive). Both predicted axes must be
    # strictly greater for the 45 kg rider than the 95 kg rider.
    import fingen.optimize as opt
    from fingen import spider

    fin = FinParams(outline=OutlineParams(depth=128.0, base=101.0, sweep=33.0,
                                          tip_width_ratio=0.35),
                    foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    light = RiderSpec(weight_kg=45.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER, speed_ms=6.4)
    heavy = RiderSpec(weight_kg=95.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER, speed_ms=6.4)
    ev_l, ev_h = evaluate(fin, light), evaluate(fin, heavy)
    res_l, res_h = ev_l.spider_predicted, ev_h.spider_predicted
    # Forgiveness is now read at the PEAK turn load and fleet-ranked at that
    # same load, so its RANK is near weight-neutral by construction (the fleet
    # shifts with the rider). The physics the comment above describes lives in
    # the RAW margin, which must still favour the light rider — and on this fin
    # the heavy rider's is NEGATIVE (stalled in the turn), which is the point.
    assert ev_l.margins["margin_peak_deg"] > ev_h.margins["margin_peak_deg"] + 5.0
    assert ev_h.margins["margin_peak_deg"] < 0.0
    assert res_l["drive"] > res_h["drive"]

    # Magnitude pin. Substituting the W_REF default would REVERSE both directions
    # above (the 77.5 kg work force stalls this fin, flooring the light rider),
    # but pin it independently anyway: forgiveness carries no washout, so
    # evaluate's predicted forgiveness for the 45 kg rider must equal the
    # fleet-normalized rank of spider.raw_scores(fin, 6.4, 45.0)['forgiveness']
    # against the 45 kg fleet — computed here directly WITH the weight. Under the
    # W_REF default this reads ~0 (the floored margin) instead of ~59.
    peak45 = opt.anchor(45.0, Skill.INTERMEDIATE, design_speed=6.4,
                        config=FinConfig.THRUSTER).force_peak_n
    raw45 = spider.raw_scores(fin, 6.4, 45.0, peak45)
    expected_forgiveness = opt._normalize(
        raw45, opt._fleet_raw(6.4, 45.0, round(peak45, 2)))["forgiveness"]
    assert expected_forgiveness > 55.0          # the real value, not the ~0 floor
    assert res_l["forgiveness"] == pytest.approx(expected_forgiveness)


def test_stability_axis_in_objective():
    # (A) The stability (roll) axis is SCORED, not report-only: moving only its
    # target changes the weighted quadratic distance. Mutation guard "stability
    # axis dropped from distance" (or from AXES): the objective would then be
    # indifferent to the stability target.
    fin = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    low = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE, config=FinConfig.THRUSTER,
                    spider_targets={"stability": 0.10})
    high = RiderSpec(weight_kg=75.0, skill=Skill.INTERMEDIATE, config=FinConfig.THRUSTER,
                     spider_targets={"stability": 0.90})
    r_low = evaluate(fin, low)
    r_high = evaluate(fin, high)
    assert "stability" in r_low.spider_predicted
    assert 0.0 <= r_low.spider_predicted["stability"] <= 100.0
    # Same fin, same everything but the stability target -> different distance.
    assert r_low.distance != pytest.approx(r_high.distance)
    assert r_low.objective != pytest.approx(r_high.objective)


def test_stability_target_varies_with_skill_and_weight():
    # Mutation guard "stability target map returning constant" AND the Finding-2
    # middle-tier permutation: the INTERMEDIATE↔ADVANCED base swap (0.55↔0.45)
    # survived the old test because its only skill check was CRUISER vs PRO and
    # its heavy/light pair shared — and thus cancelled — the INTERMEDIATE base.
    # Pin STRICT MONOTONICITY across ALL FOUR skill bases at W_REF (77.5 kg, where
    # the weight term is exactly 0) to hand-computed literals carried through the
    # damping/clip pipeline  0.5 + 0.72·(base − 0.5), clipped to [0.12, 0.85]:
    #   CRUISER 0.70 → 0.644   INTERMEDIATE 0.55 → 0.536
    #   ADVANCED 0.45 → 0.464  PRO 0.35 → 0.392
    st = {sk: default_spider_targets(77.5, sk)["stability"]
          for sk in (Skill.CRUISER, Skill.INTERMEDIATE, Skill.ADVANCED, Skill.PRO)}
    assert st[Skill.CRUISER] == pytest.approx(0.644, rel=1e-9)
    assert st[Skill.INTERMEDIATE] == pytest.approx(0.536, rel=1e-9)
    assert st[Skill.ADVANCED] == pytest.approx(0.464, rel=1e-9)
    assert st[Skill.PRO] == pytest.approx(0.392, rel=1e-9)
    # Strict monotone CRUISER > INTERMEDIATE > ADVANCED > PRO — an INTERMEDIATE↔
    # ADVANCED base swap breaks both the middle literals and this ordering.
    assert (st[Skill.CRUISER] > st[Skill.INTERMEDIATE] > st[Skill.ADVANCED]
            > st[Skill.PRO])
    # The named anchor the finding calls out, pinned on its own line, through the
    # full damping/clip pipeline.
    assert default_spider_targets(77.5, Skill.ADVANCED)["stability"] == pytest.approx(
        0.464, rel=1e-9)
    # Weight: at fixed skill a heavier rider wants more damping (control-torque
    # scaling) — the original directional check, retained.
    light = default_spider_targets(45.0, Skill.INTERMEDIATE)["stability"]
    heavy = default_spider_targets(110.0, Skill.INTERMEDIATE)["stability"]
    assert heavy > light + 0.10


def test_p_design_map_varies_by_skill():
    # (B) Mutation guard "p_design map collapsed to one value": the four skill
    # tiers carry four distinct roll rates, pinned to independent literals.
    from fingen.optimize import _P_DESIGN_RAD_S
    vals = [_P_DESIGN_RAD_S[s] for s in
            (Skill.CRUISER, Skill.INTERMEDIATE, Skill.ADVANCED, Skill.PRO)]
    assert vals == [2.5, 4.0, 6.0, 8.0]
    assert len(set(vals)) == 4


def test_roll_augmented_stress_gate_uses_worse_case():
    # (B) evaluate() reports BOTH stress margins and gates on the WORSE. A deep
    # blade under a hard PRO roll rate overstresses more in the combined case, so
    # the roll SF is the smaller one and it drives the penalty.
    deep = FinParams(outline=OutlineParams(depth=140, base=95, sweep=33,
                                           tip_width_ratio=0.35),
                     foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    rider = RiderSpec(weight_kg=95.0, skill=Skill.PRO, config=FinConfig.THRUSTER)
    r = evaluate(deep, rider)
    assert "stress_sf" in r.margins and "stress_sf_roll" in r.margins
    assert r.margins["stress_sf_roll"] < r.margins["stress_sf"]  # roll adds tip load
    worst = min(r.margins["stress_sf"], r.margins["stress_sf_roll"])
    assert worst < 1.0  # this blade is overstressed
    # Mutation guard "gate uses steady only": the penalty must be driven by the
    # WORSE (roll) case, not the steady one.
    assert r.penalties["stress"] != pytest.approx(1.0 - r.margins["stress_sf"])
    # The penalty comes from the ENVELOPE that check_anchor also reads —
    # max(root-plane estimate, worst span sweep) — not from flex's span sweep
    # alone. That is what keeps the optimizer's wall and the exporter's wall
    # from crossing (see test_soft_and_hard_stress_gates_never_cross). The
    # envelope can only be the STRICTER of the two, never looser:
    envelope_sf = 1.0 - r.penalties["stress"]
    assert envelope_sf <= worst + 1e-9
    # ...and on this blade the root term is what adds the extra bite.
    assert r.penalties["stress"] >= 1.0 - worst


def test_tab_sf_gate_active_inactive_and_grades():
    # (a) Glass-on blade: no tabs, no stress to compute, gate inactive.
    import math as _m
    rider = RiderSpec(weight_kg=80.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER)
    glass = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    r = evaluate(glass, rider)
    assert r.margins["tab_sf"] == _m.inf
    assert "tab_sf" not in r.penalties

    # (b) The SAME blade with tabs computes a finite SF. Under the corrected
    # BENDING model this is a demanding number — the tabs are the smallest
    # section in the load path and carry the whole root moment — so a printed
    # blade that passes the blade gate can still fail here. That ordering is the
    # physics; it is not a bug to be tuned away.
    tabbed = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE),
                       tabs=TabParams(system=TabSystem.DUAL_TAB))
    rt = evaluate(tabbed, rider)
    assert _m.isfinite(rt.margins["tab_sf"]) and rt.margins["tab_sf"] > 0.0
    assert rt.margins["tab_sf"] < rt.margins["stress_sf_roll"]  # tab governs

    # (c) The gate GRADES when active (fractional margin, not a cliff)...
    assert rt.penalties["tab_sf"] == pytest.approx(
        (rider.tab_sf_min - rt.margins["tab_sf"]) / rider.tab_sf_min)

    # (d) ...and tab_sf_min=None makes it REPORT-ONLY: the number is still
    # computed and surfaced, but it stops steering the search. That is the
    # deliberate handover to tier-1 (CFD pressure -> FEM fixed at the box
    # interface), because the analytic model cannot see the junction geometry
    # and S_tab is fixed by the box — so gating on it degrades the blade
    # instead of improving the mount.
    ungated = RiderSpec(weight_kg=80.0, skill=Skill.ADVANCED,
                        config=FinConfig.THRUSTER, tab_sf_min=None)
    ru = evaluate(tabbed, ungated)
    assert ru.margins["tab_sf"] == pytest.approx(rt.margins["tab_sf"])  # still reported
    assert "tab_sf" not in ru.penalties                                 # but not gated
    assert not any("tab SF" in i for i in ru.issues)


def test_a_fin_thinner_at_the_base_than_its_tab_is_not_feasible_whatever_the_tab_gate():
    # 2026-12-03: set searches without the tab gate made symmetric centres of t/c 0.047
    # on a 104 mm base (4.9 mm), which the loft refuses: a click tab is 6.15 mm as printed.
    import dataclasses

    from fingen import tabs as tabs_mod
    from fingen.params import DEFAULT_SETTINGS, OutlineParams
    from fingen.sizing import TAB_FIT_SLACK_MM, tab_overhang_mm
    ungated = RiderSpec(weight_kg=60.0, skill=Skill.ADVANCED, config=FinConfig.THRUSTER,
                        tab_sf_min=None)

    def centre(tc: float, system: TabSystem) -> FinParams:
        return FinParams(outline=OutlineParams(depth=140.0, base=104.0),
                         foil=FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=tc),
                         tabs=TabParams(system=system))

    thin, thick = centre(0.047, TabSystem.CLICK_TAB), centre(0.070, TabSystem.CLICK_TAB)
    # the search's reading is the loft's: positive where the loft raises, and by how much
    # (the section as lofted is a few percent thicker than its nominal t/c: the trailing
    # edge's thickness is added to it)
    assert tab_overhang_mm(thin) == pytest.approx(
        (6.15 - 0.047 * 104.0) / 2.0 - TAB_FIT_SLACK_MM, abs=0.12)
    assert 0.0 < tab_overhang_mm(thin) < (6.15 - 0.047 * 104.0) / 2.0 - TAB_FIT_SLACK_MM
    with pytest.raises(ValueError, match="base section envelope"):
        tabs_mod._tab_center_y(thin, DEFAULT_SETTINGS, tabs_mod.system_thickness(thin.tabs))
    assert tab_overhang_mm(thick) < 0.0
    tabs_mod._tab_center_y(thick, DEFAULT_SETTINGS, tabs_mod.system_thickness(thick.tabs))
    r_thin, r_thick = evaluate(thin, ungated), evaluate(thick, ungated)
    assert r_thin.penalties["tab_fit"] == pytest.approx(tab_overhang_mm(thin) / 6.0)
    assert not r_thin.feasible and any("cannot be built" in i for i in r_thin.issues)
    assert "tab_fit" not in r_thick.penalties
    assert r_thick.margins["tab_overhang_mm"] == pytest.approx(tab_overhang_mm(thick))
    # glass-on: nothing to fit
    glass = dataclasses.replace(thin, tabs=TabParams(system=TabSystem.NONE))
    assert tab_overhang_mm(glass) is None
    assert "tab_fit" not in evaluate(glass, ungated).penalties
    # a flat-inside fin's tab is flush with the flat face: it needs the whole thickness
    flat = FinParams(outline=OutlineParams(depth=110.0, base=104.0),
                     foil=FoilParams(family=FoilFamily.FLAT_INSIDE, thickness_ratio=0.055),
                     tabs=TabParams(system=TabSystem.CLICK_TAB))
    assert tab_overhang_mm(flat) == pytest.approx(6.15 - 0.055 * 104.0 - TAB_FIT_SLACK_MM,
                                                  abs=0.25)
    assert tab_overhang_mm(flat) > tab_overhang_mm(
        dataclasses.replace(flat, foil=dataclasses.replace(flat.foil, thickness_ratio=0.07)))


def test_normalize_stable_at_tied_fleet_values():
    # Landscape finding: tied fleet breakpoints made ranks flip 0<->40 under
    # sub-ULP jitter. Ranks at a tie must sit at the tie-group mean, stably.

    import fingen.optimize as opt
    from fingen import spider

    tied = 0.6
    fleet = tuple(
        tuple({ax: (tied if i < 4 else 5.0 + i) for ax in spider.AXES}.items())
        for i in range(6))
    a = opt._normalize({ax: tied for ax in spider.AXES}, fleet)
    b = opt._normalize({ax: tied + 1e-12 for ax in spider.AXES}, fleet)
    c = opt._normalize({ax: tied - 1e-12 for ax in spider.AXES}, fleet)
    for ax in spider.AXES:
        assert abs(a[ax] - 30.0) < 1.0     # mean rank of the 4-way tie
        assert abs(a[ax] - b[ax]) < 0.5
        assert abs(a[ax] - c[ax]) < 0.5


def test_soft_and_hard_stress_gates_never_cross():
    """evaluate() must never call a fin feasible that check_anchor refuses.

    These are the OPTIMIZER's wall and the EXPORTER's wall, and they used to
    read different numbers: the soft gate saw only flex's span sweep while the
    hard gate took the envelope with the root-plane estimate, which governs
    ~71 % of fins. An audit found 26 fins in a 17k-fin search that evaluate
    called feasible and check_anchor refused — scripts/export_martina_set.py
    turns exactly that into a SystemExit on a fin the optimizer just shipped.

    Both now read peak_bending_stress_mpa over the worse of steady and roll:
    one number, two thresholds (rider.stress_sf_min for the search, 1.0 for the
    exporter). This test is the thing that keeps them that way.
    """
    import numpy as np

    from fingen.optimize import _SLIDER_BOUNDS, _decode
    from fingen.sizing import anchor, check_anchor

    rider = RiderSpec(weight_kg=95.0, skill=Skill.PRO, config=FinConfig.THRUSTER,
                      material="pet-cf", tabs=TabSystem.NONE)
    sheet = anchor(rider.weight_kg, rider.skill, design_speed=rider.speed,
                   config=rider.config, material=rider.material, tabs=rider.tabs)
    rng = np.random.default_rng(7)
    feasible = 0
    for _ in range(1500):
        x = rng.random(len(_SLIDER_BOUNDS))
        try:
            fin = _decode(x, rider.config, use_offsets=False, use_grooves=False,
                          tabs=rider.tabs)
            res = evaluate(fin, rider)
        except Exception:  # noqa: BLE001 — decode rejects are not the subject
            continue
        if not res.feasible:
            continue
        feasible += 1
        assert not check_anchor(fin, sheet), (
            f"evaluate() passed a fin check_anchor refuses: {check_anchor(fin, sheet)}")
    assert feasible > 20, f"probe found only {feasible} feasible fins — not a real test"


def test_wash_in_earns_no_hold_credit():
    """Elastic WASH-IN (positive lift_knockdown — the blade twisting to load
    itself up) must not be credited as extra hold/drive. The twist model has no
    validation anchor (flex.py: "torsion is left uncorrected"), and before the
    clip both cruiser searches converged with wash-in pinned at +washout_max,
    buying 2% free performance from an unmeasured mechanism. Tier-0 flex may
    COST performance; it may not EARN it.

    The fin is a real search winner that exhibits wash-in (85 kg cruiser,
    FCS1): wide-based, thin, tip-heavy — the planform that twists nose-up.
    """

    from fingen import spider
    from fingen.flex import flex_report
    from fingen.sizing import anchor

    fin = FinParams(
        outline=OutlineParams(depth=140.0, base=153.64, sweep=32.4,
                              tip_width_ratio=0.513, le_fullness=0.011,
                              te_shape=1.0),
        foil=FoilParams(family=FoilFamily.FLAT_INSIDE, thickness_ratio=0.04,
                        te_thickness=0.7),
        thickness_tip_factor=1.2,
        tabs=TabParams(system=TabSystem.DUAL_TAB, fit_offset=-0.2),
    )
    rider = RiderSpec(weight_kg=85.0, skill=Skill.CRUISER,
                      config=FinConfig.THRUSTER, material="paht-cf",
                      tabs=TabSystem.DUAL_TAB, tab_sf_min=None)
    sheet = anchor(rider.weight_kg, rider.skill, design_speed=rider.speed,
                   config=rider.config, material=rider.material, tabs=rider.tabs)
    flex = flex_report(fin, sheet.force_peak_n, rider.speed, material=rider.material)
    assert flex.lift_knockdown > 0.005, (
        "fixture no longer exhibits wash-in — pick a fin that does, the test "
        "is about the crediting path, not this geometry")

    res = evaluate(fin, rider)
    # The ceiling on predicted hold is the UNAMPLIFIED capacity: raw hold at
    # washout factor exactly 1.0. Before the clip this assertion fails, because
    # f_max_eff = raw_hold * (1 + knockdown) > raw_hold.
    raw_hold = spider.raw_scores(fin, rider.speed, rider.weight_kg)["hold"]
    req = sheet.force_work_n * 1.3  # required_side_force_n = f_work * FORCE_SF
    assert res.spider_predicted["hold"] <= spider.hold_score(raw_hold, req) + 1e-9


def test_optimize_progress_stream():
    """optimize(progress=...) emits one snapshot per CMA generation, across all
    three stages, with whole-call eval accounting. This is the live-feedback
    contract the web worker forwards to the browser — if it breaks, the UI goes
    dark silently, so it is pinned here.

    Note evals_done may OVERSHOOT evals_budget by up to one population (CMA
    finishes the generation in flight); consumers clamp the fraction at 1.
    """
    seen = []
    rider = RiderSpec(weight_kg=60.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER, material="pet-cf",
                      tabs=TabSystem.CLICK_TAB, tab_sf_min=None)
    optimize(rider, budget_evals=300, seed=0, progress=seen.append)

    assert seen, "no progress snapshots emitted"
    stages = {p.stage for p in seen}
    assert stages == {"outline", "refine", "center"}
    assert all(a.evals_done <= b.evals_done for a, b in zip(seen, seen[1:], strict=False))
    assert all(p.evals_budget == 300 for p in seen)
    # The stream must end with a decodable best — the UI draws it live.
    assert seen[-1].best_fin is not None
    # A crashing observer must not kill the search (contextlib.suppress in the
    # generation loop): same run, exploding callback, still completes.
    def boom(_):
        raise RuntimeError("observer bug")
    res = optimize(rider, budget_evals=120, seed=1, progress=boom)
    assert res.fin is not None


def test_rider_serialization_is_strict_json_safe():
    """No non-finite floats in the serialized rider: JSON has no inf, and
    strict encoders (httpx) raise on it. The failure mode this pins: a worker
    completed a full search, then crashed POSTing the result because
    area_max_factor=inf reached json.dumps — 221 requeues of one job."""
    import json as _json
    import math

    from fingen.optimize import _rider_to_dict

    rider = RiderSpec(weight_kg=60.0, skill=Skill.INTERMEDIATE,
                      config=FinConfig.THRUSTER, material="pet-cf",
                      tabs=TabSystem.CLICK_TAB,
                      area_max_factor=float("inf"))
    d = _rider_to_dict(rider)
    _json.dumps(d, allow_nan=False)                 # the strict-encoder test
    assert d["area_max_factor"] == "inf"
    assert math.isinf(float(d["area_max_factor"]))  # and it round-trips

    # And the WHOLE result, not just the rider: margins.area_max_mm2 is inf
    # for an uncapped rider (and tab_sf for a glass-on fin) — the second inf
    # hid behind the first and cost four more doomed production runs. The
    # boundary, not the field, is what must be safe.
    from fingen.optimize import optimize, result_to_dict

    res = optimize(rider, budget_evals=60, seed=0)
    _json.dumps(result_to_dict(res), allow_nan=False)


# --- the first field complaint, pinned ---------------------------------------
# A pro reported "feels sliding, for top turn lose the control" on a blade
# tier-0 scored hold 73 / forgiveness 36. Two model defects, both fixed here:
# the lift model had no camber term (CFD measured CL 0.325 at alpha = 0 on
# this flat-inside section; tier-0 assumed 0), and every handling axis was
# read at the SUSTAINED cruise load while the failure happens at the PEAK
# turn load. out/cfd/omar-big-asridden/verify-polar.json is the measurement.

_OMAR_BIG_AS_RIDDEN = dict(
    outline=dict(depth=131.1, base=110.1, sweep=28.5, tip_width_ratio=0.25,
                 le_fullness=0.57, te_shape=-0.32),
    foil=dict(family=FoilFamily.FLAT_INSIDE, thickness_ratio=0.0989))


def _omar_rider():
    return RiderSpec(weight_kg=60.0, skill=Skill.PRO, config=FinConfig.THRUSTER,
                     material="ppa-cf", tabs=TabSystem.CLICK_TAB, tab_sf_min=None,
                     stress_sf_min=1.3, washout_max=0.015)


def test_camber_term_matches_the_cfd_polar():
    """Thin-airfoil alpha_0 from the section's own camber line reproduces the
    first production CFD polar to within 10 %: CFD-implied -4.68 deg, theory
    -4.22 deg. SYMMETRIC must give exactly 0 (no camber line to integrate)."""
    from fingen.hydro import zero_lift_alpha_deg
    fin = FinParams(outline=OutlineParams(**_OMAR_BIG_AS_RIDDEN["outline"]),
                    foil=FoilParams(**_OMAR_BIG_AS_RIDDEN["foil"]))
    a0 = zero_lift_alpha_deg(fin)
    assert -4.68 * 1.10 < a0 < -4.68 * 0.90
    sym = FinParams(foil=FoilParams(family=FoilFamily.SYMMETRIC))
    assert zero_lift_alpha_deg(sym) == pytest.approx(0.0, abs=1e-9)


def test_handling_axes_are_read_at_the_peak_turn_load():
    """The fin the pro rode must now score as the fin he described.

    At the 93 N cruise load it needs ~1 deg and looks fine; at the 318 N peak
    turn it needs ~14 deg, past its 12 deg break. So: hold well below the old
    73 (it is now scored against the turn, not the cruise), a NEGATIVE peak
    margin reported, and an issue saying so in words a rider would use."""
    fin = FinParams(outline=OutlineParams(**_OMAR_BIG_AS_RIDDEN["outline"]),
                    foil=FoilParams(**_OMAR_BIG_AS_RIDDEN["foil"]))
    r = evaluate(fin, _omar_rider())
    m = r.margins
    assert m["alpha_work_deg"] < 2.0                       # cruise: trivially easy
    assert m["alpha_peak_deg"] > 12.0                      # turn: past the break
    assert m["margin_peak_deg"] < 0.0
    assert r.spider_predicted["hold"] < 60.0               # was 73.4 at cruise
    assert any("cannot deliver the turn force" in i for i in r.issues)


def test_peak_referenced_hold_is_sensitive_where_fins_live():
    """The point of the reference change. Against the sustained load the
    commercial fleet sat at r = 2-4, in the flat tail of 100r/(r+r_ref), and
    +50 % area bought ~4 points. Against the peak, real fins sit at r ~ 0.5-1,
    where the curve is steep. Honest magnitude: per unit r the slope is 5.8x
    steeper, but r is ~4x smaller, so per unit AREA the gain is ~1.4x (a 15 %
    bigger copy of the ridden blade: +3.5 now vs ~+2.6 under the old model).
    The larger win is the SPREAD — the fleet occupies 41-72 instead of 73-91,
    so hold targets become distinguishable. Pin the per-area gain."""
    import dataclasses
    import math
    fin = FinParams(outline=OutlineParams(**_OMAR_BIG_AS_RIDDEN["outline"]),
                    foil=FoilParams(**_OMAR_BIG_AS_RIDDEN["foil"]))
    k = math.sqrt(1.15)
    big = dataclasses.replace(fin, outline=dataclasses.replace(
        fin.outline, depth=fin.outline.depth * k, base=fin.outline.base * k))
    h0 = evaluate(fin, _omar_rider()).spider_predicted["hold"]
    h1 = evaluate(big, _omar_rider()).spider_predicted["hold"]
    assert h1 - h0 > 3.0, (h0, h1)   # old model: ~2.6 for the same +15 %


def test_peak_margin_gate_is_opt_in_and_bites():
    """Default None leaves evaluate() untouched; set, it penalizes a fin whose
    peak-turn angle sits too close to the break — the gen-2 search's first
    answer for the sliding complaint was a fin with +0.05 deg of margin. Also
    pins that the penalty is summed into the objective (it was first written
    below penalty_sum and would have been silently inert)."""
    import dataclasses
    fin = FinParams(outline=OutlineParams(**_OMAR_BIG_AS_RIDDEN["outline"]),
                    foil=FoilParams(**_OMAR_BIG_AS_RIDDEN["foil"]))
    base = evaluate(fin, _omar_rider())
    assert "peak_margin" not in base.penalties
    gated = evaluate(fin, dataclasses.replace(_omar_rider(), peak_margin_min_deg=3.0))
    assert gated.penalties["peak_margin"] > 0.0
    assert not gated.feasible
    assert gated.penalty > base.penalty            # it reached the sum
    assert any("peak-turn margin" in i for i in gated.issues)


def test_tail_behind_the_tab_set_is_capped():
    """The base is bounded from ABOVE by the mount: more than TAIL_MAX_MM of fin
    behind the rear tab sticks out past the board. FCS II set ends 93.5 mm aft
    of the LE, so base_max = 123.5. Both gen-2 first results (base 131-149)
    violated it on both blades; the user caught it on a render. Soft gate and
    hard gate must agree, like base_min."""
    import dataclasses
    from fingen.sizing import TAIL_MAX_MM, anchor, check_anchor
    from fingen.tabs import base_max_for_tail
    assert base_max_for_tail(TabSystem.CLICK_TAB, TAIL_MAX_MM) == pytest.approx(123.5)
    assert base_max_for_tail(TabSystem.NONE, TAIL_MAX_MM) == float("inf")
    rider = _omar_rider()
    sheet = anchor(60.0, Skill.PRO, design_speed=8.5, config=FinConfig.THRUSTER,
                   material="ppa-cf", tabs=TabSystem.CLICK_TAB)
    assert sheet.base_max_mm == pytest.approx(123.5)
    for base, bad in ((120.0, False), (131.4, True)):
        fin = FinParams(outline=OutlineParams(**{**_OMAR_BIG_AS_RIDDEN["outline"], "base": base}),
                        foil=FoilParams(**_OMAR_BIG_AS_RIDDEN["foil"]))
        r = evaluate(fin, rider)
        assert ("base_max" in r.penalties) is bad, (base, r.penalties)
        assert any("behind the tab set" in i for i in check_anchor(fin, sheet)) is bad
