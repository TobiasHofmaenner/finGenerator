"""A table of `design_job.py` results, as markdown, from the stored numbers.

    python3 bench/configs/design_jobs_table.py FILE.json...

One row per file: the rider, the force of the design turn, whether the design is inside
every gate, its score, the two fins, the grip the set holds, its three drags (going straight,
at the working force, at the turn's force), its side force per degree of slip at the working
force, the tabs' strength over the load of the rider's own hardest turn (side / centre; files
made before 2026-12-05 do not carry it), the tabs' reading at the peak-event load, the bending
safety factors, the wall time.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


def main() -> None:
    print("| job | rider | turn force | inside every gate | score | side fin | centre fin | "
          "grip | drag straight / working / turn | response | tabs in the turn | "
          "tabs at the peak load | bending | wall time |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for a in sys.argv[1:]:
        d = json.loads(Path(a).read_text())
        job, m = d["design_job"], d["margins"]
        c = d.get("center") or {}
        cm = c.get("margins", {})
        o, f, co = d["fin"]["outline"], d["fin"]["foil"], d["center_fin"]["outline"]
        inside = d["feasible"] and c.get("feasible", True)
        pol = job["policy"]
        gate = (", peak tab gate" if pol.get("tab_sf_min") else
                f", tab {pol['tab_turn_sf_min']:g} in the turn" if pol.get("tab_turn_sf_min")
                else ", tab gate off")
        print(f"| {Path(a).stem} | {job['rider'].replace(' deg', '°')}{gate} | "
              f"{job['turn_force_n']:.0f} N | {'yes' if inside else 'NO'} | "
              f"{d['objective']:+.2f} | {o['depth']:.0f} on {o['base']:.0f}, "
              f"{100 * f.get('camber_ratio', 0):.1f} %, t/c {f['thickness_ratio']:.3f} | "
              f"{co['depth']:.0f} on {co['base']:.0f}, t/c "
              f"{d['center_fin']['foil']['thickness_ratio']:.3f} | "
              f"{num(m.get('hold_ratio')):.2f} | {num(m.get('trim_drag_n')):.1f} / "
              f"{num(m.get('work_drag_n')):.1f} / {num(m.get('turn_drag_n')):.1f} N | "
              f"{num(m.get('response_n_per_deg')):.1f} N/° | "
              f"{num(m.get('tab_turn_sf')):.2f} / {num(cm.get('tab_turn_sf')):.2f} | "
              f"{num(m.get('tab_sf')):.2f} / {num(cm.get('tab_sf')):.2f} | "
              f"{num(m.get('stress_sf_roll')):.1f} / {num(cm.get('stress_sf_roll')):.1f} | "
              f"{job['wall_s']:.0f} s, {job['workers']} workers |")


if __name__ == "__main__":
    main()
