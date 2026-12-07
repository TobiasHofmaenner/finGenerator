"""The model's own solve at the leeway where a set makes the whole of the turn's force, past
its knee where it has to, beside the price the score puts on that force (the knee's lift over
drag). Is the score's fourth good honest for a set whose hold is under 1?"""
import dataclasses, json, sys
sys.path.insert(0, "/home/kali/finGenerator/bench/configs")
import fingen.optimize as O
from fingen import sethydro, spider, sizing
from fingen.params import TabParams
import design_job as J

def look(label, f, w, sp, bk):
    rider = J.rider_for(w, sp, bk, None)
    tabs = TabParams(system=rider.tabs)
    d = json.load(open(f)); d = d.get("worker", {}).get("result", d)
    side = dataclasses.replace(O.fin_from_dict(d["fin"]), tabs=tabs); centre = dataclasses.replace(O.fin_from_dict(d["center_fin"]), tabs=tabs)
    s, a, b, fin_set = O.joint_results(side, centre, rider)
    table = spider.SECTION_TABLE[rider.hydro_model]; f_turn = sizing.turn_force_n(w, bk)
    out = []
    for rule in sethydro.OUTSIDE_FIN_RULES:
        with sethydro.outside_fin_rule(rule):
            k = sethydro.knee(fin_set, sp, table)
            lo, hi = 0.0, 30.0
            top = sethydro.point(fin_set, sp, hi, table)
            if top.total_force_n < f_turn:
                out.append(f"{rule}: knee {k.leeway_deg:.1f} deg; the lattice does not reach {f_turn:.0f} N by 30 deg ({top.total_force_n:.0f} N)")
                continue
            for _ in range(22):
                mid = 0.5 * (lo + hi)
                if sethydro.point(fin_set, sp, mid, table).total_force_n < f_turn: lo = mid
                else: hi = mid
            pt = sethydro.point(fin_set, sp, hi, table)
            pk = sethydro.point(fin_set, sp, k.leeway_deg, table)
            out.append(f"{rule}: knee {k.leeway_deg:.1f} deg ({pk.total_force_n:.0f} N for {pk.total_drag_n:.1f} N; lower mark {min(k.lower_by_fin_deg.values()):.1f}); "
                       f"the turn's {f_turn:.0f} N at {pt.leeway_deg:.1f} deg for {pt.total_drag_n:.1f} N (fins " + " / ".join(f"{n} {pt.force_n[n]:.0f}:{pt.drag_n[n]:.1f}" for n in pt.force_n) + f"), residual {pt.residual:.3f}")
    m = a.margins
    print(f"{label}: score {s:+.2f}, hold {m['hold_ratio']:.2f}, the score's price for the turn's force {m['turn_drag_n']:.1f} N")
    for line in out: print("    " + line)

R = "/home/kali/finGenerator/bench/configs/design-jobs"
look("r07 low  ", f"{R}/range-recipe2/r07.json", 60, 5.5, 38)
look("r07 tall ", f"{R}/range2/r07.json", 60, 5.5, 38)
look("r08 good ", f"{R}/range-nogate/r08.json", 75, 6.0, 50)
look("r08 found", f"{R}/range2/r08.json", 75, 6.0, 50)
look("r01 now  ", f"{R}/range2/r01.json", 60, 7.5, 48)
look("r01 old  ", f"{R}/range/r01.json", 60, 7.5, 48)
look("r03 now  ", f"{R}/range2/r03.json", 75, 7.5, 48)
