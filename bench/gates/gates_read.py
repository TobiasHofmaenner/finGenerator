"""Which search limits and gates each stored set sits on (docs/GEN3-PLAN.md item 3.4).

    uv run python bench/gates/gates_read.py FILE.json... [--all]

FILE.json are sets `bench/configs/design_job.py` ended in (with GATES_LIFT set as
`lift_job.py` had it, a set searched with a wall lifted is read on its own walls). Each
is read again with today's library on the policy a quiz job gets from the worker (no gate
at the peak-event load, tab and blade held to the rider's own hardest turn, washout 3 %,
camber from 2 %), whatever policy it was searched on.

For the side fin and the centre fin of a set, two kinds of wall:

  limit  the box a slider of the search runs in (`optimize._SLIDER_BOUNDS`, the camber
         gene). A design on a limit gets no penalty and no margin: the box simply ends.
  gate   something the evaluation refuses (`optimize.evaluate`'s penalties), with its
         slack as a share of the gate's own value.

A wall is "on" where a slider is within 1 % of its range from an end, or a gate's slack is
under 2 %. One line per set names the walls that are on and the three nearest others;
`--all` prints every wall of every fin. The summary counts, per wall, the sets it is on.
A model's reading of its own walls; nothing here says a wall is right.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "configs"))
sys.path.insert(0, str(Path(__file__).parent))
import feel_read  # noqa: E402
import lift  # noqa: E402

from fingen import optimize as O  # noqa: E402
from fingen import safety, sections, sizing, spider  # noqa: E402
from fingen.outline import metrics  # noqa: E402
from fingen.params import TabParams  # noqa: E402

LIFTED = lift.apply()      # GATES_LIFT: a file made by lift_job.py is read on its own walls
POLICY = {"stress_sf_min": None, "blade_turn_sf_min": 1.5, "tab_sf_min": None,
          "outside_fin_rule": "worse",
          **{k: lift.design_job.POLICY.get(k) for k in ("washout_max", "camber_min")},
          **({"tip_deflection_max_frac": lift.design_job.POLICY["tip_deflection_max_frac"]}
             if "tip_deflection_max_frac" in lift.design_job.POLICY else {})}
ON_LIMIT, ON_GATE = 0.01, 0.02


def walls(fin, res, rider, centre: bool) -> list[dict]:
    """Every wall of one fin: {name, kind, value, bound, slack, on}. `slack` is a share
    of a slider's range (limits) or of the gate's value (gates); negative = through it."""
    o, f, m = fin.outline, fin.foil, res.margins
    out = []

    def limit(name, value, lo, hi):
        p = (value - lo) / (hi - lo)
        for end, slack, bound in (("low", p, lo), ("high", 1.0 - p, hi)):
            out.append({"name": f"{name} {end}", "kind": "limit", "value": value,
                        "bound": bound, "slack": slack, "on": slack < ON_LIMIT})

    def gate(name, value, bound, at_least: bool, scale=None):
        scale = abs(bound) if scale is None else scale
        slack = ((value - bound) if at_least else (bound - value)) / scale
        out.append({"name": name, "kind": "gate", "value": value, "bound": bound,
                    "slack": slack, "on": slack < ON_GATE})

    values = {"depth": o.depth, "base": o.base, "sweep": o.sweep,
              "tip_width_ratio": o.tip_width_ratio, "le_fullness": o.le_fullness,
              "te_shape": o.te_shape, "thickness_ratio": f.thickness_ratio,
              "thickness_tip_factor": fin.thickness_tip_factor}
    for name, lo, hi in O._SLIDER_BOUNDS:
        limit(name, values[name], lo, hi)
    if not centre and rider.side_foil == "cambered":
        limit("camber", f.camber_ratio, max(O._CAMBER_BOUNDS[0], rider.camber_min or 0.0),
              O._CAMBER_BOUNDS[1])

    sheet = sizing.anchor(rider.weight_kg, rider.skill, design_speed=rider.speed,
                          config=rider.config, material=rider.material, tabs=rider.tabs,
                          member="center" if centre else "dominant",
                          area_max_factor=rider.area_max_factor, bank_deg=rider.bank_deg)
    d_lo, d_hi = O._DEPTH_CORRIDOR_MM[rider.config]
    gate("depth corridor low", o.depth, d_lo, True)
    gate("depth corridor high", o.depth, d_hi, False)
    ar = metrics(o).aspect_ratio
    gate("aspect ratio low", ar, O.AR_GEO_MIN, True)
    gate("aspect ratio high", ar, O.AR_GEO_MAX, False)
    gate("area low", m["area_mm2"], sheet.area_min_mm2, True)
    if sheet.area_max_mm2 < float("inf"):
        gate("area high", m["area_mm2"], sheet.area_max_mm2, False)
    gate("base low (tab system)", o.base, sheet.base_min_mm, True)
    if sheet.base_max_mm < float("inf"):
        gate("base high (board fit)", o.base, sheet.base_max_mm, False)
    gate("capacity", m["capacity_n"], m["capacity_req_n"], True)
    gate("wet frequency", m["f_wet_hz"], O.F_WET_MIN_HZ, True)
    gate("divergence speed", m["divergence_ms"], O.DIVERGENCE_SF * rider.speed, True)
    if rider.tip_deflection_max_frac is not None:
        gate("tip deflection", abs(m["tip_deflection_mm"]) / o.depth,
             rider.tip_deflection_max_frac, False)
    if rider.washout_max is not None:
        gate("washout", abs(m["washout_pct"]) / 100.0, rider.washout_max, False)
    if rider.tab_turn_sf_min is not None and m.get("tab_turn_sf") is not None:
        gate("tab in the rider's turn", m["tab_turn_sf"], rider.tab_turn_sf_min, True)
    if rider.blade_turn_sf_min is not None and m.get("blade_turn_sf") is not None:
        gate("blade in the rider's turn", m["blade_turn_sf"], rider.blade_turn_sf_min, True)
    if m.get("tab_overhang_mm") is not None:
        gate("tab fit", -m["tab_overhang_mm"], 0.0, True, scale=6.0)
    tc_lo, tc_hi = sections.thickness_range(f.family, spider.SECTION_TABLE[rider.hydro_model])
    tcs = (f.thickness_ratio, f.thickness_ratio * fin.thickness_tip_factor)
    gate("section table thin", min(tcs), tc_lo, True)
    gate("section table thick", max(tcs), tc_hi, False)
    gate("forward hook", safety.hook_depth(o), safety.HOOK_MAX_MM, False,
         scale=safety.HOOK_PENALTY_SCALE_MM)
    gate("tip radius", safety.tip_radius(o), safety.TIP_RADIUS_MIN_MM, True)
    if not centre:
        gate("hold floor (the set)", m["hold_ratio"], rider.resolved_hold_min(), True)
    for w in out:
        w["fin"] = "centre" if centre else "side"
    return out


def read(path: Path) -> tuple[float, list[dict], dict]:
    d = json.loads(path.read_text())
    rider = dataclasses.replace(feel_read.rider_of(d), **POLICY)
    tabs = TabParams(system=rider.tabs)
    side, centre = (dataclasses.replace(O.fin_from_dict(d[k]), tabs=tabs)
                    for k in ("fin", "center_fin"))
    score, a, b, _ = O.joint_results(side, centre, rider)
    info = {"rider": f"{rider.weight_kg:.0f} kg, {rider.speed:g} m/s, {rider.bank_deg:g}°",
            "side": f"{side.outline.depth:.0f} on {side.outline.base:.0f}, "
                    f"{100 * side.foil.camber_ratio:.1f} %, t/c {side.foil.thickness_ratio:.3f}",
            "centre": f"{centre.outline.depth:.0f} on {centre.outline.base:.0f}, "
                      f"t/c {centre.foil.thickness_ratio:.3f}",
            "inside": bool(a.feasible and b.feasible),
            "penalties": {**a.penalties, **{f"centre {k}": v for k, v in b.penalties.items()}}}
    return score, walls(side, a, rider, False) + walls(centre, b, rider, True), info


def short(w: dict) -> str:
    unit = "of its range" if w["kind"] == "limit" else ""
    return f"{w['name']} ({100 * w['slack']:.0f} % {unit})".replace(" )", ")")


def main() -> None:
    args = sys.argv[1:]
    every = "--all" in args
    files = [Path(a) for a in args if not a.startswith("--")]
    count, n = Counter(), 0
    print("| set | rider | score | fin | on | the three nearest others |")
    print("|---|---|---|---|---|---|")
    for path in files:
        score, ws, info = read(path)
        n += 1
        name = f"{path.parent.name}/{path.stem}"
        for which in ("side", "centre"):
            mine = sorted((w for w in ws if w["fin"] == which), key=lambda w: w["slack"])
            on = [w for w in mine if w["on"]]
            near = [w for w in mine if not w["on"]][:3]
            for w in on:
                count[(which, w["name"], w["kind"])] += 1
            mark = "" if info["inside"] else " (outside a gate)"
            print(f"| {name} | {info['rider']} | {score:+.3f}{mark} "
                  f"| {which} {info[which]} | {'; '.join(w['name'] for w in on) or '–'} "
                  f"| {'; '.join(short(w) for w in near)} |")
            if every:
                for w in mine:
                    print(f"|  |  |  |  | {w['kind']} {w['name']}: {w['value']:.4g} "
                          f"against {w['bound']:.4g} | {100 * w['slack']:.1f} % |")
    print(f"\n| wall | kind | side fins on it (of {n}) | centre fins on it (of {n}) |")
    print("|---|---|---|---|")
    names = sorted({(k[1], k[2]) for k in count}, key=lambda k: -(count[("side", *k)]
                                                                   + count[("centre", *k)]))
    for nm, kind in names:
        print(f"| {nm} | {kind} | {count[('side', nm, kind)]} | {count[('centre', nm, kind)]} |")


if __name__ == "__main__":
    main()
