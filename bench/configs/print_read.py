"""Sets searched to be built (`set_search.py`), term by term, with what building asks.

    uv run python bench/configs/print_read.py set-search-print-worse/thruster-mid-*.json

A result of `design_job.py`, or the `result` block a worker returns, is read the same way
(the rider's weight, material and turn are the file's).

Per result, two lines. The fins: side (area, depth on base, sweep, tip width, camber,
thickness and its tip factor) and centre, or a quad's rear. The set: score, hold, drag
going straight, at the working force with its slip, and at the turn's force on each
reading of the outside fin with the slip there. Then what building asks of each fin: bending
safety factor in roll, tab safety factor (read, not gated, in these searches), washout,
and how far the tab stands out of the base section past what the loft allows (positive:
the fin cannot be built); last, how far the blade's edges stand outside the base's ends
(leading edge ahead of the front end / trailing edge behind the rear end, mm): nothing in
the model or the gates asks about that, so it is printed to be looked at.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import fingen.optimize as O
from fingen import sethydro
from fingen.outline import metrics, planform
from fingen.params import FinConfig, FinSetParams, TabParams, TabSystem
from fingen.sizing import tab_overhang_mm

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import set_search  # noqa: E402

TURN = ("weight_kg", "material", "speed_ms", "bank_deg", "stress_sf_min", "washout_max")


def outside_base(fin) -> tuple[float, float]:
    """(leading edge ahead of the base's front end, trailing edge behind its rear end), mm."""
    _, x_le, chord = planform(fin.outline)
    return float(max(0.0, -x_le.min())), float(max(0.0, (x_le + chord).max() - x_le[0] - chord[0]))


def main() -> None:
    for path in (Path(a) for a in sys.argv[1:]):
        d = json.loads(path.read_text())
        config = FinConfig(d["rider"]["config"])
        tabs = TabParams(system=TabSystem(d["rider"]["tabs"]))
        side = dataclasses.replace(O.fin_from_dict(d["fin"]), tabs=tabs)
        centre = (dataclasses.replace(O.fin_from_dict(d["center_fin"]), tabs=tabs)
                  if "center_fin" in d else None)
        rear = (dataclasses.replace(O.fin_from_dict(d["rear_fin"]), tabs=tabs)
                if "rear_fin" in d else None)
        turn = {k: d["rider"][k] for k in TURN if k in d["rider"]}
        ctx = (FinSetParams(config=config, center=centre) if centre is not None else
               FinSetParams(config=config, rear=rear) if rear is not None else None)
        rider = set_search.rider_for(config, set_context=ctx, **turn)
        read = {}
        for rule in sethydro.OUTSIDE_FIN_RULES:
            with sethydro.outside_fin_rule(rule):
                read[rule] = O.evaluate(side, rider)
        m = max(read.values(), key=lambda e: e.margins["turn_drag_n"]).margins
        o, f = side.outline, side.foil
        fins = (f"side {metrics(o).area:,.0f} mm², {o.depth:.0f} on {o.base:.0f}, swept "
                f"{o.sweep:.0f}°, tip {o.tip_width_ratio:.2f}, {100 * f.camber_ratio:.1f} %, "
                f"t/c {f.thickness_ratio:.3f} (tip ×{side.thickness_tip_factor:.2f})")
        if centre is not None:
            c = centre.outline
            fins += (f"; centre {metrics(c).area:,.0f} mm², {c.depth:.0f} on {c.base:.0f}, "
                     f"swept {c.sweep:.0f}°, tip {c.tip_width_ratio:.2f}, t/c "
                     f"{centre.foil.thickness_ratio:.3f}")
        if rear is not None:
            c = rear.outline
            fins += (f"; rear {metrics(c).area:,.0f} mm², {c.depth:.0f} on {c.base:.0f}, "
                     f"swept {c.sweep:.0f}°, tip {c.tip_width_ratio:.2f}, "
                     f"{100 * rear.foil.camber_ratio:.1f} %, t/c "
                     f"{rear.foil.thickness_ratio:.3f}")
        drags = ", ".join(f"{read[r].margins['turn_drag_n']:.1f} on {r}" for r in read)
        searched_on = ((d.get("set_search") or {}).get("outside_fin_rule")
                       or d["rider"].get("outside_fin_rule"))
        print(f"{path.name}: score {d['objective']:+.3f} on \"{searched_on}\" | {fins}")
        print(f"    hold {m['hold_ratio']:.2f}, {m['trim_drag_n']:.1f} N straight, "
              f"{m['work_drag_n']:.1f} N at {m['set_leeway_work_deg']:.1f}°, turn {drags} N at "
              f"{m['set_leeway_turn_deg']:.1f}°", end="")
        build = [("side", side, d["margins"])]
        if centre is not None:
            build.append(("centre", centre, d["center"]["margins"]))
        if rear is not None and "rear" in d:
            build.append(("rear", rear, d["rear"]["margins"]))
        print(" | " + "; ".join(
            f"{n}: bending {g['stress_sf_roll']:.1f}, tab {g['tab_sf']:.2f}, washout "
            f"{g['washout_pct']:.1f} %, tab out {tab_overhang_mm(fin):+.2f} mm, edges outside "
            f"the base {outside_base(fin)[0]:.1f} / {outside_base(fin)[1]:.1f} mm"
            for n, fin, g in build))


if __name__ == "__main__":
    main()
