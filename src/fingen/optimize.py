"""The optimizer: rider data → a fin the rider will want (docs/PHYSICS.md §10).

This is the piece the whole `fingen` library exists to feed. The geometry
(`params`/`outline`/`foil`/`loft`), the fast physics (`hydro`/`flex`/`sizing`)
and the surfer-language objective (`spider`) are all upstream of one question:
given a rider, what fin parameters land closest to what that rider wants while
staying inside the absolute constraints? This module answers it.

Three moving parts, all tier-0 and analytic (no OCCT in the hot loop — every
`evaluate` is milliseconds, so a few-thousand-evaluation search is seconds):

1. RiderSpec — the input. Weight, skill, speed, config, material, and a
   *derived* spider target: a documented mapping from rider inputs to the six
   0..1 axis wishes (heavier/faster/more-skilled riders weight drive+hold;
   beginners weight forgiveness/pivot/release). An explicit `spider_targets`
   override merges over the derived defaults.

2. evaluate(fin, rider) — the objective. Hard gates first, cheap-to-expensive
   (sizing area/force/stress corridor, then the flex report's structural
   margins), each failure a GRADED penalty so the search has a gradient toward
   feasibility rather than a cliff. Then the spider axes at the rider's working
   point, washed out by the flex model's lift knockdown and knocked down by the
   config's measured multi-fin interference environment, scored as a weighted
   quadratic distance to the rider's targets. Lower is better.

3. optimize(rider) — the search. CMA-ES in two stages: level-1 sliders first
   (the human/template interface), then the level-2 Bézier control-point
   offsets (`le_dx`/`te_dx`) unlocked from the stage-A optimum with a tight
   sigma, plus grooves when the rider profile asks for flex/forgiveness. Decode
   is ValueError→penalty (the production contract), deterministic under seed.

The interference environment (constant `_FALK_REAR_DEFICIT`) is the measured
thruster anchor from bench/falk/thruster-run-summary.json: the aft (center) fin
sits in the forward pair's downwash and makes measurably less side force than a
front fin. See `falk_rear_deficit`/`interference_factor` for the mapping.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import json
import math
import os
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from fingen import aeroelastic, bladehydro, generation, sections, sethydro, spider
from fingen.flex import FlexReport, flex_report
from fingen.hydro import (
    CAMBER_CREDIT_TC,
    RHO_SEAWATER,
    break_alpha_deg,
    camber_break_shift_deg,
    lift_curve_slope,
    zero_lift_alpha_deg,
)
from fingen.outline import metrics, planform
from fingen.params import (
    FinConfig,
    FinParams,
    FinSetParams,
    FoilFamily,
    FoilParams,
    GrooveParams,
    GrooveSurface,
    OutlineParams,
    TabParams,
    TabSystem,
)
from fingen.roll import roll_report, roll_set_report
from fingen.safety import safety_penalties
from fingen.sizing import (
    STRUCTURAL_SF,
    AnchorSheet,
    Skill,
    anchor,
    base_bending_stress_mpa,
    check_anchor,
    peak_bending_stress_mpa,
    required_side_force_n,
    tab_neck_stress_mpa,
    tab_overhang_mm,
    turn_force_n,
)

# --- objective tuning constants ---------------------------------------------
# Structural floors the flex report is gated against. f_wet 8 Hz keeps the wet
# fundamental clear of the O(1 Hz) wave/maneuver forcing band (flexy commercial
# fins sit ~10 Hz [Krz24]); divergence must clear the working speed with margin
# (the tow-in envelope motivates the >15 m/s screen in test_flex).
F_WET_MIN_HZ = 8.0
DIVERGENCE_SF = 1.6
# Penalties are fractional margins (O(0.1-1)); the feasible objective is a
# weighted quadratic distance in [0, ~2]. Scale infeasibility far above it so a
# single violated constraint dominates any score gain, but keep it a slope, not
# a cliff — the search needs a gradient back toward the feasible set.
PENALTY_WEIGHT = 100.0
# Undecodable vectors (level-2 offsets that cross the planform, or groove bands
# that fail the FinParams checks) return this flat, larger-than-any-feasible
# value: the search simply routes around the pocket.
DECODE_PENALTY = 1.0e4

# Practical planform corridor (graded gates, not hard walls). Depth bounds
# per config reflect board clearance / swing weight / commercial practice:
# side fins cluster near 110-125 mm, singles run far deeper. Geometric AR
# band from the replicated references (BW04 1.51, Merrick 1.78) with slack.
_DEPTH_CORRIDOR_MM = {
    FinConfig.SINGLE: (160.0, 290.0),
    FinConfig.TWIN: (95.0, 150.0),
    FinConfig.THRUSTER: (90.0, 140.0),
    FinConfig.QUAD: (85.0, 135.0),
    FinConfig.TWO_PLUS_ONE: (90.0, 140.0),
}
AR_GEO_MIN, AR_GEO_MAX = 1.05, 2.6

# Section thickness above which tier-0's two thin-section assumptions stop
# holding: flex.py's strip torsion constant (docs/PHYSICS.md 5b) and hydro's
# thin-airfoil 2*pi lift slope. This was the FoilParams ceiling until the ceiling
# was raised to 0.22 to stop truncating the search; the PHYSICS limit stayed at
# 0.15, so it now lives here as a reported model-validity note (see evaluate()).
_THIN_SECTION_TC_MAX = 0.15

# --- rider → working-point mapping ------------------------------------------
# Design riding speed per skill (m/s): the sizing default 6.4 [Forsyth24] is the
# intermediate anchor; cruisers ride slower, advanced/pro faster (the working
# point q scales the area corridor and every lift-dependent axis).
_SKILL_SPEED_MS = {
    Skill.CRUISER: 5.5,
    Skill.INTERMEDIATE: 6.4,
    Skill.ADVANCED: 7.5,
    Skill.PRO: 8.5,
}

# Design roll rate per skill (rad/s) for the roll-augmented stress case (#23):
# a rail-to-rail (90° = π/2 rad) reversal in 0.63/0.39/0.26/0.20 s → p ≈
# 2.5/4.0/6.0/8.0 rad/s. Documented engineering estimates of how hard each skill
# tier throws the board; a bench/IMU study calibrates them later.
_P_DESIGN_RAD_S = {
    Skill.CRUISER: 2.5,
    Skill.INTERMEDIATE: 4.0,
    Skill.ADVANCED: 6.0,
    Skill.PRO: 8.0,
}

# Stability (roll-damping) target base per skill — a provisional PERCEPTUAL
# prior (the Bali cohort calibrates it): cruisers want a planted, damped blade
# (high), pros a loose/agile one (low). High = damped/locked-in, low = agile.
_STABILITY_SKILL_BASE = {
    Skill.CRUISER: 0.70,
    Skill.INTERMEDIATE: 0.55,
    Skill.ADVANCED: 0.45,
    Skill.PRO: 0.35,
}


# The lean angles the model is used at: the four skill levels span them.
BANK_RANGE_DEG = (Skill.CRUISER.value, Skill.PRO.value)


def design_roll_rate_rad_s(bank_deg: float) -> float:
    """Design roll rate for the roll-augmented stress case at a lean angle: the
    skill table's four values (_P_DESIGN_RAD_S) joined by straight lines, so a
    lean angle given directly lands on the table at 30 / 40 / 48 / 55 deg."""
    levels = sorted(_P_DESIGN_RAD_S, key=lambda s: s.value)
    return float(np.interp(bank_deg, [s.value for s in levels],
                           [_P_DESIGN_RAD_S[s] for s in levels]))


def _skill_norm(skill: Skill) -> float:
    """Skill on 0..1 from its design bank angle (CRUISER 0 … PRO 1)."""
    return (skill.value - Skill.CRUISER.value) / (Skill.PRO.value - Skill.CRUISER.value)


def _weight_norm(weight_kg: float) -> float:
    """Rider mass on 0..1 over a 55-100 kg shortboard band (clipped)."""
    return float(min(max((weight_kg - 55.0) / (100.0 - 55.0), 0.0), 1.0))


def default_spider_targets(weight_kg: float, skill: Skill) -> dict[str, float]:
    """Derive the rider's six 0..1 axis wishes from weight and skill.

    A documented, deliberately simple prior (NOT physics — the physics lives in
    `evaluate`'s scoring). Two drivers: skill `s` (bank-angle intensity) and
    mass `w`. Heavier and more aggressive riders load the fin harder, so they
    weight the extensive/driving axes (drive, hold, speed); lighter and less
    aggressive riders want a forgiving, loose, pivoty fin. The coefficients are
    calibrated so a mid rider (75 kg intermediate) lands near mid-fleet on every
    axis and the extremes push sensibly:

        speed       0.40 + 0.30·s + 0.10·w    faster riders want low drag
        drive       0.45 + 0.30·s + 0.15·w    L/D-at-load rises with skill+mass
        hold        0.40 + 0.30·s + 0.25·w    max side force scales with both
        pivot       0.60 − 0.30·s − 0.10·w    tight pivot favours light/casual
        release     0.35 + 0.40·s             drawn-out release is an advanced want
        forgiveness 0.75 − 0.55·s − 0.10·w    beginners need it; pros trade it away
        stability   base(skill) + 0.10·(m−77.5)/32.5  planted vs agile roll feel

    The stability base is a per-skill PERCEPTUAL prior (CRUISER 0.70 planted …
    PRO 0.35 agile, `_STABILITY_SKILL_BASE`, Bali-cohort-calibrated later); the
    weight term is control-torque scaling — a heavier rider needs more roll
    damping for the same feel, +0.10 at 110 kg, −0.10 at 45 kg about W_REF 77.5.

    Clipped to [0.05, 0.95] so no axis is an unreachable 0 or 1.
    """
    s = _skill_norm(skill)
    w = _weight_norm(weight_kg)
    raw = {
        "speed": 0.40 + 0.30 * s + 0.10 * w,
        "drive": 0.45 + 0.30 * s + 0.15 * w,
        "hold": 0.40 + 0.30 * s + 0.25 * w,
        "pivot": 0.60 - 0.30 * s - 0.10 * w,
        "release": 0.35 + 0.40 * s,
        "forgiveness": 0.75 - 0.55 * s - 0.10 * w,
        "stability": _STABILITY_SKILL_BASE[skill] + 0.10 * (weight_kg - 77.5) / 32.5,
    }
    # Damp toward the achievable envelope: undamped heavy/aggressive profiles
    # demand hold+drive+speed simultaneously (physically antagonistic), which
    # floors the best feasible distance ~0.7 and flattens the landscape into
    # seed lottery. Compression keeps the ORDERING of the rider's priorities
    # while placing the vector near the reachable frontier; the result card
    # reports predicted-vs-target shortfall honestly either way.
    return {axis: float(min(0.85, max(0.12, 0.5 + 0.72 * (raw[axis] - 0.5))))
            for axis in spider.AXES}


@dataclass
class RiderSpec:
    """The optimizer's input: who the fin is for and how it is mounted.

    speed_ms defaults from skill; config selects the fin's family (single →
    symmetric center fin, everything else → flat-inside side fin) and its
    interference environment. spider_targets, when given, MERGES over the
    derived defaults (pass just the axes you want to override).

    practical_corridor (default True, the product contract) gates the two
    CONVENTION penalties — the per-config depth band and the geometric-AR band
    — that encode board clearance / swing weight / commercial practice, NOT
    physics. Set it False to let the search run free of them (the free-run
    exploit study): the load-bearing PHYSICS gates (area anchor, side-force
    capacity, base minimum, bending stress SF, wet fundamental, divergence)
    always stay on. See docs/… / scripts/freerun.py.
    """

    weight_kg: float
    skill: Skill = Skill.INTERMEDIATE
    speed_ms: float | None = None
    # The design turn's lean angle in degrees, given directly (GEN3-PLAN 1.0:
    # the rider sets lean angle and speed, not a skill label). It sets the peak
    # turn force, m g tan(lean) x the fin's share, and the roll rate of the
    # structural case. None = the skill level's (30 / 40 / 48 / 55 deg), which
    # is how every existing rider file reads. With `bank_deg` and `speed_ms`
    # both given, `skill` is not read by frontier scoring at all.
    bank_deg: float | None = None
    config: FinConfig = FinConfig.THRUSTER
    material: str = "pet-cf"
    # The rider's BOARD mounting system. Not cosmetic: it sets the base-chord
    # minimum (the tab set has to fit — FCS II spans 98 mm) and activates the
    # tab-neck stress gate. Left at NONE (glass-on) the optimizer is free to
    # design a blade too short-based to mount, which is exactly what happened
    # before this was threaded through.
    tabs: TabSystem = TabSystem.NONE
    # Required structural safety factor on the bending gate (the WORSE of the
    # steady and roll-augmented cases). 1.0 means "design right up to the
    # allowable", which is only honest when the material card is measured — the
    # PAHT-CF card is an APPROXIMATION good to ~+-20-30% on modulus, so a fin
    # meant to be surfed wants real headroom above the gate, not none.
    # None reports the number (`margins["stress_sf_worst"]`) without gating: a job
    # from the quiz holds the blade to the rider's own hardest turn instead
    # (`blade_turn_sf_min` below).
    stress_sf_min: float | None = 1.0
    # Maximum tolerable flex lift-knockdown (washout), as a FRACTION. None = no
    # gate (the original behaviour). This is a HANDLING requirement, not a
    # structural one: nothing else in the objective bounds deflection, and
    # washout is applied as a MULTIPLIER on drive/hold — a floppier blade sheds
    # tip load, which the fleet ranking can read as a better L/D. So the search
    # can buy score with floppiness right up to the strength wall. A rider who
    # asks for "locked-in" wants the opposite.
    washout_max: float | None = None
    # Required tab safety factor, or None to REPORT ONLY (no penalty).
    #
    # The analytic tab model (sizing.tab_neck_stress_mpa) is beam theory across
    # a stepped section with a GUESSED stress-concentration factor for a fillet
    # the generator does not build. It is the right order of magnitude and the
    # wrong tool for a gate: it cannot see the actual junction geometry, and
    # S_tab is fixed by the box standard, so the search cannot satisfy it by
    # designing a better tab — only by degrading the blade until the moment
    # drops (observed: it widens the base to drag the load centroid inboard,
    # exploiting flex.py's unvalidated w ∝ c(z) load shape, and stability
    # collapses). Gating on a model that crude buys a worse fin, not a safer one.
    #
    # None = let tier-1 adjudicate: CFD surface pressure -> FEM with the mesh
    # fixed at the BOX interface, which resolves the tab junction directly
    # instead of guessing K_t. That is task #24's stated plan.
    tab_sf_min: float | None = 1.0
    # The tab in the rider's OWN hardest turn (decision D13, 2026-12-05). The gate
    # above takes a peak-event load: the one-blade share of the turn's force (0.60 on
    # a thruster's side fin) with a roll transient, about what the fin can carry at
    # all, against an allowable that already holds a factor of 2. On the placed set
    # that is 2.4 times what the steady turn puts on a fin, and across the quiz's
    # range it refused every turn of 550 N and more and bent the fins of the 510 N
    # ones (bench/configs/README.md). A tab is the fuse that saves the board in an
    # impact; what it has to carry is the riding. So: the whole of the turn's force,
    # shared between the fins as the set's own solve shares it at the turn (the
    # one-blade share where no set is solved), at the load arm of the flex model;
    # the print's wet as-printed strength over the stress that gives at the tab's
    # shoulder is `margins["tab_turn_sf"]`, with no safety factor inside it. This is
    # the floor on that number; None reports it without gating. The side load at
    # which the tab is expected to let go is `margins["tab_break_load_n"]`.
    tab_turn_sf_min: float | None = None
    # The blade's bending in the rider's OWN hardest turn: the tab's treatment above
    # for the blade (decided 2026-12-17). `stress_sf_min` reads the blade at the same
    # peak-event load the tab gate took, and for the fastest, hardest turn of the
    # quiz's range (60 kg at 9.5 m/s and 55 deg) it was what bound the design. Here
    # the same load as the tab's: the whole of the turn's force at the designed
    # blade's share in the set's own solve, at the flex model's load arm; the print's
    # wet as-printed strength over the worst bending stress that gives (the envelope
    # of the root-plane estimate and the station sweep, as the peak-load gate takes
    # it) is `margins["blade_turn_sf"]`, with no safety factor inside it. This is the
    # floor on that number; None reports it without gating. The side load at which
    # the blade is expected to let go is `margins["blade_break_load_n"]`.
    blade_turn_sf_min: float | None = None
    # Tip deflection as a fraction of span, above which the LINEAR flex model
    # that produced every structural number is out of validity. Not a comfort
    # preference — see the gate in evaluate(). None disables it, which should be
    # reserved for deliberately probing the nonlinear regime.
    tip_deflection_max_frac: float | None = 0.15
    # Override sizing.AREA_MAX_FACTOR for this rider; math.inf removes the
    # over-finned ceiling. Exposed because that ceiling was measured to be the
    # binding constraint on every seed of a 46 kg pet-cf multistart, so whether
    # it is doing real work needs to be testable rather than argued.
    area_max_factor: float | None = None
    # Minimum angular margin, in degrees, between the angle a PEAK TURN demands
    # and the section's break. None = no gate. The first gen-2 search for the
    # pro who reported sliding converged to a peak margin of +0.05 deg: it made
    # the turn force exactly and spent every other degree on speed, because
    # forgiveness is fleet-RANKED and the whole fleet is marginal at a 60 kg
    # pro's 318 N, so "as forgiving as typical" still means "no headroom". This
    # is the absolute floor the rank cannot express. A candidate default for
    # gen 3; opt-in now so existing riders' numbers do not move.
    peak_margin_min_deg: float | None = None
    # Floor on hold (force at the break over the peak turn force): the same
    # reserve as the peak margin, in the units it is scored in. None = the
    # model's own floor: HOLD_FLOOR_KNEE where the knee is read off the strips
    # (spider.STRIP_KNEE), none otherwise. Under those models this floor
    # REPLACES peak_margin_min_deg, which was set in degrees against the 12 deg
    # break rule and has no meaning against a knee at 7 (decision D11).
    hold_min: float | None = None
    spider_targets: dict[str, float] | None = None
    practical_corridor: bool = True
    # A device of `design_set`'s starts, never a rider's own: the depth a START's side
    # fin is held under while it is searched (graded like the corridor's upper end), so
    # that a start searches its own family of depths. The sliders run over 260 mm of
    # depth, a start's width is a tenth of that, and the low fin's neighbourhood is
    # narrow: left free, the starts that begin at 100 mm end at 140 mm (2026-12-17:
    # thirteen of fifteen). A design is refined and returned without it.
    start_depth_max_mm: float | None = None
    # Which hydrodynamics score the blade (spider.HYDRO_MODELS). "tier0" is the
    # closed-form model every shipped result was scored with. "lattice" takes
    # the lift curve, the centre of pressure and the drag from the viscous
    # lattice and the section table (bladehydro.py): the blade is read as
    # mounted, so a flat inside face pays for its toe angle and a cambered one
    # does not. "lattice-v1" is the same lattice on section table v1 (v0 moved
    # onto the resolved-wall RANS sections: both ends of each section's attached
    # range, drag level, lift slope). "lattice-knee" is lattice-v1 with the
    # break angle read off the blade's own strips (bladehydro.knee) instead of
    # the aspect-ratio rule: hold and the peak margin then depend on how the
    # planform spreads its load and on what its sections can lift. Hold is then
    # on its own scale, anchored on fins of known behaviour (HOLD_FLOOR_KNEE,
    # HOLD_ASPIRATION_KNEE, `hold_min`). Opt-in until a before/after on every
    # rider spec is accepted.
    hydro_model: str = "tier0"
    # Foil family of the SIDE blade (SIDE_FOILS). "flat_inside" is the classic
    # flat foil every shipped set uses. "cambered" searches a conventional
    # cambered section instead, its camber ratio a design gene (0-5 %): the
    # inside-face shape becomes a lever between speed in trim and drive/hold
    # under load. Only the lattice hydro model can price that trade; under
    # tier-0 the two families differ by their zero-lift angle alone.
    side_foil: str = "flat_inside"
    # How the blade is scored (SCORINGS). "targets" is the weighted distance to
    # the seven spider targets — every shipped result. "frontier" maximises the
    # goods in physical units and uses `aspirations` only to choose the
    # point on the frontier (see the frontier-scoring block). `aspirations`
    # merges over DEFAULT_ASPIRATIONS; `taste_bands` optionally bounds
    # TASTES as (low, high) in physical units.
    scoring: str = "targets"
    aspirations: dict[str, float] | None = None
    taste_bands: dict[str, tuple[float, float]] | None = None
    # Whether the frontier score goes on paying for hold past its aspiration.
    # None: yes where one blade is scored (every result so far), no where the
    # placed set is (see `resolved_hold_surplus`).
    hold_surplus: bool | None = None
    # Two settings a fin to be BUILT is searched with (the worker's policy for a quiz
    # job; None = the library's own). `camber_min`: the least camber the side fin's
    # camber gene may take; the rule for a fin driven the other way round is measured
    # from 2 % of camber up and a drawn line below (lattice.LOWER_SHARE_CAMBER), so a
    # search that is to stay on measured ground starts there. `outside_fin_rule`: how
    # the fin on the outside of the turn is read on the placed set ("sections", "blade",
    # or "worse" for each good at the worse of the two; None = sethydro's setting, the
    # environment's). Fields, not module state, so that they reach a process pool.
    camber_min: float | None = None
    outside_fin_rule: str | None = None
    # Whether the search's second stage unlocks the twelve edge offsets (le_dx,
    # te_dx). None = the scoring's own default: on under "targets" (every shipped
    # result was found with them), off under "frontier". On the lattice the
    # offsets spread the chord until five or six strips reach the knee criterion
    # together and draw a slender blade on a base flare; searched without them
    # the fin is an ordinary one and reads under a tenth of a felt step worse.
    # In CFD the offset-shaped fin leaves its lift line at the same angle as
    # the plain one and carries 12 % less side force there: the offsets had
    # moved the criterion, not the fin (bench/design-points).
    edge_offsets: bool | None = None
    # The set the blade is designed INTO, for a set-level model (spider.SET_MODELS):
    # its placement (toe, cant, stations: properties of the board's boxes, not of
    # the fin) and the fins that are not being designed. The blade under design
    # takes its own slot (`set_with`). None = the library's default placement
    # with the template blades in the other slots. A dict (a rider file, a job)
    # is read with `fin_set_from_dict`.
    set_context: FinSetParams | None = None

    def __post_init__(self) -> None:
        if not 30.0 <= self.weight_kg <= 160.0:
            raise ValueError(f"weight_kg {self.weight_kg} outside 30-160 kg")
        lo, hi = BANK_RANGE_DEG
        if self.bank_deg is not None and not lo <= self.bank_deg <= hi:
            raise ValueError(f"bank_deg {self.bank_deg} outside {lo:g}-{hi:g} deg")
        if self.hydro_model not in spider.HYDRO_MODELS:
            raise ValueError(f"hydro_model {self.hydro_model!r} not in {spider.HYDRO_MODELS}")
        if self.side_foil not in SIDE_FOILS:
            raise ValueError(f"side_foil {self.side_foil!r} not in {SIDE_FOILS}")
        if self.scoring not in SCORINGS:
            raise ValueError(f"scoring {self.scoring!r} not in {SCORINGS}")
        unknown = set(self.aspirations or {}) - set(GOODS)
        if unknown:
            raise ValueError(f"unknown aspirations: {sorted(unknown)} (known: {GOODS})")
        if self.camber_min is not None and not 0.0 <= self.camber_min < _CAMBER_BOUNDS[1]:
            raise ValueError(f"camber_min {self.camber_min!r} outside 0-{_CAMBER_BOUNDS[1]:g}")
        rules = (*sethydro.OUTSIDE_FIN_RULES, sethydro.WORSE_OF_BOTH)
        if self.tab_turn_sf_min is not None and not self.tab_turn_sf_min > 0.0:
            raise ValueError(f"tab_turn_sf_min {self.tab_turn_sf_min!r} must be positive")
        if self.blade_turn_sf_min is not None and not self.blade_turn_sf_min > 0.0:
            raise ValueError(f"blade_turn_sf_min {self.blade_turn_sf_min!r} must be positive")
        if self.stress_sf_min is not None and not self.stress_sf_min > 0.0:
            raise ValueError(f"stress_sf_min {self.stress_sf_min!r} must be positive")
        if self.start_depth_max_mm is not None and not self.start_depth_max_mm > 0.0:
            raise ValueError(f"start_depth_max_mm {self.start_depth_max_mm!r} must be "
                             "positive")
        if self.outside_fin_rule is not None and self.outside_fin_rule not in rules:
            raise ValueError(f"outside_fin_rule {self.outside_fin_rule!r} not in {rules}")
        for name, band in (self.taste_bands or {}).items():
            known = (*TASTES, *SET_TASTES)
            if name not in known or not 0.0 < band[0] < band[1]:
                raise ValueError(f"taste band {name!r}: {band!r} (known: {known}, 0 < low < high)")
        if self.spider_targets is not None:
            unknown = set(self.spider_targets) - set(spider.AXES)
            if unknown:
                raise ValueError(f"unknown spider target axes: {sorted(unknown)}")
        if isinstance(self.set_context, dict):
            self.set_context = fin_set_from_dict(self.set_context)
        if self.set_context is not None and self.set_context.config is not self.config:
            raise ValueError(f"set_context is a {self.set_context.config.value}, the rider "
                             f"rides a {self.config.value}")

    @property
    def speed(self) -> float:
        """Resolved design riding speed (m/s)."""
        return self.speed_ms if self.speed_ms is not None else _SKILL_SPEED_MS[self.skill]

    @property
    def bank(self) -> float:
        """Resolved lean angle of the design turn (deg)."""
        return self.bank_deg if self.bank_deg is not None else self.skill.value

    def resolved_aspirations(self) -> dict[str, float]:
        """DEFAULT_ASPIRATIONS with the rider's own merged over them. Where the
        knee is read off the strips, hold is on its own scale (D11)."""
        base = dict(DEFAULT_ASPIRATIONS)
        if self.hydro_model in spider.SET_MODELS:
            base = dict(DEFAULT_ASPIRATIONS_SET)
        elif self.hydro_model in spider.STRIP_KNEE:
            base["hold"] = HOLD_ASPIRATION_KNEE
        return {**base, **(self.aspirations or {})}

    def resolved_hold_surplus(self) -> bool:
        """Whether hold past its aspiration lowers the frontier objective. On the
        placed set it does not: the aspiration is the hold a rider wants, and a
        rider who wants more raises it by a known amount (2026-12-02)."""
        if self.hold_surplus is not None:
            return self.hold_surplus
        return self.hydro_model not in spider.SET_MODELS

    def resolved_hold_min(self) -> float | None:
        """The floor on hold this rider's fin must clear, or None."""
        if self.hold_min is not None:
            return self.hold_min
        if self.hydro_model in spider.SET_MODELS:
            return HOLD_FLOOR_SET
        return HOLD_FLOOR_KNEE if self.hydro_model in spider.STRIP_KNEE else None

    def resolved_edge_offsets(self) -> bool:
        """Whether the search opens the edge offsets for this rider."""
        return self.scoring != "frontier" if self.edge_offsets is None else self.edge_offsets

    def resolved_targets(self, *, rear_member: bool = False) -> dict[str, float]:
        """Derived defaults with any explicit override merged over them.

        `rear_member` returns the target vector for the aft/CENTER blade of a
        set. It is a DIFFERENT machine from the side fin and must not be scored
        against the side's wishes: a symmetric 50/50 blade on the stringer
        cannot reach a side fin's forgiveness or stability numbers at all, so
        holding it to them drives it into the corner of the feasible box
        (base-min, area-max, AR-max, t/c-max simultaneously) chasing points it
        can never score. Its job is to anchor the tail — hold and pivot — while
        the fronts drive; forgiveness and stability belong to the side blade.
        """
        targets = default_spider_targets(self.weight_kg, self.skill)
        if self.spider_targets:
            targets.update({a: float(v) for a, v in self.spider_targets.items()})
        if rear_member:
            targets = dict(targets)
            targets.update(_CENTER_TARGET_OVERRIDES)
        return targets


def family_for_config(config: FinConfig) -> FoilFamily:
    """The blade family the optimizer builds for a config: a symmetric center
    fin for a single, a flat-inside side fin for every set (the dominant,
    chiral blade exported both hands)."""
    return FoilFamily.SYMMETRIC if config is FinConfig.SINGLE else FoilFamily.FLAT_INSIDE


def _roll_context(fin: FinParams, config: FinConfig) -> FinSetParams:
    """Place the optimized blade into its set at DEFAULT placements, so the
    report-only roll metrics can show the set-level damping the fin lives in.
    The MVP designs the dominant blade — the center fin for a single, the side
    blade for every set (family_for_config) — so it goes in that slot; the other
    slot keeps the template default (context only, not designed here)."""
    if config is FinConfig.SINGLE:
        return FinSetParams(config=config, center=fin)
    return FinSetParams(config=config, side=fin)


def set_with(fin: FinParams, rider: RiderSpec, rear_member: bool = False) -> FinSetParams:
    """The rider's set with `fin` in the slot it is designed for: the centre slot
    for a single and for the centre of a set (`rear_member`), the rear pair of a
    quad (`rear_member`), the side slot otherwise (a quad's rear pair then stays
    what the set has: its own blade, or the side blade again). Placement and the
    other fins are `rider.set_context`'s, or the library's defaults."""
    base = rider.set_context or FinSetParams(config=rider.config)
    if rider.config is FinConfig.QUAD and rear_member:
        return dataclasses.replace(base, rear=fin)
    if rider.config is FinConfig.SINGLE or rear_member:
        return dataclasses.replace(base, center=fin)
    return dataclasses.replace(base, side=fin)


def designed_slot(config: FinConfig, rear_member: bool = False) -> str:
    """The lattice's name for the loaded fin of the designed blade's slot at positive
    leeway (`lattice.set_blades`)."""
    if config is FinConfig.QUAD:
        return "rear_right" if rear_member else "front_right"
    if config is FinConfig.SINGLE or rear_member:
        return "center"
    return "right"


def _both_hands(slot: str) -> tuple[str, ...]:
    """A slot and its mirror: a side fin is built as a pair, a centre fin stands alone."""
    if slot.endswith("right"):
        return slot, slot[:-len("right")] + "left"
    return (slot,)


# --- multi-fin interference environment (bench/falk) -------------------------
# Digitized from bench/falk/thruster-run-summary.json: a fingen THRUSTER swept
# in leeway, per-fin CFD side force. The center fin is the REAR member (rides
# the stringer aft of the forward side pair) and reads a side-force DEFICIT vs
# the dominant (leeward) front fin — the measured multi-fin interference the
# single-fin spider/hydro model cannot see. deficit(α) = 1 − CL_center/CL_front
# where CL_front is the more-loaded of the two fronts. Reproduces the [Falk20]
# Fig 10 anchor (front→rear ≈ 23% at the 20° lift peak) and grows into the
# post-peak wake shadow. Baked as the portable authority (the JSON is not
# packaged); regenerate with the thruster CFD driver (separate private repo).
_FALK_ANGLE_DEG = np.array([0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0])
_FALK_REAR_DEFICIT = np.array([0.00, 0.296, 0.239, 0.223, 0.262, 0.276, 0.416])
# Configs whose optimized blade lives in a downwash environment (a rear member
# exists behind another fin). SINGLE/TWIN have no aft-shadowed member here, so
# they run at the isolated (factor 1.0) spider model; QUAD reuses the thruster
# curve as the best available proxy (no quad-specific summary yet — documented
# gap, conservative).
_INTERFERENCE_CONFIGS = frozenset(
    {FinConfig.THRUSTER, FinConfig.TWO_PLUS_ONE, FinConfig.QUAD})

# Configs whose CENTER fin is co-designed (a symmetric rear member on the
# stringer) rather than left at the template default. THRUSTER only for now: its
# center is unambiguously the aft-shadowed symmetric member the Falk deficit
# describes. QUAD (front==rear side blade, no true center) and 2+1 (its
# physically dominant blade IS the center — family_for_config/anchor currently
# treat the side as dominant, a separate fix) are deferred, documented gaps.
_CENTER_DESIGN_CONFIGS = frozenset({FinConfig.THRUSTER})
# The center's weight in the REPORTED set objective (the search is separable —
# the side is scored unchanged and the center independently — so this only sets
# how the two sub-distances combine for display). Anchored to the Falk load
# split: two front fins + one rear making (1−deficit) of a front → the center is
# ~0.27–0.35 of the fin-force at working leeway. A share, not new physics.
CENTER_OBJECTIVE_WEIGHT = 0.35
# Target overrides for the aft/CENTER member (see RiderSpec.resolved_targets).
# Reachability, not preference: a SYMMETRIC blade on the stringer tops out far
# below a flat-inside side fin on forgiveness and stability, so those targets
# are set where the member can actually live. Its role is to ANCHOR the tail —
# hold and pivot — while the forward pair drives, hence pivot up and drive down.
_CENTER_TARGET_OVERRIDES = {
    "forgiveness": 0.10,
    "stability": 0.30,
    "pivot": 0.55,
    "drive": 0.60,
}


def falk_rear_deficit(alpha_deg: float) -> float:
    """Measured rear-fin side-force deficit fraction at working leeway α."""
    a = min(max(abs(alpha_deg), 0.0), float(_FALK_ANGLE_DEG[-1]))
    return float(np.interp(a, _FALK_ANGLE_DEG, _FALK_REAR_DEFICIT))


def interference_factor(config: FinConfig, alpha_deg: float) -> float:
    """Lift-axis multiplier (0..1] for operating inside a set at working α.

    The single-fin spider model scores an isolated blade; a fin in a set makes
    less side force per fin (downwash interference). For the interference
    configs we apply the measured rear-fin deficit as the environment factor —
    the honest, data-backed magnitude of that loss — leaving isolated configs
    at 1.0.
    """
    if config in _INTERFERENCE_CONFIGS:
        return 1.0 - falk_rear_deficit(alpha_deg)
    return 1.0


# --- normalization against the reference fleet -------------------------------


@functools.lru_cache(maxsize=64)
def _fleet_raw(speed_key: float, weight_key: float, peak_key: float,
               model: str = "tier0") -> tuple[tuple[tuple[str, float], ...], ...]:
    """Reference-fleet raw axis values at `speed_key`/`weight_key`, cached (the
    fleet is fixed; recomputing six fins' raw scores every evaluate would blow
    the budget). Keyed on weight too because the drive/forgiveness working point
    scales with the rider's force (spider.work_force_n), so the fleet must be
    ranked at the same weight as the candidate. Keyed on the
    PEAK force too, since forgiveness is now read at the turn load and the
    fleet has to be read at the same one. Returned as hashable sorted-item
    tuples."""
    fleet = spider.reference_fleet()
    return tuple(tuple(sorted(spider.raw_scores(f, speed_key, weight_key,
                                               peak_key, model=model).items()))
                 for f in fleet.values())


def _normalize(raw: dict[str, float], fleet: tuple) -> dict[str, float]:
    """0..100 per axis, interpolated rank against the fleet (spider.py's rule)."""
    fleet_dicts = [dict(f) for f in fleet]
    out = {}
    for axis in spider.AXES:
        values = np.sort([f[axis] for f in fleet_dicts])
        ranks = np.linspace(0.0, 100.0, len(values))
        # Tied fleet values (e.g. four fins at the stall-limited forgiveness
        # floor) make np.interp's rank flip 0<->40 on sub-ULP input changes —
        # a deterministic noise band that polluted ~10% of feasible space
        # (found by the landscape characterization). Collapse ties to their
        # mean rank so the interpolant is single-valued and stable.
        uniq, inverse = np.unique(np.round(values, 9), return_inverse=True)
        mean_ranks = np.array([ranks[inverse == i].mean()
                               for i in range(len(uniq))])
        out[axis] = float(np.interp(raw[axis], uniq, mean_ranks))
    return out


# --- frontier scoring (generation 3, opt-in: RiderSpec.scoring = "frontier") ---
#
# The spider distance below treats all seven axes as tastes with a point target,
# so OVERSHOOTING a target is taxed like falling short. Four of them are goods
# nobody wants less of — low drag going straight, low drag under load, hold,
# margin — and the tax made the search throw away free improvements: a centre
# fattened to add drag against a speed target; a peak margin parked at +0.05
# deg; a search that prefers a fin with twice the trim drag because it lands on
# "speed 65" instead of overshooting it (docs/GEN3-PLAN.md, MODEL-EXTENSION.md).
#
# Frontier scoring is the reference-point (achievement) method: the goods are
# measured in PHYSICAL units, each divided by the step a rider would notice,
# and the objective is
#
#     max_i d_i  +  FRONTIER_RHO * sum_i d_i,        d_i = shortfall_i / step_i
#
# where shortfall is positive below the rider's aspiration and NEGATIVE above
# it. The max term serves the worst-served good first; the sum term keeps
# rewarding every good past its aspiration, so the search runs to the Pareto
# frontier and the aspirations only decide WHERE on it — "optimize first, then
# consult the spider for the tradeoffs". Tastes (yaw stiffness, roll damping)
# enter as optional bands, zero inside.
#
# THREE goods, not four. The reserve between the peak turn demand and the
# break is ONE quantity: in force it is hold = F_max / F_peak, in angle the
# peak margin, and the linear lift curve ties them,
#     margin = (alpha_break - alpha_zero) * (1 - 1 / hold).
# The first cut scored both. With the reserve credited twice a second valley
# opened at the largest fin the shape sliders can draw, and for the two sets
# of aspirations a lean fin serves better, six searches of six ended in it
# anyway (docs/MODEL-EXTENSION.md, "The oversized fin"). Hold is the scored
# term; the peak margin stays a reported number and the rider's gate
# (peak_margin_min_deg).
#
# On the placed set HOLD IS PAID UP TO ITS ASPIRATION AND NO FURTHER
# (`RiderSpec.resolved_hold_surplus`). Drag saved is felt at any level; hold
# past what the design turn asks is force at a leeway that turn never reaches.
# With the sum term paying 0.20 of hold like a step of drag, four of eight twin
# searches ended at 15 000 mm2 fins of hold 1.5, their marks at 20 deg of
# leeway where the turn's force comes at 10.6, three of them at the sweep
# slider's end (bench/configs/README.md). The fins are not forbidden: they have
# to earn their place by drag. One blade keeps the surplus pay it was searched
# with.
#
# Steps = one noticeable difference (GEN3-PLAN D2): 5 % of the rider's total
# board drag for the fin SET (so half of that per blade of a side pair), 20 %
# of the peak turn force for hold, 30 % of a taste.
SCORINGS = ("targets", "frontier")
FRONTIER_RHO = 0.10
DRAG_STEP_SET_FRACTION = 0.05     # of board drag, for the whole set
HOLD_STEP = 0.20                  # of the peak turn force
TASTE_STEP = 0.30                 # relative, outside a taste band
BOARD_LIFT_TO_DRAG = 5.0          # planing board + rider: the drag yardstick
BOARD_MASS_KG = 3.0
# Aspirations a rider gets when nothing is said: what a good blade for the
# design point reaches (the cambered lattice winner for a 60 kg pro reads 0.044
# / 0.052 of board drag, hold 1.14). They set the direction of the trade, not a
# ceiling.
DEFAULT_ASPIRATIONS = {
    "trim_drag_frac": 0.04,       # drag going straight, per blade, / board drag
    "work_drag_frac": 0.05,       # drag at the working load, per blade, / board drag
    "hold": 1.15,                 # max side force / peak turn force
}
GOODS = (*DEFAULT_ASPIRATIONS, "turn_drag_frac")   # the last on the set only
# Decision D11 (2026-11-20). Where the knee is read off the strips
# (spider.STRIP_KNEE), hold is anchored on fins of known behaviour, not on 1.0:
# on that measure the gen-2 side reads 0.704 for its 60 kg rider (it holds), the
# gen-1 side that slid 0.57, and a commercial medium thruster fin 0.65-0.85 over
# the weight band size charts sell it for (scripts/hold_anchor.py,
# bench/knee/hold-anchor.md). The number is a convention — lean and speed of the
# design turn are assumed, and a blade keeps lifting past its knee; the order of
# those fins is not. The floor is the gen-2 side's level and moves with the
# measure: 0.72 on the section table of 2026-11-20 (the side read 0.729), 0.70
# on the table of 2026-11-22.
HOLD_FLOOR_KNEE = 0.70            # the gen-2 side's level: nothing goes below it
HOLD_ASPIRATION_KNEE = 0.80       # what a search aims for when nothing is said
# The same anchor read on the placed SET (spider.SET_MODELS; sethydro): the
# side force the set holds at its knee, every fin counted up to its own mark,
# over what the turn asks of the fins together. The shipped gen-2 sides with
# the centre their rider has read 0.64 for him there, the gen-1 set that slid
# 0.51, a commercial medium thruster set 0.63-0.84 over its size-chart band
# (bench/configs/hold_anchor_set.py). Floor and aspiration keep their places:
# the gen-2 set's level, and half a step above it. D11 carried over to this
# measure, to be confirmed with it.
HOLD_FLOOR_SET = 0.64
HOLD_ASPIRATION_SET = 0.74
# What a good set for the design turn reaches, for the whole SET and as a share
# of board drag: the one-blade gen-3 side fin of 7.5 m/s and 48 deg with the
# ridden centre reads 0.083 going straight and 0.19 at the working force
# (bench/configs/). The drag of a turn is mostly the outside fin's, which the
# one-blade aspirations (per blade, the loaded one) never saw.
DEFAULT_ASPIRATIONS_SET = {
    "trim_drag_frac": 0.08,       # the set's drag going straight / board drag
    "work_drag_frac": 0.18,       # the set's drag at the working force / board drag
    "turn_drag_frac": 0.40,       # the set's drag at the turn's force / board drag
    "hold": HOLD_ASPIRATION_SET,  # the set's force at its knee / the turn's
}
# A fourth good, on the set only: the drag of the set when it makes the TURN's
# force (plan item 1.3; "the one place the fins differ by felt amounts"). One
# blade cannot be asked: its drag near its own break is not in the lattice. A
# set can, because what differs there is induced drag and the fin on the
# outside of the turn, both of which the lattice has. For the design turn of
# 60 kg, 7.5 m/s and 48 deg the sets on file read 35 N (a single) to 85 N (the
# gen-2 thruster, a one-blade twin), fourteen steps apart. Without it the first
# twins searched on the set ran to the shallowest fin allowed, a keel that
# makes the turn's force at 21-24 deg of leeway for 69-85 N: nothing in the
# score asked at what leeway, or at what cost, the held force comes.
# The working force of a blade (spider.work_force_n) is that of a thruster's
# side fin; the set's is that over the share it was calibrated at, for every
# setup: the turn asks the same of any set.
SET_WORK_SHARE = 0.6
# A number read off a set solve that did not close is not a number. The strip
# iteration ends within 0.002 of every section's lift; where the outside fin
# sits on the step at the end of its attached range it can stop at 0.01-0.05,
# and the set's drag then jitters by about 1.5 %. Past this residual the solve
# has found nothing: a quad searched on the set scored a drag at the turn's
# force of 25 N off a solve that ended 0.33 from its sections, with a negative
# drag on one fin. Above the bound the candidate carries the residual as a
# penalty.
SET_SOLVE_RESIDUAL_MAX = 0.1
TASTES = ("yaw_stiffness_nm_rad", "roll_damping_nm_s")
# A taste the placed set alone has (`spider.SET_MODELS`): the set's side force per
# degree of slip at the working force, N per degree. Tobias's proposal of 2026-12-02:
# how directly the board answers. Two sets of one score differ in it by a fifth (a tall
# side fin of 3-5 % camber makes the working force at 3.9 deg of slip, a low one of 2 %
# at 4.7 deg, for 7 N less in a hard turn), so it is a lever a rider could be given;
# whether it is felt is for a ridden pair to say. A band on it is `RiderSpec.taste_bands`
# like the others'. With it the roll damping of the set as placed (every fin where the
# board has it, the designed centre in its slot; `margins["roll_set_damping_nm_s"]` is
# the side blade with the template's centre). The two are what the quiz's tail and roll
# settings hold on the placed set (`design_set_with_tastes`): all of a set's fins sit at
# the tail, so the side force they put up per degree of slip is how stiff the tail is.
SET_TASTES = ("response_n_per_deg", "set_roll_damping_nm_s")


def board_drag_n(weight_kg: float) -> float:
    """The rider's total drag yardstick in N: weight of rider and board over a
    planing lift-to-drag ratio. A scale for "would this be felt", not a model."""
    return (weight_kg + BOARD_MASS_KG) * 9.81 / BOARD_LIFT_TO_DRAG


def frontier_achievement(goods: dict[str, float], tastes: dict[str, float], rider: RiderSpec,
                         rear_member: bool = False,
                         taste_range: dict[str, tuple[float, float]] | None = None,
                         ) -> tuple[float, dict[str, float]]:
    """(objective, per-term shortfalls in steps) of the reference-point method.

    `goods`: trim_drag_n, work_drag_n (N per blade), hold (F_max / F_peak).
    `tastes`: yaw_stiffness_nm_rad, roll_damping_nm_s. A shortfall of +1 means
    one noticeable step short of the aspiration, -1 one step past.

    `taste_range`: (least, most) of a taste that was read more than one way (the set's
    response on both readings of the outside fin). A band is then held on both: "at
    least" by the least reading, "at most" by the most. (Held on the one reported
    number, a search asked for a looser tail found sets whose two readings were 38 %
    apart, loose on one and stiffer than the balanced set on the other: 2026-12-17.)"""
    asp = rider.resolved_aspirations()
    d_board = board_drag_n(rider.weight_kg)
    # the step is per SET; a side pair shares it, a centre or single carries it
    # alone, and under a set-level model the goods are the set's already
    paired = (rider.config is not FinConfig.SINGLE and not rear_member
              and rider.hydro_model not in spider.SET_MODELS)
    drag_step = DRAG_STEP_SET_FRACTION * d_board / (2.0 if paired else 1.0)
    hold = (asp["hold"] - goods["hold"]) / HOLD_STEP
    if not rider.resolved_hold_surplus():
        hold = max(hold, 0.0)
    d = {
        "trim_drag": (goods["trim_drag_n"] - asp["trim_drag_frac"] * d_board) / drag_step,
        "work_drag": (goods["work_drag_n"] - asp["work_drag_frac"] * d_board) / drag_step,
        "hold": hold,
    }
    if "turn_drag_n" in goods and "turn_drag_frac" in asp:
        d["turn_drag"] = (goods["turn_drag_n"] - asp["turn_drag_frac"] * d_board) / drag_step
    value = max(d.values()) + FRONTIER_RHO * sum(d.values())
    for name, band in (rider.taste_bands or {}).items():
        lo, hi = band
        if name not in tastes:
            raise ValueError(f"the taste {name!r} is read on the placed set: it needs a "
                             f"set model (hydro_model in {sorted(spider.SET_MODELS)})")
        x_least, x_most = (taste_range or {}).get(name, (tastes[name], tastes[name]))
        out = max((lo - x_least) / lo, (x_most - hi) / hi, 0.0) / TASTE_STEP
        d[name] = out
        value += out
    return value, d


# --- the objective -----------------------------------------------------------


@dataclass
class EvalResult:
    """One fin scored for one rider. objective is what the search minimizes:
    the weighted quadratic spider distance plus the scaled penalty sum (0 when
    feasible). Lower is better."""

    objective: float
    distance: float
    penalty: float
    feasible: bool
    spider_predicted: dict[str, float]  # 0..100, washout+interference applied
    spider_target: dict[str, float]  # 0..100 (targets ×100, for plotting)
    flex: FlexReport
    margins: dict[str, float]
    penalties: dict[str, float]
    issues: list[str]


def _set_goods(sp: FinSetParams, speed: float, table: str, f_turn: float, f_work_set: float,
               washout: float):
    """The four goods of the placed set on the reading of the outside fin in force
    (`sethydro.OUTSIDE_FIN_RULE`), with the knee, the two solves they are read at and the
    largest residual of the solves behind them."""
    s_knee = sethydro.knee(sp, speed, table)
    # a set too small for the working force is priced at the lift-to-drag ratio it has
    # just short of its knee, as a blade is
    s_work = sethydro.at_force(sp, speed, min(f_work_set, 0.95 * s_knee.force_n),
                               s_knee.leeway_deg, table)
    # The turn's force itself, solved where the set makes it: past its knee for a set
    # that holds under 1, as far as the loaded strips are inside their sections' attached
    # range (`SetKnee.limit_leeway_deg`); a set that cannot make it by then is priced at
    # the lift-to-drag ratio it has there. Until 2026-12-07 the cap was the KNEE, and every
    # set that holds under 1 was priced at its knee's lift over drag: the search parked the
    # outside fin's own let-go 0.0 to 0.3 deg behind the knee in every set on file, where
    # the score had stopped looking, and the drag "at the turn's force" was under-read by
    # 13 to 40 N (bench/configs/forecast.txt). The fin on the outside of the turn lets go
    # where it lets go; whether that is before the turn's force is what this good is for.
    s_turn = sethydro.at_force(sp, speed, f_turn, s_knee.limit_leeway_deg, table)
    goods = {
        "trim_drag_n": sethydro.trim_drag_n(sp, speed, table),
        "work_drag_n": f_work_set * s_work.total_drag_n / max(s_work.total_force_n, 1e-9),
        "turn_drag_n": f_turn * s_turn.total_drag_n / max(s_turn.total_force_n, 1e-9),
        "hold": s_knee.force_n * washout / f_turn,
    }
    read_at = (*sethydro.line_points(sp), 0.0, bladehydro.TRIM_LEEWAY_DEG)
    residual = max(s_work.residual, s_turn.residual,
                   *(sethydro.point(sp, speed, x, table).residual for x in read_at))
    return goods, s_knee, s_work, s_turn, residual


def evaluate(fin: FinParams, rider: RiderSpec, *,
             rear_member: bool = False) -> EvalResult:
    """Score `fin` for `rider`. <= 50 ms: all tier-0 analytic, no OCCT.

    `rear_member` scores the fin as the aft/center member of a set (thruster/2+1
    center), which sits in the forward pair's downwash: its produced side force
    is derated by the measured Falk interference factor on the capacity gate and
    the hold axis. Default False = the dominant/side blade, unchanged (env 1.0).

    Gates, cheap-to-expensive, each a graded (fractional-margin) penalty:
      * sizing area corridor, steady side-force capacity, mounting base min;
      * flex structural: bending SF >= 1 (incl. the groove band via stress_max),
        wet fundamental >= 8 Hz, divergence speed clear of the working speed.
    Then the six spider axes at the rider's working point, with the flex lift
    knockdown (washout) and the config interference factor applied to the
    lift-dependent axes (hold, drive), scored as a weighted quadratic distance
    to the rider's targets.
    """
    speed = rider.speed
    # The rear/center member carries its OWN (smaller) share of the load — see
    # sizing.CONFIG_CENTER_SHARE. Sizing it against the dominant share while
    # also derating its produced force would demand it out-produce the front
    # through the same downwash (systematic oversizing).
    sheet: AnchorSheet = anchor(rider.weight_kg, rider.skill, design_speed=speed,
                                config=rider.config, material=rider.material,
                                tabs=rider.tabs,
                                member="center" if rear_member else "dominant",
                                area_max_factor=rider.area_max_factor,
                                bank_deg=rider.bank_deg)

    penalties: dict[str, float] = {}
    m = metrics(fin.outline)
    area = m.area
    # Third-party injury constraints (fingen.safety): no forward-hooking leading
    # edge, no tip sharper than the commercial baseline. Always on — unlike
    # practical_corridor these are not convention, they protect people the fin
    # hits — and read by check_anchor too, so the exporter refuses the same set.
    penalties.update(safety_penalties(fin.outline))
    if area < sheet.area_min_mm2:
        penalties["area_low"] = (sheet.area_min_mm2 - area) / sheet.area_min_mm2
    if area > sheet.area_max_mm2:
        penalties["area_high"] = (area - sheet.area_max_mm2) / sheet.area_max_mm2

    slope, ar_eff = lift_curve_slope(fin)
    # The break is the AR heuristic less the camber shift: camber beyond the
    # validated range lowers the break degree for degree, so it no longer buys
    # max lift or margin (hydro.break_alpha_deg; 0 shift for every symmetric
    # foil and for flat-inside foils up to CAMBER_CREDIT_TC).
    a_break = break_alpha_deg(fin, ar_eff)
    a_zero = zero_lift_alpha_deg(fin)   # < 0 when cambered; see hydro
    if rider.hydro_model in spider.SECTION_TABLE:
        # Lift curve of the blade's own planform, tip thickness and section,
        # on a real board (bladehydro). The break angle stays the heuristic
        # unless the model reads the knee off the strips too.
        slope, a_zero, _ = bladehydro.lift_curve(
            fin, speed, spider.SECTION_TABLE[rider.hydro_model])
        if rider.hydro_model in spider.STRIP_KNEE:
            a_break = bladehydro.knee(
                fin, speed, spider.SECTION_TABLE[rider.hydro_model])[0]
    q = 0.5 * RHO_SEAWATER * speed**2
    f_capacity = q * area * 1e-6 * slope * math.radians(a_break - a_zero)
    # The angle a PEAK TURN demands, uncapped, and the margin left to the break.
    # Negative = the fin cannot make the turn force at any angle. This is the
    # number that explained the first field complaint: tier-0 had only ever
    # looked at alpha_work (cruise) while the rider was describing a turn.
    # Computed HERE, above penalty_sum, so the opt-in gate below actually counts.
    cl_peak = sheet.force_peak_n / (q * area * 1e-6)
    alpha_peak = math.degrees(cl_peak / slope) + a_zero
    margin_peak = a_break - alpha_peak
    # The gate in degrees belongs to the break rule; under the strip knee the
    # floor on hold takes its place (below, once hold is known).
    knee_model = rider.hydro_model in spider.STRIP_KNEE
    margin_gate = None if knee_model else rider.peak_margin_min_deg
    if margin_gate is not None and margin_peak < margin_gate:
        penalties["peak_margin"] = ((margin_gate - margin_peak)
                                    / max(margin_gate, 1e-9))
    # A designed REAR/center member (thruster/2+1) sits in the forward pair's
    # downwash: derate its produced side force by the measured Falk factor
    # (interference_factor) — at the break angle for the capacity gate here, at
    # the working angle for the hold axis below. The dominant/side blade keeps 1.
    env_cap = interference_factor(rider.config, a_break) if rear_member else 1.0
    f_capacity *= env_cap
    req = required_side_force_n(sheet)  # F_req: also the hold axis reference
    # One blade's own force at its break against an ASSUMED share of the turn. Under the
    # set models the shares are the set's own solve and the floor on hold is the set's
    # (below), so this gate is a leftover there: it held 2 of 48 fins in the gates review
    # of 2026-12-18 (bench/gates/) and stands for nothing the set's hold does not say.
    # Read and reported as before (margins capacity_n, capacity_req_n), gated only where
    # one blade is all that is scored.
    if f_capacity < req and rider.hydro_model not in spider.SET_MODELS:
        penalties["capacity"] = (req - f_capacity) / req
    if fin.outline.base < sheet.base_min_mm:
        penalties["base_min"] = ((sheet.base_min_mm - fin.outline.base)
                                 / max(sheet.base_min_mm, 1.0))
    if fin.outline.base > sheet.base_max_mm:
        # Blade overhang behind the tab set; see sizing.TAIL_MAX_MM.
        penalties["base_max"] = ((fin.outline.base - sheet.base_max_mm)
                                 / sheet.base_max_mm)

    # Practical planform corridor — constraints reality imposes that no hydro
    # axis prices: board clearance / swing weight bound the span per config,
    # and commercial fins live in a narrow geometric-AR band (BW04 replica
    # 1.51, Merrick template 1.78). Without these the search ships pancakes
    # (base 3.5x depth) or longboard-depth "side fins" as feasible winners.
    # CONVENTION, not physics: rider.practical_corridor=False skips exactly
    # this block (the free-run exploit study); the physics gates above/below
    # always apply.
    if rider.practical_corridor:
        d_lo, d_hi = _DEPTH_CORRIDOR_MM[rider.config]
        if rider.start_depth_max_mm is not None and not rear_member:
            d_hi = min(d_hi, rider.start_depth_max_mm)       # a start held to its family
        depth = fin.outline.depth
        if depth < d_lo:
            penalties["depth_low"] = (d_lo - depth) / d_lo
        if depth > d_hi:
            penalties["depth_high"] = (depth - d_hi) / d_hi
        ar_geo = m.aspect_ratio
        if ar_geo < AR_GEO_MIN:
            penalties["ar_low"] = (AR_GEO_MIN - ar_geo) / AR_GEO_MIN
        if ar_geo > AR_GEO_MAX:
            penalties["ar_high"] = (ar_geo - AR_GEO_MAX) / AR_GEO_MAX

    # Structural gates: stress at the transient PEAK load, washout/frequency at
    # the working speed (the knockdown is load-independent — see flex.py). The
    # roll-augmented case (#23) adds the rider's skill-scaled roll rate on top of
    # the steady peak; the gate takes the WORSE of steady-only and combined.
    #
    # Under the set models the beam carries the three factors anchored on loads spread
    # along the span, as a fin carries them (aeroelastic.BEAM: thirteen blades against
    # finite-element models, deflection within 16 %, tip twist within 0.25 deg;
    # bench/flex-coupled/). flex's own factors came from a tip-read pressure demo and
    # tip couples and read a fin's tip deflection about a third too large. The spider
    # path keeps them, so no number of an earlier generation moves. Stress does not
    # depend on either set (the moments are equilibrium's).
    beam = aeroelastic.BEAM if rider.hydro_model in spider.SET_MODELS else {}
    flex = flex_report(fin, sheet.force_peak_n, speed, material=rider.material,
                       p_design_rad_s=design_roll_rate_rad_s(rider.bank), **beam)
    # ONE STRESS NUMBER, TWO THRESHOLDS. The soft gate here and the hard gate in
    # sizing.check_anchor must read the SAME quantity or the two walls cross:
    # they did, and an audit found 26 fins in a 17k-fin search that evaluate
    # called feasible and check_anchor refused — which scripts/export_set.py
    # turns into a SystemExit on a fin the optimizer just shipped. The soft gate
    # saw only flex's SPAN sweep while the hard gate took the envelope with the
    # root-plane estimate, and the root term governs ~71 % of fins.
    #
    # So both now read peak_bending_stress_mpa over the worst of steady and
    # roll. The optimizer targets rider.stress_sf_min; the exporter refuses only
    # at 1.0. Same wall, two heights, which is coherent — a margin the search
    # aims for versus an overload the exporter will not write.
    span_worst = max(flex.stress_max_mpa, flex.stress_max_roll_mpa)
    stress_mpa = peak_bending_stress_mpa(fin, sheet, span_worst)
    worst_stress_sf = sheet.allow_mpa / max(stress_mpa, 1e-12)
    stress_sf = flex.stress_margin
    stress_sf_roll = flex.stress_margin_roll
    if rider.stress_sf_min is not None and worst_stress_sf < rider.stress_sf_min:
        penalties["stress"] = ((rider.stress_sf_min - worst_stress_sf)
                               / rider.stress_sf_min)
    if flex.f_wet_hz < F_WET_MIN_HZ:
        penalties["f_wet"] = (F_WET_MIN_HZ - flex.f_wet_hz) / F_WET_MIN_HZ
    div_req = DIVERGENCE_SF * speed
    if flex.divergence_speed_ms < div_req:
        penalties["divergence"] = (div_req - flex.divergence_speed_ms) / div_req
    # MODEL-VALIDITY gate, not a design preference. Everything above comes out
    # of a LINEAR Euler-Bernoulli solve (fingen.flex), and linear beam theory
    # stops describing a cantilever once the tip moves an appreciable fraction
    # of its span: the moment arm shortens and the load rotates relative to the
    # deforming surface. Tier-1 measured a 3.7 % stress shift at 10.3 % of span
    # on the anchor blade (docs/FEM-BENCH.md), so ~15 % is where the linear
    # numbers stop being worth quoting.
    #
    # WHY THIS EXISTS AT ALL. Without it the search finds the floppy corner and
    # lives there: a 95 kg FCS1 run produced a centre blade deflecting 36.6 % of
    # span while reporting washout 2.00 % — a fin bending that far cannot be
    # shedding 2 % of its lift, so the two outputs contradicted each other and
    # nothing caught it. Both blades sat pinned at the t/c floor AND the washout
    # cap, the signature of an optimizer exploiting a region where the model
    # under-reports the penalty. A stress or washout number computed outside the
    # model's validity is not a conservative estimate; it is not an estimate.
    if rider.tip_deflection_max_frac is not None:
        defl_frac = abs(flex.tip_deflection_mm) / max(fin.outline.depth, 1e-9)
        if defl_frac > rider.tip_deflection_max_frac:
            penalties["tip_deflection"] = (
                (defl_frac - rider.tip_deflection_max_frac)
                / rider.tip_deflection_max_frac)

    # Stiffness gate (handling): cap how much lift the blade sheds to flex.
    if rider.washout_max is not None:
        washout_frac = abs(flex.lift_knockdown)
        if washout_frac > rider.washout_max:
            penalties["washout"] = ((washout_frac - rider.washout_max)
                                    / max(rider.washout_max, 1e-6))

    # Tab-mounting gate (#24): the combined-case root moment + shear through the
    # TABS' own section at the base plane (fingen.sizing.tab_neck_stress_mpa),
    # against the SAME material allowable the blade gate uses. LIVE whenever the
    # rider's board has boxes (RiderSpec.tabs); inactive (tab_sf = ∞) only for
    # glass-on / TabSystem.NONE.
    #
    # Held to the SAME safety factor as the blade, not a laxer 1.0: the tab is a
    # smaller, notched, stress-concentrated section carrying the full root
    # moment — S_tab is BELOW the blade root's own S — so giving it less margin
    # than the blade is backwards.
    tab_stress = tab_neck_stress_mpa(fin, flex.root_moment_roll_nm,
                                     flex.root_shear_roll_n)
    tab_sf = math.inf if tab_stress is None else sheet.allow_mpa / max(tab_stress, 1e-12)
    if rider.tab_sf_min is not None and tab_sf < rider.tab_sf_min:
        penalties["tab_sf"] = (rider.tab_sf_min - tab_sf) / rider.tab_sf_min
    # Whether the fin can be built at all: `fingen.tabs` refuses a tab that stands out
    # of the base section it grows from (a click tab is 6.15 mm as printed, so a base
    # under 5.55 mm thick). Not a strength gate and not the rider's to switch off: a
    # set search without the tab gate made centre fins of t/c 0.047 on a 104 mm base
    # that the loft rejects (2026-12-03). Graded in tab thicknesses.
    tab_overhang = tab_overhang_mm(fin)
    if tab_overhang is not None and tab_overhang > 0.0:
        penalties["tab_fit"] = tab_overhang / 6.0

    # MODEL-VALIDITY gate of the set-level model: a blade thicker or thinner than
    # the section table holds is read as the table's edge section, so past that
    # edge thickness costs no drag and still looks as if it kept the outside fin
    # attached. Two of the first four searches on the set ended there (t/c 0.18
    # and 0.22 on a table that ends at 0.16 for cambered sections). Not a taste:
    # the table can be extended, the model cannot be asked beyond it.
    section_issue = None
    if rider.hydro_model in spider.SET_MODELS:
        tc_lo, tc_hi = sections.thickness_range(
            fin.foil.family, spider.SECTION_TABLE[rider.hydro_model])
        tcs = (fin.foil.thickness_ratio, fin.foil.thickness_ratio * fin.thickness_tip_factor)
        beyond = max(max(tcs) - tc_hi, tc_lo - min(tcs), 0.0)
        if beyond > 1e-9:
            penalties["section_table"] = beyond / tc_hi
            section_issue = (f"t/c {min(tcs):.3f}-{max(tcs):.3f} along the span is outside the "
                             f"section table ({tc_lo:g}-{tc_hi:g} for this foil family): "
                             "read as the table's edge section")

    penalty_sum = float(sum(penalties.values()))
    feasible = penalty_sum <= 1e-9

    # Tier-0 roll dynamics (fingen.roll). Roll damping NOW prices into the
    # objective through the `stability` spider axis (below, via spider.raw_scores
    # → the CORRECTED |L_p|). These blocks compute the REPORT-ONLY roll margins:
    # the blade's own damping/inertia/agility and the set-level damping it lives
    # in (default placements) — surfaced for the card/JSON but NOT summed into
    # the objective (the stability axis is the only roll term that scores).
    # ROLL INERTIA stays report-only, never an axis. The practical DEPTH CORRIDOR
    # above stays a hard-ish gate until the study rerun confirms roll pricing —
    # so the corridor is NOT demoted here.
    roll = roll_report(fin, speed)
    roll_set = roll_set_report(_roll_context(fin, rider.config), speed)

    # Raw spider axes at the rider's working point, then washout on the
    # lift-magnitude axes. work_force_n scales the drive/forgiveness working
    # point with rider weight (spider.raw_scores takes it), so a light rider's
    # drive is read at a lighter force budget than an adult's.
    raw = spider.raw_scores(fin, speed, rider.weight_kg, sheet.force_peak_n,
                            model=rider.hydro_model)
    cl_work = min(spider.work_force_n(rider.weight_kg) / (q * area * 1e-6),
                  0.95 * slope * math.radians(a_break - a_zero))
    alpha_work = math.degrees(cl_work / slope) + a_zero
    # knockdown < 0 = lift lost (washout). CLIPPED AT 1.0: a positive knockdown
    # is elastic WASH-IN — the blade twisting to load itself up — and crediting
    # it pays the optimizer for flexibility out of a torsion model that has no
    # validation anchor (flex.py: "torsion is left uncorrected"). It did exactly
    # that: both cruiser sets converged with wash-in pinned at +washout_max,
    # buying 2% free drive/hold from an unmeasured mechanism. Tier-0 flex may
    # COST performance; it may not EARN it until the twist model is calibrated.
    # The abs() gate below still bounds the magnitude in either direction.
    washout = max(0.0, min(1.0, 1.0 + flex.lift_knockdown))
    # Interference: the measured Falk deficit belongs to the REAR/center
    # member relative to the dominant front — and the MVP designs the
    # dominant blade, so it does NOT carry that knockdown (front-in-set vs
    # isolated is unmeasured; treated as 1.0 and documented). The deficit
    # curve stays available (interference_factor) for the future set-level
    # optimizer that designs the rear member too.
    #
    # DRIVE stays fleet-ranked (an intensive L/D), so the washout multiplies its
    # raw value before ranking. HOLD is EXTENSIVE (side force in N): ranking it
    # against the adult fleet is what put the light rider's target out of reach,
    # so it becomes requirement-relative (spider.hold_score) against F_req — the
    # same threshold the capacity gate uses. Washout still knocks the effective
    # f_max down (a floppy blade makes less side force).
    # Rear/center member: the Falk downwash derates the side force it can hold
    # (at the working angle). The dominant/side blade stays at env 1.0. DRIVE
    # (an intensive L/D) is left un-derated for now — the in-set L/D change is
    # second-order and unmeasured; documented, revisited with the set solve.
    env_work = interference_factor(rider.config, alpha_work) if rear_member else 1.0
    raw["drive"] *= washout
    f_max_eff = raw["hold"] * washout * env_work

    predicted = _normalize(raw, _fleet_raw(round(speed, 2),
                                           round(rider.weight_kg, 2),
                                           round(sheet.force_peak_n, 2),
                                           rider.hydro_model))
    # Scored against the PEAK TURN demand, not the sustained requirement (see
    # spider.raw_scores). `req` still drives the capacity GATE above — that is
    # a different question: "can it cruise at all" vs "can it hold a turn".
    predicted["hold"] = spider.hold_score(f_max_eff, sheet.force_peak_n)
    targets = rider.resolved_targets(rear_member=rear_member)
    distance = 0.0
    for axis in spider.AXES:
        tgt = targets[axis]
        weight = 1.0 + abs(tgt - 0.5)  # axes pushed to extremes matter more
        distance += weight * (predicted[axis] / 100.0 - tgt) ** 2

    # The goods in physical units (always reported; they drive the objective
    # only under frontier scoring). The peak margin is the hold reserve read in
    # degrees: reported and gated, not scored a second time.
    work_force_n = cl_work * q * area * 1e-6
    goods = {
        "trim_drag_n": 1.0 / raw["speed"],
        "work_drag_n": work_force_n / max(raw["drive"], 1e-9),
        "hold": f_max_eff / sheet.force_peak_n,
    }
    tastes = {"yaw_stiffness_nm_rad": 1.0 / raw["pivot"],
              "roll_damping_nm_s": raw["stability"]}
    set_margins: dict[str, float] = {}
    f_turn_all = turn_force_n(rider.weight_kg, rider.bank)
    turn_share = sheet.force_peak_n / max(f_turn_all, 1e-9)   # the one-blade share
    taste_range: dict[str, tuple[float, float]] = {}
    if rider.hydro_model in spider.SET_MODELS:
        # The three goods read on the placed set, every fin in the others' wash
        # (sethydro): the shares are results, the fin on the outside of the turn
        # is counted, and a centre is scored by what it does for the set. The
        # gates above stay the blade's own (its assumed share sizes the
        # structure); the Falk derate of a rear member is not applied here, the
        # lattice has the wash.
        table = spider.SECTION_TABLE[rider.hydro_model]
        sp = set_with(fin, rider, rear_member)
        f_turn = turn_force_n(rider.weight_kg, rider.bank)
        f_work_set = spider.work_force_n(rider.weight_kg) / SET_WORK_SHARE
        # one reading of the fin on the outside of the turn, or both with every good
        # at the worse one (`sethydro.readings`); the margins of the knee and of the
        # turn are then those of the reading with the larger drag at the turn's force,
        # and the working point is that of the reading on which the set answers less
        # directly (more slip for the working force). Until 2026-12-17 the working
        # point came with the turn's reading, so one set's response read 37.8 or 42.0
        # N per degree as its two turn drags differed by 0.01 N either way: where the
        # outside fin of a cambered set passes its lower mark before the working force
        # the two readings are 8 to 10 % apart there.
        read = {}
        for rule in sethydro.readings(rider.outside_fin_rule):
            with sethydro.outside_fin_rule(rule):
                read[rule] = _set_goods(sp, speed, table, f_turn, f_work_set, washout)
        goods = {k: (min if k == "hold" else max)(r[0][k] for r in read.values())
                 for k in next(iter(read.values()))[0]}
        governing = max(read, key=lambda r: read[r][0]["turn_drag_n"])
        _, s_knee, _, s_turn, _ = read[governing]
        answers = {rule: r[2].total_force_n / max(r[2].leeway_deg, 1e-6)
                   for rule, r in read.items()}
        s_work = read[min(answers, key=answers.get)][2]
        # the designed blade's part of the turn's force: the more loaded of its two
        # hands (a side fin is built as a pair; on a cambered set the fin on the
        # outside of the turn can carry the most)
        at_turn = s_turn.share()
        turn_share = max(abs(at_turn[n]) for n in _both_hands(designed_slot(rider.config,
                                                                           rear_member)))
        residual = max(r[4] for r in read.values())
        if residual > SET_SOLVE_RESIDUAL_MAX:
            penalties["set_solve"] = residual
            penalty_sum = float(sum(penalties.values()))
            feasible = False
        slot = designed_slot(rider.config, rear_member)
        outside = sum(v for n, v in s_work.drag_n.items() if n.endswith("left"))
        tastes["response_n_per_deg"] = s_work.total_force_n / max(s_work.leeway_deg, 1e-6)
        taste_range["response_n_per_deg"] = (min(answers.values()), max(answers.values()))
        tastes["set_roll_damping_nm_s"] = roll_set_report(sp, speed).roll_damping_nm_s
        set_margins = {
            "response_n_per_deg": tastes["response_n_per_deg"],
            "set_roll_damping_nm_s": tastes["set_roll_damping_nm_s"],
            "set_knee_leeway_deg": s_knee.leeway_deg,
            "set_first_is_designed": float(s_knee.first == slot),
            "set_own_knee_leeway_deg": s_knee.by_fin_deg[slot],
            "set_share_at_knee": s_knee.share[slot],
            "set_share_at_work": s_work.share()[slot],
            "set_leeway_work_deg": s_work.leeway_deg,
            "set_leeway_turn_deg": s_turn.leeway_deg,
            "turn_drag_n": goods["turn_drag_n"],
            "set_drag_outside_n": outside,
            "set_solve_residual": residual,
            "set_turn_force_n": f_turn,
        }
        if len(read) > 1:
            set_margins.update({f"turn_drag_{rule}_n": r[0]["turn_drag_n"]
                                for rule, r in read.items()})
            set_margins.update({f"response_{rule}_n_per_deg": v
                                for rule, v in answers.items()})
    # The tab in the rider's own hardest turn (`RiderSpec.tab_turn_sf_min`): the whole
    # of the turn's force at the designed blade's share, at the flex model's load arm,
    # against the print's wet as-printed strength with no factor in it. The stress is
    # linear in the load, so the load at which the tab lets go is the turn's times the
    # factor.
    tab_turn_load = turn_share * f_turn_all
    scale = tab_turn_load / max(flex.root_shear_roll_n, 1e-9)
    turn_stress = tab_neck_stress_mpa(fin, flex.root_moment_roll_nm * scale, tab_turn_load)
    tab_turn_sf = (math.inf if turn_stress is None
                   else sheet.allow_mpa * STRUCTURAL_SF / max(turn_stress, 1e-12))
    if rider.tab_turn_sf_min is not None and tab_turn_sf < rider.tab_turn_sf_min:
        penalties["tab_turn_sf"] = ((rider.tab_turn_sf_min - tab_turn_sf)
                                    / rider.tab_turn_sf_min)
        penalty_sum = float(sum(penalties.values()))
        feasible = False
    # The blade under the same load (`RiderSpec.blade_turn_sf_min`): the worst bending
    # stress as the peak-load gate reads it, the root-plane estimate and the station
    # sweep, both linear in the load.
    blade_turn_stress = max(base_bending_stress_mpa(fin, tab_turn_load),
                            flex.stress_max_roll_mpa * scale)
    blade_turn_sf = sheet.allow_mpa * STRUCTURAL_SF / max(blade_turn_stress, 1e-12)
    if rider.blade_turn_sf_min is not None and blade_turn_sf < rider.blade_turn_sf_min:
        penalties["blade_turn_sf"] = ((rider.blade_turn_sf_min - blade_turn_sf)
                                      / rider.blade_turn_sf_min)
        penalty_sum = float(sum(penalties.values()))
        feasible = False
    shortfalls: dict[str, float] = {}
    if rider.scoring == "frontier":
        distance, shortfalls = frontier_achievement(goods, tastes, rider, rear_member,
                                                    taste_range)

    hold_min = rider.resolved_hold_min()
    if hold_min is not None and goods["hold"] < hold_min:
        penalties["hold_min"] = (hold_min - goods["hold"]) / hold_min
        penalty_sum = float(sum(penalties.values()))
        feasible = False

    objective = distance + PENALTY_WEIGHT * penalty_sum
    margins = {
        "trim_drag_n": goods["trim_drag_n"],
        "work_drag_n": goods["work_drag_n"],
        "hold_ratio": goods["hold"],
        "yaw_stiffness_nm_rad": tastes["yaw_stiffness_nm_rad"],
        **{f"shortfall_{k}": v for k, v in shortfalls.items()},
        **set_margins,
        "stress_sf": stress_sf,
        "stress_sf_roll": stress_sf_roll,
        "stress_sf_worst": worst_stress_sf,     # what `stress_sf_min` gates
        "blade_turn_sf": blade_turn_sf,
        "blade_break_load_n": tab_turn_load * blade_turn_sf,
        "tab_sf": tab_sf,
        "tab_turn_sf": tab_turn_sf,
        "tab_turn_load_n": tab_turn_load,
        "tab_break_load_n": tab_turn_load * tab_turn_sf,
        "tab_overhang_mm": float("nan") if tab_overhang is None else tab_overhang,
        "f_wet_hz": flex.f_wet_hz,
        "divergence_ms": flex.divergence_speed_ms,
        "area_mm2": area,
        "area_min_mm2": sheet.area_min_mm2,
        "area_max_mm2": sheet.area_max_mm2,
        "capacity_n": f_capacity,
        "capacity_req_n": req,
        "base_max_mm": sheet.base_max_mm,
        "alpha_work_deg": alpha_work,
        "alpha_peak_deg": alpha_peak,
        "margin_peak_deg": margin_peak,
        "washout_pct": 100.0 * flex.lift_knockdown,
        "env_factor": env_work,  # rear member: Falk downwash; dominant blade 1.0
        "tip_deflection_mm": flex.tip_deflection_mm,
        # Roll dynamics (report-only margins — the scoring |L_p| rides the
        # stability axis via spider.raw_scores): blade damping |L_p| and added
        # inertia, the fin-only roll time constant, the rail-to-rail agility
        # proxy (1/|L_p|, higher = looser), and the set-level damping.
        "roll_damping_nm_s": roll.roll_damping_nm_s,
        "roll_inertia_kgm2": roll.added_inertia_kgm2,
        "roll_tau_ms": roll.tau_ms,
        "roll_agility": roll.agility_proxy,
        "roll_set_damping_nm_s": roll_set.roll_damping_nm_s,
    }
    issues = check_anchor(fin, sheet, span_worst)   # SAME number as the soft gate
    if section_issue is not None:
        issues.append(section_issue)
    if "set_solve" in penalties:
        issues.append(f"a set solve the goods are read from ended {penalties['set_solve']:.2f} "
                      f"from its sections' lift (bound {SET_SOLVE_RESIDUAL_MAX:g}): no reading")
    if margin_gate is not None and margin_peak < margin_gate:
        issues.append(f"peak-turn margin {margin_peak:.1f} deg < required "
                      f"{margin_gate:.1f} deg")
    if hold_min is not None and goods["hold"] < hold_min:
        issues.append(f"hold {goods['hold']:.2f} of the peak turn force is below the "
                      f"floor {hold_min:.2f}")
    if margin_peak < 0.0 and not knee_model:
        # Informational, not a gate (the hold axis already prices it): the
        # peak turn demands more angle than the section has before its break.
        issues.append(f"peak turn ({sheet.force_peak_n:.0f} N) needs {alpha_peak:.1f} deg, "
                      f"{-margin_peak:.1f} deg past the {a_break:.0f} deg break — the fin "
                      "cannot deliver the turn force at any angle (will slide)")
    if rider.stress_sf_min is not None and stress_sf < rider.stress_sf_min:
        issues.append(f"flex bending SF {stress_sf:.2f} < {rider.stress_sf_min:.2f} "
                      "at the peak load")
    if rider.stress_sf_min is not None and stress_sf_roll < rider.stress_sf_min:
        issues.append(f"roll-augmented bending SF {stress_sf_roll:.2f} < "
                      f"{rider.stress_sf_min:.2f} "
                      f"(p_design {design_roll_rate_rad_s(rider.bank):.1f} rad/s)")
    if "tab_fit" in penalties:
        issues.append(f"the tab stands {tab_overhang:.2f} mm out of the base section past "
                      "what the loft allows: the fin cannot be built (thicken the base)")
    if rider.tab_sf_min is not None and tab_sf < rider.tab_sf_min:
        issues.append(f"tab SF {tab_sf:.2f} < {rider.tab_sf_min:.2f} at the "
                      f"combined load ({fin.tabs.system.value})")
    if "tab_turn_sf" in penalties:
        issues.append(f"the tab holds {tab_turn_sf:.2f} times the load of the rider's own "
                      f"hardest turn ({tab_turn_load:.0f} N on this fin), under "
                      f"{rider.tab_turn_sf_min:.2f} ({fin.tabs.system.value})")
    if "blade_turn_sf" in penalties:
        issues.append(f"the blade holds {blade_turn_sf:.2f} times the load of the rider's "
                      f"own hardest turn ({tab_turn_load:.0f} N on this fin), under "
                      f"{rider.blade_turn_sf_min:.2f}")
    if flex.f_wet_hz < F_WET_MIN_HZ:
        issues.append(f"wet fundamental {flex.f_wet_hz:.1f} Hz < {F_WET_MIN_HZ:.0f} Hz")
    if flex.divergence_speed_ms < div_req:
        issues.append(f"divergence speed {flex.divergence_speed_ms:.1f} m/s below "
                      f"{div_req:.1f} m/s margin")
    # MODEL-VALIDITY NOTE, not a gate. The FoilParams ceiling was raised 0.15 ->
    # 0.22 because the search was pinned to the old one; the physics that
    # justified 0.15 did NOT move with it. Two models thin out first:
    #   * flex.py's strip torsion constant J = (1/3)int t^3 dx is a SOLID THIN
    #     section formula (docs/PHYSICS.md 5b), so twist, washout and divergence
    #     speed are increasingly optimistic past t/c 0.15;
    #   * hydro.SECTION_SLOPE is the thin-airfoil 2*pi, and real lift slope
    #     falls while cd0 rises well before that.
    # Reported rather than penalized on purpose: a thick blade may be the right
    # answer and tier-1 (CFD + FEM) is what adjudicates it. Silently allowing it
    # is what would be wrong — the previous ceiling at least made the wall
    # visible by being hit.
    shift = camber_break_shift_deg(fin)
    if shift > 0.0:
        issues.append(
            f"camber beyond the validated range (zero-lift angle {shift:.1f} deg past "
            f"that of a flat inside face of t/c {CAMBER_CREDIT_TC:.2f}): break angle "
            f"lowered {shift:.1f} deg, so the extra camber earns no max lift or "
            "margin — section polars adjudicate")
    if fin.foil.thickness_ratio > _THIN_SECTION_TC_MAX:
        issues.append(
            f"t/c {fin.foil.thickness_ratio:.3f} above the thin-section validity "
            f"limit {_THIN_SECTION_TC_MAX:.2f}: strip torsion overestimates J "
            "(divergence speed optimistic, washout conservative — see flex.py) "
            "and the thin-airfoil lift slope is optimistic — tier-1 adjudicates")
    return EvalResult(
        objective=objective,
        distance=distance,
        penalty=penalty_sum,
        feasible=feasible,
        spider_predicted=predicted,
        spider_target={a: 100.0 * targets[a] for a in spider.AXES},
        flex=flex,
        margins=margins,
        penalties=penalties,
        issues=issues,
    )


# --- design-vector decode ----------------------------------------------------
# Level-1 sliders, in the params-validation order/bounds. The search works in a
# normalized [0,1]^n box; decode maps each gene back to its physical range.
_SLIDER_BOUNDS: tuple[tuple[str, float, float], ...] = (
    ("depth", 40.0, 300.0),
    ("base", 40.0, 250.0),
    ("sweep", 0.0, 60.0),
    ("tip_width_ratio", 0.05, 0.6),
    ("le_fullness", 0.0, 1.0),
    ("te_shape", -1.0, 1.0),
    # 0.22, matching the raised params bound. The centre blade sat on the old
    # 0.15 edge in 28/28 archived seeds; a box edge produces no penalty and no
    # margin entry, so it truncated the design space silently.
    ("thickness_ratio", 0.04, 0.22),
    ("thickness_tip_factor", 0.5, 1.2),
)
_N_SLIDERS = len(_SLIDER_BOUNDS)
# Level-2 offsets: 6 le + 6 te, each ±_OFFSET_FRAC·base. Kept just inside the
# params bound (0.3·base) so a decoded vector is always in range for the offset
# check; a level-2 shape that crosses the planform still fails in planform() and
# is caught as a ValueError→penalty.
_OFFSET_FRAC = 0.29
_N_OFFSETS = 12
# Groove genes (relaxed-continuous, rounded): count, depth_ratio, span_start.
# length/pitch/width/surface are fixed to a sensible printable band so the band
# fits inside the depth for typical fins (edge cases fail → penalty).
_GROOVE_BOUNDS: tuple[tuple[str, float, float], ...] = (
    ("count", 0.0, 6.49),
    ("depth_ratio", 0.10, 0.50),
    ("span_start", 0.18, 0.55),
)
_N_GROOVES = len(_GROOVE_BOUNDS)
# Camber gene of a CAMBERED side blade (RiderSpec.side_foil = "cambered"): NACA
# camber ratio at 40 % chord, 0 = the symmetric section, 0.05 = the FoilParams
# ceiling. A flat-inside foil's camber is t/2 by construction and cannot be
# chosen; this family makes the inside-face shape a design parameter
# (bench/foil-family: 6.4 vs 13.4 N per fin going straight, against drive and
# hold under load). The gene is APPENDED after every other gene, so vectors of
# searches that do not use it keep their layout. Start: 3 %, whose zero-lift
# angle sits near the 3.5 deg production toe.
_CAMBER_BOUNDS = (0.0, 0.05)
_CAMBER_POSITION = 0.4
_CAMBER_X0 = 0.6
SIDE_FOILS = ("flat_inside", "cambered")


def _clip01(v: float) -> float:
    return float(min(1.0, max(0.0, v)))


def _decode(x: np.ndarray, config: FinConfig, *, use_offsets: bool,
            use_grooves: bool, family: FoilFamily | None = None,
            tabs: TabSystem = TabSystem.NONE, camber: bool = False) -> FinParams:
    """Normalized vector → FinParams. Raises ValueError for combinations the
    params/planform checks reject (the search treats that as a penalty).

    `family` overrides the config's default foil family — used to decode the
    SYMMETRIC center of a set while `config` still selects its corridor/anchor.
    `camber` reads one more gene AFTER all others and builds a CAMBERED section
    with that camber ratio: True over the library's range (_CAMBER_BOUNDS), a
    (low, high) pair over that one (`camber_range`)."""
    vals = {name: lo + _clip01(x[i]) * (hi - lo)
            for i, (name, lo, hi) in enumerate(_SLIDER_BOUNDS)}
    base = vals["base"]

    idx = _N_SLIDERS
    if use_offsets:
        le_dx = tuple((2.0 * _clip01(x[idx + j]) - 1.0) * _OFFSET_FRAC * base
                      for j in range(6))
        te_dx = tuple((2.0 * _clip01(x[idx + 6 + j]) - 1.0) * _OFFSET_FRAC * base
                      for j in range(6))
        idx += _N_OFFSETS
    else:
        le_dx = te_dx = (0.0,) * 6

    grooves = GrooveParams()
    if use_grooves:
        g = {name: lo + _clip01(x[idx + i]) * (hi - lo)
             for i, (name, lo, hi) in enumerate(_GROOVE_BOUNDS)}
        count = int(round(g["count"]))
        if count > 0:
            grooves = GrooveParams(count=count, length=55.0, pitch=6.0, width=3.0,
                                   depth_ratio=g["depth_ratio"],
                                   span_start=g["span_start"],
                                   surface=GrooveSurface.OUTER)

    outline = OutlineParams(depth=vals["depth"], base=base, sweep=vals["sweep"],
                            tip_width_ratio=vals["tip_width_ratio"],
                            le_fullness=vals["le_fullness"], te_shape=vals["te_shape"],
                            le_dx=le_dx, te_dx=te_dx)
    # Force the planform check now (edge crossing from level-2 offsets) so the
    # caller's ValueError→penalty contract catches it before any scoring.
    planform(outline)
    if camber:
        lo, hi = _CAMBER_BOUNDS if camber is True else camber
        foil = FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=vals["thickness_ratio"],
                          camber_ratio=lo + _clip01(x[idx + (_N_GROOVES if use_grooves else 0)])
                          * (hi - lo), camber_position=_CAMBER_POSITION)
    else:
        foil = FoilParams(family=family or family_for_config(config),
                          thickness_ratio=vals["thickness_ratio"])
    return FinParams(outline=outline, foil=foil,
                     thickness_tip_factor=vals["thickness_tip_factor"], grooves=grooves,
                     tabs=TabParams(system=tabs))


def _x0_sliders(config: FinConfig) -> list[float]:
    """Stage-A start: the template default fin, back-projected to [0,1] genes."""
    template = FinParams(foil=FoilParams(family=family_for_config(config)))
    src = {
        "depth": template.outline.depth,
        "base": template.outline.base,
        "sweep": template.outline.sweep,
        "tip_width_ratio": template.outline.tip_width_ratio,
        "le_fullness": template.outline.le_fullness,
        "te_shape": template.outline.te_shape,
        "thickness_ratio": template.foil.thickness_ratio,
        "thickness_tip_factor": template.thickness_tip_factor,
    }
    return [(src[name] - lo) / (hi - lo) for name, lo, hi in _SLIDER_BOUNDS]


def searches_camber(rider: RiderSpec, family: FoilFamily | None = None) -> bool:
    """Whether the blade being designed carries the camber gene: the dominant
    side blade of a set whose rider asked for a cambered side foil. Never the
    symmetric centre, never a single fin."""
    return (family is None and rider.side_foil == "cambered"
            and rider.config is not FinConfig.SINGLE)


def _fin_to_sliders(fin: FinParams) -> list[float]:
    """Back-project any fin's level-1 params to the [0,1] gene box (clamped) —
    a warm start for the center search from the rider-sized side blade."""
    src = {
        "depth": fin.outline.depth, "base": fin.outline.base,
        "sweep": fin.outline.sweep, "tip_width_ratio": fin.outline.tip_width_ratio,
        "le_fullness": fin.outline.le_fullness, "te_shape": fin.outline.te_shape,
        "thickness_ratio": fin.foil.thickness_ratio,
        "thickness_tip_factor": fin.thickness_tip_factor,
    }
    return [_clip01((src[name] - lo) / (hi - lo)) for name, lo, hi in _SLIDER_BOUNDS]


def camber_range(rider: RiderSpec, family: FoilFamily | None = None,
                 ) -> tuple[float, float] | bool:
    """False where the blade being designed carries no camber gene (`searches_camber`),
    else the gene's range: the library's, from the rider's `camber_min` up where given."""
    if not searches_camber(rider, family):
        return False
    lo, hi = _CAMBER_BOUNDS
    return (lo if rider.camber_min is None else max(lo, rider.camber_min), hi)


def start_from(fin: FinParams, rider: RiderSpec | None = None) -> list[float]:
    """`fin` as a start for `optimize(x0=...)`: its level-1 sliders and, last, its
    camber as the camber gene (read where the search has camber open), on the range
    that `rider`'s search gives the gene (the library's without one)."""
    rng = camber_range(rider) if rider is not None else True
    lo, hi = _CAMBER_BOUNDS if rng in (True, False) else rng
    return [*_fin_to_sliders(fin), _clip01((fin.foil.camber_ratio - lo) / (hi - lo))]


def groove_trigger(rider: RiderSpec) -> bool:
    """Stage B unlocks grooves only when the rider profile weights flex: a high
    forgiveness or release target. Grooves add tip flex and +11% L/D at high
    incidence [Els22] — a forgiveness/looseness feature, not a driver's."""
    t = rider.resolved_targets()
    return t["forgiveness"] >= 0.6 or t["release"] >= 0.6


# --- the search --------------------------------------------------------------


@dataclass
class OptimizationResult:
    """The optimizer's output: the winning blade, its full evaluation, the
    convergence history (best-so-far per generation across both stages) and the
    stage-A/B boundary index into that history."""

    fin: FinParams
    result: EvalResult
    rider: RiderSpec
    history: list[float]
    stage_boundary: int
    n_evals: int
    seed: int
    grooves_enabled: bool
    # Co-designed set members (center-design configs only; None otherwise). `fin`
    # stays the dominant/side blade; `center` is the symmetric rear member and
    # `fin_set` the assembled set ready for placement/export.
    center: FinParams | None = None
    center_result: EvalResult | None = None
    fin_set: FinSetParams | None = None
    # A quad searched on the set (spider.SET_MODELS): the rear pair's own blade,
    # searched in the set the front fins make. `fin` is the front blade.
    rear: FinParams | None = None
    rear_result: EvalResult | None = None


_SIGMA_A = 0.25  # broad in the normalized box: level-1 sliders explore widely
_SIGMA_B = 0.08  # tight: refine near the stage-A optimum, gently open offsets


def _scored_candidate(payload: tuple) -> tuple[float, bool]:
    """Decode + score ONE candidate: (objective, inside every gate). Module-level
    (hence picklable) so a whole CMA generation can be farmed out to a process pool
    — every candidate in a generation is independent, which is the only parallelism
    this search needs."""
    x, rider, use_offsets, use_grooves, family, rear_member = payload
    try:
        fin = _decode(np.asarray(x), rider.config, use_offsets=use_offsets,
                      use_grooves=use_grooves, family=family, tabs=rider.tabs,
                      camber=camber_range(rider, family))
        res = evaluate(fin, rider, rear_member=rear_member)
        return res.objective, res.feasible
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        # Production contract: rejection paths live beyond _decode too
        # (chord_schedule's needle-tip/waist guards fire inside flex_report
        # for outlines planform() accepts). A degenerate candidate that breaks
        # the arithmetic of a solve (a set making no force, a singular lattice)
        # is one bad candidate, not a reason to lose the search.
        return DECODE_PENALTY, False


def _score_candidate(payload: tuple) -> float:
    """`_scored_candidate`'s objective alone."""
    return _scored_candidate(payload)[0]


def resolve_workers(workers: int | None, popsize: int) -> int:
    """How many processes to score a generation with. More than `popsize` is
    useless (that is all the work there is), and one core is left for the rest
    of the machine. FINGEN_WORKERS overrides; 1 forces the serial path."""
    if workers is None:
        env = os.environ.get("FINGEN_WORKERS")
        workers = int(env) if env else (os.cpu_count() or 1) - 1
    return max(1, min(int(workers), popsize))


def _probe() -> int:
    """Trivial task proving a start method actually round-trips."""
    return 1


@functools.lru_cache(maxsize=1)
def _mp_context():
    """The multiprocessing context to score generations with, probed once.

    Prefer `forkserver`: numpy/OpenBLAS keep worker threads, and forking a
    multi-threaded parent can deadlock the child (CPython warns about exactly
    this). But forkserver re-imports `__main__` in the child, which fails when
    the entry point is not importable (a REPL, `python -`, a heredoc). So probe
    it with one cheap round-trip and fall back to plain `fork`, then to serial.
    """
    import multiprocessing as mp
    from concurrent.futures import ProcessPoolExecutor

    for method in ("forkserver", "fork"):
        try:
            ctx = mp.get_context(method)
        except ValueError:  # pragma: no cover - method missing on this platform
            continue
        try:
            with ProcessPoolExecutor(max_workers=1, mp_context=ctx) as ex:
                if ex.submit(_probe).result(timeout=60) == 1:
                    return ctx
        except Exception:  # noqa: BLE001 — any breakage means "try the next one"
            continue
    return None


@contextlib.contextmanager
def _generation_mapper(n_workers: int):
    """Yield a `map(fn, items) -> list` for one CMA stage. Order is preserved
    (Executor.map does), so the values handed to `es.tell` are identical to the
    serial path and the search stays deterministic under seed."""
    if n_workers <= 1:
        yield lambda fn, items: [fn(i) for i in items]
        return
    from concurrent.futures import ProcessPoolExecutor

    ctx = _mp_context()
    if ctx is None:  # no usable start method — correctness over speed
        yield lambda fn, items: [fn(i) for i in items]
        return
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
        yield lambda fn, items: list(ex.map(fn, items))


@dataclass(frozen=True)
class OptimizeProgress:
    """One generation's snapshot, handed to optimize(progress=...).

    Built for LIVE FEEDBACK on a slow search: a web worker forwards these to a
    job queue so a browser can watch the fin converge. `best_fin` is the decoded
    current best (None while every candidate still rejects) — cheap to build (no
    loft, no evaluate), so the callback fires every generation and the CONSUMER
    decides how much to compute from it (spider scores, outlines) and how often.
    evals_done/evals_budget span the WHOLE optimize() call, all stages, so
    evals_done/evals_budget is a honest progress fraction; `stage` names what is
    being searched right now ("outline", "refine", "center").
    """

    stage: str
    evals_done: int
    evals_budget: int
    best_objective: float
    best_fin: FinParams | None


def _run_cma(rider: RiderSpec, x0: list[float], sigma0: float, *, use_offsets: bool,
             use_grooves: bool, budget: int, seed: int,
             family: FoilFamily | None = None, rear_member: bool = False,
             workers: int | None = None,
             progress: Callable[[int, float, np.ndarray], None] | None = None,
             joint_first: int | None = None, feasible_first: bool = False,
             ) -> tuple[np.ndarray, float, list[float], int]:
    """One CMA-ES stage in the [0,1]^n box. Returns (best_x, best_f, best-so-far
    history per generation, evals spent).

    `feasible_first`: return the best candidate inside every gate where the search
    scored one, and the best score only where it scored none. A gate is a slope in
    the score (`PENALTY_WEIGHT`), so a search that ends on a gate ends a hair outside
    it as readily as inside: a rider on the corner of two gates was handed "no
    feasible fin" for a hold four parts in a million under its floor (bench/configs
    forecast.txt, 2026-12-05). For the stage a design is returned from; a stage whose
    result the next one starts at keeps the best score, as the recipe was measured.

    `family`/`rear_member` select what is being designed: the default is the
    dominant blade; the center search passes SYMMETRIC + rear_member=True. They
    are plain values rather than a closure so the work is picklable and a
    generation can be scored in parallel (see `_score_candidate`). `joint_first`:
    the vector holds two blades of a set, the first that many genes long
    (`optimize_joint`, `_score_joint`)."""
    import cma

    es = cma.CMAEvolutionStrategy(list(x0), sigma0, {
        "bounds": [0.0, 1.0],
        "seed": seed + 1,  # cma treats 0/None as time-randomized
        "maxfevals": budget,
        "verbose": -9,
    })
    best_x = np.asarray(x0, dtype=float)
    best_f = float("inf")
    inside_x: np.ndarray | None = None
    inside_f = float("inf")
    history: list[float] = []
    n_evals = 0
    with _generation_mapper(resolve_workers(workers, es.popsize)) as run_generation:
        while not es.stop() and n_evals < budget:
            xs = es.ask()
            if joint_first is None:
                scored = run_generation(_scored_candidate,
                                        [(x, rider, use_offsets, use_grooves, family,
                                          rear_member) for x in xs])
            else:
                scored = run_generation(_scored_joint,
                                        [(x, rider, joint_first) for x in xs])
            fs = [f for f, _ in scored]
            es.tell(xs, fs)
            n_evals += len(xs)
            i = int(np.argmin(fs))
            if fs[i] < best_f:
                best_f = float(fs[i])
                best_x = np.asarray(xs[i], dtype=float)
            if feasible_first:
                for x, (f, inside) in zip(xs, scored, strict=True):
                    if inside and f < inside_f:
                        inside_f, inside_x = float(f), np.asarray(x, dtype=float)
            history.append(best_f)
            if progress is not None:
                # A broken observer must never kill a half-spent search.
                with contextlib.suppress(Exception):
                    if inside_x is not None:
                        progress(n_evals, inside_f, inside_x)
                    else:
                        progress(n_evals, best_f, best_x)
    if inside_x is not None:
        return inside_x, inside_f, history, n_evals
    return best_x, best_f, history, n_evals


def optimize(rider: RiderSpec, budget_evals: int = 4000, seed: int = 0,
             x0: list[float] | None = None,
             workers: int | None = None,
             progress: Callable[[OptimizeProgress], None] | None = None,
             sigma: float | None = None,
             ) -> OptimizationResult:
    """Search the design space for the fin closest to the rider's targets.

    Stage A optimizes the eight level-1 sliders (CMA-ES, broad sigma). Stage B
    unlocks the twelve level-2 le_dx/te_dx Bézier offsets from the stage-A
    optimum with a tight sigma (`RiderSpec.resolved_edge_offsets`: not under
    frontier scoring unless asked), plus grooves when `groove_trigger` fires;
    with neither to open, stage A has the whole budget. Decode is
    ValueError→penalty; deterministic under `seed`.

    `x0` overrides the stage-A start: a level-1 slider vector in the normalized
    [0,1]^8 box (default None → the template default via `_x0_sliders`, i.e. the
    original behavior). Only stage A's mean moves; stage B still unlocks from
    stage A's optimum. This lets a multistart study spread starts across the
    grid without touching the search internals. A ninth value is the start of the
    camber gene where the search has camber open (`start_from` writes a fin so);
    without it camber starts at `_CAMBER_X0` wherever the planform starts.

    On a set model with a `set_context`, the centre (a quad: the rear pair) of that
    set is where the second search starts, and it is kept when no blade found serves
    the set better: a search that goes round on its own result never ends below it
    for the second fin's sake.

    `sigma` is the width the level-1 searches start with, as a share of the box
    (default `_SIGMA_A`, a quarter: a search of the whole box). A search started at
    a good fin with that width leaves a narrow basin more often than it stays
    (bench/configs: seven of eight seeds from the twin's best fin); refining near a
    start wants a width of its own, about a third of that.
    """
    sigma_a = _SIGMA_A if sigma is None else float(sigma)
    camber_x0 = _CAMBER_X0
    if x0 is None:
        x0_a = _x0_sliders(rider.config)
    elif len(x0) not in (_N_SLIDERS, _N_SLIDERS + 1):
        raise ValueError(f"x0 must hold {_N_SLIDERS} level-1 sliders (and, last, the "
                         f"camber gene if any), got {len(x0)}")
    else:
        x0_a = [float(v) for v in x0[:_N_SLIDERS]]
        if len(x0) > _N_SLIDERS:
            camber_x0 = _clip01(float(x0[_N_SLIDERS]))

    # Center-design configs carve the center's search OUT of budget_evals (a
    # third of it) rather than spending extra on top, so `budget_evals` stays
    # the honest total cost and n_evals never exceeds it.
    designs_center = rider.config in _CENTER_DESIGN_CONFIGS
    # On the set a quad's rear pair is a blade of its own, searched after the
    # front fins in the set they make (the same third of the budget).
    designs_rear = (rider.config is FinConfig.QUAD
                    and rider.hydro_model in spider.SET_MODELS)
    budget_c = max(int(budget_evals / 3.0), 1) if (designs_center or designs_rear) else 0
    budget_side = max(budget_evals - budget_c, 1)
    use_grooves = groove_trigger(rider)
    use_offsets = rider.resolved_edge_offsets()
    # the second stage has something to open, or stage A keeps the whole budget
    budget_a = max(int(budget_side * 0.6), 1) if (use_offsets or use_grooves) else budget_side
    budget_b = max(budget_side - budget_a, 0)

    def _stage_cb(stage: str, evals_before: int, **decode_kw):
        """Adapt _run_cma's (n_evals, best_f, best_x) to OptimizeProgress with
        WHOLE-CALL eval counts, decoding the current best (None while every
        candidate still rejects — early generations of a hard corridor)."""
        if progress is None:
            return None

        def cb(n_stage: int, best_f: float, best_x) -> None:
            fin = None
            with contextlib.suppress(ValueError):
                fin = _decode(best_x, rider.config, tabs=rider.tabs,
                              camber=camber_range(rider, decode_kw.get("family")),
                              **decode_kw)
            progress(OptimizeProgress(
                stage=stage, evals_done=evals_before + n_stage,
                evals_budget=budget_evals, best_objective=best_f, best_fin=fin))
        return cb

    side_camber = searches_camber(rider)
    if side_camber:
        x0_a = [*x0_a, camber_x0]           # the camber gene rides last
    xa, fa, hist_a, na = _run_cma(rider, x0_a, sigma_a,
                                  use_offsets=False, use_grooves=False,
                                  budget=budget_a, seed=seed, workers=workers,
                                  progress=_stage_cb("outline", 0,
                                                     use_offsets=False,
                                                     use_grooves=False))
    fin_a = _decode(xa, rider.config, use_offsets=False, use_grooves=False,
                    tabs=rider.tabs, camber=camber_range(rider))

    best_fin = fin_a
    hist_b: list[float] = []
    nb = 0
    if budget_b > 0:
        x0_b = (list(xa[:_N_SLIDERS]) + ([0.5] * _N_OFFSETS if use_offsets else [])
                + ([0.5] * _N_GROOVES if use_grooves else [])
                + ([float(xa[_N_SLIDERS])] if side_camber else []))
        xb, fb, hist_b, nb = _run_cma(rider, x0_b, _SIGMA_B, use_offsets=use_offsets,
                                      use_grooves=use_grooves, budget=budget_b,
                                      seed=seed, workers=workers,
                                      progress=_stage_cb("refine", na,
                                                         use_offsets=use_offsets,
                                                         use_grooves=use_grooves))
        if fb <= fa:
            try:
                best_fin = _decode(xb, rider.config, use_offsets=use_offsets,
                                   use_grooves=use_grooves, tabs=rider.tabs,
                                   camber=camber_range(rider))
            except ValueError:
                best_fin = fin_a

    # Best-so-far across both stages (a monotone convergence curve for the card).
    combined: list[float] = []
    run = float("inf")
    for h in hist_a + hist_b:
        run = min(run, h)
        combined.append(run)

    result = evaluate(best_fin, rider)

    # Co-design the SYMMETRIC center for center-design configs (thruster): its
    # own CMA over the level-1 genes, scored as the aft/rear member (Falk
    # downwash via evaluate(rear_member=True)), warm-started from the rider-sized
    # side blade. The objective is separable — the side score does not depend on
    # the center — so this independent search IS the co-optimum, and it leaves
    # the validated side path untouched (full budget, unchanged winner). The
    # side/center coupling (cant/toe on the side, a real force balance) is the
    # documented next stage.
    center: FinParams | None = None
    center_result: EvalResult | None = None
    fin_set: FinSetParams | None = None
    nc = 0
    # Under a set-level model the centre is searched in the set the side fin just
    # made, and scored by what it does for that set.
    set_model = rider.hydro_model in spider.SET_MODELS
    rider_c = (dataclasses.replace(rider, set_context=set_with(best_fin, rider))
               if set_model else rider)
    # A set handed in (`set_context`) has a centre already: the search starts there
    # and, further down, keeps it when nothing found serves the set better.
    given_center = (rider.set_context.center
                    if set_model and rider.set_context is not None else None)
    if designs_center:
        xc, _fc, _hc, nc = _run_cma(
            rider_c, _fin_to_sliders(given_center or best_fin), sigma_a, use_offsets=False,
            use_grooves=False, budget=budget_c, seed=seed + 7,
            family=FoilFamily.SYMMETRIC, rear_member=True, workers=workers,
            progress=_stage_cb("center", na + nb, use_offsets=False,
                               use_grooves=False,
                               family=FoilFamily.SYMMETRIC))
        # Guarded like the side stage-B decode: the in-search closure swallows
        # ValueError, so a run whose every candidate rejected leaves best_x on a
        # rejecting vector. Re-raising here would abort optimize() and discard
        # the already-computed, valid SIDE result — so fall back to no center.
        try:
            center = _decode(xc, rider.config, use_offsets=False,
                             use_grooves=False, family=FoilFamily.SYMMETRIC,
                             tabs=rider.tabs)
            center_result = evaluate(center, rider_c, rear_member=True)
            fin_set = (set_with(center, rider_c, rear_member=True) if set_model else
                       FinSetParams(config=rider.config, side=best_fin, center=center))
            if set_model:      # the side fin's numbers in the set as it ends up
                found = evaluate(best_fin, dataclasses.replace(rider, set_context=fin_set))
                kept = (evaluate(given_center, rider_c, rear_member=True)
                        if given_center is not None else None)
                # the set with each centre, the centre's own gates counted: a given
                # centre that breaks one (its tab, say) is not kept for a better score
                if kept is not None and (result.objective + _own_penalty(kept)
                                         <= found.objective + _own_penalty(center_result)):
                    center, center_result = given_center, kept   # `result` is with it
                    fin_set = set_with(center, rider_c, rear_member=True)
                else:
                    result = found
        except ValueError:
            center = center_result = fin_set = None

    rear: FinParams | None = None
    rear_result: EvalResult | None = None
    if designs_rear:
        given_rear = rider.set_context.rear if rider.set_context is not None else None
        x0_r = start_from(given_rear or best_fin, rider)
        if not side_camber:
            x0_r = x0_r[:_N_SLIDERS]
        xr, _fr, _hr, nc = _run_cma(
            rider_c, x0_r, sigma_a, use_offsets=False, use_grooves=False,
            budget=budget_c, seed=seed + 7, rear_member=True, workers=workers,
            progress=_stage_cb("rear", na + nb, use_offsets=False, use_grooves=False))
        try:
            rear = _decode(xr, rider.config, use_offsets=False, use_grooves=False,
                           tabs=rider.tabs, camber=camber_range(rider))
            rear_result = evaluate(rear, rider_c, rear_member=True)
            if rear_result.objective < result.objective:
                fin_set = set_with(rear, rider_c, rear_member=True)
                result = evaluate(best_fin, dataclasses.replace(rider, set_context=fin_set))
            else:      # no rear blade found that serves the set better than the front one
                rear = rear_result = None
                fin_set = set_with(best_fin, rider)
        except ValueError:
            rear = rear_result = fin_set = None

    return OptimizationResult(
        fin=best_fin,
        result=result,
        rider=rider,
        history=combined,
        stage_boundary=len(hist_a),
        n_evals=na + nb + nc,
        seed=seed,
        grooves_enabled=use_grooves and best_fin.grooves.count > 0,
        center=center,
        center_result=center_result,
        fin_set=fin_set,
        rear=rear,
        rear_result=rear_result,
    )


# Penalties that belong to the set, not to the blade an evaluation is made for: both
# blades' evaluations carry them, a joint score counts them once.
_SET_PENALTIES = ("set_solve", "hold_min")


def _decode_joint(x: np.ndarray, rider: RiderSpec, n_first: int) -> tuple[FinParams, FinParams]:
    """The two blades of a joint candidate: the side (a quad: front) blade, then the
    symmetric centre (a quad: the rear blade, cambered where the front one is)."""
    quad = rider.config is FinConfig.QUAD
    camber = camber_range(rider)
    first = _decode(x[:n_first], rider.config, use_offsets=False, use_grooves=False,
                    tabs=rider.tabs, camber=camber)
    second = _decode(x[n_first:], rider.config, use_offsets=False, use_grooves=False,
                     family=None if quad else FoilFamily.SYMMETRIC, tabs=rider.tabs,
                     camber=camber if quad else False)
    return first, second


def _own_penalty(second: EvalResult) -> float:
    """What a second blade's own gates add to a set's score: its penalties but for the
    set's (`_SET_PENALTIES`), at the objective's weight."""
    return PENALTY_WEIGHT * sum(v for k, v in second.penalties.items()
                                if k not in _SET_PENALTIES)


def joint_results(first: FinParams, second: FinParams, rider: RiderSpec,
                  ) -> tuple[float, EvalResult, EvalResult, FinSetParams]:
    """Two blades scored as one set: (the joint score, the first blade's result in the
    set, the second's, the set). The joint score is the first blade's objective (the
    set's goods and that blade's gates) and the second blade's own gates; placements
    and the remaining fins are `rider.set_context`'s or the library's."""
    with_second = dataclasses.replace(
        rider, set_context=set_with(second, rider, rear_member=True))
    fin_set = set_with(first, with_second)
    in_set = dataclasses.replace(rider, set_context=fin_set)
    a = evaluate(first, in_set)
    b = evaluate(second, in_set, rear_member=True)
    return a.objective + _own_penalty(b), a, b, fin_set


def _scored_joint(payload: tuple) -> tuple[float, bool]:
    """Decode + score ONE candidate of a joint search (`_scored_candidate`'s twin):
    (the joint score, both blades inside every gate)."""
    x, rider, n_first = payload
    try:
        first, second = _decode_joint(np.asarray(x), rider, n_first)
        score, a, b, _ = joint_results(first, second, rider)
        return score, bool(a.feasible and b.feasible)
    except (ValueError, ArithmeticError, np.linalg.LinAlgError):
        return DECODE_PENALTY, False


def _score_joint(payload: tuple) -> float:
    """`_scored_joint`'s score alone."""
    return _scored_joint(payload)[0]


def optimize_joint(rider: RiderSpec, budget_evals: int = 6000, seed: int = 0,
                   start: tuple[FinParams, FinParams] | None = None,
                   workers: int | None = None,
                   sigma: float | None = None,
                   progress: Callable[[int, float, FinParams], None] | None = None,
                   ) -> OptimizationResult:
    """Search both designed blades of a set at once: a thruster's side and centre fin,
    a quad's front and rear fin. One CMA-ES over both blades' level-1 sliders (and
    camber where the side foil is cambered), every candidate scored as the set it
    makes (`joint_results`).

    `optimize` searches the first blade in a set that still has a template second
    blade, then the second blade for it. Where the score has more than one basin that
    order decides: at this bench's mid turn on the worse of the two outside-fin
    readings no seed of eight found the low side fin, which only pays with the centre
    fin that goes with it (bench/configs/README.md). Here no blade is searched in a
    set it will not be in.

    `start`: (first, second) blades to begin at, in place of the library's templates;
    the start is scored itself and kept where nothing found betters it; a design
    inside every gate goes before one that is not, whatever the scores (`_run_cma`'s
    `feasible_first`). `sigma`: the
    search's starting width as in `optimize`. Set models only (`spider.SET_MODELS`);
    no edge offsets, no grooves. Deterministic under `seed`. `progress` is called once
    a generation with (evaluations done, best score so far, its first blade).

    What it is good for, as measured (bench/configs/forecast.txt, 2026-12-04): refining
    near a set at a narrow width (`sigma` about 0.08), where it bettered its start with
    the tab gate on. At the library's width it is seventeen genes against five or six
    gates and does not find its way back to a good start in 6 000 evaluations (eight of
    eight runs with a taste band ended at their start), and from the library's templates
    it ends in the same basin as `optimize`. It is not a way out of a basin."""
    quad = rider.config is FinConfig.QUAD
    if rider.hydro_model not in spider.SET_MODELS or not (
            quad or rider.config in _CENTER_DESIGN_CONFIGS):
        raise ValueError("a joint search needs a set model and a set with a second "
                         "blade to design (thruster, quad)")
    camber = searches_camber(rider)
    n_first = _N_SLIDERS + (1 if camber else 0)
    n_second = _N_SLIDERS + (1 if camber and quad else 0)
    if start is None:
        base = rider.set_context or FinSetParams(config=rider.config)
        x_first = [*_x0_sliders(rider.config), _CAMBER_X0]
        second0 = base.rear if quad else base.center
        x_second = start_from(second0, rider) if second0 is not None else list(x_first)
    else:
        x_first, x_second = start_from(start[0], rider), start_from(start[1], rider)
    x0 = [*x_first[:n_first], *x_second[:n_second]]
    f0, inside0 = _scored_joint((x0, rider, n_first))

    def seen(n_evals: int, f: float, x: np.ndarray) -> None:
        progress(n_evals + 1, min(f, f0), _decode_joint(np.asarray(x), rider, n_first)[0])

    xb, fb, hist, n = _run_cma(rider, x0, _SIGMA_A if sigma is None else float(sigma),
                               use_offsets=False, use_grooves=False,
                               budget=max(budget_evals - 1, 1), seed=seed, workers=workers,
                               joint_first=n_first, feasible_first=True,
                               progress=None if progress is None else seen)
    # a design inside every gate before one that is not, then the score (`_set_rank`)
    fb, inside_b = _scored_joint((xb, rider, n_first))
    if (not inside0, f0) <= (not inside_b, fb):
        xb = np.asarray(x0, dtype=float)
    first, second = _decode_joint(np.asarray(xb), rider, n_first)
    _, a, b, fin_set = joint_results(first, second, rider)
    return OptimizationResult(
        fin=first, result=a, rider=rider, history=[min(f0, h) for h in hist],
        stage_boundary=len(hist), n_evals=n + 1, seed=seed, grooves_enabled=False,
        center=None if quad else second, center_result=None if quad else b,
        fin_set=fin_set, rear=second if quad else None, rear_result=b if quad else None)


# --- a set found without a file to start from ---------------------------------
# What a job from the quiz needs: the rider and nothing else in, a set out. `optimize`
# called cold ends at one kind of thruster fin on every seed (a tall side fin of 3-5 %
# camber), because its first search has a template centre in the set; the low side fin
# that scores better on the placed set was found only from a start in its own basin
# (bench/configs/README.md, "The thruster to print"). So the recipe carries its starts:
# sets built from the library's own template, the centre at the deep end of the depth
# corridor, the side fin as the template has it and at two depths and two cambers. The
# deep centre is what matters most: with it the template side fin alone ends at the low
# fin on six seeds of eight (two of eight with the template's own centre; forecast.txt,
# 2026-12-05). Each start is searched side then centre from where it starts, at a width
# that does not throw the start away; the best is then refined with both fins at once.
#
# The last start is the largest side fin the board takes (`LARGEST_START`): the deep end
# of the depth corridor, the longest base the board fits, the widest tip the sliders
# allow, the lesser camber. A rider whose turn asks for more fin than the board takes
# (both fins on depth and base) has most of the five other starts end outside their
# gates, and the best of them was refined from a place 0.7 to 0.8 of a felt step behind
# a set already on file; this start ends inside its gates and its refinement reaches
# that set (the 90 kg rider: +4.37 against +5.10 to +5.20; bench/gates/README.md,
# bench/configs/forecast.txt of 2026-12-19 and 12-20). It is the last of the list, so
# the five before it keep their seeds and end where they ended without it.
#
# The two best starts are refined, not the best alone (`REFINE_STARTS`). Which start
# is the best as found is decided by little: over five riders the two at the top lay
# 0.004 to 0.3 of a felt step apart, while a refinement moved its start by nothing
# (three times), 0.01, 0.06, 0.25, 0.39 and 0.95. The search of a start ranks places;
# it does not rank where their refinements end. With the largest start in the list
# and one refinement, the 75 kg rider's job refined that start (best by 0.013, and its
# refinement did not move) in place of the template start, whose refinement gains 0.25
# (forecast.txt, 2026-12-20, run 27). The design is the better of the two refined sets.
COLD_START_DEPTHS_MM = (100.0, 135.0)
COLD_START_CAMBERS = (0.022, 0.042)
LARGEST_START = "the largest side fin"
REFINE_STARTS = 2
COLD_START_SIGMA = 0.12
REFINE_SIGMA = 0.08
# The refinement is run again from its own result while it still moves the design: by more
# than a tenth of a felt step, or from outside the gates to inside them. Where a rider's
# tabs bind, the starts end far outside their gates and the refinement travels instead of
# polishing: run a second time from the filed design it gained 0.2 for the 75 kg rider of
# the range check, nothing for a rider already settled, 0.05 for the test rider
# (bench/configs/forecast.txt, 2026-12-05). `REFINE_MOST` bounds what a job can cost.
REFINE_GAIN = 0.1
REFINE_MOST = 4
# Two kinds of set can be level. On the score as corrected on 2026-12-07 the test rider
# has a low side fin (100 mm, 2 % of camber: the working force at 4.5 deg of slip, roll
# damping as placed 1.0 N m s) and a tall one (140 mm, 4-5 %: at 3.7 to 4.1 deg, 1.5
# N m s) within a tenth of a felt step of each other, and level in the set simulations
# up to 300 N (bench/configs/README.md); which of them a job returned was the luck of
# its starts. Decided 2026-12-17: a job returns the more direct kind (stiffer in the
# tail, calmer in roll); the other is what the rider's feel settings ask for.
#
# Two sets are of two kinds where a rider would feel one as the more direct: ahead of
# the other by more than `KIND_APART` in one of the two feel settings (`SET_TASTES`:
# the response, the roll damping as placed) and not behind it by as much in the other.
# `KIND_APART` is a whole felt step of a feel setting (`TASTE_STEP`). The low kind has
# 0.82 to 0.92 of the tall sets' response and 0.63 to 0.69 of their roll damping: the
# tall kind is 45 to 58 % ahead in roll damping. Sets of ONE kind scatter by less: 11 %
# in response and 5 % in roll damping over three seeds on 12-17, up to 17 % in roll
# damping among one job's starts on 12-19. Half a felt step (0.15, until 2026-12-19) sat
# inside that scatter: three jobs of the gates review took a tall START as it was found
# for "the more direct kind" over their refined best, 0.14 to 0.21 of a felt step
# behind it, because its roll damping was 16 % higher.
#
# The rule is read on the design a job would return. Its best start is refined; where
# another set the job found is of the more direct kind than that design and not far
# behind it, that set is refined as well, held to its kind, and is the job's where the
# two end within `KIND_LEVEL` felt steps of score: a quarter of the least difference a
# rider notices (seeds of one kind differ by 0.09, the kinds by 0.03 to 0.11). "Not far
# behind" is twice that before refinement, which has gained 0.05 to 0.15 where no gate
# binds. (As first built the rule asked only the best START for a more direct
# neighbour, so a refinement that changed kind went unseen.)
KIND_LEVEL = 0.25
KIND_APART = TASTE_STEP
DESIGN_CONFIGS = frozenset({FinConfig.THRUSTER})


# The low kind of side fin is not the template made shallow. Five sets of it found between
# 2026-12-07 and 2026-12-17 (three riders' jobs) agree: 99 to 103 mm deep, the tip as wide
# as the sliders allow (0.59 to 0.60 of the base), a full leading edge (0.8 to 1.0), a full
# trailing edge (+0.6 to +1.0), swept 12 to 25 deg, 11 to 13 % thick, camber on its floor.
# The template is 0.4, 0.65, -0.3, 33 deg and 9 %: from it at 100 mm, more depth pays at
# once, and a start held under 117.5 mm ends at 115 to 117 mm with 4.5 % of camber. So the
# low kind has a start with its own proportions, in round numbers and short of the tip
# width's bound, the same for every rider.
LOW_START_OUTLINE = {"sweep": 20.0, "tip_width_ratio": 0.55, "le_fullness": 0.9,
                     "te_shape": 0.6}
LOW_START_THICKNESS = 0.12


def held_low_starts(rider: RiderSpec) -> tuple[list[tuple[str, FinParams, FinParams]],
                                                dict[str, float]]:
    """(starts, the depth each is held under) for the low kind of set: one start at the
    lower of `COLD_START_DEPTHS_MM` with the low fin's proportions (`LOW_START_OUTLINE`)
    and the lesser of `COLD_START_CAMBERS`, its side fin held under the middle between
    the two start depths while it is searched (`RiderSpec.start_depth_max_mm`). The
    library's own starts end at the tall kind from wherever they begin, so a rider who
    asked for a looser tail or a quicker roll, which is the low kind's side, got a tall
    set a few percent off the balanced one (2026-12-17)."""
    low, tall = COLD_START_DEPTHS_MM
    centre = cold_starts(rider)[0][2]
    side = FinParams(
        outline=dataclasses.replace(OutlineParams(), depth=low, **LOW_START_OUTLINE),
        foil=FoilParams(family=FoilFamily.CAMBERED, thickness_ratio=LOW_START_THICKNESS,
                        camber_ratio=COLD_START_CAMBERS[0]),
        tabs=TabParams(system=rider.tabs))
    name = f"{low:.0f} mm, full outline, held low"
    return [(name, side, centre)], {name: 0.5 * (low + tall)}


def cold_starts(rider: RiderSpec) -> list[tuple[str, FinParams, FinParams]]:
    """(name, side fin, centre fin) of every starting set of `design_set`, on the
    rider's tabs. Nothing in them comes from a search result."""
    template = OutlineParams()
    tabs = TabParams(system=rider.tabs)
    centre = FinParams(
        outline=dataclasses.replace(template, depth=_DEPTH_CORRIDOR_MM[rider.config][1]),
        foil=FoilParams(family=FoilFamily.SYMMETRIC), tabs=tabs)
    lo, hi = camber_range(rider) or _CAMBER_BOUNDS
    out = [("the template", FinParams(
        outline=template, tabs=tabs,
        foil=FoilParams(family=FoilFamily.CAMBERED,
                        camber_ratio=lo + _CAMBER_X0 * (hi - lo))), centre)]
    for depth in COLD_START_DEPTHS_MM:
        for camber in COLD_START_CAMBERS:
            side = FinParams(outline=dataclasses.replace(template, depth=depth),
                             foil=FoilParams(family=FoilFamily.CAMBERED, camber_ratio=camber),
                             tabs=tabs)
            out.append((f"{depth:.0f} mm, {100 * camber:.1f} %", side, centre))
    sheet = anchor(rider.weight_kg, rider.config, design_speed=rider.speed_ms,
                   bank_deg=rider.bank_deg, tabs=rider.tabs)
    if math.isfinite(sheet.base_max_mm):
        widest = next(hi for name, _, hi in _SLIDER_BOUNDS if name == "tip_width_ratio")
        out.append((LARGEST_START, FinParams(
            outline=dataclasses.replace(
                template, depth=_DEPTH_CORRIDOR_MM[rider.config][1],
                base=sheet.base_max_mm, tip_width_ratio=widest),
            foil=FoilParams(family=FoilFamily.CAMBERED,
                            camber_ratio=COLD_START_CAMBERS[0]),
            tabs=tabs), centre))
    return out


@dataclass
class SetDesign:
    """What `design_set` found: the set, and what each start ended at (name, objective,
    feasible), the refinements last: the ledger a result page shows, so that one lucky
    start cannot pass for a search."""

    best: OptimizationResult
    ledger: list[dict]
    # Where the job found two kinds of set (`KIND_LEVEL`): the one not chosen, and what
    # decided ("score", the two feel settings and "side_depth_mm" of both, "as_found"
    # where the more direct one is a start that was refined, standing as it was found,
    # "level" whether they ended level, "chosen" in words). None where it found one kind.
    alternative: OptimizationResult | None = None
    kinds: dict | None = None


def _set_rank(res: OptimizationResult) -> tuple[bool, float]:
    """Feasible first (both designed fins), then the lower score."""
    second = res.center_result or res.rear_result
    return (res.result.feasible and (second is None or second.feasible),
            -res.result.objective)


def _response(res: OptimizationResult) -> float:
    """The set's side force per degree of slip at the working force, N per degree."""
    return float(res.result.margins.get("response_n_per_deg", 0.0))


SIZE_LIMIT_SLACK = 0.02


def size_limits(fin: FinParams, rider: RiderSpec, rear_member: bool = False) -> list[str]:
    """Which of the two walls on a fin's SIZE it sits on, within `SIZE_LIMIT_SLACK`:
    "depth", the upper end of the setup's depth corridor (a convention, kept at 140 mm
    for a thruster in generation 3), and "base", the longest base the board takes
    behind its tab system (a fact about the board). A rider whose turn asks for more
    fin than these allow gets a set on both, with drag at the turn's force over its
    aim; a result says so (bench/gates/, 2026-12-18)."""
    sheet = anchor(rider.weight_kg, rider.skill, design_speed=rider.speed,
                   config=rider.config, material=rider.material, tabs=rider.tabs,
                   member="center" if rear_member else "dominant",
                   area_max_factor=rider.area_max_factor, bank_deg=rider.bank_deg)
    on = []
    if (rider.practical_corridor and fin.outline.depth
            >= _DEPTH_CORRIDOR_MM[rider.config][1] * (1.0 - SIZE_LIMIT_SLACK)):
        on.append("depth")
    if (math.isfinite(sheet.base_max_mm)
            and fin.outline.base >= sheet.base_max_mm * (1.0 - SIZE_LIMIT_SLACK)):
        on.append("base")
    return on


def _feel(res: OptimizationResult) -> tuple[float, ...]:
    """What a rider feels of a set, in `SET_TASTES`' order."""
    return tuple(float(res.result.margins.get(name, 0.0)) for name in SET_TASTES)


def _the_more_direct_kind(a: OptimizationResult, b: OptimizationResult) -> bool:
    """Whether a rider would feel `a` as a more direct kind of set than `b`: ahead of it
    by more than `KIND_APART` in one feel setting, not behind it by as much in the other."""
    ratios = [x / y for x, y in zip(_feel(a), _feel(b), strict=True) if x > 0.0 and y > 0.0]
    return (bool(ratios) and max(ratios) > 1.0 + KIND_APART
            and min(ratios) > 1.0 / (1.0 + KIND_APART))


def _more_direct(best: OptimizationResult, found: list[OptimizationResult],
                 level: float) -> OptimizationResult | None:
    """The best-scoring of the sets in `found` that are of a more direct kind than
    `best` (`KIND_APART`), inside their gates and within twice `level` of its score; None
    where there is none, or `best` is outside its gates."""
    inside, score = _set_rank(best)
    if not inside or level <= 0.0:
        return None
    kind = [c for c in found if _set_rank(c)[0] and score - _set_rank(c)[1] <= 2.0 * level
            and _the_more_direct_kind(c, best)]
    return max(kind, key=_set_rank) if kind else None


def _holds_as_well(a: OptimizationResult, b: OptimizationResult, level: float) -> bool:
    """Whether set `a` holds the rider's grip as well as `b`: not more than `level`
    further under the aim (the hold's shortfall, in felt steps). Grip is the one
    performance a rider asks for; a set does not go before another for answering more
    directly where it gives up grip a rider would begin to notice."""
    short = [float(r.result.margins.get("shortfall_hold", 0.0)) for r in (a, b)]
    return max(short[0], 0.0) - max(short[1], 0.0) <= level


def _level_choice(best: OptimizationResult, direct: OptimizationResult,
                  level: float) -> tuple[OptimizationResult, bool]:
    """(the design, whether the two were level) of two sets: inside the gates first;
    then, where they are of two kinds (`KIND_APART`), within `level` of each other and
    the more direct one holds the rider's grip as well (`_holds_as_well`), the more
    direct; else the better score."""
    (a_in, a), (b_in, b) = _set_rank(best), _set_rank(direct)
    if a_in != b_in:
        return (best if a_in else direct), False
    if a_in and abs(a - b) <= level:
        if _the_more_direct_kind(direct, best) and _holds_as_well(direct, best, level):
            return direct, True
        if _the_more_direct_kind(best, direct) and _holds_as_well(best, direct, level):
            return best, True
    return (best if a >= b else direct), False


def design_set(rider: RiderSpec, budget_evals: int = 6000, seed: int = 0,
               workers: int | None = None,
               progress: Callable[[OptimizeProgress], None] | None = None,
               between: Callable[[], None] | None = None,
               starts: list[tuple[str, FinParams, FinParams]] | None = None,
               start_search: str = "side then centre",
               level_within: float = KIND_LEVEL,
               start_depth_max: dict[str, float] | None = None,
               refine_starts: int = REFINE_STARTS) -> SetDesign:
    """The set for a rider, from the rider alone (a quiz job): every start of
    `cold_starts` (or of `starts`, for a study of the recipe: a job gives none)
    searched side then centre (`budget_evals` each; `start_search="both at once"`, also
    for study, searches a start's two fins together from where they begin), the best
    `refine_starts` of them (`REFINE_STARTS`) each refined with both fins at once
    (`budget_evals` again, and again from its own result while that still moves the
    design: `REFINE_GAIN`, at most `REFINE_MOST` times); the better of the refined sets
    is the design. Where the job found a more direct kind of set than that design and
    not far behind it, that one is refined too (held to its kind; a set that was refined
    already stands as it is) and is the design if the two end within `level_within`
    felt steps (`KIND_LEVEL`; 0 for the best score alone, as before 2026-12-17); the
    other is `SetDesign.alternative`. Set
    models and the configs of DESIGN_CONFIGS only: the recipe is measured where it is
    offered. `start_depth_max` holds the side fin of the starts it names under a depth
    while they are searched (`held_low_starts`); the refinement is free of it.
    `progress` gets whole-run counts, its stage naming the start; `between` is
    called before every search and may raise to stop the run (a worker that lost its
    lease). Deterministic under `seed`."""
    if rider.hydro_model not in spider.SET_MODELS or rider.config not in DESIGN_CONFIGS:
        raise ValueError("design_set takes a set model and one of "
                         f"{sorted(c.value for c in DESIGN_CONFIGS)}")
    starts = cold_starts(rider) if starts is None else list(starts)
    refine_starts = max(1, min(int(refine_starts), len(starts)))
    total = (len(starts) + refine_starts) * budget_evals

    def stage_cb(k: int, name: str):
        if progress is None:
            return None

        def cb(p: OptimizeProgress) -> None:
            progress(OptimizeProgress(
                stage=f"{name}: {p.stage}", evals_done=k * budget_evals + p.evals_done,
                evals_budget=total, best_objective=p.best_objective, best_fin=p.best_fin))
        return cb

    def where(res: OptimizationResult) -> dict:
        return {**{name: round(v, 3) for name, v in zip(SET_TASTES, _feel(res), strict=True)},
                "side_depth_mm": round(res.fin.outline.depth, 1),
                "side_camber": round(res.fin.foil.camber_ratio, 4)}

    ledger, found = [], []
    for k, (name, side, centre) in enumerate(starts):
        if between is not None:
            between()
        in_set = dataclasses.replace(rider, set_context=dataclasses.replace(
            rider.set_context or FinSetParams(config=rider.config), center=centre))
        free = in_set
        held = (start_depth_max or {}).get(name)
        if held is not None:
            in_set = dataclasses.replace(in_set, start_depth_max_mm=held)
        t0 = time.perf_counter()
        if start_search == "both at once":
            res = optimize_joint(rider, budget_evals=budget_evals, seed=seed + k,
                                 workers=workers, start=(side, centre),
                                 sigma=COLD_START_SIGMA)
        elif start_search == "side then centre":
            res = optimize(in_set, budget_evals=budget_evals, seed=seed + k, workers=workers,
                           x0=start_from(side, rider), sigma=COLD_START_SIGMA,
                           progress=stage_cb(k, f"start {k + 1} of {len(starts)}"))
        else:
            raise ValueError(f"start_search {start_search!r}")
        if held is not None:
            # what the start found, read and kept as any other design: without the hold
            scored = joint_results(res.fin, res.center, rider)
            res = dataclasses.replace(res, rider=free, result=scored[1],
                                      center_result=scored[2], fin_set=scored[3])
        ledger.append({"start": name, "objective": res.result.objective,
                       "feasible": _set_rank(res)[0], "n_evals": res.n_evals,
                       "wall_s": round(time.perf_counter() - t0, 1), **where(res)})
        found.append(res)

    def refine(design: OptimizationResult, name: str,
               than: OptimizationResult | None = None, slot: int = 0) -> OptimizationResult:
        """`design` refined; with `than`, only while it stays the more direct kind of
        the two (a refinement that leaves the kind is in the ledger, not taken). `slot`:
        which of the run's refinements it is, for the count `progress` gets."""
        for k in range(REFINE_MOST):
            if between is not None:
                between()
            t0 = time.perf_counter()

            def seen(n_evals: int, f: float, fin: FinParams, again: bool = k > 0) -> None:
                # a refinement run again stays at the end of its share of the count
                done = (len(starts) + slot) * budget_evals + (
                    budget_evals if again else min(n_evals, budget_evals))
                progress(OptimizeProgress(
                    stage=f"{name}, both fins at once", evals_done=min(done, total),
                    evals_budget=total, best_objective=f, best_fin=fin))

            refined = optimize_joint(rider, budget_evals=budget_evals, seed=seed + k,
                                     workers=workers, start=(design.fin, design.center),
                                     sigma=REFINE_SIGMA,
                                     progress=None if progress is None else seen)
            stays = than is None or _the_more_direct_kind(refined, than)
            ledger.append({"start": f"{name}, both fins at once" + (", again" if k else ""),
                           "objective": refined.result.objective,
                           "feasible": _set_rank(refined)[0], "n_evals": refined.n_evals,
                           "wall_s": round(time.perf_counter() - t0, 1), **where(refined),
                           **({} if stays else {"left_its_kind": True})})
            (was_inside, was), (inside, now) = _set_rank(design), _set_rank(refined)
            if stays and (inside, now) > (was_inside, was):
                design = refined
            if not stays or (not (inside and not was_inside) and now - was <= REFINE_GAIN):
                break
        return design

    # the best starts as found (inside their gates first), each refined; the design is
    # the better of what they come to
    names = ("the best", "the second best", "the third best")
    ranked = sorted(found, key=_set_rank, reverse=True)[:refine_starts]
    refined = [refine(res, names[min(k, len(names) - 1)], slot=k)
               for k, res in enumerate(ranked)]
    best = max(refined, key=_set_rank)
    # a set that was refined already, or is a refinement: the same search again would
    # end the same way, so it stands as it is
    settled = [*ranked, *refined]
    other = _more_direct(best, [*found, *(r for r in refined if r is not best)],
                         level_within)
    if other is None:
        return SetDesign(best=best, ledger=ledger)
    direct = (other if any(other is r for r in settled)
              else refine(other, "the more direct kind", than=best, slot=refine_starts))
    chosen, level = _level_choice(best, direct, level_within)
    kinds = {"best": {"score": best.result.objective, **where(best)},
             "more_direct": {"score": direct.result.objective, **where(direct),
                             "as_found": any(other is r for r in ranked)},
             "level": level, "level_within": level_within, "apart": KIND_APART,
             "holds_grip": _holds_as_well(direct, best, level_within),
             "chosen": "the more direct kind" if chosen is direct else "the best"}
    return SetDesign(best=chosen, ledger=ledger, kinds=kinds,
                     alternative=best if chosen is direct else direct)


# --- serialization (web tier + verification handoff) -------------------------


# --- tastes relative to the balanced fin --------------------------------------
# A rider does not know a yaw stiffness in N m/rad. What can be asked is "looser
# or stiffer than the fin we would make you anyway", so a taste is given as a
# MULTIPLE of the balanced fin's own value (1.0 = that fin). Only once that fin is
# known does the multiple become a band in physical units (GEN3-PLAN 1.7; the web
# quiz sends {"tastes": {"yaw_stiffness_nm_rad": 0.8, "roll_damping_nm_s": 1.0}}).
TASTE_MULTIPLE_RANGE = (0.2, 5.0)
# A multiple this close to 1 asks for the balanced fin: no band, no second search.
# (Six seeds of the balanced search differ by +-10 % in both tastes at one score.)
TASTE_MULTIPLE_DEADBAND = 0.02
# How far outside its band a taste may end and still count as reached: a tenth of
# TASTE_STEP, well under what the seeds of one search differ by.
TASTE_REACHED_TOL = 0.03
_TASTE_FAR = 1e-6           # the open side of a one-sided band, as a multiple of the reference


@dataclass
class TastedResult:
    """What `optimize_with_tastes` found.

    `balanced` is the fin for the rider with no taste asked; `tasted` the fin of
    the second search, or None when every multiple asked for the balanced fin.
    `reference` holds the balanced fin's own tastes in physical units, `bands` what
    the second search was held to, `achieved` where its fin ended (as multiples of
    the reference) and `reached` whether that is inside the band. A band that was
    not reached is a finding about the rider's frontier, not an error: the range
    in which a taste can be moved is not the same for every rider."""

    balanced: OptimizationResult
    tasted: OptimizationResult | None
    multiples: dict[str, float]
    reference: dict[str, float]
    bands: dict[str, tuple[float, float]]
    achieved: dict[str, float]
    reached: dict[str, bool]

    @property
    def chosen(self) -> OptimizationResult:
        """The fin the rider asked for: the tasted one where there is one."""
        return self.tasted if self.tasted is not None else self.balanced

    @property
    def n_evals(self) -> int:
        return self.balanced.n_evals + (self.tasted.n_evals if self.tasted is not None else 0)


def taste_bands_from_multiples(reference: dict[str, float],
                               multiples: dict[str, float]) -> dict[str, tuple[float, float]]:
    """Bands in physical units for tastes given as multiples of `reference`.

    Below 1 the multiple is an upper bound (looser, quicker: "at most 0.8 x"),
    above 1 a lower bound (stiffer, calmer: "at least 1.25 x"), as the lever audit
    moved them (bench/levers). Within TASTE_MULTIPLE_DEADBAND of 1 there is no
    band."""
    lo_m, hi_m = TASTE_MULTIPLE_RANGE
    bands = {}
    for name, multiple in multiples.items():
        if name not in (*TASTES, *SET_TASTES):
            raise ValueError(f"unknown taste {name!r} (known: {(*TASTES, *SET_TASTES)})")
        if not lo_m <= multiple <= hi_m:
            raise ValueError(f"taste multiple {name}={multiple!r} outside {lo_m:g}-{hi_m:g}")
        ref = reference[name]
        if not ref > 0.0:
            raise ValueError(f"reference {name}={ref!r} must be positive")
        if multiple < 1.0 - TASTE_MULTIPLE_DEADBAND:
            bands[name] = (_TASTE_FAR * ref, multiple * ref)
        elif multiple > 1.0 + TASTE_MULTIPLE_DEADBAND:
            bands[name] = (multiple * ref, ref / _TASTE_FAR)
    return bands


def optimize_with_tastes(rider: RiderSpec, tastes: dict[str, float], budget_evals: int = 4000,
                         seed: int = 0, workers: int | None = None,
                         progress: Callable[[OptimizeProgress], None] | None = None,
                         ) -> TastedResult:
    """The fin for a rider whose tastes are given relative to the balanced fin.

    Two searches of `budget_evals` each at most: the balanced fin (the rider as
    given, without taste bands), then, if a multiple in `tastes` is off 1, the same
    rider held to the bands those multiples make of the balanced fin's own yaw
    stiffness and roll damping. Tastes act under frontier scoring only
    (`RiderSpec.scoring = "frontier"`); `rider.taste_bands` must be empty, the
    bands are this function's to set.

    Both results carry their shortfalls per good in felt steps
    (`result.margins["shortfall_*"]`), which is what a result page draws: what the
    taste cost against the balanced fin is the difference of the two."""
    if rider.scoring != "frontier":
        raise ValueError("tastes act under frontier scoring only (RiderSpec.scoring)")
    if rider.taste_bands:
        raise ValueError("give tastes as multiples OR RiderSpec.taste_bands, not both")
    multiples = {name: float(tastes.get(name, 1.0)) for name in TASTES}
    unknown = set(tastes) - set(TASTES)
    if unknown:
        raise ValueError(f"unknown tastes: {sorted(unknown)} (known: {TASTES})")
    balanced = optimize(rider, budget_evals=budget_evals, seed=seed, workers=workers,
                        progress=progress)
    reference = {name: float(balanced.result.margins[name]) for name in TASTES}
    bands = taste_bands_from_multiples(reference, multiples)
    if not bands:
        return TastedResult(balanced=balanced, tasted=None, multiples=multiples,
                            reference=reference, bands={}, achieved=dict.fromkeys(TASTES, 1.0),
                            reached=dict.fromkeys(TASTES, True))
    tasted = optimize(dataclasses.replace(rider, taste_bands=bands), budget_evals=budget_evals,
                      seed=seed, workers=workers, progress=progress)
    achieved = {name: float(tasted.result.margins[name]) / reference[name] for name in TASTES}
    reached = {}
    for name in TASTES:
        lo, hi = bands.get(name, (0.0, math.inf))
        x = achieved[name] * reference[name]
        reached[name] = lo * (1.0 - TASTE_REACHED_TOL) <= x <= hi * (1.0 + TASTE_REACHED_TOL)
    return TastedResult(balanced=balanced, tasted=tasted, multiples=multiples,
                        reference=reference, bands=bands, achieved=achieved, reached=reached)


# The least a feel setting has to move, as a share of the balanced set's own, for a
# rider to tell: half a felt step of a feel setting (`TASTE_STEP`).
FEEL_FELT = 0.15


@dataclass
class TastedSet:
    """What `design_set_with_tastes` found: `TastedResult` for a set. `balanced` is the
    set for the rider with no feel asked, `tasted` the set of the second run of the recipe
    (None where every multiple asked for the balanced set); `reference` the balanced
    set's own response and roll damping, `bands` what the second run was held to,
    `achieved` where its set ended as multiples of the reference, `reached` whether that
    is inside the band. `felt` is whether that set moved by what a rider would tell
    (`FEEL_FELT`) toward what was asked in at least one setting; where it did not, the
    balanced set is the rider's and the second run's is kept beside it. A rider whose
    fins are on their size limits asked for "calmer" and was handed a set 9 % calmer and
    a sixth of a felt step worse (bench/configs/design-jobs/feel2/, 2026-12-18)."""

    balanced: SetDesign
    tasted: SetDesign | None
    multiples: dict[str, float]
    reference: dict[str, float]
    bands: dict[str, tuple[float, float]]
    achieved: dict[str, float]
    reached: dict[str, bool]
    felt: bool = True

    @property
    def chosen(self) -> SetDesign:
        """The rider's set: the tasted one where there is one and its feel is felt."""
        return self.tasted if self.tasted is not None and self.felt else self.balanced


def set_feel(reference: OptimizationResult, tasted: OptimizationResult,
             bands: dict[str, tuple[float, float]],
             ) -> tuple[dict[str, float], dict[str, bool]]:
    """(achieved, reached) of a set held to `bands` against the balanced `reference`:
    each of `SET_TASTES` as a multiple of the reference's own, and whether it ended
    inside its band (within `TASTE_REACHED_TOL`). A taste read more than one way (the
    response, on both readings of the outside fin) is judged as the search held it: an
    "at most" by its most reading, anything else by its least; the multiple reported is
    that reading's."""
    achieved, reached = {}, {}
    for name in SET_TASTES:
        m = tasted.result.margins
        ref = float(reference.result.margins[name])
        stem = name.removesuffix("_n_per_deg")
        readings = [float(v) for k, v in m.items()
                    if k.startswith(stem + "_") and k.endswith("_n_per_deg") and k != name]
        least, most = (min(readings), max(readings)) if readings else (float(m[name]),) * 2
        lo, hi = bands.get(name, (0.0, math.inf))
        at_most = name in bands and lo <= _TASTE_FAR * ref * (1.0 + 1e-9)
        achieved[name] = (most if at_most else least) / ref
        reached[name] = (lo * (1.0 - TASTE_REACHED_TOL) <= least
                         and most <= hi * (1.0 + TASTE_REACHED_TOL))
    return achieved, reached


def design_set_with_tastes(rider: RiderSpec, tastes: dict[str, float],
                           budget_evals: int = 6000, seed: int = 0,
                           workers: int | None = None,
                           progress: Callable[[OptimizeProgress], None] | None = None,
                           between: Callable[[], None] | None = None) -> TastedSet:
    """The set for a rider whose feel is given relative to the balanced set
    (`optimize_with_tastes` for the placed set). `tastes` holds multiples of the balanced
    set's own `SET_TASTES`: its side force per degree of slip at the working force (the
    quiz's tail, loose to stiff) and its roll damping as placed (the quiz's roll, quick to
    calm); 1.0, or a name left out, asks for the balanced set. The recipe (`design_set`)
    is run for the rider as given and, where a multiple is off 1, again with the rider
    held to the bands those multiples make of the first run's set: below 1 "at most",
    above 1 "at least" (`taste_bands_from_multiples`). The second run takes the best
    score alone: the rule for two level kinds of set (`KIND_LEVEL`) is what a rider who
    asked for no feel gets, and would pull against one who asked for a looser tail.
    Where a multiple is below 1 the second run has one start more, with the low kind
    of side fin's proportions and held to its depths (`held_low_starts`).
    `progress` counts both runs."""
    if rider.taste_bands:
        raise ValueError("give tastes as multiples OR RiderSpec.taste_bands, not both")
    unknown = set(tastes) - set(SET_TASTES)
    if unknown:
        raise ValueError(f"unknown tastes: {sorted(unknown)} (known: {SET_TASTES})")
    multiples = {name: float(tastes.get(name, 1.0)) for name in SET_TASTES}
    asked = any(abs(m - 1.0) > TASTE_MULTIPLE_DEADBAND for m in multiples.values())
    runs = 2 if asked else 1

    def stage_cb(k: int, name: str):
        if progress is None:
            return None

        def cb(p: OptimizeProgress) -> None:
            progress(OptimizeProgress(
                stage=f"{name}: {p.stage}", evals_done=k * p.evals_budget + p.evals_done,
                evals_budget=runs * p.evals_budget, best_objective=p.best_objective,
                best_fin=p.best_fin))
        return cb

    balanced = design_set(rider, budget_evals=budget_evals, seed=seed, workers=workers,
                          progress=stage_cb(0, "the balanced set"), between=between)
    reference = {name: float(balanced.best.result.margins[name]) for name in SET_TASTES}
    bands = taste_bands_from_multiples(reference, multiples)
    if not bands:
        return TastedSet(balanced=balanced, tasted=None, multiples=multiples,
                         reference=reference, bands={},
                         achieved=dict.fromkeys(SET_TASTES, 1.0),
                         reached=dict.fromkeys(SET_TASTES, True))
    held = dataclasses.replace(rider, taste_bands=bands)
    starts, start_depth_max = None, None
    if any(m < 1.0 - TASTE_MULTIPLE_DEADBAND for m in multiples.values()):
        # looser or quicker is the low kind's side: its starts held low as well
        low, start_depth_max = held_low_starts(held)
        starts = [*cold_starts(held), *low]
    tasted = design_set(held, budget_evals=budget_evals, seed=seed, workers=workers,
                        progress=stage_cb(1, "the feel asked for"), between=between,
                        level_within=0.0, starts=starts, start_depth_max=start_depth_max)
    achieved, reached = set_feel(balanced.best, tasted.best, bands)
    # how far each asked setting moved the way it was asked, as a share of the balanced
    # set's own
    moved = [(1.0 - achieved[name]) if multiples[name] < 1.0 else (achieved[name] - 1.0)
             for name in bands]
    return TastedSet(balanced=balanced, tasted=tasted, multiples=multiples,
                     reference=reference, bands=bands, achieved=achieved, reached=reached,
                     felt=any(m >= FEEL_FELT - 1e-9 for m in moved))


def tasted_result_to_dict(result: TastedResult) -> dict:
    """A `TastedResult` as plain data: both fins as `result_to_dict` writes them,
    and what the tastes asked for, were held to and reached."""
    return {
        "balanced": result_to_dict(result.balanced),
        "tasted": None if result.tasted is None else result_to_dict(result.tasted),
        "tastes": {name: {"multiple": result.multiples[name],
                          "reference": result.reference[name],
                          "band": (list(result.bands[name]) if name in result.bands else None),
                          "achieved_multiple": result.achieved[name],
                          "reached": result.reached[name]} for name in TASTES},
    }


def fin_to_dict(fin: FinParams) -> dict:
    """FinParams → plain JSON-able dict (round-trips through `fin_from_dict`)."""
    o, f, g = fin.outline, fin.foil, fin.grooves
    return {
        "outline": {
            "depth": o.depth, "base": o.base, "sweep": o.sweep,
            "tip_width_ratio": o.tip_width_ratio, "le_fullness": o.le_fullness,
            "te_shape": o.te_shape, "le_dx": list(o.le_dx), "te_dx": list(o.te_dx),
        },
        "foil": {
            "family": f.family.value, "thickness_ratio": f.thickness_ratio,
            "camber_ratio": f.camber_ratio, "camber_position": f.camber_position,
            "te_thickness": f.te_thickness,
        },
        "thickness_tip_factor": fin.thickness_tip_factor,
        "grooves": {
            "count": g.count, "length": g.length, "pitch": g.pitch, "width": g.width,
            "depth_ratio": g.depth_ratio, "span_start": g.span_start,
            "surface": g.surface.value,
        },
    }


def fin_from_dict(data: dict) -> FinParams:
    """Inverse of `fin_to_dict`."""
    o, f, g = data["outline"], data["foil"], data["grooves"]
    return FinParams(
        outline=OutlineParams(
            depth=o["depth"], base=o["base"], sweep=o["sweep"],
            tip_width_ratio=o["tip_width_ratio"], le_fullness=o["le_fullness"],
            te_shape=o["te_shape"], le_dx=tuple(o["le_dx"]), te_dx=tuple(o["te_dx"])),
        foil=FoilParams(
            family=FoilFamily(f["family"]), thickness_ratio=f["thickness_ratio"],
            camber_ratio=f["camber_ratio"], camber_position=f["camber_position"],
            te_thickness=f["te_thickness"]),
        thickness_tip_factor=data["thickness_tip_factor"],
        grooves=GrooveParams(
            count=g["count"], length=g["length"], pitch=g["pitch"], width=g["width"],
            depth_ratio=g["depth_ratio"], span_start=g["span_start"],
            surface=GrooveSurface(g["surface"])),
    )


def fin_set_to_dict(fin_set: FinSetParams) -> dict:
    """FinSetParams → plain JSON-able dict (round-trips through
    `fin_set_from_dict`). Carries the per-slot blades AND the placement
    transforms, so a consumer — the multi-fin CFD writer above all — can
    reconstruct the exact set that was designed."""
    return {
        "config": fin_set.config.value,
        "center": fin_to_dict(fin_set.center) if fin_set.center else None,
        "side": fin_to_dict(fin_set.side) if fin_set.side else None,
        "toe": fin_set.toe, "cant": fin_set.cant,
        "side_x": fin_set.side_x, "side_y": fin_set.side_y,
        "rear_x": fin_set.rear_x, "rear_y": fin_set.rear_y,
        "rear_toe": fin_set.rear_toe, "rear_cant": fin_set.rear_cant,
        "rear": fin_to_dict(fin_set.rear) if fin_set.rear else None,
    }


def fin_set_from_dict(data: dict) -> FinSetParams:
    """Inverse of `fin_set_to_dict`. Placement keys are optional — omitted ones
    fall back to the production-convention defaults on FinSetParams."""
    defaults = FinSetParams()
    return FinSetParams(
        config=FinConfig(data["config"]),
        center=fin_from_dict(data["center"]) if data.get("center") else None,
        side=fin_from_dict(data["side"]) if data.get("side") else None,
        toe=float(data.get("toe", defaults.toe)),
        cant=float(data.get("cant", defaults.cant)),
        side_x=float(data.get("side_x", defaults.side_x)),
        side_y=float(data.get("side_y", defaults.side_y)),
        rear_x=float(data.get("rear_x", defaults.rear_x)),
        rear_y=float(data.get("rear_y", defaults.rear_y)),
        rear_toe=float(data.get("rear_toe", defaults.rear_toe)),
        rear_cant=float(data.get("rear_cant", defaults.rear_cant)),
        rear=fin_from_dict(data["rear"]) if data.get("rear") else None,
    )


def _json_finite(v):
    """Recursively replace non-finite floats with strings ('inf', '-inf',
    'nan' — all round-trip through float()). JSON has no representation for
    them and strict encoders raise; this is applied to the WHOLE serialized
    result, not to individually remembered fields, because the second inf
    (margins.area_max_mm2 under an uncapped rider) hid behind the first
    (rider.area_max_factor) and cost four more doomed production runs after
    the "fix" for the first one shipped."""
    if isinstance(v, float) and not math.isfinite(v):
        return str(v)
    if isinstance(v, dict):
        return {k: _json_finite(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_json_finite(x) for x in v]
    return v


def _rider_to_dict(rider: RiderSpec) -> dict:
    """Serialize EVERY RiderSpec field, derived from the dataclass.

    This used to be a hand-written literal, and it silently dropped whatever was
    added to RiderSpec afterwards — both `tip_deflection_max_frac` and
    `area_max_factor` went missing that way. The failure is quiet and nasty: a
    consumer rebuilding the rider from JSON gets the DEFAULTS, so the exporter
    re-derived an anchor sheet with the standard area ceiling and refused a
    design the search had legitimately produced without one. Deriving the dict
    means a new field cannot be forgotten.

    `speed_ms` keeps its published name (the CFD service reads it) even though
    the field is `speed_ms` resolved through the `speed` property, and
    spider_targets is written RESOLVED rather than raw so the file records what
    was actually optimized against.
    """
    import dataclasses as _dc

    special = {"skill": lambda v: v.name,
               "config": lambda v: v.value,
               "tabs": lambda v: v.value,
               "spider_targets": lambda _v: rider.resolved_targets(),
               "set_context": lambda v: None if v is None else fin_set_to_dict(v)}
    out: dict = {}
    for f in _dc.fields(rider):
        v = getattr(rider, f.name)
        v = special[f.name](v) if f.name in special else v
        # NON-FINITE floats become strings: JSON has no inf, and strict
        # encoders (httpx among them) raise on it — a worker completed a
        # 30-minute search and then CRASHED delivering the result because
        # area_max_factor=inf reached json.dumps. float("inf") round-trips,
        # so consumers just call float() on the field.
        if isinstance(v, float) and not math.isfinite(v):
            v = str(v)
        out[f.name] = v
    out["speed_ms"] = rider.speed          # resolved, not the raw override
    return out





def result_to_dict(result: OptimizationResult) -> dict:
    """Full result → JSON dict for the web tier and the CFD verification stage.

    Carries the fin params, every scored number, and the search metadata. The
    frozen CFD polar (verification stage, now a separate private repo) reads `fin` + `rider`.
    """
    r = result.result
    rider = result.rider
    out = {
        "rider": _rider_to_dict(rider),
        "fin": fin_to_dict(result.fin),
        "objective": r.objective,
        "distance": r.distance,
        "penalty": r.penalty,
        "feasible": r.feasible,
        "spider_predicted": r.spider_predicted,
        "spider_target": r.spider_target,
        "margins": r.margins,
        "penalties": r.penalties,
        "issues": r.issues,
        "planform": {
            "area_mm2": metrics(result.fin.outline).area,
            "aspect_ratio": metrics(result.fin.outline).aspect_ratio,
        },
        # Which PHYSICS scored this — see fingen.generation. Without it, two
        # files for the same blade from different model generations are
        # indistinguishable, and their scores are not comparable.
        "generation": generation.stamp(),
        "search": {
            "n_evals": result.n_evals, "seed": result.seed,
            "stage_boundary": result.stage_boundary,
            "grooves_enabled": result.grooves_enabled,
            "history": result.history,
        },
    }
    # Co-designed set: the symmetric center and the assembled set (center-design
    # configs only). `fin` above stays the dominant/side blade for back-compat.
    if result.center is not None and result.center_result is not None:
        cr = result.center_result
        out["center_fin"] = fin_to_dict(result.center)
        out["center"] = {
            "objective": cr.objective,
            "distance": cr.distance,
            "penalty": cr.penalty,
            "feasible": cr.feasible,
            "spider_predicted": cr.spider_predicted,
            "margins": cr.margins,
            "planform": {
                "area_mm2": metrics(result.center.outline).area,
                "aspect_ratio": metrics(result.center.outline).aspect_ratio,
            },
        }
        # Blend the members' full OBJECTIVES (distance + penalty), not bare
        # distances: a penalized center must not read as a healthy set. Both
        # `distance` (the pure spider blend) and `feasible` are surfaced too, so
        # a consumer can never mistake an infeasible member for a good set.
        out["set"] = {
            "config": result.rider.config.value,
            # The assembled set, placements included — what the multi-fin CFD
            # (fincfd.setcase) meshes to resolve the real inter-fin interference.
            "fin_set": (fin_set_to_dict(result.fin_set)
                        if result.fin_set is not None else None),
            "objective_weight_center": CENTER_OBJECTIVE_WEIGHT,
            "objective": ((1.0 - CENTER_OBJECTIVE_WEIGHT) * r.objective
                          + CENTER_OBJECTIVE_WEIGHT * cr.objective),
            "distance": ((1.0 - CENTER_OBJECTIVE_WEIGHT) * r.distance
                         + CENTER_OBJECTIVE_WEIGHT * cr.distance),
            "feasible": bool(r.feasible and cr.feasible),
        }
    # A quad searched on the set: the rear pair's own blade and the set. Front and
    # rear read the same set, so there is nothing to blend.
    if result.rear is not None and result.rear_result is not None:
        rr = result.rear_result
        out["rear_fin"] = fin_to_dict(result.rear)
        out["rear"] = {
            "objective": rr.objective, "penalty": rr.penalty, "feasible": rr.feasible,
            "margins": rr.margins,
            "planform": {"area_mm2": metrics(result.rear.outline).area,
                         "aspect_ratio": metrics(result.rear.outline).aspect_ratio},
        }
        out["set"] = {
            "config": result.rider.config.value,
            "fin_set": (fin_set_to_dict(result.fin_set)
                        if result.fin_set is not None else None),
            "objective": r.objective,
            "feasible": bool(r.feasible and rr.feasible),
        }
    elif result.fin_set is not None and result.rider.config is FinConfig.QUAD:
        # No rear blade of this search served the set better than the one it began
        # with: the rear pair is the set's own (the rider's `set_context`, say an
        # earlier round's rear blade) or the front blade again. The set goes on file
        # all the same; without it the numbers above cannot be read again.
        if result.fin_set.rear is not None:
            out["rear_fin"] = fin_to_dict(result.fin_set.rear)
        out["set"] = {
            "config": result.rider.config.value,
            "fin_set": fin_set_to_dict(result.fin_set),
            "objective": r.objective,
            "feasible": bool(r.feasible),
        }
    # The ENTIRE payload goes through the finite-JSON sanitizer at the boundary
    # — see _json_finite for why field-by-field fixing is the wrong altitude.
    return _json_finite(out)


def write_result_json(result: OptimizationResult, path: str | Path) -> Path:
    """Write the result dict to `path` (creating parent dirs)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result_to_dict(result), indent=2) + "\n")
    return path


# --- result card -------------------------------------------------------------
# House style (brief): near-black bg, cyan primary, orange accent.
_BG = "#0b0e11"
_PANEL = "#12171c"
_CYAN = "#7fd4e0"
_ORANGE = "#f2a154"
_INK = "#e8edf0"
_MUTED = "#8a97a0"
_GRID = (1.0, 1.0, 1.0, 0.12)


def _draw_radar(ax, result: OptimizationResult) -> None:
    axes = spider.AXES
    ang = np.linspace(0.0, 2.0 * np.pi, len(axes), endpoint=False)
    ang_c = np.concatenate((ang, ang[:1]))
    pred = np.array([result.result.spider_predicted[a] for a in axes])
    tgt = np.array([result.result.spider_target[a] for a in axes])
    for values, color, label, fill in ((tgt, _ORANGE, "target", 0.06),
                                        (pred, _CYAN, "predicted", 0.14)):
        v = np.concatenate((values, values[:1]))
        ax.plot(ang_c, v, color=color, lw=2.0, label=label)
        ax.fill(ang_c, v, color=color, alpha=fill)
    ax.set_xticks(ang)
    # HOLD carries a * — it is requirement-relative (headroom over F_req), not
    # fleet-ranked like the other five axes (spider.hold_score).
    ax.set_xticklabels([(a.upper() + "*" if a == "hold" else a.upper())
                        for a in axes], color=_INK, fontsize=8, family="monospace")
    ax.set_ylim(0, 100)
    ax.set_yticks([25, 50, 75])
    ax.set_yticklabels(["25", "50", "75"], color=_MUTED, fontsize=6)
    ax.grid(color=_GRID, lw=0.8)
    ax.set_facecolor(_BG)
    ax.spines["polar"].set_color(_GRID)
    ax.legend(loc="upper right", bbox_to_anchor=(1.32, 1.14), facecolor=_PANEL,
              edgecolor=_GRID, labelcolor=_INK, fontsize=8)
    ax.set_title("spider: predicted vs target", color=_INK, fontsize=10, pad=18)
    ax.text(0.5, -0.13, "* hold = requirement-relative (f_max / F_req)",
            color=_MUTED, fontsize=6.5, family="monospace", ha="center",
            va="top", transform=ax.transAxes)


def _draw_convergence(ax, result: OptimizationResult) -> None:
    hist = result.history
    ax.set_facecolor(_PANEL)
    if hist:
        gens = np.arange(1, len(hist) + 1)
        ax.plot(gens, hist, color=_CYAN, lw=2.0)
        b = result.stage_boundary
        if 0 < b < len(hist):
            ax.axvline(b, color=_ORANGE, lw=1.2, ls="--")
            ax.text(b, ax.get_ylim()[1], " stage B", color=_ORANGE, fontsize=8,
                    va="top", ha="left", family="monospace")
        ax.set_yscale("log" if min(hist) > 0 else "linear")
    ax.set_xlabel("generation", color=_MUTED, fontsize=9)
    ax.set_ylabel("best objective", color=_MUTED, fontsize=9)
    ax.set_title("convergence (best-so-far)", color=_INK, fontsize=10)
    ax.tick_params(colors=_MUTED, labelsize=7)
    for s in ax.spines.values():
        s.set_color("#2a333b")


def _draw_outline(ax, fin: FinParams) -> None:
    z, x_le, chord = planform(fin.outline)
    live = chord > 0.3
    x = np.concatenate((x_le[live], (x_le + chord)[live][::-1]))
    y = np.concatenate((z[live], z[live][::-1]))
    ax.set_facecolor(_PANEL)
    ax.fill(x, y, color=_CYAN, alpha=0.10)
    ax.plot(x, y, color=_CYAN, lw=2.0)
    if fin.grooves.count:
        g = fin.grooves
        for i in range(g.count):
            zc = g.span_start * fin.outline.depth + i * g.pitch
            x0 = float(np.interp(zc, z, x_le))
            run = min(g.length, 0.55 * float(np.interp(zc, z, chord)))
            ax.plot([x0 + 2, x0 + 2 + run], [zc, zc], color=_ORANGE, lw=2.0,
                    solid_capstyle="round", alpha=0.9)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    ax.set_title("winning outline", color=_INK, fontsize=10)
    ax.tick_params(colors=_MUTED, labelsize=7)
    for s in ax.spines.values():
        s.set_color("#2a333b")


def _draw_numbers(ax, result: OptimizationResult) -> None:
    ax.set_facecolor(_PANEL)
    ax.axis("off")
    r = result.result
    o = result.fin.outline
    f = result.fin.foil
    mg = r.margins
    verdict = "FEASIBLE" if r.feasible else "INFEASIBLE"
    vcolor = _CYAN if r.feasible else _ORANGE
    lines = [
        (f"{verdict}   objective {r.objective:.3f}", vcolor),
        (f"distance {r.distance:.3f}   penalty {r.penalty:.3f}", _MUTED),
        ("", _INK),
        (f"depth {o.depth:.0f}  base {o.base:.0f}  sweep {o.sweep:.0f}deg", _INK),
        (f"t/c {f.thickness_ratio:.3f}  tip x{result.fin.thickness_tip_factor:.2f}"
         f"  tipw {o.tip_width_ratio:.2f}", _INK),
        (f"le_full {o.le_fullness:.2f}  te_shape {o.te_shape:+.2f}", _INK),
        (f"grooves {result.fin.grooves.count}"
         + (f" d{result.fin.grooves.depth_ratio:.2f}"
            if result.fin.grooves.count else ""), _INK),
        ("", _INK),
        (f"area {mg['area_mm2']:.0f} mm2  "
         f"[{mg['area_min_mm2']:.0f}-{mg['area_max_mm2']:.0f}]", _MUTED),
        (f"stress SF {mg['stress_sf']:.2f} (roll {mg['stress_sf_roll']:.2f})   "
         f"f_wet {mg['f_wet_hz']:.0f} Hz", _MUTED),
        (f"divergence {mg['divergence_ms']:.0f} m/s   "
         f"washout {mg['washout_pct']:+.1f}%", _MUTED),
        (f"working {mg['alpha_work_deg']:.1f}deg  env x{mg['env_factor']:.2f}"
         f"  tipdefl {mg['tip_deflection_mm']:.2f}mm", _MUTED),
        (f"roll Lp {mg['roll_damping_nm_s']:.3f}Nms  tau {mg['roll_tau_ms']:.1f}ms"
         f"  set {mg['roll_set_damping_nm_s']:.2f}", _MUTED),
    ]
    y = 0.97
    for text, color in lines:
        ax.text(0.02, y, text, color=color, fontsize=9, family="monospace",
                va="top", transform=ax.transAxes)
        y -= 0.077
    ax.set_title("margins & headline params", color=_INK, fontsize=10)


def render_result_card(result: OptimizationResult, path: str | Path) -> Path:
    """Dark-style PNG result card: spider radar (predicted vs target),
    convergence curve, winning outline, and a margins/params panel."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rider = result.rider
    fig = plt.figure(figsize=(12.5, 9.0), facecolor=_BG)
    fig.suptitle(
        f"fingen optimize  ·  {rider.weight_kg:.0f} kg "
        + (rider.skill.name.lower() if rider.bank_deg is None else f"{rider.bank:.0f} deg lean")
        +
        f"  ·  {rider.config.value}  ·  {rider.material}"
        f"  ·  {rider.speed:.1f} m/s",
        color=_INK, fontsize=13, family="monospace")
    ax_r = fig.add_subplot(2, 2, 1, projection="polar")
    _draw_radar(ax_r, result)
    _draw_convergence(fig.add_subplot(2, 2, 2), result)
    _draw_outline(fig.add_subplot(2, 2, 3), result.fin)
    _draw_numbers(fig.add_subplot(2, 2, 4), result)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=110, facecolor=_BG)
    plt.close(fig)
    return path
