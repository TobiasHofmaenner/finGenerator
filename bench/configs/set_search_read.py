"""The searches of `set_search.py`, each winner read under both readings of the outside fin.

    uv run python bench/configs/set_search_read.py [set-search/thruster-*.json ...]

One line per result: the side fin, its centre, then hold, the drag going straight, at the
working force and at the turn's force with the slip there, and the score, as the set model
has them on "sections" (measured sections, the default), on "sections" with the measured
share at every camber (no line up to the symmetric section's), and on "blade", each at the
design turn and gates the file's search was made on. A search on "worse" scored the worse
of the first and the last column, good by good.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import fingen.optimize as O
from fingen import lattice, sethydro
from fingen.outline import metrics
from fingen.params import FinConfig, FinSetParams

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import set_search  # noqa: E402

TURN = ("speed_ms", "bank_deg", "stress_sf_min", "washout_max")


def read(fin, centre, config: FinConfig, rule: str, flat_share: bool = False,
         turn: dict | None = None, rear=None) -> str:
    """`turn`: the design turn and gates the search was made on (the file's rider), where
    they are not this directory's test rider's. `rear`: a quad's rear fin."""
    ctx = (FinSetParams(config=config, center=centre) if centre is not None else
           FinSetParams(config=config, rear=rear) if rear is not None else None)
    rider = set_search.rider_for(config, set_context=ctx, **(turn or {}))
    was = lattice.LOWER_SHARE_CAMBER
    try:
        if flat_share:
            lattice.LOWER_SHARE_CAMBER = 1e-9
            sethydro._context.cache_clear()
            sethydro._point.cache_clear()
        with sethydro.outside_fin_rule(rule):
            m = O.evaluate(fin, rider)
    finally:
        lattice.LOWER_SHARE_CAMBER = was
        if flat_share:
            sethydro._context.cache_clear()
            sethydro._point.cache_clear()
    g = m.margins
    return (f"{g['hold_ratio']:.2f}, {g['trim_drag_n']:.1f}, {g['work_drag_n']:.1f} at "
            f"{g['set_leeway_work_deg']:.1f}°, {g['turn_drag_n']:.1f} at "
            f"{g['set_leeway_turn_deg']:.1f}°, {m.objective:+.2f}"
            + ("" if m.feasible else " (not feasible)"))


def main() -> None:
    files = [Path(a) for a in sys.argv[1:]] or sorted((HERE / "set-search").glob("*.json"))
    print("hold, drag going straight N, at the working force N at its slip, at the turn's "
          "force N at its slip, score\n")
    print("| search | side fin | centre or rear | on sections | sections, share 0.70 throughout | "
          "on blade |")
    print("|---|---|---|---|---|---|")
    for path in files:
        d = json.loads(path.read_text())
        s = d["set_search"]
        config = FinConfig(d["rider"]["config"])
        fin = O.fin_from_dict(d["fin"])
        centre = O.fin_from_dict(d["center_fin"]) if "center_fin" in d else None
        o, fo = fin.outline, fin.foil
        side = (f"{metrics(o).area:,.0f} mm², {o.depth:.0f} deep, swept {o.sweep:.0f}°, "
                f"{100 * fo.camber_ratio:.1f} %, t/c {fo.thickness_ratio:.3f}")
        rear = O.fin_from_dict(d["rear_fin"]) if "rear_fin" in d else None
        cen = (f"{centre.outline.depth:.0f} deep, t/c {centre.foil.thickness_ratio:.3f}"
               if centre is not None else
               f"rear: {metrics(rear.outline).area:,.0f} mm², {rear.outline.depth:.0f} deep, "
               f"swept {rear.outline.sweep:.0f}°, {100 * rear.foil.camber_ratio:.1f} %, "
               f"t/c {rear.foil.thickness_ratio:.3f}" if rear is not None else "")
        turn = {k: d["rider"][k] for k in TURN if k in d["rider"]}
        cells = [read(fin, centre, config, "sections", turn=turn, rear=rear),
                 read(fin, centre, config, "sections", flat_share=True, turn=turn, rear=rear),
                 read(fin, centre, config, "blade", turn=turn, rear=rear)]
        print(f"| {config.value}, {s['outside_fin_rule']}, seed {s['seed']} | {side} | {cen} | "
              + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
