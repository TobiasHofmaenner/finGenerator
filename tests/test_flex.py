"""Tier-0 flex model against the [Zar14] measurements and the CalculiX tier.

The money anchor is the Zarruk Type I stainless hydrofoil
(bench/zarruk/geometry.md): measured dimensionless tip deflection
δ' = δ·E·I/(F·s³) = 0.204, independent of α and Re — a pure test of the
structural model with the hydrodynamics divided out. The CalculiX demo
(scripts/fem_demo.py: 1.19 mm at a 74 N resultant) pins the stubby end.
Both anchors calibrate the root-compliance slope in fingen.flex — treat
these tests as regression pins on that calibration.
"""

import math

import numpy as np
import pytest

from fingen.flex import flex_report, flex_solve, section_mech
from fingen.foil import section_points
from fingen.hydro import RHO_SEAWATER
from fingen.materials import get_card
from fingen.params import FinParams, FoilFamily, FoilParams, GrooveParams

# [Zar14] Type I geometry and Table 2 properties (bench/zarruk/geometry.md).
SPAN = 300.0  # mm
C_ROOT, C_TIP = 120.0, 60.0  # mm, taper ratio 0.5
E_STEEL = 193000.0  # MPa, 316L
I_TABLE = 5956.0  # mm⁴, their base-section bending inertia
DELTA_PRIME = 0.204  # measured δ', Type I SS mean (Fig. 18)
F_WET = 62.0  # Hz, Type I SS first mode in water
FORCE = 600.0  # N — arbitrary: δ' and f_wet are load-independent

FEM_TIP_MM = 1.19  # CalculiX demo max |u| on the default side fin
FEM_FORCE_N = 74.0  # its pressure-patch resultant


def _zarruk_arrays(n: int = 61):
    """Type I as station arrays: trapezoid, NACA0009 sections, unswept
    elastic axis (x_le chosen so the centroid locus is exactly vertical)."""
    z = np.linspace(0.0, SPAN, n)
    chord = C_ROOT + (C_TIP - C_ROOT) * z / SPAN
    foil = FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=0.09,
                      te_thickness=0.4)  # thinnest printable TE ≈ their 0.2%c
    sections = [section_points(foil, c, n_points=120) for c in chord]
    frac = section_mech(*sections[0]).x_c_mm / chord[0]
    return z, chord, -frac * chord, sections


def _load_c43(z_mm: np.ndarray) -> np.ndarray:
    """Linear spanwise loading with centroid at 0.43·span — where our CFD of
    this foil puts the lift centroid (Schrenk-like, between the trapezoid's
    0.444 and the elliptic 0.424)."""
    return 1.0 - 0.5917 * (z_mm / SPAN)


def _zarruk_report(n: int = 61):
    z, chord, x_le, sections = _zarruk_arrays(n)
    # lift_slope ≈ Helmbold at the root-mirrored AR 6.67 (only the knockdown
    # and divergence numbers use it); tunnel water is fresh (ρ = 1000).
    return flex_solve(z, chord, x_le, sections, E_STEEL, FORCE, 6.7, 4.7,
                      load=_load_c43, rho_struct=7900.0, rho_fluid=1000.0)


def test_zarruk_dimensionless_deflection():
    rep = _zarruk_report()
    # Numeric section integration must reproduce their tabulated base
    # inertia (the +2% residual is the printable-TE wedge and quadrature).
    assert rep.i_root_mm4 == pytest.approx(I_TABLE, rel=0.10)
    d_prime = (rep.tip_deflection_mm * 1e-3) * (E_STEEL * 1e6) \
        * (rep.i_root_mm4 * 1e-12) / (FORCE * (SPAN * 1e-3) ** 3)
    # Measured 0.204, α- and Re-independent. The raw wetted-span beam gives
    # 0.164 (their clamp sits above the tunnel-ceiling plane, so the real
    # cantilever is softer); the calibrated root-compliance factor lands −2%.
    assert d_prime == pytest.approx(DELTA_PRIME, rel=0.15)
    # Same solve, same shape: Rayleigh + flat-plate added mass must hit the
    # measured in-water first mode (structural-only would be ~100 Hz).
    assert rep.f_wet_hz == pytest.approx(F_WET, rel=0.15)


def test_unswept_axis_no_twist():
    # Their metal foils showed no resolvable twist [Zar14 p.15]. With the
    # elastic axis exactly vertical the rake coupling is identically zero;
    # what remains is the small nose-up direct-torsion term — same sign as
    # the +0.6° they measured on CFRP00, the first blade soft enough to read.
    rep = _zarruk_report()
    assert 0.0 <= rep.tip_twist_deg < 0.15


def test_raked_fin_washes_out():
    # Default fin, 33° sweep, +y load: bending along the raked elastic axis
    # must dominate the nose-up torsion term — net twist NEGATIVE (washout),
    # and the washout must cost lift (knockdown fraction < 0).
    rep = flex_report(FinParams(), 74.0, 6.4)
    assert rep.tip_twist_deg < -0.1
    assert rep.lift_knockdown < 0.0


def test_fem_cross_check():
    # CalculiX C3D10 demo on this exact blade: 1.19 mm max |u| at 74 N
    # (uniform outer-face pressure ⇒ w ∝ c, our default load). The RAW
    # wetted-span beam reads ~1.5× too stiff for this stubby blade (root
    # warping/shear lag grow with c_root/span); the calibrated compliance
    # slope centers it — expect the beam slightly SOFT here (+1%), slightly
    # stiff on slender blades (Zarruk −2%).
    side = FinParams(foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    rep = flex_report(side, FEM_FORCE_N, 6.4, e_mpa=7000.0)
    assert rep.tip_deflection_mm == pytest.approx(FEM_TIP_MM, rel=0.25)


def test_default_fin_screening_bands():
    # Sanity corridor, not a measurement. The default blade is short, solid
    # and thick (bench stiffness ~60 N/mm) — its wet first mode sits near
    # 100 Hz, far above flexy commercial fins (~3.6 N/mm, O(10 Hz) [Krz24]);
    # the added-mass-loaded band 40–200 Hz flags unit bugs either way.
    # Divergence must clear the tow-in envelope top (15 m/s) with margin.
    rep = flex_report(FinParams(), 74.0, 6.4)
    assert 40.0 < rep.f_wet_hz < 200.0
    assert rep.divergence_speed_ms > 15.0
    assert rep.stress_margin > 1.0  # working load far below the allowable


def test_grooves_soften_and_relocate_critical_section():
    # [Els22/For24] bench result: the grooved blade is measurably softer.
    plain = flex_report(FinParams(), 74.0, 6.4)
    grooved_fin = FinParams(grooves=GrooveParams(count=6))
    grooved = flex_report(grooved_fin, 74.0, 6.4)
    assert grooved.tip_deflection_mm / plain.tip_deflection_mm > 1.05
    # The tier-0 groove-band stress check (closes the PHYSICS.md §4 TODO):
    # the critical bending station must fall INSIDE the band — near-root
    # moment against a section modulus cut that goes as thickness squared.
    g = grooved_fin.grooves
    band_lo = g.span_start * grooved_fin.outline.depth - 0.5 * g.width
    band_hi = band_lo + (g.count - 1) * g.pitch + g.width
    assert band_lo <= grooved.z_stress_max_mm <= band_hi
    assert grooved.stress_groove_mpa == pytest.approx(grooved.stress_max_mpa)
    assert grooved.stress_groove_mpa > grooved.stress_root_mpa
    assert plain.stress_groove_mpa is None


def _rect_flex_arrays(c_m: float, s_m: float, n: int = 61):
    """Constant-chord unswept blade as flex_solve arrays (root→tip)."""
    z = np.linspace(0.0, s_m * 1e3, n)
    chord = np.full(n, c_m * 1e3)
    foil = FoilParams(family=FoilFamily.SYMMETRIC, thickness_ratio=0.09, te_thickness=0.4)
    sections = [section_points(foil, c_m * 1e3, n_points=80) for _ in range(n)]
    return z, chord, np.zeros(n), sections


def test_roll_increment_root_moment_closed_form():
    # #23 closed form: for a rectangular blade the roll-transient increment adds
    # a distributed load Δw = q·c·a·(p·z/U); its root bending moment is
    #   ΔM_root = ∫₀ˢ Δw·z dz = q·c·a·(p/U)·s³/3.
    # Pinned against an independent literal by running p=0 (steady) and p>0 with
    # an unclipped stall, then differencing the reported combined root moment.
    c, s = 0.090, 0.130  # m
    z, chord, x_le, sections = _rect_flex_arrays(c, s)
    a = 2.0 * math.pi
    p, u = 6.0, 7.5
    steady = flex_solve(z, chord, x_le, sections, 5000.0, 300.0, u, a, p_design_rad_s=0.0)
    rolled = flex_solve(z, chord, x_le, sections, 5000.0, 300.0, u, a,
                        p_design_rad_s=p, stall_alpha_rad=100.0)  # huge stall = no clip
    q = 0.5 * RHO_SEAWATER * u**2
    expected_dm = q * c * a * (p / u) * s**3 / 3.0
    assert (rolled.root_moment_roll_nm - steady.root_moment_roll_nm) == pytest.approx(
        expected_dm, rel=1e-3)
    # p = 0 reproduces the steady case bit-for-bit; p > 0 (unclipped) adds load.
    assert steady.stress_max_roll_mpa == pytest.approx(steady.stress_max_mpa)
    assert rolled.stress_max_roll_mpa > rolled.stress_max_mpa
    # The combined root shear grows by ∫Δw dz = q·c·a·(p/U)·s²/2.
    assert (rolled.root_shear_roll_n - steady.root_shear_roll_n) == pytest.approx(
        q * c * a * (p / u) * s**2 / 2.0, rel=1e-3)


def test_roll_increment_clipped_at_section_stall():
    # Un-clipped mutation guard: with a roll rate large enough that Δα(z)=p·z/U
    # passes the section stall over the outer span, the clipped increment loads
    # LESS than the unclipped p·z/U would. Pin the clipped root-moment increment
    # against its closed form: for z < z* = α_stall·U/p the increment is p·z/U,
    # above it the flat α_stall, so
    #   ΔM = q·c·a·[(p/U)·z*³/3 + α_stall·(s² − z*²)/2].
    c, s = 0.090, 0.130  # m
    z, chord, x_le, sections = _rect_flex_arrays(c, s, n=201)
    a = 2.0 * math.pi
    p, u = 12.0, 6.0
    stall = math.radians(8.0)
    z_star = stall * u / p  # 0.070 m, inside (0, s)
    assert 0.0 < z_star < s
    clipped = flex_solve(z, chord, x_le, sections, 5000.0, 300.0, u, a,
                         p_design_rad_s=p, stall_alpha_rad=stall)
    unclipped = flex_solve(z, chord, x_le, sections, 5000.0, 300.0, u, a,
                           p_design_rad_s=p, stall_alpha_rad=100.0)
    steady = flex_solve(z, chord, x_le, sections, 5000.0, 300.0, u, a, p_design_rad_s=0.0)
    assert clipped.root_moment_roll_nm < unclipped.root_moment_roll_nm  # the clip bit
    q = 0.5 * RHO_SEAWATER * u**2
    expected_dm = q * c * a * ((p / u) * z_star**3 / 3.0 + stall * (s**2 - z_star**2) / 2.0)
    assert (clipped.root_moment_roll_nm - steady.root_moment_roll_nm) == pytest.approx(
        expected_dm, rel=2e-3)


def test_wrapper_material_and_modulus_paths():
    fin = FinParams()
    soft = flex_report(fin, 74.0, 6.4, e_mpa=3500.0)
    stiff = flex_report(fin, 74.0, 6.4, e_mpa=7000.0)
    # Deflection is linear in compliance (explicit e_mpa 3500 → 2× the 7000 run).
    assert soft.tip_deflection_mm == pytest.approx(2.0 * stiff.tip_deflection_mm)
    # With no override the default E is the pet-cf material card (fingen.materials,
    # the datasheet in-plane flexural modulus), not the 7000 placeholder.
    card_run = flex_report(fin, 74.0, 6.4, e_mpa=get_card("pet-cf").e_mpa)
    assert flex_report(fin, 74.0, 6.4).tip_deflection_mm == \
        pytest.approx(card_run.tip_deflection_mm)
    paht = flex_report(fin, 74.0, 6.4, material="paht-cf")
    # Derived from the CARD, not a literal: Elegoo X-Y 138 MPa, wet-derated for
    # PA12 (x0.85), times the IN-PLANE as-printed knockdown, over the structural
    # SF. In-plane because the blade is printed FLAT (bending tension within the
    # layer planes) — the old blanket 0.5 was the material's own Z/XY ratio and
    # double-counted anisotropy on a part oriented to avoid it.
    from fingen.sizing import STRUCTURAL_SF
    card = get_card("paht-cf")
    assert paht.allow_mpa == pytest.approx(
        card.strength_xy_mpa * 0.85 * card.as_printed_retention / STRUCTURAL_SF)
    with pytest.raises(ValueError):
        flex_report(fin, 74.0, 6.4, material="unobtainium")
    with pytest.raises(ValueError):
        flex_report(fin, -5.0, 6.4)


# --- 3D torsional-compliance anchor -------------------------------------------
# scripts/torsion_anchor.py, out/torsion-anchor.json: 12 CalculiX pure-couple
# runs over c_root/span 0.27-1.59. These are regression pins on that fit, in the
# same spirit as the bending anchors above.

def test_torsion_factor_matches_the_calculix_anchor_points():
    """The fit must reproduce the measured FEM ratios at the sweep's ends and
    at the geometry the bending anchor also used. Tolerance is the fit's own
    spread (max residual 0.041), not machine precision."""
    from fingen.flex import torsion_compliance_factor as f

    for c_root, span, measured in (
        (70.0, 260.0, 1.768),    # veryslender, c/s 0.27
        (95.0, 150.0, 1.659),    # mid,         c/s 0.63
        (110.0, 115.0, 1.420),   # default,     c/s 0.96 (the CalculiX bending anchor)
        (135.0, 85.0, 1.202),    # verystubby,  c/s 1.59
    ):
        assert f(c_root, span) == pytest.approx(measured, abs=0.045)


def test_torsion_factor_trends_opposite_to_bending():
    """The whole reason this is a separate calibration: bending's correction
    GROWS with c_root/span and torsion's SHRINKS. Sharing one constant would be
    right near c/s 0.9 and wrong at both ends."""
    from fingen.flex import ROOT_COMPLIANCE_SLOPE
    from fingen.flex import torsion_compliance_factor as f

    slender, stubby = f(80.0, 200.0), f(125.0, 100.0)
    assert slender > stubby, "torsional correction must shrink with stubbiness"
    bend_slender = 1.0 + ROOT_COMPLIANCE_SLOPE * (80.0 / 200.0)
    bend_stubby = 1.0 + ROOT_COMPLIANCE_SLOPE * (125.0 / 100.0)
    assert bend_stubby > bend_slender, "bending correction must grow with stubbiness"


def test_torsion_factor_stays_bounded_across_the_whole_search_box():
    """_SLIDER_BOUNDS lets the optimizer reach depth 40 / base 250, i.e.
    c/s = 6.25 — far outside the fitted 0.27-1.59. The linear fit that was
    marginally better in range returns NEGATIVE compliance there (zero crossing
    at c/s 3.85), which is why the saturating form was chosen. Guard the
    property that made the choice."""
    from fingen.flex import TORSION_COMPLIANCE_A
    from fingen.flex import torsion_compliance_factor as f

    for c_root, span in ((40.0, 300.0), (250.0, 40.0), (110.0, 115.0), (40.0, 40.0)):
        v = f(c_root, span)
        assert 1.0 <= v <= 1.0 + TORSION_COMPLIANCE_A + 1e-9, (c_root, span, v)
    assert f(0.0, 100.0) == pytest.approx(1.0 + TORSION_COMPLIANCE_A)
    assert f(110.0, 0.0) == pytest.approx(1.0 + TORSION_COMPLIANCE_A)  # no divide-by-zero


def test_torsion_correction_reaches_the_report_and_softens_twist():
    """End-to-end: the factor must actually change flex_report, not just exist.

    Softening GJ REDUCES washout magnitude on a raked blade — nose-down rake
    coupling minus a now-larger nose-up direct-torsion term — and lowers the
    divergence speed. Both directions are asserted because the washout one is
    counter-intuitive and was got wrong once by reasoning alone."""

    import fingen.flex as flex
    from fingen.params import FinParams, FoilFamily, FoilParams, OutlineParams

    fin = FinParams(outline=OutlineParams(depth=115.0, base=110.0, sweep=35.0),
                    foil=FoilParams(family=FoilFamily.FLAT_INSIDE))
    live = flex.flex_report(fin, 300.0, 7.5)

    # Recompute with the correction disabled, by neutralising the factor.
    orig = flex.torsion_compliance_factor
    flex.torsion_compliance_factor = lambda *_a, **_k: 1.0
    try:
        raw = flex.flex_report(fin, 300.0, 7.5)
    finally:
        flex.torsion_compliance_factor = orig

    assert live.divergence_speed_ms < raw.divergence_speed_ms
    assert abs(live.lift_knockdown) < abs(raw.lift_knockdown)
    assert live.divergence_speed_ms == pytest.approx(
        raw.divergence_speed_ms / math.sqrt(orig(110.0, 115.0)), rel=0.02)


# --------------------------------------------------------------------------
# Generation 3 — groove calibration against the first 3D check (bench/groove-fem)
# --------------------------------------------------------------------------

def _groove_fem_fin(name: str):
    import json
    from pathlib import Path

    from fingen.optimize import fin_from_dict

    path = Path(__file__).parents[1] / "bench/groove-fem" / f"{name}.json"
    return fin_from_dict(json.loads(path.read_text())["fin"])


@pytest.mark.parametrize("name, fem_softening", [
    ("g3-d035", 0.1088),      # 3 channels, depth 0.35: FEM tip deflection 5.567 vs 5.021 mm
    ("g6-d035", 0.1994),      # 6 channels, depth 0.35: 6.022 mm
    ("g6-d050", 0.4093),      # 6 channels, depth 0.50 from 30 % span: 7.076 mm
])
def test_groove_softening_matches_the_fem_anchors(name, fem_softening):
    # CalculiX at the blade's 317.7 N peak load (scripts/validate_fin_fem.py). The
    # uncorrected beam captured only 60-75 % of these (+7.4 / +15.0 / +24.5 %): a
    # channel is softer than its thinned section over its own width. One constant,
    # GROOVE_NOTCH_K, has to carry all three.
    from fingen.flex import flex_report

    plain = flex_report(_groove_fem_fin("plain"), 317.7, 8.5, material="ppa-cf")
    grooved = flex_report(_groove_fem_fin(name), 317.7, 8.5, material="ppa-cf")
    softening = grooved.tip_deflection_mm / plain.tip_deflection_mm - 1.0
    assert softening == pytest.approx(fem_softening, rel=0.08)


def test_groove_calibration_leaves_plain_blades_alone_and_scales_with_k(monkeypatch):
    import fingen.flex as flex_mod

    plain = _groove_fem_fin("plain")
    grooved = _groove_fem_fin("g6-d035")
    base = flex_mod.flex_report(plain, 317.7, 8.5, material="ppa-cf")
    with_k = flex_mod.flex_report(grooved, 317.7, 8.5, material="ppa-cf")
    monkeypatch.setattr(flex_mod, "GROOVE_NOTCH_K", 0.0)
    monkeypatch.setattr(flex_mod, "GROOVE_STRESS_KT", 1.0)
    assert flex_mod.flex_report(plain, 317.7, 8.5, material="ppa-cf").tip_deflection_mm == \
        base.tip_deflection_mm                              # no channels: bit-for-bit
    raw = flex_mod.flex_report(grooved, 317.7, 8.5, material="ppa-cf")
    assert raw.tip_deflection_mm / base.tip_deflection_mm - 1.0 == pytest.approx(0.150, abs=0.01)
    assert with_k.tip_deflection_mm > raw.tip_deflection_mm
    # the band stress carries the concentration factor, and only the band does
    assert with_k.stress_groove_mpa == pytest.approx(1.20 * raw.stress_groove_mpa, rel=1e-9)
    assert with_k.stress_root_mpa == pytest.approx(raw.stress_root_mpa, rel=1e-9)
    assert with_k.stress_groove_mpa == pytest.approx(41.0, rel=0.05)   # FEM raw peak
