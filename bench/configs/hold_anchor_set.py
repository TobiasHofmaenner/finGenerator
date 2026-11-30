"""Where known thruster sets sit on the set's hold measure (the anchor of decision D11, read
on the set).

    uv run python bench/configs/hold_anchor_set.py

`scripts/hold_anchor.py` put known side fins on the one-blade measure: a blade's force at
its knee over its assumed share of the turn's force. The floor on hold is the level of the
shipped gen-2 side for its rider (0.70), which holds; the gen-1 side that slid reads 0.57.
This is the same table on the set (`fingen.sethydro`): the set's side force at its knee over
the fins' part of the turn force, for the same riders (level sets lean and speed). The two
ridden sets carry the gen-1 centre their rider has; the commercial medium set (the tunnel
fin [BW04]) is given a centre of its own outline with a symmetric foil of the same
thickness, as such sets are sold. Default placement.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

from fingen import sethydro, sizing
from fingen.optimize import _SKILL_SPEED_MS, fin_from_dict
from fingen.outline import metrics
from fingen.params import FinConfig, FinSetParams, FoilFamily
from fingen.sizing import Skill

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from knee_survey import bw04  # noqa: E402

RIDERS = ((60, Skill.PRO), (65, Skill.INTERMEDIATE), (65, Skill.PRO), (75, Skill.INTERMEDIATE),
          (75, Skill.PRO), (80, Skill.INTERMEDIATE), (80, Skill.PRO), (90, Skill.PRO))


def _fin(rel: str):
    raw = json.loads((REPO / "bench" / rel).read_text())
    return fin_from_dict(raw.get("fin", raw))


def main() -> None:
    centre = _fin("mount/fins/centre-ridden-gen1.json")
    medium = bw04()
    medium_centre = dataclasses.replace(
        medium, foil=dataclasses.replace(medium.foil, family=FoilFamily.SYMMETRIC))
    sets = {"commercial medium thruster (tunnel fin [BW04], own symmetric centre)":
            (medium, medium_centre),
            "gen-2 sides as shipped, gen-1 centre":
            (_fin("mount/fins/side-shipped-gen2.json"), centre),
            "gen-1 sides as ridden, gen-1 centre":
            (_fin("mount/fins/side-asridden-gen1.json"), centre)}
    print("| set | side fin mm² | "
          + " | ".join(f"{w} kg {s.name.lower()}" for w, s in RIDERS) + " | first fin |")
    print("|---|---|" + "---|" * (len(RIDERS) + 1))
    for name, (side, cen) in sets.items():
        sp = FinSetParams(config=FinConfig.THRUSTER, side=side, center=cen)
        row, first = [], set()
        for w, s in RIDERS:
            k = sethydro.knee(sp, _SKILL_SPEED_MS[s])
            row.append(f"{k.force_n / sizing.turn_force_n(w, s.value):.2f}")
            first.add(f"{k.first} ({k.leeway_deg:.1f}°; side {k.by_fin_deg['right']:.1f}°)")
        print(f"| {name} | {metrics(side.outline).area:.0f} | " + " | ".join(row)
              + f" | {'; '.join(sorted(first))} |")


if __name__ == "__main__":
    main()
