"""What the tabs of a set from `design_job.py` (or a worker's `result` block) carry.

    uv run python bench/configs/tab_load.py RESULT.json...

Per file: the allowable and how it is made; then per designed fin the load the tab gate
takes (the one-blade share of the turn's force, with the roll transient: shear, root moment
and its arm), the stress at the tab's shoulder and the reading that follows, with the
moment at which the model has a dry tab break; then what the set's own solve has each fin
carrying at its knee, and the root moment that would be at the same arm; last the whole of
the turn's force shared as at the knee (the rider's own hardest turn on each fin), with how
many times that load the model's dry and wet as-printed strength is (no safety factor in
it; the stress concentration is). The rider is the file's (weight, turn, material, tabs; the
tab gate as the file's policy has it).
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import fingen.optimize as O
from fingen import sethydro, sizing, spider
from fingen.materials import get_card
from fingen.params import TabParams

sys.path.insert(0, str(Path(__file__).parent))
import design_job  # noqa: E402


def main() -> None:
    for path in (Path(a) for a in sys.argv[1:]):
        d = json.loads(path.read_text())
        d = d.get("worker", {}).get("result", d)
        r = d["rider"]
        rider = design_job.rider_for(
            r["weight_kg"], r["speed_ms"], r["bank_deg"], (r.get("aspirations") or {}).get("hold"),
            tabs=r["tabs"], material=r["material"], tab_gate=r.get("tab_sf_min") is not None)
        tabs = TabParams(system=rider.tabs)
        side = dataclasses.replace(O.fin_from_dict(d["fin"]), tabs=tabs)
        centre = dataclasses.replace(O.fin_from_dict(d["center_fin"]), tabs=tabs)
        _, a, b, fin_set = O.joint_results(side, centre, rider)
        card = get_card(rider.material)
        allow = sizing._MATERIAL_ALLOW_MPA[rider.material]
        dry = card.strength_xy_mpa * card.as_printed_retention
        f_turn = sizing.turn_force_n(rider.weight_kg, rider.bank_deg)
        print(f"{path.name}: {r['weight_kg']:g} kg, {r['speed_ms']:g} m/s, {r['bank_deg']:g} deg, "
              f"{rider.material}, {r['tabs']}; the turn asks {f_turn:.0f} N of the fins")
        print(f"  allowable {card.strength_xy_mpa:g} MPa x {card.wet_retention:g} wet x "
              f"{card.as_printed_retention:g} as printed / {sizing.STRUCTURAL_SF:g} = {allow:.1f} "
              f"MPa; stress concentration {sizing.KT_TAB:g}")
        arms = {}
        for name, fin, res, member in (("side", side, a, None), ("centre", centre, b, "center")):
            sheet = sizing.anchor(rider.weight_kg, rider.config, design_speed=rider.speed_ms,
                                  bank_deg=rider.bank_deg, tabs=rider.tabs,
                                  **({"member": member} if member else {}))
            fl = res.flex
            m, v = fl.root_moment_roll_nm, fl.root_shear_roll_n
            stress = sizing.tab_neck_stress_mpa(fin, m, v)
            # the moment at which the model has a dry tab let go: the gate's own stress line,
            # scaled to the dry as-printed strength
            m_break = m * dry / stress
            arms[name] = m / max(v, 1e-9)
            print(f"  {name} ({fin.outline.depth:.0f} on {fin.outline.base:.0f}): the gate's load "
                  f"{sheet.force_peak_n:.0f} N ({sheet.force_peak_n / f_turn:.2f} of the turn's), "
                  f"{v:.0f} N with the roll transient at {1000 * arms[name]:.0f} mm above the base "
                  f"= {m:.1f} N m; {stress:.0f} MPa at the shoulder, reading {allow / stress:.2f}; "
                  f"the model has a dry tab break at {m_break:.1f} N m "
                  f"({m_break / max(arms[name], 1e-9):.0f} N at that arm)")
        table = spider.SECTION_TABLE[rider.hydro_model]
        knee = sethydro.knee(fin_set, rider.speed_ms, table)
        pt = sethydro.point(fin_set, rider.speed_ms, knee.leeway_deg, table)
        arm_of = {"center": arms["centre"], "right": arms["side"], "left": arms["side"]}
        fin_of = {"center": centre, "right": side, "left": side}
        print(f"  the set's own solve at its knee ({knee.leeway_deg:.1f} deg, "
              f"{pt.total_force_n:.0f} N of the turn's {f_turn:.0f}): "
              + ", ".join(f"{k} {v:.0f} N ({v / pt.total_force_n:.2f}; {v * arm_of[k]:.1f} N m)"
                          for k, v in pt.force_n.items()))
        # the rider's own hardest turn on each fin: the whole of the turn's force, shared as
        # the set shares it at its knee; against the strength the model gives the tab
        wet = dry * card.wet_retention
        rows = []
        for k, v in pt.force_n.items():
            load = f_turn * v / pt.total_force_n
            stress = sizing.tab_neck_stress_mpa(fin_of[k], load * arm_of[k], load)
            rows.append(f"{k} {load:.0f} N, {load * arm_of[k]:.1f} N m, {stress:.0f} MPa: "
                        f"the strength is {dry / stress:.2f} times that dry, {wet / stress:.2f} wet")
        print("  the turn's whole force by those shares: " + "; ".join(rows))


if __name__ == "__main__":
    main()
