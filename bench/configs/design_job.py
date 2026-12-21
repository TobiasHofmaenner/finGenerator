"""One job as the quiz's pipeline runs it, timed: `optimize.design_set` for a rider under the
worker's policy for a fin to be built.

    uv run python bench/configs/design_job.py OUT.json [--weight 60 --speed 7.5 --bank 48]
        [--budget 6000] [--workers 4] [--seed 0] [--start-width 0.12] [--hold 0.74]
        [--tabs click_tab] [--material ppa-cf] [--refine-from FILE.json]
        [--response LOW HIGH] [--tab-turn-sf 1.5 | --no-tab-gate | --peak-tab-gate]
        [--peak-stress-gate] [--level-within 0.25]
        [--feel-from BALANCED.json [--tail 0.85] [--roll 0.7]]
        [--largest-start out | only] [--refine-starts 2] [--start-search both-at-once]
        [--thick-starts added | only [--thick-tc 0.15]]

The rider is built as the worker builds it from a quiz job (finGenerator-cfd
`service/worker/optimizer.py`: `_SET_POLICY`, copied here and to be kept the same): the
placed-set model, frontier scoring, cambered side fins, click tabs, PPA-CF; washout 3 %,
the tab and the blade each holding 1.5 times the load of the rider's own hardest turn
(`RiderSpec.tab_turn_sf_min`, decision D13 of 2026-12-05; `blade_turn_sf_min`, the same
for the blade's bending, 2026-12-17), camber from 2 %, each good at the worse of the two
readings of the outside fin. Nothing else goes in: no file to start from.

Writes the set as `result_to_dict` has it, the ledger (what every start ended at, and the
refinement), the wall time and the evaluations spent. `--start-width` overrides the width
the starts are searched at (`optimize.COLD_START_SIGMA`) for the study of what the recipe's
parts buy; `--tab-turn-sf` sets the reserve of tab and blade to another value,
`--no-tab-gate` runs the rider with the tab read and not gated at all, `--peak-tab-gate`
with the gate of before 2026-12-05 (the tab at the peak-event load against the allowable,
at 1.0; the files in `design-jobs/range/` were made with it); `--peak-stress-gate` with
the bending gate of before 2026-12-17 (the blade at the peak-event load, 1.3 times the
allowable; every file up to `design-jobs/fixed/` was made with it). `--level-within` is
the recipe's rule for two level kinds of set (`optimize.KIND_LEVEL`; 0 switches it off:
the best score alone, as before 2026-12-17);
`--refine-from` runs the recipe's last step alone (`optimize_joint` at the refinement's
width) from the set in a result file, for the same rider flags: whether a design still
moves when it is refined again. `--response` holds the set's side force per degree of slip
at the working force to a band (`optimize.SET_TASTES`), for the lever's audit.
`--feel-from` with `--tail` and `--roll` runs the second half of
`optimize.design_set_with_tastes`: the rider held to the bands those multiples make of the
set in BALANCED.json (its response for the tail, its roll damping as placed for the roll;
below 1 "at most", above 1 "at least"), which is what a quiz job with a feel asked for
runs after its balanced set. `--largest-start` is a study of the recipe's last start
(`optimize.LARGEST_START`: the low-camber side fin at the deep end of the depth corridor
on the longest base the board takes with the widest tip; a rider on the size bound has
most other starts end outside their gates): `out` leaves it out, `only` searches it alone.
Files of 2026-12-19 and 12-20 carry "added" or "no" from when the start was this tool's
own and not yet the recipe's. `--refine-starts` is how many of the best starts are refined
(`optimize.REFINE_STARTS`; 1 is the recipe of before 2026-12-21). `--start-search
both-at-once` searches every start with its two fins together from where they begin
(`optimize_joint` at the starts' width) in place of side fin then centre fin.
`--thick-starts` adds the two low-camber starts again with a thick side section (t/c 0.15
where the template has 0.09), or searches those two alone.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import time
import types
from pathlib import Path

import fingen.optimize as O
from fingen.params import FinConfig, TabParams, TabSystem

POLICY = {"stress_sf_min": None, "blade_turn_sf_min": 1.5, "washout_max": 0.03,
          "tab_sf_min": None, "tab_turn_sf_min": 1.5, "camber_min": 0.02,
          "outside_fin_rule": "worse"}
# The policy before 2026-12-17: the blade's bending at the peak-event load in place of
# the floor in the rider's own hardest turn. `--peak-stress-gate`.
PEAK_STRESS_GATE = {"stress_sf_min": 1.3, "blade_turn_sf_min": None}
# The policy before 2026-12-05 (decision D13): the tab gate at the peak-event load in
# place of the floor on the tab in the rider's own hardest turn. `--peak-tab-gate`.
PEAK_TAB_GATE = {"tab_sf_min": 1.0, "tab_turn_sf_min": None}
NO_TAB_GATE = {"tab_sf_min": None, "tab_turn_sf_min": None}


def rider_for(weight: float, speed: float, bank: float, hold: float | None,
              config: FinConfig = FinConfig.THRUSTER, tabs: str = "click_tab",
              material: str = "ppa-cf", tab_gate: bool | str = True,
              response: tuple[float, float] | None = None,
              tab_turn_sf: float | None = None,
              peak_stress_gate: bool = False,
              bands: dict[str, tuple[float, float]] | None = None) -> O.RiderSpec:
    """`tab_gate`: True for the policy's floor on the tab in the rider's own turn (at
    `tab_turn_sf` where one is given: the reserve asked of tab and blade), False for no
    tab gate of either kind, "peak" for the gate of before 2026-12-05.
    `peak_stress_gate`: the bending gate of before 2026-12-17."""
    policy = {**POLICY, **(PEAK_TAB_GATE if tab_gate == "peak" else {} if tab_gate
                           else NO_TAB_GATE), **(PEAK_STRESS_GATE if peak_stress_gate else {})}
    if tab_turn_sf is not None and tab_gate is True:
        policy["tab_turn_sf_min"] = tab_turn_sf
    if tab_turn_sf is not None and not peak_stress_gate:
        policy["blade_turn_sf_min"] = tab_turn_sf
    return O.RiderSpec(
        weight_kg=weight, config=config, material=material, tabs=TabSystem(tabs),
        bank_deg=bank, speed_ms=speed, scoring="frontier", hydro_model="lattice-set",
        side_foil="cambered", aspirations=None if hold is None else {"hold": hold},
        taste_bands=bands or (None if response is None
                              else {"response_n_per_deg": response}), **policy)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--weight", type=float, default=60.0)
    ap.add_argument("--speed", type=float, default=7.5)
    ap.add_argument("--bank", type=float, default=48.0)
    ap.add_argument("--hold", type=float, default=None)
    ap.add_argument("--budget", type=int, default=6000)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--start-width", type=float, default=None)
    ap.add_argument("--tabs", default="click_tab")
    ap.add_argument("--material", default="ppa-cf")
    ap.add_argument("--no-tab-gate", action="store_true")
    ap.add_argument("--peak-tab-gate", action="store_true")
    ap.add_argument("--tab-turn-sf", type=float, default=None)
    ap.add_argument("--peak-stress-gate", action="store_true")
    ap.add_argument("--level-within", type=float, default=O.KIND_LEVEL)
    ap.add_argument("--refine-from", type=Path, default=None)
    ap.add_argument("--largest-start", choices=("in", "out", "only"), default="in")
    ap.add_argument("--refine-starts", type=int, default=O.REFINE_STARTS)
    ap.add_argument("--thick-starts", choices=("no", "added", "only"), default="no")
    ap.add_argument("--thick-tc", type=float, default=0.15)
    ap.add_argument("--start-search", choices=("side-then-centre", "both-at-once"),
                    default="side-then-centre")
    ap.add_argument("--response", type=float, nargs=2, default=None, metavar=("LOW", "HIGH"))
    ap.add_argument("--feel-from", type=Path, default=None)
    ap.add_argument("--tail", type=float, default=1.0)
    ap.add_argument("--roll", type=float, default=1.0)
    a = ap.parse_args()
    if a.start_width is not None:
        O.COLD_START_SIGMA = a.start_width          # read in this process only
    gate = "peak" if a.peak_tab_gate else not a.no_tab_gate
    feel = None
    if a.feel_from is not None:
        # the balanced set re-read with today's library for this rider: its own response
        # and roll damping are what the multiples are of
        ref = json.loads(a.feel_from.read_text())
        plain = rider_for(a.weight, a.speed, a.bank, a.hold, tabs=a.tabs, material=a.material,
                          tab_gate=gate, tab_turn_sf=a.tab_turn_sf,
                          peak_stress_gate=a.peak_stress_gate)
        tabs0 = TabParams(system=plain.tabs)
        balanced = O.joint_results(*(dataclasses.replace(O.fin_from_dict(ref[k]), tabs=tabs0)
                                     for k in ("fin", "center_fin")), plain)[1]
        reference = {n: float(balanced.margins[n]) for n in O.SET_TASTES}
        multiples = {"response_n_per_deg": a.tail, "set_roll_damping_nm_s": a.roll}
        feel = {"from": a.feel_from.name, "reference": reference, "multiples": multiples,
                "bands": O.taste_bands_from_multiples(reference, multiples)}
        feel_reference = types.SimpleNamespace(result=balanced)
        # as `design_set_with_tastes` runs its second pass: the best score alone
        a.level_within = 0.0
    rider = rider_for(a.weight, a.speed, a.bank, a.hold, tabs=a.tabs, material=a.material,
                      tab_gate=gate, tab_turn_sf=a.tab_turn_sf,
                      peak_stress_gate=a.peak_stress_gate,
                      response=None if a.response is None else tuple(a.response),
                      bands=None if feel is None else feel["bands"])
    marks: list[tuple[float, str]] = []

    def progress(p: O.OptimizeProgress) -> None:
        name = p.stage.split(":")[0]
        if not marks or marks[-1][1] != name:
            marks.append((time.time(), name))

    t0 = time.time()
    if a.refine_from is None:
        starts = None
        if a.largest_start != "in":
            # the recipe's last start (since 2026-12-20) left out, or searched alone
            starts = [st for st in O.cold_starts(rider)
                      if (st[0] == O.LARGEST_START) == (a.largest_start == "only")]
        if a.thick_starts != "no":
            # the low-camber starts at both depths with a thick side section: a thick,
            # lightly cambered fin on the outside of the turn stays attached up to the
            # set's knee, and a search from a thin one does not cross to it
            first = O.cold_starts(rider)
            low = [(n, sd, c) for n, sd, c in first
                   if abs(sd.foil.camber_ratio - O.COLD_START_CAMBERS[0]) < 1e-9]
            thick = [(f"{n}, t/c {a.thick_tc:g}", dataclasses.replace(
                sd, foil=dataclasses.replace(sd.foil, thickness_ratio=a.thick_tc)), c)
                     for n, sd, c in low]
            starts = thick if a.thick_starts == "only" else [*(starts or first), *thick]
        start_depth_max = None
        if feel is not None and (min(feel["multiples"].values())
                                 < 1.0 - O.TASTE_MULTIPLE_DEADBAND):
            # as `design_set_with_tastes`: looser or quicker is the low kind's side, and
            # its starts are searched held low as well
            low, start_depth_max = O.held_low_starts(rider)
            starts = [*(starts or O.cold_starts(rider)), *low]
        design = O.design_set(rider, budget_evals=a.budget, seed=a.seed, workers=a.workers,
                              progress=progress, starts=starts,
                              start_search=a.start_search.replace("-", " "),
                              level_within=a.level_within, start_depth_max=start_depth_max,
                              refine_starts=a.refine_starts)
    else:
        d0 = json.loads(a.refine_from.read_text())
        tabs = TabParams(system=rider.tabs)
        side, centre = (dataclasses.replace(O.fin_from_dict(d0[k]), tabs=tabs)
                        for k in ("fin", "center_fin"))
        at_start = O.joint_results(side, centre, rider)[0]
        best = O.optimize_joint(rider, budget_evals=a.budget, seed=a.seed,
                                start=(side, centre), workers=a.workers, sigma=O.REFINE_SIGMA)
        design = O.SetDesign(best=best, ledger=[
            {"start": f"{a.refine_from.name} as filed", "objective": at_start,
             "feasible": bool(d0["set"]["feasible"]), "n_evals": 1, "wall_s": 0.0},
            {"start": "refined again", "objective": best.result.objective,
             "feasible": O._set_rank(best)[0], "n_evals": best.n_evals,
             "wall_s": time.time() - t0}])
    wall = time.time() - t0
    d = O.result_to_dict(design.best)
    m = design.best.result.margins
    d["design_job"] = {
        "rider": f"{a.weight:g} kg, {a.speed:g} m/s, {a.bank:g} deg, {a.material}, {a.tabs}"
                 + ("" if a.hold is None else f", hold {a.hold:g}")
                 + ("" if a.response is None
                    else f", response {a.response[0]:g} to {a.response[1]:g} N per deg"),
        "turn_force_n": m.get("set_turn_force_n"),
        "turn_force_at_7p5_ms_n": (None if m.get("set_turn_force_n") is None
                                   else m["set_turn_force_n"] * (7.5 / a.speed) ** 2),
        "policy": {k: getattr(rider, k) for k in POLICY},
        "budget_evals": a.budget, "workers": a.workers, "seed": a.seed,
        "start_width": O.COLD_START_SIGMA, "refine_width": O.REFINE_SIGMA,
        "largest_start": a.largest_start, "refine_starts": a.refine_starts,
        "start_search": a.start_search,
        "thick_starts": a.thick_starts, "thick_tc": a.thick_tc,
        "level_within": a.level_within, "kinds": design.kinds,
        "feel": None if feel is None else {**feel, **dict(zip(
            ("achieved", "reached"),
            O.set_feel(feel_reference, design.best, feel["bands"]), strict=True))},
        "ledger": design.ledger, "wall_s": round(wall, 1),
        "starts_began_s": [round(t - t0, 1) for t, _ in marks],
    }
    if design.alternative is not None:
        # the kind of set not chosen, whole, beside the design
        d["design_job"]["alternative"] = O.result_to_dict(design.alternative)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(d, indent=1))
    for row in design.ledger:
        print(f"  {row['start']:40s} {row['objective']:+.3f}  feasible {row['feasible']}  "
              f"{row['n_evals']} evaluations, {row['wall_s']:.0f} s"
              + (f"  ({row['side_depth_mm']:.0f} mm, {100 * row['side_camber']:.1f} %, "
                 f"{row['response_n_per_deg']:.1f} N per deg"
                 + (f", roll {row['set_roll_damping_nm_s']:.2f} N m s"
                    if "set_roll_damping_nm_s" in row else "") + ")"
                 if "response_n_per_deg" in row else "")
              + ("  left its kind, not taken" if row.get("left_its_kind") else ""))
    if design.kinds is not None:
        k = design.kinds

        def feel_of(w: dict) -> str:
            return (f"{w['score']:+.3f} at {w['response_n_per_deg']:.1f} N per deg, roll "
                    f"{w['set_roll_damping_nm_s']:.2f} N m s")
        print(f"two kinds: the best {feel_of(k['best'])}; the more direct "
              f"{feel_of(k['more_direct'])}"
              + (" (as its start found it)" if k["more_direct"].get("as_found") else "")
              + f"; {'level' if k['level'] else 'not level'} within {k['level_within']:g}: "
              f"{k['chosen']}")
    if feel is not None:
        # as the search held it: an "at most" by the most direct reading of the outside
        # fin, anything else by the least (`optimize.set_feel`)
        got = d["design_job"]["feel"]
        print("feel: " + ", ".join(
            f"{n} {got['achieved'][n] * feel['reference'][n]:.2f} = {got['achieved'][n]:.2f} "
            f"of the balanced set's {feel['reference'][n]:.2f} (asked "
            f"{feel['multiples'][n]:g}{'' if got['reached'][n] else ', NOT reached'})"
            for n in O.SET_TASTES))
    o = design.best.fin
    print(f"design: {design.best.result.objective:+.3f}, side {o.outline.depth:.0f} on "
          f"{o.outline.base:.0f}, {100 * o.foil.camber_ratio:.1f} %, t/c "
          f"{o.foil.thickness_ratio:.3f}; turn {m['turn_drag_n']:.1f} N, hold "
          f"{m['hold_ratio']:.2f}; feasible {design.best.result.feasible}; {wall:.0f} s "
          f"with {a.workers} workers")


if __name__ == "__main__":
    main()
