"""One job as the quiz's pipeline runs it, timed: `optimize.design_set` for a rider under the
worker's policy for a fin to be built.

    uv run python bench/configs/design_job.py OUT.json [--weight 60 --speed 7.5 --bank 48]
        [--budget 6000] [--workers 4] [--seed 0] [--start-width 0.12] [--hold 0.74]
        [--tabs click_tab] [--material ppa-cf] [--no-tab-gate] [--refine-from FILE.json]
        [--response LOW HIGH]

The rider is built as the worker builds it from a quiz job (finGenerator-cfd
`service/worker/optimizer.py`: `_SET_POLICY`, copied here and to be kept the same): the
placed-set model, frontier scoring, cambered side fins, click tabs, PPA-CF; bending 1.3,
washout 3 %, the tab gate at 1.0, camber from 2 %, each good at the worse of the two
readings of the outside fin. Nothing else goes in: no file to start from.

Writes the set as `result_to_dict` has it, the ledger (what every start ended at, and the
refinement), the wall time and the evaluations spent. `--start-width` overrides the width
the starts are searched at (`optimize.COLD_START_SIGMA`) for the study of what the recipe's
parts buy; `--no-tab-gate` runs the same rider with the tab's safety factor read and not
gated (what a rider the gate refuses would get, and what the tab then reads);
`--refine-from` runs the recipe's last step alone (`optimize_joint` at the refinement's
width) from the set in a result file, for the same rider flags: whether a design still
moves when it is refined again. `--response` holds the set's side force per degree of slip
at the working force to a band (`optimize.SET_TASTES`), for the lever's audit: the worker
does not take a taste on the set yet.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import time
from pathlib import Path

import fingen.optimize as O
from fingen.params import FinConfig, TabParams, TabSystem

POLICY = {"stress_sf_min": 1.3, "washout_max": 0.03, "tab_sf_min": 1.0,
          "camber_min": 0.02, "outside_fin_rule": "worse"}


def rider_for(weight: float, speed: float, bank: float, hold: float | None,
              config: FinConfig = FinConfig.THRUSTER, tabs: str = "click_tab",
              material: str = "ppa-cf", tab_gate: bool = True,
              response: tuple[float, float] | None = None) -> O.RiderSpec:
    policy = dict(POLICY) if tab_gate else {**POLICY, "tab_sf_min": None}
    return O.RiderSpec(
        weight_kg=weight, config=config, material=material, tabs=TabSystem(tabs),
        bank_deg=bank, speed_ms=speed, scoring="frontier", hydro_model="lattice-set",
        side_foil="cambered", aspirations=None if hold is None else {"hold": hold},
        taste_bands=None if response is None else {"response_n_per_deg": response}, **policy)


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
    ap.add_argument("--refine-from", type=Path, default=None)
    ap.add_argument("--response", type=float, nargs=2, default=None, metavar=("LOW", "HIGH"))
    a = ap.parse_args()
    if a.start_width is not None:
        O.COLD_START_SIGMA = a.start_width          # read in this process only
    rider = rider_for(a.weight, a.speed, a.bank, a.hold, tabs=a.tabs, material=a.material,
                      tab_gate=not a.no_tab_gate,
                      response=None if a.response is None else tuple(a.response))
    marks: list[tuple[float, str]] = []

    def progress(p: O.OptimizeProgress) -> None:
        name = p.stage.split(":")[0]
        if not marks or marks[-1][1] != name:
            marks.append((time.time(), name))

    t0 = time.time()
    if a.refine_from is None:
        design = O.design_set(rider, budget_evals=a.budget, seed=a.seed, workers=a.workers,
                              progress=progress)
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
        "policy": {**POLICY, **({"tab_sf_min": None} if a.no_tab_gate else {})},
        "budget_evals": a.budget, "workers": a.workers, "seed": a.seed,
        "start_width": O.COLD_START_SIGMA, "refine_width": O.REFINE_SIGMA,
        "ledger": design.ledger, "wall_s": round(wall, 1),
        "starts_began_s": [round(t - t0, 1) for t, _ in marks],
    }
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(d, indent=1))
    for row in design.ledger:
        print(f"  {row['start']:32s} {row['objective']:+.3f}  feasible {row['feasible']}  "
              f"{row['n_evals']} evaluations, {row['wall_s']:.0f} s")
    o = design.best.fin
    print(f"design: {design.best.result.objective:+.3f}, side {o.outline.depth:.0f} on "
          f"{o.outline.base:.0f}, {100 * o.foil.camber_ratio:.1f} %, t/c "
          f"{o.foil.thickness_ratio:.3f}; turn {m['turn_drag_n']:.1f} N, hold "
          f"{m['hold_ratio']:.2f}; feasible {design.best.result.feasible}; {wall:.0f} s "
          f"with {a.workers} workers")


if __name__ == "__main__":
    main()
