"""A searched set as files to print: each fin as STEP and STL, with the geometry check's word.

    uv run python bench/configs/export_set.py RESULT.json OUT_DIR [--name thruster-mid]

RESULT.json is a file of `set_search.py`. Side fins are written as a right and a left blade,
a symmetric centre whole and as the two halves that print flat. The summary printed (and
written as OUT_DIR/<name>.md) has, per fin, its outline and section, planform area and volume,
whether the geometry check passed, and the structural margins the search read: bending and
roll-bending safety factors, washout, tip deflection, and the tab's safety factor (read, not
enforced, where the search ran without the tab gate; the summary says which).
"""

from __future__ import annotations

import argparse
import dataclasses
import json
from pathlib import Path

import fingen.optimize as O
from fingen.check import check_solid
from fingen.export import mirror_hand, split_halves, to_step, to_stl
from fingen.loft import fin_solid
from fingen.params import FoilFamily, TabParams, TabSystem


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("result", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--name", default=None)
    a = ap.parse_args()
    d = json.loads(a.result.read_text())
    name = a.name or a.result.stem
    a.out.mkdir(parents=True, exist_ok=True)
    s, m = d["set_search"], d["margins"]
    lines = [f"# {name}", "",
             f"From `{a.result.name}`: {s['rider']}; {s['gates']}; outside fin read on "
             f"'{s['outside_fin_rule']}'; sweep term {'on' if s.get('sweep_term') else 'off'}.",
             "",
             f"Set: hold {m['hold_ratio']:.2f}, {m['trim_drag_n']:.1f} N going straight, "
             f"{m['work_drag_n']:.1f} N at the working force ({m['set_leeway_work_deg']:.1f}° of "
             f"slip), {m['turn_drag_n']:.1f} N at the turn's force "
             f"({m['set_leeway_turn_deg']:.1f}°). Model output.", ""]
    # a result file does not carry the tabs: they are the rider's
    tabs = TabParams(system=TabSystem(d["rider"]["tabs"]))

    def fin_of(key: str):
        return dataclasses.replace(O.fin_from_dict(d[key]), tabs=tabs)

    fins = [("side", fin_of("fin"), m)]
    for key, label in (("center_fin", "centre"), ("rear_fin", "rear")):
        if d.get(key):
            sub = (d.get("center") or d.get("rear") or {}).get("margins", {})
            fins.append((label, fin_of(key), sub))
    for label, fin, marg in fins:
        part = fin_solid(fin)
        rep = check_solid(part, fin)
        o, f = fin.outline, fin.foil
        written = []
        if f.family is FoilFamily.SYMMETRIC:
            half_a, half_b = split_halves(part)
            outs = [(part, ""), (half_a, "-half-A"), (half_b, "-half-B")]
        else:
            outs = [(part, "-R"), (mirror_hand(part), "-L")]
        for solid, suffix in outs:
            for writer, ext in ((to_step, ".step"), (to_stl, ".stl")):
                written.append(writer(solid, a.out / f"{name}-{label}{suffix}{ext}").name)
        lines += [f"## {label}", "",
                  f"- {o.depth:.1f} mm deep on a {o.base:.1f} mm base, swept {o.sweep:.0f}°, tip "
                  f"width {o.tip_width_ratio:.2f} of the base; {f.family.value} section, "
                  f"{100 * f.thickness_ratio:.1f} % thick"
                  + (f", {100 * f.camber_ratio:.1f} % camber" if f.camber_ratio else "")
                  + f", tip thickness factor {fin.thickness_tip_factor:.2f}; tabs: "
                  f"{fin.tabs.system.value}.",
                  f"- planform {rep.area:,.0f} mm², aspect ratio {rep.aspect_ratio:.2f}, volume "
                  f"{rep.volume / 1000.0:.1f} cm³; geometry check "
                  + ("passed." if rep.ok else "FAILED: " + "; ".join(rep.issues))]
        if marg:
            keys = (("stress_sf", "bending safety factor"), ("stress_sf_roll", "in roll"),
                    ("washout_pct", "washout %"), ("tip_deflection_mm", "tip deflection mm"),
                    ("tab_sf", "tab safety factor (" + ("not enforced" if "no tab gate" in
                                                        d["set_search"].get("gates", "no tab gate")
                                                        else "the gate was on") + ")"))
            lines.append("- " + ", ".join(f"{t} {marg[k]:.2f}" for k, t in keys if k in marg) + ".")
        lines += ["- files: " + ", ".join(f"`{w}`" for w in written), ""]
    text = "\n".join(lines)
    (a.out / f"{name}.md").write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
