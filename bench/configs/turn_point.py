"""A set of `design_job.py` (or a worker's `result` block) at its knee and at the leeway where
it makes the whole of the turn's force, on each reading of the fin on the outside of the turn.

    uv run python bench/configs/turn_point.py RESULT.json...

Per file: the score as the library has it now and the price it puts on the turn's force;
then per reading the set's knee (leeway, force, drag), the leeway at which the outside fin
lets go by its own mark, the leeway up to which the loaded strips are inside their sections'
attached range, and the set solved where it makes the turn's force (leeway, drag, and force
and drag fin by fin).

Written on 2026-12-07 to find out why no starting set reached two sets that scored better:
the fourth good was priced at the knee's lift over drag for a set that holds under 1, and
every search had parked the outside fin's let-go just behind the knee. The library now
solves the turn's force where the set makes it; this prints what that solve sees.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import fingen.optimize as O
from fingen import sethydro, sizing, spider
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
            tabs=r["tabs"], material=r["material"])
        tabs = TabParams(system=rider.tabs)
        side = dataclasses.replace(O.fin_from_dict(d["fin"]), tabs=tabs)
        centre = dataclasses.replace(O.fin_from_dict(d["center_fin"]), tabs=tabs)
        score, a, _, fin_set = O.joint_results(side, centre, rider)
        table = spider.SECTION_TABLE[rider.hydro_model]
        speed = rider.speed_ms
        f_turn = sizing.turn_force_n(rider.weight_kg, rider.bank_deg)
        m = a.margins
        filed = d["margins"]["turn_drag_n"]
        print(f"{path.name}: on file {d['objective']:+.2f} with {filed:.1f} N "
              f"at the turn's force; now {score:+.2f}, hold {m['hold_ratio']:.2f}, "
              f"{m['turn_drag_n']:.1f} N for the turn's {f_turn:.0f} N")
        for rule in sethydro.OUTSIDE_FIN_RULES:
            with sethydro.outside_fin_rule(rule):
                k = sethydro.knee(fin_set, speed, table)
                at_knee = sethydro.point(fin_set, speed, k.leeway_deg, table)
                pt = sethydro.at_force(fin_set, speed, f_turn, k.limit_leeway_deg, table)
                fins = " / ".join(f"{n} {pt.force_n[n]:.0f}:{pt.drag_n[n]:.1f}" for n in pt.force_n)
                print(f"    {rule}: knee {k.leeway_deg:.1f} deg ({at_knee.total_force_n:.0f} N for "
                      f"{at_knee.total_drag_n:.1f} N), the outside fin lets go at "
                      f"{min(k.lower_by_fin_deg.values(), default=float('inf')):.1f}, strips "
                      f"attached to {k.limit_leeway_deg:.1f}; {pt.total_force_n:.0f} N at "
                      f"{pt.leeway_deg:.1f} deg for {pt.total_drag_n:.1f} N ({fins})")


if __name__ == "__main__":
    main()
