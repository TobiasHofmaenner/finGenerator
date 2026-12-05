"""Starting sets made from the library's own templates, for a search that is to find its fin
without a result file to start from.

    uv run python bench/configs/cold_start_sets.py OUT_DIR

The cold search (side fin in a template centre, then the centre) ends at one kind of
thruster fin, the tall one, on every seed; the low kind, which scores better on the placed
set, was found only when a search was started at a low set on file (README, "The thruster to
print"). A quiz job has no such file. These are the starts a recipe can carry instead: the
library's template side fin at two depths and two cambers, each with the template centre
fin at the depth corridor's bound. Nothing in them comes from a search result.

Writes thruster-{low,tall}-{c2,c4}.json and thruster-plain.json (the library's own side
start with the deep centre), each with "fin" and "center_fin" as `set_search.py --start`
reads them.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import fingen.optimize as O
from fingen.params import FinConfig, FinParams, FoilFamily, FoilParams, OutlineParams

DEPTHS = {"low": 100.0, "tall": 135.0}
CAMBERS = {"c2": 0.022, "c4": 0.042}


def start_sets(config: FinConfig = FinConfig.THRUSTER) -> dict[str, tuple[FinParams, FinParams]]:
    """name -> (side fin, centre fin): the template outline at each depth and camber, the
    template centre at the deep end of the config's depth corridor."""
    template = OutlineParams()
    centre = FinParams(
        outline=dataclasses.replace(template, depth=O._DEPTH_CORRIDOR_MM[config][1]),
        foil=FoilParams(family=FoilFamily.SYMMETRIC))
    # the library's own side start (the template as it is, camber where the gene starts
    # on a range from 2 %), with nothing changed but the centre's depth: what the deep
    # centre does alone
    out = {"plain": (FinParams(outline=template, foil=FoilParams(
        family=FoilFamily.CAMBERED, camber_ratio=0.02 + O._CAMBER_X0 * 0.03)), centre)}
    for d_name, depth in DEPTHS.items():
        for c_name, camber in CAMBERS.items():
            side = FinParams(outline=dataclasses.replace(template, depth=depth),
                             foil=FoilParams(family=FoilFamily.CAMBERED, camber_ratio=camber))
            out[f"{d_name}-{c_name}"] = (side, centre)
    return out


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, (side, centre) in start_sets().items():
        (out / f"thruster-{name}.json").write_text(json.dumps(
            {"fin": O.fin_to_dict(side), "center_fin": O.fin_to_dict(centre),
             "note": "a starting set from the library's templates (cold_start_sets.py), "
                     "not a search result"}, indent=1) + "\n")
        print(f"thruster-{name}: side {side.outline.depth:.0f} deep, "
              f"{100 * side.foil.camber_ratio:.1f} % camber; centre "
              f"{centre.outline.depth:.0f} deep")


if __name__ == "__main__":
    main()
