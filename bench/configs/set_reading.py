"""A whole fin set read at once (`fingen.sethydro`): what it holds, what each fin carries,
what it costs.

    uv run python bench/configs/set_reading.py <set.json> [...] [--weight=60 --speed=7.5
                                               --lean=48] [--json=out.json]

set.json: {"config": "thruster", "side": "<fin.json>", "center": "<fin.json>", "toe": 3.5, ...}
(paths relative to the file; any key of `FinSetParams`; a fin file is an optimizer result
with a "fin" key or a bare fin dict).

Printed per set: the side force the turn asks of the fins (`sizing.FIN_FORCE_SHARE` of rider
and board at the lean angle), the set's knee and the force it holds there, every fin counted
up to its own mark (hold = that force over the turn's), each fin's own mark, what it is
credited with, and its share at the set's knee and at the working force (the
scoring's: a side blade's working force over the share it was calibrated at, the same
number for every setup), and the drag going straight and at the working force, fin by fin.

A model's reading: no set of these fins at these placements has been simulated.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from fingen import sethydro, sizing, spider
from fingen.optimize import SET_WORK_SHARE, fin_from_dict
from fingen.outline import metrics
from fingen.params import FinConfig, FinSetParams


def load_fin(path: Path):
    data = json.loads(path.read_text())
    return fin_from_dict(data.get("fin", data))


def load_set(path: Path) -> FinSetParams:
    d = json.loads(path.read_text())
    kw = {k: v for k, v in d.items() if k not in ("config", "side", "center", "note")}
    for slot in ("side", "center"):
        kw[slot] = load_fin(path.parent / d[slot]) if d.get(slot) else None
    return FinSetParams(config=FinConfig(d["config"]), **kw)


def work_force_n(weight_kg: float) -> float:
    """The set's working force as the scoring has it (`optimize.SET_WORK_SHARE`)."""
    return spider.work_force_n(weight_kg) / SET_WORK_SHARE


def reading(sp: FinSetParams, speed: float, weight_kg: float, lean_deg: float) -> dict:
    k = sethydro.knee(sp, speed)
    f_turn, f_work = sizing.turn_force_n(weight_kg, lean_deg), work_force_n(weight_kg)
    work = sethydro.at_force(sp, speed, f_work, k.leeway_deg)
    turn = sethydro.at_force(sp, speed, f_turn, k.leeway_deg)
    straight = sethydro.point(sp, speed, 0.0)
    return {
        "config": sp.config.value, "weight_kg": weight_kg, "speed": speed, "lean_deg": lean_deg,
        "turn_force_n": f_turn, "knee_leeway_deg": k.leeway_deg, "first": k.first,
        "force_at_knee_n": k.force_n, "hold": k.force_n / f_turn,
        "knee_by_fin_deg": {n: (v if math.isfinite(v) else None) for n, v in k.by_fin_deg.items()},
        "other_side_mark_deg": k.lower_by_fin_deg, "credited_n": k.credited_n,
        "force_solved_at_knee_n": sethydro.point(sp, speed, k.leeway_deg).total_force_n,
        "share_at_knee": k.share,
        "work_force_n": f_work, "work_force_made_n": work.total_force_n,
        "leeway_work_deg": work.leeway_deg, "share_at_work": work.share(),
        "drag_work_n": work.total_drag_n, "drag_work_by_fin_n": work.drag_n,
        "drag_trim_n": sethydro.trim_drag_n(sp, speed),
        "leeway_turn_deg": turn.leeway_deg,
        "drag_turn_n": f_turn * turn.total_drag_n / turn.total_force_n,
        "drag_turn_outside_share": sum(v for n, v in turn.drag_n.items() if n.endswith("left"))
        / turn.total_drag_n,
        "drag_straight_by_fin_n": straight.drag_n, "force_straight_by_fin_n": straight.force_n,
        "area_mm2": {n: metrics(sethydro.fin_of(sp, n).outline).area for n in k.share},
    }


def show(name: str, r: dict) -> None:
    print(f"\n== {name}: {r['config']}, {r['weight_kg']:g} kg, {r['speed']:g} m/s, "
          f"lean {r['lean_deg']:g} deg")
    print(f"  the turn asks {r['turn_force_n']:.0f} N of the fins; the set's knee is at leeway "
          f"{r['knee_leeway_deg']:.1f} deg ({r['first']} first), where it holds "
          f"{r['force_at_knee_n']:.0f} N: hold {r['hold']:.2f} (the solve there has "
          f"{r['force_solved_at_knee_n']:.0f} N, fins past their marks included)")
    for n in r["share_at_knee"]:
        own = r["knee_by_fin_deg"][n]
        if own is None and n in r["other_side_mark_deg"]:
            own_txt = f"other side {r['other_side_mark_deg'][n]:.1f}"
        else:
            own_txt = "none" if own is None else format(own, ".1f")
        print(f"    {n:12s} {r['area_mm2'][n]:6.0f} mm2  own mark {own_txt:>15s}  credited "
              f"{r['credited_n'][n]:5.0f} N, share at the knee "
              f"{r['share_at_knee'][n]:+.2f}, at the working force {r['share_at_work'][n]:+.2f}"
              f"  drag there {r['drag_work_by_fin_n'][n]:5.1f} N  straight: "
              f"{r['force_straight_by_fin_n'][n]:+6.1f} N side, "
              f"{r['drag_straight_by_fin_n'][n]:.1f} N drag")
    print(f"  drag: going straight {r['drag_trim_n']:.1f} N; at the working force "
          f"({r['work_force_n']:.0f} N, leeway {r['leeway_work_deg']:.1f} deg) "
          f"{r['drag_work_n']:.1f} N; at the turn's force (leeway {r['leeway_turn_deg']:.1f} deg, "
          f"or the knee) {r['drag_turn_n']:.1f} N, {r['drag_turn_outside_share']:.2f} of it "
          "the outside fins'")


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--") and "=" in a)
    if not args:
        sys.exit(__doc__)
    weight, speed, lean = (float(opt.get(k, v))
                           for k, v in (("weight", 60), ("speed", 7.5), ("lean", 48)))
    out = {}
    for path in map(Path, args):
        out[path.stem] = r = reading(load_set(path), speed, weight, lean)
        show(path.stem, r)
    if "json" in opt:
        Path(opt["json"]).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
