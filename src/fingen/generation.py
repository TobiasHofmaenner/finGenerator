"""Model generation: which version of the PHYSICS produced a result.

A result JSON records the fin and its scores, but until 2026-10-27 nothing
recorded which model scored it. That mattered the day the model changed: the
camber term and the peak-load axes re-score every fin ever shipped, so "hold
73" on a file from September and "hold 50" on one from October can be the
SAME blade. Package version does not capture this (0.13.2 spanned both), and
a git SHA is too fine (most commits change no physics). MODEL_GENERATION is
the coarse, hand-bumped integer that means "the numbers are comparable".

RULE: bump it when a change alters what evaluate() returns for an unchanged
fin and rider — scoring, gates, lift/drag/structural models, normalization
basis. Do NOT bump for tooling, export, UI, tests, or refactors. Describe the
change in GENERATIONS so a reader of an old file can learn what it predates.
"""
from __future__ import annotations

import functools
import subprocess
from pathlib import Path

MODEL_GENERATION = 3

GENERATIONS: dict[int, str] = {
    1: ("Everything before 2026-10-27, stamped retroactively (no file carried a "
        "generation). Handling axes read at the SUSTAINED cruise load; lift model "
        "with no camber term (CL = 0 at alpha = 0). Sub-history by git date: "
        "area ceiling removed, t/c ceiling 0.22, 3D torsional anchor (Aug-Sep); "
        "injury constraints, FCS II tab fixes (Sep-Oct). All first-contact sets "
        "ridden in Bali are generation 1."),
    2: ("2026-10-27. (i) Thin-airfoil camber term: alpha_0 integrated from the "
        "section's own camber line (hydro.zero_lift_alpha_deg), validated against "
        "the first production CFD polar to within 10 %. (ii) hold and forgiveness "
        "scored at the PEAK turn load (sizing force_peak_n) instead of the "
        "sustained cruise load; the sustained value still drives the capacity "
        "gate. Motivated by the first field complaint: a pro's \"feels sliding, "
        "top turn lose the control\" on a gen-1 blade scored hold 73 / "
        "forgiveness 36, which gen 2 scores hold 50 with a NEGATIVE peak margin. "
        "Also adds the opt-in RiderSpec.peak_margin_min_deg gate (default None, so "
        "no existing rider's numbers move)."),
    3: ("2026-11-19 to 2026-12-21, LOCKED 2026-12-21 (fingen 0.14.0; what it is, "
        "what it is not and its known limits: docs/GEN3-SCOPE.md; how it came "
        "about: docs/GEN3-PLAN.md). A generation of the model: nothing in it has "
        "been measured on one of its own printed fins or ridden. In the order "
        "it grew, first three model defects found by "
        "the reach audit (docs/MODEL-REACH.md): (i) pivot: the yaw arm was "
        "|x_cp - base/2| + c/4, a distance inside the fin with an absolute "
        "value, so rake up to ~45 deg scored as MORE pivoty; now the signed arm "
        "from the board's yaw centre to the blade's CP (spider.YAW_ARM_REF_MM). "
        "(ii) speed: every blade was read isolated at +1 deg; a toed side fin "
        "is now read at its own incidence, pair-averaged, so a toe-matched "
        "cambered blade trims like a symmetric one (spider.trim_drag_n). "
        "(iii) camber credit: alpha_0 was converted 1:1 into max lift at any "
        "thickness; beyond flat-inside t/c 0.10 the break angle now drops degree "
        "for degree (hydro.break_alpha_deg). Symmetric blades change on pivot "
        "only; flat-inside blades up to t/c 0.10 change on pivot and speed. "
        "(iv) grooves, from their first 3D check (bench/groove-fem): the bending "
        "compliance a channel adds is scaled by 1 + 0.60 * depth/width and the "
        "band stress by 1.20 (flex.GROOVE_NOTCH_K, GROOVE_STRESS_KT); only "
        "grooved blades change, and they read softer and closer to the "
        "allowable than before. "
        "(v) the placed set (2026-11-30 on; opt-in, RiderSpec.hydro_model = "
        "'lattice-set' with scoring = 'frontier'): every fin of the set in the "
        "water at its placement (fingen.sethydro: a vortex lattice with section "
        "data from a table of simulated sections), scored on four goods at the "
        "rider's own design turn (lean angle and speed): drag going straight, at "
        "the working force and at the turn's force, and the hold the set keeps "
        "(floor 0.64, aim 0.74 on the set's scale), in place of the spider axes. "
        "The fin on the outside of the turn is read as measured sections or as a "
        "whole blade (RiderSpec.outside_fin_rule; a fin to be built is searched "
        "at the worse of the two, good by good), and leading-edge sweep pays in "
        "suction lost, fitted to measured swept wings (lattice.sweep_suction_lost). "
        "(vi) a set for a quiz job is made by optimize.design_set from the rider "
        "alone (the library's own starting sets, each searched side fin then "
        "centre fin, the best refined with both at once until it stops moving; a "
        "design inside every gate goes before a better score outside one). "
        "(vii) 2026-12-07: under (v) the drag at the turn's force is solved WHERE "
        "the set makes that force, past its knee where it has to be, as far as "
        "the loaded strips are inside their sections' attached range. Before, a "
        "set that holds under 1 was priced at its knee's lift over drag, and the "
        "fin on the outside of the turn letting go just behind the knee went "
        "unpriced: margins['turn_drag_n'] of a file made before this date is 13 "
        "to 40 N low for a generation-3 set, and its score with it. "
        "(viii) 2026-12-17: under (v) a quiz job's fin is gated in the rider's own "
        "hardest turn: the blade's wet as-printed strength over its worst bending "
        "stress there (margins['blade_turn_sf'], RiderSpec.blade_turn_sf_min) "
        "beside the tab's (tab_turn_sf, 2026-12-05), in place of the gates at the "
        "peak-event load; a click tab is read on its pocketed section as well "
        "(2.5 % off a symmetric centre's tab, nothing off a side fin's). The "
        "set's response (response_n_per_deg) is that of the reading of the "
        "outside fin on which the set answers less directly (it had flipped "
        "between the two readings on 0.01 N of turn drag), and a taste band is "
        "held on both readings. design_set returns the more direct of two kinds "
        "of set that are level in the score (apart by 15 % in response or in the "
        "roll damping as placed, set_roll_damping_nm_s), and a looser or quicker "
        "request has a start of the low fin's proportions beside the template's. "
        "(ix) 2026-12-18: under (v) the flex gates (tip deflection, washout, and "
        "with them the wet-frequency and divergence readings) read the beam on "
        "the three factors anchored on loads spread along the span "
        "(aeroelastic.BEAM, bench/flex-coupled) in place of flex's own: tip "
        "deflection reads about a quarter lower and a symmetric centre's washout "
        "a third to 60 % lower than in a file made before; stress, tab and blade "
        "readings do not move. "
        "(x) 2026-12-19, from the review of every gate and bound (bench/gates): "
        "under (v) the capacity gate (one blade's force at its break against an "
        "assumed share of the turn) is read and no longer gated, the set's own "
        "hold floor being what it stood for; of two level kinds of set the more "
        "direct is the design only where it holds the rider's grip as well "
        "(its hold shortfall within KIND_LEVEL of the other's); and a feel "
        "whose set moved under FEEL_FELT (15 %) toward what was asked returns the "
        "balanced set (TastedSet.felt). Two sets are of two kinds from a whole "
        "felt step apart (KIND_APART 0.30, was 0.15): half a step sat inside the "
        "scatter of one kind's roll damping, and jobs returned a start as found "
        "over their refined best. The depth corridor's upper end stays at "
        "140 mm for a thruster: a convention that costs a 60 kg rider 0.29 of a "
        "felt step and a 90 kg rider three, kept because nothing of this "
        "generation has been ridden or broken on a bench. "
        "(xi) 2026-12-21, the recipe (no fin scores differently, a job can return "
        "another set): design_set has a sixth start, the largest side fin the "
        "board takes (LARGEST_START), and refines its two best starts "
        "(REFINE_STARTS) where it refined the best alone; the better end is the "
        "design. A rider on both size limits gains up to 0.8 of a felt step by it "
        "(90 kg); sets a job could have returned still lie up to a tenth of a "
        "felt step apart (bench/configs/README.md, 'Which starts a job refines'). "
        "Results under (v) carry rider.hydro_model, rider.scoring and "
        "rider.outside_fin_rule; their scores are not comparable with a spider "
        "result of any generation."),
}


@functools.lru_cache(maxsize=1)
def _git() -> tuple[str | None, bool | None]:
    """(short SHA, dirty) of the checkout this package runs from, or (None,
    None) when it is an installed wheel / container image with no .git.

    The checkout must be this package's own: installed into another project's
    environment, `git -C` from here finds THAT project's repository, and a result
    made by its worker was stamped with the worker repository's commit as if it
    were this library's (found 2026-12-05). The consumer's lock file is what names
    the library's revision there."""
    root = Path(__file__).resolve().parents[2]
    if not (root / ".git").exists() or not (root / "src" / "fingen").is_dir():
        return None, None
    try:
        sha = subprocess.run(["git", "-C", str(root), "rev-parse", "--short=12", "HEAD"],
                             capture_output=True, text=True, timeout=5)
        if sha.returncode != 0:
            return None, None
        st = subprocess.run(["git", "-C", str(root), "status", "--porcelain"],
                            capture_output=True, text=True, timeout=5)
        return sha.stdout.strip(), bool(st.stdout.strip()) if st.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None, None


def stamp() -> dict:
    """The provenance block written into every result JSON."""
    from fingen import __version__
    sha, dirty = _git()
    return {"model": MODEL_GENERATION, "fingen": __version__, "git": sha, "dirty": dirty}
