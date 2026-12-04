"""One search on the placed set, one seed, written as a result file.

    FINGEN_WORKERS=1 uv run python bench/configs/set_search.py thruster 0 out/thruster-0.json
        [--budget 6000] [--hold-surplus yes|no] [--sweep-max 40] [--camber-min 0.02]
        [--rounds 2] [--start RESULT.json] [--joint] [--sigma 0.08]
        [--speed 7.5 --bank 48 --stress-sf 1.5 --washout 0.015]

The 60 kg test rider of this directory (7.5 m/s, 48 deg of lean, PPA-CF, click tabs, a single
on the box tab of a centre box since 2026-12-04 and on the long single tab before; bending
1.5, washout 1.5 %, no tab gate), scored on the set by the frontier score, cambered side
fins. How the fin on the outside of the turn is read is the environment's
(FINGEN_OUTSIDE_FIN_RULE, default "sections"; "worse" scores every good at the worse of the
two readings, at twice the time, and is what a fin to be built is searched on) and is
written into the file, with the set's leeway at the working and the turn's force. One
process per seed: run seeds side by side, each with FINGEN_WORKERS=1.

`--rounds` (default 1): the library searches the side fin with a template centre and then the
centre for that side fin, once each. A further round searches the side fin again in the set
the best round so far ended with (from that side fin, camber and all, another seed), then the
centre again from that set's centre, which is kept where nothing found serves the set better;
the round with the best set is kept and every round's score is written into the file. Each
round costs the whole budget. `--speed`, `--bank`, `--stress-sf` and `--washout` put another design
turn or another rider's gates in place of this directory's test rider's; `--tab-sf` switches
the tab gate on at that safety factor (off in this directory's searches, as in the rider
files the fins on the water were made from). `--response LOW HIGH` holds the set's side
force per degree of slip at the working force inside a band, N per degree (a taste, like
yaw stiffness and roll damping: `optimize.SET_TASTES`).

`--start` begins the first round at the set of another result file (its designed fin as the
starting point, its centre or rear fin as the set it is searched in): for a score with
several basins, where seeds from the library's own starting points end in different ones
and the best known fin is on file. The start is scored and kept unless a round betters it,
so a search started at a set never ends below it. Written into the file.

`--joint` searches both designed fins of the set at once (`optimize.optimize_joint`: a
thruster's side and centre, a quad's front and rear), in place of one after the other; a
further round then starts again at the best set so far with another seed. `--sigma` is the
width the searches start with as a share of the box (0.25 in the library: the whole box);
about 0.08 refines near a `--start` set, which the full width leaves more often than not.

`--sweep-max` narrows the search's sweep bound (60 deg in the library) for a what-if: what the
search makes inside the range the model has been checked in (40 deg, item 57). `--camber-min`
raises the side fin's least camber (none in the library) for another: what it makes where
the outside fin's rule is measured (from 2 % of camber up). Both are written into the file;
neither is a gate of the library's.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import time
from pathlib import Path

import fingen.optimize as O
from fingen import sethydro
from fingen.params import FinConfig, FinSetParams, TabParams, TabSystem

GATES = {"stress_sf_min": 1.5, "washout_max": 0.015, "tab_sf_min": None}
SPEED, BANK, WEIGHT = 7.5, 48.0, 60.0


def rider_for(config: FinConfig, hold_surplus: bool | None = None, **kw) -> O.RiderSpec:
    single = config is FinConfig.SINGLE
    return O.RiderSpec(**{
        "weight_kg": WEIGHT, "config": config, "material": "ppa-cf",
        "tabs": TabSystem("box_tab" if single else "click_tab"), "bank_deg": BANK,
        "speed_ms": SPEED, "scoring": "frontier", "hydro_model": "lattice-set",
        "hold_surplus": hold_surplus, **({} if single else {"side_foil": "cambered"}),
        **GATES, **kw})


def _rank(res: O.OptimizationResult) -> tuple[bool, float]:
    """Feasible first (every designed fin of the set), then the lower score."""
    second = res.center_result or res.rear_result
    return (res.result.feasible and (second is None or second.feasible),
            -res.result.objective)


def _second(res: O.OptimizationResult):
    """The second designed fin of a result's set: the centre, or a quad's rear pair (the
    front blade again where the set has no rear blade of its own)."""
    own = res.center or res.rear or (res.fin_set.rear if res.fin_set is not None else None)
    return own or res.fin


def search(rider: O.RiderSpec, budget: int, seed: int, rounds: int = 1, start=None,
           joint: bool = False, sigma: float | None = None):
    """(the best round's result, every round's (seed, score, feasible)). `start`: a
    (designed fin, set) pair the first round begins at, in place of the library's own
    starting points and template set. `joint`: both designed fins of the set in one
    search (`optimize.optimize_joint`)."""
    best, log, context, x0 = None, [], rider.set_context, None
    if start is not None:
        context, x0 = start[1], O.start_from(start[0], rider)
        best = as_result(start[0], context, rider, seed)     # kept unless a round betters it
        log.append({"seed": "start", "objective": best.result.objective,
                    "feasible": _rank(best)[0]})
    for k in range(max(rounds, 1)):
        if joint:
            pair = None if best is None else (best.fin, _second(best))
            res = O.optimize_joint(rider, budget_evals=budget, seed=seed + 101 * k,
                                   workers=1, start=pair, sigma=sigma)
        else:
            r = dataclasses.replace(rider, set_context=context)
            res = O.optimize(r, budget_evals=budget, seed=seed + 101 * k, workers=1, x0=x0,
                             sigma=sigma)
        log.append({"seed": seed + 101 * k, "objective": res.result.objective,
                    "feasible": _rank(res)[0]})
        if best is None or _rank(res) > _rank(best):
            best = res
        if best.fin_set is None:
            break                       # nothing to go round on (a twin, a single)
        context, x0 = best.fin_set, O.start_from(best.fin, rider)
    return best, log


def as_result(fin, context, rider: O.RiderSpec, seed: int) -> O.OptimizationResult:
    """A set on file as a search result: what a search started there ends at when it
    finds nothing better."""
    r = dataclasses.replace(rider, set_context=context)
    fin_set = O.set_with(fin, r)
    in_set = dataclasses.replace(rider, set_context=fin_set)
    centre = centre_result = None
    if rider.config in O._CENTER_DESIGN_CONFIGS:
        centre = fin_set.center
        centre_result = O.evaluate(centre, in_set, rear_member=True)
    goes_round = centre is not None or rider.config is FinConfig.QUAD
    return O.OptimizationResult(
        fin=fin, result=O.evaluate(fin, in_set), rider=r, history=[], stage_boundary=0,
        n_evals=1, seed=seed, grooves_enabled=False, center=centre,
        center_result=centre_result, fin_set=fin_set if goes_round else None)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("config", choices=[c.value for c in FinConfig])
    ap.add_argument("seed", type=int)
    ap.add_argument("out", type=Path)
    ap.add_argument("--budget", type=int, default=6000)
    ap.add_argument("--hold-surplus", choices=("yes", "no"), default=None)
    ap.add_argument("--sweep-max", type=float, default=None)
    ap.add_argument("--camber-min", type=float, default=None)
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--start", type=Path, default=None)
    ap.add_argument("--joint", action="store_true")
    ap.add_argument("--sigma", type=float, default=None)
    ap.add_argument("--speed", type=float, default=SPEED)
    ap.add_argument("--bank", type=float, default=BANK)
    ap.add_argument("--stress-sf", type=float, default=GATES["stress_sf_min"])
    ap.add_argument("--washout", type=float, default=GATES["washout_max"])
    ap.add_argument("--tab-sf", type=float, default=None)
    ap.add_argument("--response", type=float, nargs=2, default=None, metavar=("LOW", "HIGH"))
    a = ap.parse_args()
    surplus = None if a.hold_surplus is None else a.hold_surplus == "yes"
    if a.sweep_max is not None:
        O._SLIDER_BOUNDS = tuple((n, lo, a.sweep_max if n == "sweep" else hi)
                                 for n, lo, hi in O._SLIDER_BOUNDS)
    rider = rider_for(FinConfig(a.config), surplus, speed_ms=a.speed, bank_deg=a.bank,
                      stress_sf_min=a.stress_sf, washout_max=a.washout,
                      **({} if a.tab_sf is None else {"tab_sf_min": a.tab_sf}),
                      **({} if a.camber_min is None else {"camber_min": a.camber_min}),
                      **({} if a.response is None else
                         {"taste_bands": {"response_n_per_deg": tuple(a.response)}}))
    start = None
    if a.start is not None:
        d0 = json.loads(a.start.read_text())
        # a fin on file carries no tabs: it is read on this rider's, as every candidate is
        tabs = TabParams(system=rider.tabs)

        def fin_of(key):
            return dataclasses.replace(O.fin_from_dict(d0[key]), tabs=tabs)

        ctx = (FinSetParams(config=rider.config, center=fin_of("center_fin"))
               if "center_fin" in d0 else
               FinSetParams(config=rider.config, rear=fin_of("rear_fin"))
               if "rear_fin" in d0 else None)
        start = (fin_of("fin"), ctx)
    t0 = time.time()
    res, rounds = search(rider, a.budget, a.seed, a.rounds, start, a.joint, a.sigma)
    d = O.result_to_dict(res)
    m = res.result.margins
    d["set_search"] = {
        "rider": f"{WEIGHT:g} kg, {a.speed:g} m/s, {a.bank:g} deg, PPA-CF",
        "gates": (f"bending {a.stress_sf:g}, washout {100 * a.washout:g} %, "
                  + ("no tab gate" if a.tab_sf is None else f"tab {a.tab_sf:g}")),
        "rounds": rounds,
        "outside_fin_rule": sethydro.OUTSIDE_FIN_RULE,
        "sweep_term": sethydro.SWEEP_TERM,
        "hold_surplus": rider.resolved_hold_surplus(),
        "budget": a.budget, "seed": a.seed, "wall_s": round(time.time() - t0, 1),
        "sweep_max_deg": dict((n, hi) for n, _, hi in O._SLIDER_BOUNDS)["sweep"],
        "camber_min": O._CAMBER_BOUNDS[0] if a.camber_min is None else a.camber_min,
        "start": None if a.start is None else a.start.name,
        "joint": a.joint, "sigma": a.sigma, "response_band_n_per_deg": a.response,
        "response_n_per_deg": m.get("response_n_per_deg"),
        "slip_deg": {k: m[k] for k in ("set_leeway_work_deg", "set_leeway_turn_deg") if k in m},
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(d, indent=1))
    o = res.fin
    print(f"{a.config} seed {a.seed}: objective {res.result.objective:+.3f}, feasible "
          f"{res.result.feasible}, depth {o.outline.depth:.0f} mm, camber "
          f"{100 * o.foil.camber_ratio:.1f} %, t/c {o.foil.thickness_ratio:.3f}, "
          f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
