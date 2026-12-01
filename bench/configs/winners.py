"""The fins of `fins/` read on the set, as the scoring reads them (hydro_model "lattice-set").

    uv run python bench/configs/winners.py

One line per set for the 60 kg test rider at 7.5 m/s and 48 deg of lean: the one-blade search's
fin of each setup put into its set, the shipped gen-2 thruster, and the fins searched on the
set. Sets: a thruster's side fin with the ridden gen-1 centre unless it has a searched centre;
a quad as four of the one blade; a 2 + 1 with the library's template centre.
"""

from __future__ import annotations

import json
from pathlib import Path

import fingen.optimize as O
from fingen.outline import metrics
from fingen.params import FinConfig, FinSetParams, TabSystem

HERE = Path(__file__).parent
GATES = {"stress_sf_min": 1.5, "washout_max": 0.015, "tab_sf_min": None}
T, W, Q, P, S = (FinConfig.THRUSTER, FinConfig.TWIN, FinConfig.QUAD, FinConfig.TWO_PLUS_ONE,
                 FinConfig.SINGLE)


def fin(name: str):
    path = HERE / "fins" / f"{name}.json" if "/" not in name else HERE / name
    d = json.loads(path.read_text())
    return O.fin_from_dict(d.get("fin", d))


ROWS = (  # label, config, designed fin, the centre of its set (thrusters)
    ("thruster, gen-2 sides as shipped, ridden centre", T,
     "../foil-family/fins/side-shipped-gen2.json", "ridden-centre"),
    ("thruster, one-blade side, ridden centre", T, "oneblade-thruster", "ridden-centre"),
    ("thruster on the set: upright side, its centre (5 of 8 seeds)", T,
     "set5-thruster-upright-side", "set5-thruster-upright-centre"),
    ("thruster on the set: low side, its centre (3 of 8 seeds)", T,
     "set5-thruster-low-side", "set5-thruster-low-centre"),
    ("thruster on the set, round four: the set that was simulated", T, "set-thruster-side",
     "set-thruster-centre"),
    ("twin, one-blade", W, "oneblade-twin", None),
    ("twin on the set: large (4 of 8 seeds)", W, "set5-twin-large", None),
    ("twin on the set: upright, 5 % camber (4 of 8 seeds)", W, "set5-twin-upright", None),
    ("quad, one blade front and rear", Q, "oneblade-quad", None),
    ("2 + 1, one-blade sides, template centre", P, "oneblade-two_plus_one", None),
    ("single, one-blade", S, "oneblade-single", None),
)


def main() -> None:
    print("| set | designed fin | hold | first to its mark, leeway ° | drag going straight N | "
          "at the working force N | at the turn's force N (leeway °) | of it the outside fins' | "
          "score |")
    print("|---|---|---|---|---|---|---|---|---|")
    for label, cfg, name, centre in ROWS:
        f = fin(name)
        ctx = FinSetParams(config=cfg, center=fin(centre)) if centre else None
        single = cfg is S
        rider = O.RiderSpec(
            weight_kg=60.0, config=cfg, material="ppa-cf",
            tabs=TabSystem("single_tab" if single else "click_tab"), bank_deg=48.0, speed_ms=7.5,
            scoring="frontier", hydro_model="lattice-set", set_context=ctx,
            **({} if single else {"side_foil": "cambered"}), **GATES)
        e = O.evaluate(f, rider)
        m, o, fo = e.margins, f.outline, f.foil
        k = O.sethydro.knee(O.set_with(f, rider), 7.5)
        turn = O.sethydro.point(O.set_with(f, rider), 7.5, m["set_leeway_turn_deg"])
        outside = sum(v for n, v in turn.drag_n.items() if n.endswith("left")) / turn.total_drag_n
        camber = f"{100 * fo.camber_ratio:.1f} % camber, " if fo.camber_ratio > 0 else ""
        print(f"| {label} | {metrics(o).area:,.0f} mm², {o.depth:.0f} deep, {camber}"
              f"t/c {fo.thickness_ratio:.3f} | {m['hold_ratio']:.2f} | "
              f"{k.first.replace('_', ' ')}, "
              f"{k.leeway_deg:.1f} | {m['trim_drag_n']:.1f} | {m['work_drag_n']:.1f} | "
              f"{m['turn_drag_n']:.1f} ({m['set_leeway_turn_deg']:.1f}) | {outside:.2f} | "
              f"{e.objective:+.2f}{'' if e.feasible else ' (not feasible)'} |")


if __name__ == "__main__":
    main()
