"""What a rider would feel of the sets `design_job.py` ended in, read again with today's
library: how directly each answers and how quickly it rolls.

    uv run python bench/configs/feel_read.py FILE.json... [--alternative] [--over FILE.json]

One row per file (with `--alternative` a second row for the kind of set the job found
and did not choose, where it has one): the score, the side and the centre fin, the grip,
the three drags, the slip at which the set makes the working force and each fin's part of
that force there (the loaded side fin / the side fin on the outside of the turn / the
centre), the response (the working force over that slip, N per degree; on a policy that
reads the outside fin both ways, the lesser, with both readings beside it), the roll damping
of the set as placed, and with `--over` the last two as multiples of that file's set: the
numbers the quiz's tail and roll settings are multiples of. The rider, the material, the
tabs and the policy are each file's own.

A model's reading; nothing here has been simulated.
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import design_job  # noqa: E402

from fingen import optimize as O  # noqa: E402
from fingen import sethydro, spider  # noqa: E402
from fingen.params import TabParams  # noqa: E402

POLICY_KEYS = ("stress_sf_min", "blade_turn_sf_min", "washout_max", "tab_sf_min",
               "tab_turn_sf_min", "camber_min", "outside_fin_rule")


def rider_of(d: dict) -> O.RiderSpec:
    """The rider of a result file, its policy as stored, no feel asked."""
    r = d["rider"]
    plain = design_job.rider_for(r["weight_kg"], r["speed_ms"], r["bank_deg"],
                                 (r.get("aspirations") or {}).get("hold"),
                                 tabs=r["tabs"], material=r["material"])
    return dataclasses.replace(plain, **{k: r[k] for k in POLICY_KEYS if k in r})


def read(d: dict) -> dict:
    rider = rider_of(d)
    tabs = TabParams(system=rider.tabs)
    side, centre = (dataclasses.replace(O.fin_from_dict(d[k]), tabs=tabs)
                    for k in ("fin", "center_fin"))
    score, a, b, fin_set = O.joint_results(side, centre, rider)
    m = a.margins
    f_work = spider.work_force_n(rider.weight_kg) / O.SET_WORK_SHARE
    by_rule = {r: m[f"response_{r}_n_per_deg"] for r in sethydro.OUTSIDE_FIN_RULES
               if f"response_{r}_n_per_deg" in m}
    rule = min(by_rule, key=by_rule.get) if by_rule else rider.outside_fin_rule or "sections"
    with sethydro.outside_fin_rule(rule):
        kn = sethydro.knee(fin_set, rider.speed_ms)
        pt = sethydro.at_force(fin_set, rider.speed_ms, f_work, kn.leeway_deg)
    return {"score": score, "inside": bool(a.feasible and b.feasible), "side": side,
            "centre": centre, "m": m, "by_rule": by_rule,
            "by_fin_n": [pt.force_n[n] for n in ("right", "left", "center")]}


def main() -> None:
    args = sys.argv[1:]
    alternative = "--alternative" in args
    over = None
    if "--over" in args:
        k = args.index("--over")
        over = read(json.loads(Path(args[k + 1]).read_text()))["m"]
        del args[k:k + 2]
    files = [Path(a) for a in args if not a.startswith("--")]
    print("| set | inside every gate | score | side fin | centre fin | grip | "
          "drag straight / working / turn | slip at the working force | "
          "loaded side / outside side / centre fin there | response | "
          "on each reading of the outside fin | roll damping as placed |"
          + (" response, multiple | roll damping, multiple |" if over else ""))
    print("|---|---|---|---|---|---|---|---|---|---|---|---|" + ("---|---|" if over else ""))
    for path in files:
        d = json.loads(path.read_text())
        rows = [(path.stem, d)]
        alt = d.get("design_job", {}).get("alternative")
        if alternative and alt:
            rows.append((path.stem + ", the kind not chosen", alt))
        for name, one in rows:
            r = read(one)
            m, o, f, co = r["m"], r["side"].outline, r["side"].foil, r["centre"].outline
            n = r["by_fin_n"]
            line = (f"| {name} | {'yes' if r['inside'] else 'NO'} | {r['score']:+.3f} | "
                    f"{o.depth:.0f} on {o.base:.0f}, {100 * f.camber_ratio:.1f} %, "
                    f"t/c {f.thickness_ratio:.3f}, sweep {o.sweep:.0f}° | "
                    f"{co.depth:.0f} on {co.base:.0f}, "
                    f"t/c {r['centre'].foil.thickness_ratio:.3f} | "
                    f"{m['hold_ratio']:.2f} | {m['trim_drag_n']:.1f} / {m['work_drag_n']:.1f} "
                    f"/ {m['turn_drag_n']:.1f} N | {m['set_leeway_work_deg']:.2f}° | "
                    + " / ".join(f"{v:.0f}" for v in n) + " N | "
                    f"{m['response_n_per_deg']:.1f} N/° | "
                    + (", ".join(f"{k} {v:.1f}" for k, v in r["by_rule"].items()) or "one")
                    + " | "
                    f"{m['set_roll_damping_nm_s']:.2f} N m s |")
            if over:
                line += (f" {m['response_n_per_deg'] / over['response_n_per_deg']:.2f} | "
                         f"{m['set_roll_damping_nm_s'] / over['set_roll_damping_nm_s']:.2f} |")
            print(line)


if __name__ == "__main__":
    main()
