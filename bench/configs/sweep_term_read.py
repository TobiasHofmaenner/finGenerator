"""The searches of `set_search.py`, each winner read without and with the sweep term.

    uv run python bench/configs/sweep_term_read.py [set-search/thruster-*.json ...]

Every result up to 2026-12-02 was searched without it (`sethydro.sweep_term(False)`). One
line per result on the default reading of the outside fin ("sections"): hold, the drag going
straight, at the working force and at the turn's force with the slip there, and the score.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import fingen.optimize as O
from fingen import sethydro
from fingen.outline import metrics
from fingen.params import FinConfig, FinSetParams

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import set_search  # noqa: E402


def read(fin, centre, config: FinConfig, sweep: bool) -> str:
    ctx = FinSetParams(config=config, center=centre) if centre is not None else None
    rider = set_search.rider_for(config, set_context=ctx)
    with sethydro.sweep_term(sweep):
        m = O.evaluate(fin, rider)
    g = m.margins
    return (f"{g['hold_ratio']:.2f}, {g['trim_drag_n']:.1f}, {g['work_drag_n']:.1f} at "
            f"{g['set_leeway_work_deg']:.1f}°, {g['turn_drag_n']:.1f} at "
            f"{g['set_leeway_turn_deg']:.1f}°, {m.objective:+.2f}"
            + ("" if m.feasible else " (not feasible)"))


def main() -> None:
    files = [Path(a) for a in sys.argv[1:]] or sorted(
        list((HERE / "set-search").glob("*.json"))
        + list((HERE / "set-search-sweep40").glob("*.json")))
    print("hold, drag going straight N, at the working force N at its slip, at the turn's "
          "force N at its slip, score\n")
    print("| search | side fin | without the sweep term | with it |")
    print("|---|---|---|---|")
    for path in files:
        d = json.loads(path.read_text())
        s = d["set_search"]
        config = FinConfig(d["rider"]["config"])
        fin = O.fin_from_dict(d["fin"])
        centre = O.fin_from_dict(d["center_fin"]) if "center_fin" in d else None
        o, fo = fin.outline, fin.foil
        side = (f"{metrics(o).area:,.0f} mm², {o.depth:.0f} deep, swept {o.sweep:.0f}°, "
                f"{100 * fo.camber_ratio:.1f} %, t/c {fo.thickness_ratio:.3f}")
        held = (f", sweep held to {s['sweep_max_deg']:g}°"
                if s.get("sweep_max_deg", 60.0) < 60.0 else "")
        print(f"| {config.value}, {s['outside_fin_rule']}, seed {s['seed']}{held} | {side} | "
              f"{read(fin, centre, config, False)} | {read(fin, centre, config, True)} |")


if __name__ == "__main__":
    main()
