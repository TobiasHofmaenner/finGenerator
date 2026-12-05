"""The numbers a search wrote into its result files, without evaluating anything.

    python3 bench/configs/stored_read.py FILES...

One line per file: score, every round's score, the designed fin and the second one, the
goods as the search read them (the turn's drag on each reading where both were read), the
response, and what building asks. For a quick look while machines are busy; `print_read.py`
and `set_search_read.py` evaluate the sets again and are what a result is filed on.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

NAN = float("nan")


def num(v) -> float:
    """A stored number; the writer turns an infinite one into a string."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return NAN


def main() -> None:
    for a in sys.argv[1:]:
        d = json.loads(Path(a).read_text())
        o, f, m = d["fin"]["outline"], d["fin"]["foil"], d["margins"]
        second = d.get("center_fin") or d.get("rear_fin")
        sm = (d.get("center") or d.get("rear") or {}).get("margins", {})
        rounds = d.get("set_search", {}).get("rounds")
        rs = (" ".join(f"{r['objective']:+.3f}" for r in rounds)
              if isinstance(rounds, list) else "")
        line = (f"{Path(a).stem:28s} {d['objective']:+.3f} [{rs}] {num(m.get('area_mm2')):6.0f} "
                f"mm2 {o['depth']:.0f} on {o['base']:.0f} sw {o['sweep']:.0f} tip "
                f"{o['tip_width_ratio']:.2f} {100 * f.get('camber_ratio', 0):.1f}% t/c "
                f"{f['thickness_ratio']:.3f}")
        if second:
            so = second["outline"]
            line += (f" | 2nd {so['depth']:.0f} on {so['base']:.0f} sw {so['sweep']:.0f} tip "
                     f"{so['tip_width_ratio']:.2f} t/c {second['foil']['thickness_ratio']:.3f}")
        turn = m.get("turn_drag_n", NAN)

        def g(key, src=m, default=NAN):
            return num(src.get(key, default))

        line += (f" | hold {g('hold_ratio'):.2f} straight {g('trim_drag_n'):.1f} work "
                 f"{g('work_drag_n'):.1f}@{g('set_leeway_work_deg'):.1f} turn "
                 f"{g('turn_drag_sections_n', default=turn):.1f}/"
                 f"{g('turn_drag_blade_n', default=turn):.1f} response "
                 f"{g('response_n_per_deg'):.1f} | bending {g('stress_sf_roll'):.1f}/"
                 f"{g('stress_sf_roll', sm):.1f} tab {g('tab_sf'):.2f}/{g('tab_sf', sm):.2f} "
                 f"washout {g('washout_pct'):.1f}/{g('washout_pct', sm):.1f}")
        print(line)


if __name__ == "__main__":
    main()
