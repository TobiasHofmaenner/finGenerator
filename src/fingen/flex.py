"""Tier-0 flex model: cantilever bending + rake-induced twist (docs/PHYSICS.md §5b).

The blade is a tapered solid-section cantilever [GT97, Zar14]: Euler-Bernoulli
bending in the lateral (y) direction under a distributed side load, plus strip
torsion about the spanwise axis. Two mechanisms change the local incidence:

- **Rake coupling**: the bending slope θ(z), resolved along a swept elastic
  axis, tilts each streamwise section by Δα = −θ·sinΛ_e — washout on
  swept-back fins [BAH96]. An unswept axis produces exactly zero, matching
  the no-resolvable-twist measurement on the unswept metal foils of [Zar14].
- **Direct torsion**: the local center of pressure (≈ quarter chord) sits
  ahead of the elastic axis (taken as the section-centroid locus — the exact
  shear center of a solid thin section is slightly forward of it, a tier-1
  refinement), so the lift applies a nose-up distributed torque
  m = w·(x_ea − x_c/4), integrated with GJ [BAH96].

All properties are numeric over the station arrays (cumulative trapezoids):
milliseconds per evaluation, embeddable inside an optimizer loop, and the
reference line the CalculiX/FSI tier is compared against. The same solve
yields the Rayleigh wet natural frequency (structural mass + the 2D
flat-plate added mass πρ_w(c/2)² per unit span [BAH96]), a strip-theory
divergence speed (GJ torsional stiffness vs the q·c²·e·a aerodynamic
moment [BAH96]), and the bending-stress margin per station — the groove
band gets its own reported maximum, the tier-0 closure of the
critical-section note in docs/PHYSICS.md §4.

Validity limits: strip torsion constant J = (1/3)∫t³dx holds for SOLID THIN
sections (t/c ≤ 0.15). That USED to be the FoilParams ceiling, so the two
agreed by construction; the ceiling has since been raised to 0.22 (the search
was pinned to the old one on 28/28 archived seeds) and this limit did NOT move
with it. For a section of finite width-to-thickness ratio the true Saint-Venant
constant is β·b·t³ with β < 1/3, falling as the section gets stubbier, so the
strip formula OVERESTIMATES J: ~6% at t/c 0.09, ~10% at 0.15, ~12% at 0.17. A
gradual drift, not a cliff at 0.15 — a section modestly above the limit is not
categorically worse than one at it.

THE CONSEQUENCE IS NOT UNIFORMLY "OPTIMISTIC", which is worth stating because
the obvious guess is wrong. Softening GJ was measured on the 46 kg anchor fins
(J scaled by the one-term correction below): divergence speed falls 2-5%, so the
strip value there IS optimistic — but tip twist and washout fall too, 2-3% and
5-8%. Washout on a RAKED blade is dominated by the nose-down rake coupling
(Δα = −θ·sinΛ_e), while direct torsion about an elastic axis behind the c/4 CP
pushes nose-UP; a softer GJ grows the nose-up term and thus SHRINKS net washout.
So the strip formula is conservative on washout and optimistic on divergence at
the same time.

The one-term fix is known and cheap — J = (1/3)bt³[1 − 0.6302·(t/b)], the first
term of the exact Fourier solution, accurate to 0.01% for b/t ≥ 3 and 0.2% at
b/t = 2 — and is deliberately NOT applied. The 3D torsional anchor has since
been measured (TORSION_COMPLIANCE_*, 12 CalculiX runs) and is a ×1.2-1.8
effect: a 5-10% analytic SHAPE correction underneath a measured 3D correction
an order of magnitude larger would be double-counting the same discrepancy,
since the FEM ratio already contains whatever shape error the strip formula
carries. It becomes meaningful only if J_strip is ever replaced by an exact
section solve, at which point the anchor must be refitted against THAT baseline.
Nothing here rejects a thick section — optimize.evaluate() reports it as an
issue and tier-1 adjudicates.
The pure wetted-span beam
reads consistently STIFF against 3D references — root warping, shear lag
and plate behavior are missing, and they grow with how stubby the blade is —
so bending compliance carries a single calibrated knockdown (see
ROOT_COMPLIANCE_SLOPE) and torsional compliance carries its own, separately
calibrated one (TORSION_COMPLIANCE_*, 12 CalculiX pure-couple runs). The two
trend OPPOSITE ways with stubbiness — bending's correction grows with
c_root/span, torsion's shrinks — so they are deliberately not one constant.
CALIBRATION NOTE: with no explicit override, E now comes from the
material card — `get_card(material).e_mpa`, the datasheet ISO-178 X-Y bending
modulus (4744 MPa for pet-cf = Polymaker Fiberon PET-CF17 [FibPET26], the
user's filament), which is the correct span-bending stiffness of a flat-printed
blade (fingen.materials explains why flexural-X-Y, and that the datasheet is
the ANNEALED ceiling). Feed the measured effective modulus through `e_mpa`
once the load-cell bench rig supplies it. The 7000 MPa E_PLACEHOLDER_MPA below
is retained only as scripts/bench_intake.py's e_ratio anchor, not the default.

Geometry in mm like the rest of fingen; the solve converts to SI internally.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import numpy as np

from fingen.foil import section_points
from fingen.hydro import RHO_SEAWATER, lift_curve_slope, stall_alpha_deg
from fingen.loft import _groove_thins, _thickness_at, groove_station_z
from fingen.materials import get_card
from fingen.outline import chord_schedule
from fingen.params import FinParams, GenSettings
from fingen.sizing import _MATERIAL_ALLOW_MPA

# Retained as bench_intake's e_ratio reference anchor only — the live flex
# default now reads get_card(material).e_mpa (see the CALIBRATION NOTE above).
E_PLACEHOLDER_MPA = 7000.0
POISSON = 0.35  # short-CF thermoplastics; G = E / (2(1+ν))
# Printed short-CF blade density [PETCF: 1.29 g/cm³], solid infill assumed.
RHO_PRINT = 1300.0  # kg/m³
# Local center of pressure at the quarter chord (thin-airfoil result; the
# fin's low AR pulls the *total* center aft, but strip torsion wants the
# sectional value) [BAH96].
X_CP_FRAC = 0.25
# 3D ROOT-COMPLIANCE CALIBRATION. Euler-Bernoulli on the wetted span misses
# root warping above the clamp, shear lag and plate behavior — all growing
# with root-chord/span. Bending compliance is scaled by
#     1 + ROOT_COMPLIANCE_SLOPE · (c_root / span),
# one slope calibrated on the two available 3D anchors: the measured [Zar14]
# Type I dimensionless deflection δ' = 0.204 (slender, c/s = 0.4, needs
# ×1.18 over the raw beam) and the CalculiX demo on the default side fin
# (stubby, c/s = 0.96, 1.19 mm at 74 N, needs ×1.51) — both land within a
# few percent with slope 0.55, and the [Zar14] wet frequency follows to −3%.
# A fit through exactly two anchors: treat the tests as regression pins; the
# FEM tier recalibrates per-geometry, the load-cell rig per-material.
ROOT_COMPLIANCE_SLOPE = 0.55

# 3D TORSIONAL-COMPLIANCE CALIBRATION (scripts/torsion_anchor.py,
# out/torsion-anchor.json). Torsional compliance is scaled by
#     TORSION_COMPLIANCE_A / (1 + TORSION_COMPLIANCE_B · (c_root/span)^TORSION_COMPLIANCE_N)
# added to 1, i.e. torsion_compliance_factor() below.
#
# WHY THIS EXISTS. Bending got the slope above; torsion got nothing, so `gj`
# was raw Saint-Venant. That is not a neutral omission — it is an ASYMMETRY in
# a near-cancellation. Washout is nose-down rake coupling (driven by the bending
# slope θ, already softened ×1.49 on the 46 kg anchor fin) MINUS nose-up direct
# torsion (not softened at all). Inflating one term of a difference and not the
# other biased washout systematically high, and washout_max was the binding gate
# on 16 of 16 optimizer seeds. Correcting torsion REMOVES an asymmetry rather
# than introducing one: on that fin this factor is ×1.494 against bending's
# ×1.487.
#
# PROVENANCE. 12 CalculiX runs over c_root/span 0.27-1.59, comparing the FEM
# section rotation to the Saint-Venant integral T·∫dz/(G·J_strip) on identical
# geometry. The load case is a PURE COUPLE (nodal Fy = k(x−x̄) on a tip slab),
# so the resultant is zero to ~1e−13 N and no bending contaminates the twist,
# and the applied torque is reference-axis independent. Mesh-converged: 0.35%
# over a 14× element range (12.6k → 178.5k C3D10). Load-patch insensitive: 1.5%
# over patch positions 0.85/0.90/0.95 span. A fixed-chord control series (chord
# held at 110 mm, span 95-220 mm) lands within 1.6% of the varying-chord series
# at equal c/s, confirming c_root/span is the governing group — which follows,
# since the underlying warping-restraint boundary layer has a length set by the
# CHORD (measured ≈0.31·c_root, near-constant across a 1.6× chord range) and so
# occupies a span fraction of exactly c/s.
#
# TWO MECHANISMS, OPPOSITE SIGNS, SEPARATED IN SPACE — the reason a single
# scalar could not have been guessed. Inboard of z/span ≈ 0.28 the clamp
# restrains warping and the blade is STIFFER than Saint-Venant (locally ×0.42 at
# 7% span); outboard, shear lag and plate behaviour make it SOFTER (locally
# ×1.5). This factor is the integrated result, which is what the beam model
# needs.
#
# WHY THE SATURATING FORM. A linear fit is slightly better in range (RMS 0.038
# vs 0.022) and is UNUSABLE: it returns negative compliance at c/s ≥ 3.85, and
# _SLIDER_BOUNDS lets the optimizer reach c/s = 250/40 = 6.25. This form is
# bounded (1, 1.83], monotone, and saturates to 1 outside the fitted range —
# conservative, since it then never predicts stiffer-than-Saint-Venant and so
# never under-predicts washout.
#
# SCOPE. Fitted at t/c 0.09, flat-inside, no grooves, no tabs, isotropic. The
# RATIO is E-independent, but orthotropy (task #14) is untested here and printed
# blades are orthotropic. Bending's slope came from two anchors; this came from
# twelve, but both are FEM-and-literature, not bench — Test A/D on the rig is
# what makes either of them measured.
TORSION_COMPLIANCE_A = 0.8275
TORSION_COMPLIANCE_B = 0.9497
TORSION_COMPLIANCE_N = 2.8115


# GROOVE CALIBRATION (bench/groove-fem, generation 3). The first 3D check of
# the groove model: Omar's shipped gen-2 side at its 318 N peak load, plain and
# with 3 or 6 chordwise channels (3 mm wide, 6 mm pitch), gmsh + CalculiX.
#
#   variant                     softening of tip deflection vs the plain blade
#                                  FEM      beam, uncorrected
#   3 channels, depth 0.35         +10.9 %     +7.4 %
#   6 channels, depth 0.35         +19.9 %    +15.0 %
#   6 channels, depth 0.50         +40.9 %    +24.5 %
#
# The beam prices a channel as its thinned section over its own WIDTH. A notch
# in a real plate is softer than that: the stress field needs about a notch
# depth on either side to recover, so the compliance a channel adds grows with
# its depth-to-width ratio. Model: the ADDED compliance of every thinned
# station is multiplied by 1 + GROOVE_NOTCH_K * (channel depth / channel
# width), the depth read at the band's mid station on the grooved face. One
# constant, 0.60, puts the beam at +10.4 / +20.4 / +41.3 % on the three anchors
# (rms 3 % of the increment; pinned in tests/test_flex.py). Bending only — the
# torsional effect of a channel has no anchor and GJ is left as computed.
GROOVE_NOTCH_K = 0.60
# The same runs put the FEM raw stress peak at the channel roots at up to 1.20x
# the beam's net-section stress in the band (41.0 vs 34.2 MPa; 50.9 vs 45.7;
# 29.6 vs 31.7). 1.20 is the envelope of those three on a 1.4 mm mesh that does
# not resolve a 3 mm channel root, so it is a floor on the true concentration,
# applied to the thinned stations only.
GROOVE_STRESS_KT = 1.20


def torsion_compliance_factor(c_root_mm: float, span_mm: float) -> float:
    """3D torsional-compliance multiplier for a blade of this stubbiness.

    ≥ 1 always: the integrated 3D blade twists MORE than the Saint-Venant beam
    over every geometry measured. See the block comment above for provenance and
    the two competing mechanisms this single number integrates.
    """
    if span_mm <= 0.0:
        return 1.0 + TORSION_COMPLIANCE_A
    c_s = max(c_root_mm, 0.0) / span_mm
    return 1.0 + TORSION_COMPLIANCE_A / (
        1.0 + TORSION_COMPLIANCE_B * c_s**TORSION_COMPLIANCE_N)


# Station resolution for the FinParams wrapper: beam double-integrals are
# converged well below the model error at 40 stations, still milliseconds.
_N_STATIONS = 40
_N_FOIL_POINTS = 80


@dataclass(frozen=True)
class SectionMech:
    """Numeric mechanical properties of one station's solid section (mm)."""

    area_mm2: float
    i_mm4: float  # bending inertia about the chordwise neutral axis
    j_mm4: float  # torsion constant (strip formula, solid thin section)
    x_c_mm: float  # chordwise area centroid, local (from the LE)
    y_max_mm: float  # extreme-fibre distance from the neutral axis


def section_mech(upper: np.ndarray, lower: np.ndarray) -> SectionMech:
    """Section properties from the actual foil polygon (thin-strip integration).

    Bending inertia about the chordwise neutral axis (the fin bends in y)
    with the neutral-axis offset resolved numerically — flat-inside and
    grooved sections are asymmetric, so ȳ ≠ 0 [GT97]. The torsion constant
    uses the solid-thin-section strip formula J = (1/3)∫t(x)³dx, valid for
    t/c ≤ 0.15 [BAH96, Roa01]; note this is NOT the polar moment, which
    grossly overestimates torsional stiffness of non-circular sections.
    """
    xs = upper[:, 0]
    y_up = upper[:, 1]
    y_lo = np.interp(xs, lower[:, 0], lower[:, 1])
    t = y_up - y_lo
    area = float(np.trapezoid(t, xs))
    x_c = float(np.trapezoid(xs * t, xs) / max(area, 1e-12))
    y_bar = float(np.trapezoid(0.5 * (y_up + y_lo) * t, xs) / max(area, 1e-12))
    i_xx = float(np.trapezoid(((y_up - y_bar) ** 3 - (y_lo - y_bar) ** 3) / 3.0, xs))
    j = float(np.trapezoid(t**3, xs) / 3.0)
    y_max = float(max(np.max(np.abs(y_up - y_bar)), np.max(np.abs(y_lo - y_bar))))
    return SectionMech(area, i_xx, j, x_c, y_max)


@dataclass(frozen=True)
class FlexReport:
    """Tier-0 flex answers for one blade at one operating point.

    twist_deg is the local incidence change Δα(z) (rake coupling + direct
    torsion); negative = washout. lift_knockdown is ΔCL/CL from that
    washout, closed with the hydro lift slope — negative = lift lost.
    stress_groove_mpa is None when the fin has no grooves.

    Roll-augmented case (#23): stress_max_roll_mpa is the worst-station bending
    stress under the STEADY peak load PLUS the roll-transient increment (a roll
    rate p_design adds Δα(z) = p·z/U, clipped at the section stall — see
    flex_solve). It equals stress_max_mpa when no roll rate is supplied. The
    gate takes the WORSE of the two (stress_margin vs stress_margin_roll).
    root_moment_roll_nm / root_shear_roll_n are the combined-case root bending
    moment and shear (the reactions the tab gate resolves, fingen.sizing).
    """

    z_mm: np.ndarray
    deflection_mm: np.ndarray
    twist_deg: np.ndarray
    tip_deflection_mm: float
    tip_twist_deg: float
    lift_knockdown: float  # ΔCL/CL, dimensionless fraction
    f_wet_hz: float  # Rayleigh wet fundamental (added mass included)
    divergence_speed_ms: float  # strip-theory torsional divergence [BAH96]
    i_root_mm4: float  # base-section bending inertia (validation handle)
    stress_root_mpa: float
    stress_max_mpa: float
    z_stress_max_mm: float  # station of the critical bending section
    stress_groove_mpa: float | None
    allow_mpa: float
    stress_max_roll_mpa: float  # worst-station stress, steady+roll-transient (#23)
    root_moment_roll_nm: float  # combined-case root bending moment (tab gate)
    root_shear_roll_n: float  # combined-case root shear / total side force (tab gate)

    @property
    def stress_margin(self) -> float:
        """Allowable / worst-station bending stress (< 1 means overstressed)."""
        return self.allow_mpa / max(self.stress_max_mpa, 1e-12)

    @property
    def stress_margin_roll(self) -> float:
        """Allowable / worst-station stress under the steady+roll-transient case
        (#23). Equals stress_margin when no roll rate was supplied."""
        return self.allow_mpa / max(self.stress_max_roll_mpa, 1e-12)


def _cumtrapz(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Cumulative trapezoid from x[0], same length as x (starts at 0)."""
    return np.concatenate(([0.0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(x))))


def flex_solve(z_mm: np.ndarray, chord_mm: np.ndarray, x_le_mm: np.ndarray,
               sections: Sequence[tuple[np.ndarray, np.ndarray]],
               e_mpa: float, force_n: float, speed: float, lift_slope: float, *,
               nu: float = POISSON,
               load: Callable[[np.ndarray], np.ndarray] | None = None,
               rho_struct: float = RHO_PRINT, rho_fluid: float = RHO_SEAWATER,
               allow_mpa: float = _MATERIAL_ALLOW_MPA["pet-cf"],
               groove_band_mm: tuple[float, float] | None = None,
               p_design_rad_s: float = 0.0,
               stall_alpha_rad: float = math.inf,
               plain_sections: Sequence[tuple[np.ndarray, np.ndarray]] | None = None,
               groove_notch_factor: float = 1.0,
               couple: Callable[[np.ndarray], np.ndarray] | None = None,
               load_abs: Callable[[np.ndarray], np.ndarray] | None = None,
               root_factor: float | None = None,
               torsion_factor: float | None = None,
               rake_factor: float = 1.0) -> FlexReport:
    """Core solve on station arrays (root at z_mm[0], free tip at z_mm[-1]).

    couple(z_mm) is a distributed pitching couple in N·m per metre of span,
    nose-up positive (toward more incidence): a section's own moment about its
    quarter chord, cm·q·c², which twists a cambered blade even where it carries
    no lift. It is NOT normalized. None leaves the torque as the lift at the
    quarter chord alone (the tier-0 assumption).
    load_abs(z_mm) is the lateral load itself in N per metre of span, signed and
    used as it is (a lattice's strip loads); `load` is then ignored and force_n,
    which may have either sign, is only the reference of lift_knockdown.
    root_factor and torsion_factor replace the two calibrated 3-D compliance
    factors (1.0 = the raw beam); None keeps the calibrations. rake_factor
    multiplies the rake term of the incidence change (the bending slope resolved
    along the swept elastic axis). `fingen.aeroelastic` sets all three from its
    own anchoring on loads spread along the span; the gates use the defaults.

    sections are (upper, lower) polygons per station in local mm (the
    section_points convention). load(z_mm) overrides the spanwise shape of
    the lateral load (any positive scale — it is normalized so the total is
    force_n); the default w ∝ c(z) is the uniform-CL assumption. lift_slope
    is the 3D dCL/dα per radian (hydro's DATCOM value) used for the washout
    knockdown and the divergence strip estimate.

    Roll-augmented stress (#23): a roll rate p_design_rad_s adds the spanwise
    incidence Δα(z) = p·z/U — the same rolling kinematics fingen.roll damps —
    which loads the outer span harder in a rail-to-rail transient. Each section
    is clipped at stall_alpha_rad (its stall break), so a station already near
    stall takes no extra load. The extra distributed load q·c·a·Δα_eff is added
    on top of the steady distribution and a second bending pass gives
    stress_max_roll_mpa; p_design_rad_s = 0 reproduces the steady case exactly.

    Grooves: `plain_sections` are the same stations WITHOUT channel thinning.
    Given them, the bending compliance a thinned station adds over its plain
    twin is multiplied by `groove_notch_factor`, and the bending stress at
    thinned stations by GROOVE_STRESS_KT (module GROOVE CALIBRATION). Omitted,
    the sections are taken as they are.
    """
    z_mm = np.asarray(z_mm, dtype=float)
    chord_mm = np.asarray(chord_mm, dtype=float)
    x_le_mm = np.asarray(x_le_mm, dtype=float)
    if not (len(z_mm) == len(chord_mm) == len(x_le_mm) == len(sections)):
        raise ValueError("z, chord, x_le and sections must have equal length")
    if len(z_mm) < 5:
        raise ValueError(f"need at least 5 stations, got {len(z_mm)}")
    if np.any(np.diff(z_mm) <= 0.0):
        raise ValueError("z stations must be strictly increasing (root to tip)")
    if (force_n <= 0.0 and load_abs is None) or speed <= 0.0:
        raise ValueError(f"force_n {force_n} and speed {speed} must be positive")

    mech = [section_mech(u, lo) for u, lo in sections]
    z = z_mm * 1e-3
    chord = chord_mm * 1e-3
    span = float(z[-1] - z[0])
    area_m2 = np.array([m.area_mm2 for m in mech]) * 1e-6
    i_m4 = np.array([m.i_mm4 for m in mech]) * 1e-12
    j_m4 = np.array([m.j_mm4 for m in mech]) * 1e-12
    y_max = np.array([m.y_max_mm for m in mech]) * 1e-3
    x_ea = (x_le_mm + np.array([m.x_c_mm for m in mech])) * 1e-3
    x_cp = (x_le_mm + X_CP_FRAC * chord_mm) * 1e-3
    e_pa = e_mpa * 1e6
    # Effective bending stiffness: the 3D root-compliance knockdown (module
    # header) softens the beam; internal actions M, V stay equilibrium-exact.
    if root_factor is None:
        root_factor = 1.0 + ROOT_COMPLIANCE_SLOPE * float(chord[0] / span)
    ei = e_pa * i_m4 / root_factor
    thinned = np.zeros(len(z_mm), dtype=bool)
    if plain_sections is not None:
        if len(plain_sections) != len(sections):
            raise ValueError("plain_sections must match sections station for station")
        i_plain = np.array([section_mech(u, lo).i_mm4 for u, lo in plain_sections]) * 1e-12
        thinned = i_m4 < i_plain * (1.0 - 1e-9)
        ei_plain = e_pa * i_plain / root_factor
        ei = np.where(thinned,
                      1.0 / (1.0 / ei_plain + groove_notch_factor * (1.0 / ei - 1.0 / ei_plain)),
                      ei)
    # Torsion carries its OWN 3D compliance factor, not root_factor: the two are
    # numerically close on a typical side fin (1.49 vs 1.49) but they are
    # different calibrations of different physics — bending's grows with c/s,
    # torsion's SHRINKS with it (see torsion_compliance_factor). Sharing the
    # bending slope would be right at c/s ≈ 0.9 and wrong at both ends.
    if torsion_factor is None:
        torsion_factor = torsion_compliance_factor(float(chord[0]), float(span))
    gj = e_pa / (2.0 * (1.0 + nu)) * j_m4 / torsion_factor

    # Distributed lateral load, scaled so the resultant equals force_n.
    if load_abs is not None:
        w = np.asarray(load_abs(z_mm), dtype=float)
    else:
        shape = np.asarray(load(z_mm), dtype=float) if load is not None else chord
        w = shape * (force_n / float(np.trapezoid(shape, z)))

    # Cantilever internal actions, integrated from the free tip (V, M, T all
    # vanish there by construction) [GT97].
    v = float(np.trapezoid(w, z)) - _cumtrapz(w, z)
    moment = float(np.trapezoid(v, z)) - _cumtrapz(v, z)
    theta = _cumtrapz(moment / ei, z)  # bending slope dδ/dz
    delta = _cumtrapz(theta, z)

    # Rake coupling: local elastic-axis sweep from the centroid locus. An
    # unswept axis gives sinΛ_e = 0 and therefore zero bend-induced twist.
    # The locus is smoothed by a chord-weighted cubic before differentiating:
    # inside the tip lobe the raw locus curls forward (the LE keeps only a
    # small share of the lobe narrowing — a planform-construction detail on
    # millimetre chords carrying no load), and a raw local gradient would let
    # that artifact dominate the reported tip twist through sinΛ_e.
    axis_fit = np.polynomial.Polynomial.fit(z, x_ea, 3, w=chord)
    lambda_e = np.arctan(axis_fit.deriv()(z))
    # Direct torsion: sectional lift at c/4, reacted at the elastic axis;
    # m > 0 (axis aft of the load) is nose-up, i.e. +Δα [BAH96].
    m_span = w * (x_ea - x_cp)
    if couple is not None:
        m_span = m_span + np.asarray(couple(z_mm), dtype=float)
    torque = float(np.trapezoid(m_span, z)) - _cumtrapz(m_span, z)
    dalpha = -rake_factor * theta * np.sin(lambda_e) + _cumtrapz(torque / gj, z)

    # Washout-corrected lift knockdown: ΔCL = a·∫Δα·c dz / S against the
    # rigid CL = F/(qS) — both share qS, so the ratio is load-independent
    # only through δ ∝ F; report at this operating point.
    s_ref = float(np.trapezoid(chord, z))
    q = 0.5 * rho_fluid * speed**2
    dcl = lift_slope * float(np.trapezoid(dalpha * chord, z)) / s_ref
    cl_ref = force_n / (q * s_ref)
    knockdown = dcl / cl_ref if abs(cl_ref) > 1e-9 else 0.0

    # Rayleigh quotient on the static bending shape: 2U = ∫M²/EI dz,
    # 2T = ω²∫μδ² dz with μ = structural + flat-plate added mass πρ_w(c/2)²
    # per unit span [BAH96] — the added mass dominates thin blades and is
    # what separates f_wet from the in-air tap test.
    mu = rho_struct * area_m2 + rho_fluid * math.pi * chord**2 / 4.0
    omega2 = float(np.trapezoid(moment**2 / ei, z) / np.trapezoid(mu * delta**2, z))
    f_wet = math.sqrt(omega2) / (2.0 * math.pi)

    # Torsional divergence, strip theory with the assumed fundamental mode
    # φ = sin(πz/2s): q_D = ∫GJφ'² / ∫a·c·e·φ² (e = ea−cp arm; c²·(e/c)
    # = c·e). Reduces to the classic (π/2s)²GJ/(c²e'a) uniform result
    # [BAH96]. Sweep is neglected — washout on swept-back fins raises the
    # true divergence speed, so this reads conservative for raked fins.
    psi = np.sin(0.5 * math.pi * (z - z[0]) / span)
    dpsi = 0.5 * math.pi / span * np.cos(0.5 * math.pi * (z - z[0]) / span)
    aero = float(np.trapezoid(lift_slope * chord * (x_ea - x_cp) * psi**2, z))
    if aero > 0.0:
        q_div = float(np.trapezoid(gj * dpsi**2, z)) / aero
        u_div = math.sqrt(2.0 * q_div / rho_fluid)
    else:
        u_div = math.inf  # elastic axis at/ahead of the cp: no divergence

    # Bending stress per station σ = M·y_max/I [GT97]; the critical section
    # of a grooved fin is usually inside the band (nearly the root moment
    # against a disproportionate modulus cut — docs/PHYSICS.md §5b).
    kt = np.where(thinned, GROOVE_STRESS_KT, 1.0)
    sigma_mpa = kt * moment * y_max / np.maximum(i_m4, 1e-18) / 1e6
    i_max = int(np.argmax(sigma_mpa))
    groove_mpa = None
    if groove_band_mm is not None:
        in_band = (z_mm >= groove_band_mm[0]) & (z_mm <= groove_band_mm[1])
        groove_mpa = float(np.max(sigma_mpa[in_band])) if np.any(in_band) else 0.0

    # Roll-augmented case (#23): a rail-to-rail roll rate p_design adds the
    # spanwise incidence Δα(z) = p·z/U (the same rolling kinematics fingen.roll
    # damps) on top of the steady peak distribution. Δα is capped at the section
    # stall angle stall_alpha_rad: a strip cannot make more than its stall-limited
    # extra lift from the roll sweep. (The clip is against the section stall
    # rather than the headroom above the steady peak, because that "peak" is a
    # transient STRUCTURAL fiction — CL well past attached flow, sizing.py — so
    # the roll increment is bounded by the strip's own stall-limited lift.) The
    # extra load q·c·a·Δα_eff biases toward the tip and raises the root moment;
    # p_design = 0 leaves w unchanged, so the combined case reproduces the steady
    # case bit-for-bit.
    if p_design_rad_s > 0.0:
        dalpha_roll = p_design_rad_s * z / speed  # Δα(z) = p·z/U
        dalpha_eff = np.minimum(dalpha_roll, stall_alpha_rad)
        w_roll = w + q * chord * lift_slope * dalpha_eff
    else:
        w_roll = w
    v_roll = float(np.trapezoid(w_roll, z)) - _cumtrapz(w_roll, z)
    moment_roll = float(np.trapezoid(v_roll, z)) - _cumtrapz(v_roll, z)
    sigma_roll_mpa = kt * moment_roll * y_max / np.maximum(i_m4, 1e-18) / 1e6

    return FlexReport(
        z_mm=z_mm,
        deflection_mm=delta * 1e3,
        twist_deg=np.degrees(dalpha),
        tip_deflection_mm=float(delta[-1] * 1e3),
        tip_twist_deg=float(math.degrees(dalpha[-1])),
        lift_knockdown=knockdown,
        f_wet_hz=f_wet,
        divergence_speed_ms=u_div,
        i_root_mm4=mech[0].i_mm4,
        stress_root_mpa=float(sigma_mpa[0]),
        stress_max_mpa=float(sigma_mpa[i_max]),
        z_stress_max_mm=float(z_mm[i_max]),
        stress_groove_mpa=groove_mpa,
        allow_mpa=allow_mpa,
        stress_max_roll_mpa=float(np.max(sigma_roll_mpa)),
        root_moment_roll_nm=float(moment_roll[0]),
        root_shear_roll_n=float(v_roll[0]),
    )


@dataclass(frozen=True)
class FlexInputs:
    """What `flex_solve` needs of one blade in one material, built once."""

    z_mm: np.ndarray
    chord_mm: np.ndarray
    x_le_mm: np.ndarray
    sections: list
    e_mpa: float
    lift_slope: float
    allow_mpa: float
    groove_band_mm: tuple[float, float] | None
    stall_alpha_rad: float
    plain_sections: list | None
    groove_notch_factor: float

    def solve(self, force_n: float, speed: float, **kw) -> FlexReport:
        """`flex_solve` on these inputs; keyword arguments are passed through
        (load, couple, p_design_rad_s)."""
        return flex_solve(self.z_mm, self.chord_mm, self.x_le_mm, self.sections, self.e_mpa,
                          force_n, speed, self.lift_slope, allow_mpa=self.allow_mpa,
                          groove_band_mm=self.groove_band_mm,
                          stall_alpha_rad=self.stall_alpha_rad,
                          plain_sections=self.plain_sections,
                          groove_notch_factor=self.groove_notch_factor, **kw)


def flex_inputs(fin: FinParams, material: str = "pet-cf",
                e_mpa: float | None = None) -> FlexInputs:
    """Stations, sections and material of a fingen blade for `flex_solve`.

    Stations come from the outline's chord schedule with the groove stations
    injected (channel edges/centers), and each station's section reuses the
    loft's spanwise thickness schedule and groove thinning — a grooved fin
    automatically gets its softened band and its groove-band stress check.
    e_mpa overrides the material card's modulus (see the module CALIBRATION NOTE).
    The section stall clip of the roll case comes from the fin's own effective
    AR (hydro.stall_alpha_deg)."""
    if material not in _MATERIAL_ALLOW_MPA:
        raise ValueError(f"material {material!r} not in {sorted(_MATERIAL_ALLOW_MPA)}")
    # Default modulus from the datasheet card (in-plane flexural, fingen.materials);
    # an explicit e_mpa (e.g. the bench-measured effective modulus) overrides it.
    e = get_card(material).e_mpa if e_mpa is None else e_mpa
    settings = GenSettings(n_stations=_N_STATIONS, n_foil_points=_N_FOIL_POINTS)
    stations = chord_schedule(fin.outline, settings, tip_chord_min=settings.cap_chord,
                              extra_z=groove_station_z(fin))
    sections = []
    for st in stations:
        thin_outer, thin_inner = _groove_thins(fin, st.z, st.chord)
        sections.append(section_points(fin.foil, st.chord,
                                       thickness_ratio=_thickness_at(fin, st.z),
                                       n_points=settings.n_foil_points,
                                       thin_outer=thin_outer, thin_inner=thin_inner))
    slope, ar_eff = lift_curve_slope(fin)
    stall_rad = math.radians(stall_alpha_deg(ar_eff))
    band, plain, notch = None, None, 1.0
    if fin.grooves.count:
        g = fin.grooves
        z0 = g.span_start * fin.outline.depth - 0.5 * g.width
        band = (z0, z0 + (g.count - 1) * g.pitch + g.width)
        plain = [section_points(fin.foil, st.chord, thickness_ratio=_thickness_at(fin, st.z),
                                n_points=settings.n_foil_points) for st in stations]
        # Channel depth on the grooved (outer) face at the band's mid station.
        k_mid = int(np.argmin([abs(st.z - 0.5 * (band[0] + band[1])) for st in stations]))
        depth_mm = g.depth_ratio * float(np.max(plain[k_mid][0][:, 1]))
        notch = 1.0 + GROOVE_NOTCH_K * depth_mm / g.width
    return FlexInputs(z_mm=np.array([st.z for st in stations]),
                      chord_mm=np.array([st.chord for st in stations]),
                      x_le_mm=np.array([st.x_le for st in stations]),
                      sections=sections, e_mpa=e, lift_slope=slope,
                      allow_mpa=_MATERIAL_ALLOW_MPA[material], groove_band_mm=band,
                      stall_alpha_rad=stall_rad, plain_sections=plain,
                      groove_notch_factor=notch)


def flex_report(fin: FinParams, force_n: float, speed: float,
                material: str = "pet-cf", e_mpa: float | None = None,
                p_design_rad_s: float = 0.0, **beam: float) -> FlexReport:
    """Tier-0 flex of a fingen blade under force_n at boat-speed `speed` [m/s]
    (inputs: `flex_inputs`). p_design_rad_s adds the roll-transient stress case (#23).
    `beam` is `flex_solve`'s three 3-D factors (root_factor, torsion_factor, rake_factor)
    where the caller has an anchoring of its own (`aeroelastic.BEAM`)."""
    return flex_inputs(fin, material, e_mpa).solve(force_n, speed,
                                                   p_design_rad_s=p_design_rad_s, **beam)
