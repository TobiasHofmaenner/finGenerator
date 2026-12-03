"""One search on the placed set, one seed, written as a result file.

    FINGEN_WORKERS=1 uv run python bench/configs/set_search.py thruster 0 out/thruster-0.json
        [--budget 6000] [--hold-surplus yes|no] [--sweep-max 40] [--camber-min 0.02]

The 60 kg test rider of this directory (7.5 m/s, 48 deg of lean, PPA-CF, click tabs; bending
1.5, washout 1.5 %, no tab gate), scored on the set by the frontier score, cambered side
fins. How the fin on the outside of the turn is read is the environment's
(FINGEN_OUTSIDE_FIN_RULE, default "sections") and is written into the file, with the set's
leeway at the working and the turn's force. One process per seed: run seeds side by side,
each with FINGEN_WORKERS=1.

`--sweep-max` narrows the search's sweep bound (60 deg in the library) for a what-if: what the
search makes inside the range the model has been checked in (40 deg, item 57). `--camber-min`
raises the side fin's least camber (none in the library) for another: what it makes where
the outside fin's rule is measured (from 2 % of camber up). Both are written into the file;
neither is a gate of the library's.
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import fingen.optimize as O
from fingen import sethydro
from fingen.params import FinConfig, TabSystem

GATES = {"stress_sf_min": 1.5, "washout_max": 0.015, "tab_sf_min": None}
SPEED, BANK, WEIGHT = 7.5, 48.0, 60.0


def rider_for(config: FinConfig, hold_surplus: bool | None = None, **kw) -> O.RiderSpec:
    single = config is FinConfig.SINGLE
    return O.RiderSpec(
        weight_kg=WEIGHT, config=config, material="ppa-cf",
        tabs=TabSystem("single_tab" if single else "click_tab"), bank_deg=BANK, speed_ms=SPEED,
        scoring="frontier", hydro_model="lattice-set", hold_surplus=hold_surplus,
        **({} if single else {"side_foil": "cambered"}), **GATES, **kw)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("config", choices=[c.value for c in FinConfig])
    ap.add_argument("seed", type=int)
    ap.add_argument("out", type=Path)
    ap.add_argument("--budget", type=int, default=6000)
    ap.add_argument("--hold-surplus", choices=("yes", "no"), default=None)
    ap.add_argument("--sweep-max", type=float, default=None)
    ap.add_argument("--camber-min", type=float, default=None)
    a = ap.parse_args()
    surplus = None if a.hold_surplus is None else a.hold_surplus == "yes"
    if a.sweep_max is not None:
        O._SLIDER_BOUNDS = tuple((n, lo, a.sweep_max if n == "sweep" else hi)
                                 for n, lo, hi in O._SLIDER_BOUNDS)
    if a.camber_min is not None:
        O._CAMBER_BOUNDS = (a.camber_min, O._CAMBER_BOUNDS[1])
    rider = rider_for(FinConfig(a.config), surplus)
    t0 = time.time()
    res = O.optimize(rider, budget_evals=a.budget, seed=a.seed, workers=1)
    d = O.result_to_dict(res)
    m = res.result.margins
    d["set_search"] = {
        "rider": f"{WEIGHT:g} kg, {SPEED:g} m/s, {BANK:g} deg, PPA-CF",
        "gates": "bending 1.5, washout 1.5 %, no tab gate",
        "outside_fin_rule": sethydro.OUTSIDE_FIN_RULE,
        "sweep_term": sethydro.SWEEP_TERM,
        "hold_surplus": rider.resolved_hold_surplus(),
        "budget": a.budget, "seed": a.seed, "wall_s": round(time.time() - t0, 1),
        "sweep_max_deg": dict((n, hi) for n, _, hi in O._SLIDER_BOUNDS)["sweep"],
        "camber_min": O._CAMBER_BOUNDS[0],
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
