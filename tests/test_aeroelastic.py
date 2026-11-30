"""The lattice and the beam solved together (fingen.aeroelastic)."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from fingen import aeroelastic, bladehydro, lattice
from fingen.params import FinParams, FoilFamily, FoilParams, OutlineParams

SPEED = 8.5


def _fin(sweep: float = 26.0, family: FoilFamily = FoilFamily.CAMBERED) -> FinParams:
    foil = FoilParams(family=family, thickness_ratio=0.09,
                      camber_ratio=0.04 if family is FoilFamily.CAMBERED else 0.0)
    return FinParams(outline=OutlineParams(depth=130.0, base=105.0, sweep=sweep), foil=foil)


def test_a_turned_strip_is_a_turned_blade():
    # the sign and size of `twisted`: one degree on every strip is one degree of incidence
    fin = _fin()
    blade, polars = bladehydro._context(fin, round(SPEED * 1e3), "v1")
    one = np.full(len(blade.z_mid), np.radians(1.0))
    a = lattice.solve_viscous([blade], polars, SPEED, 5.0,
                              mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH).loads["blade"]
    b = lattice.solve_viscous([aeroelastic.twisted(blade, one)], polars, SPEED, 4.0,
                              mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH).loads["blade"]
    assert b.cl == pytest.approx(a.cl, rel=2e-3)


def test_a_stiff_blade_is_the_rigid_one():
    fin = _fin()
    a, cl = bladehydro.knee(fin, SPEED, "v1")
    af, clf = aeroelastic.knee(fin, SPEED, e_mpa=1e9)
    assert af == pytest.approx(a, abs=1e-3)
    assert clf == pytest.approx(cl, rel=1e-4)
    p = aeroelastic.flexed_point(fin, SPEED, 6.0, e_mpa=1e9)
    assert p.converged
    assert np.max(np.abs(p.twist_deg)) < 1e-3


def test_converged_and_independent_of_the_relaxation():
    fin = _fin()
    a = aeroelastic.flexed_point(fin, SPEED, 6.0, material="pet-cf")
    b = aeroelastic.flexed_point(fin, SPEED, 6.0, material="pet-cf", relax=0.4)
    assert a.converged and b.converged
    assert np.allclose(a.twist_deg, b.twist_deg, atol=0.01)
    assert a.force_n == pytest.approx(b.force_n, rel=1e-3)


def test_the_flexed_blade_keeps_a_lift_line():
    # attached and static: the coupled system is linear in the incidence
    fin = _fin()
    f2, f4, f6 = (aeroelastic.flexed_point(fin, SPEED, a, material="pet-cf").force_n
                  for a in (2.0, 4.0, 6.0))
    assert f4 == pytest.approx(0.5 * (f2 + f6), rel=5e-3)


def test_a_raked_blade_twists_off_under_load_and_softer_twists_more():
    fin = _fin(sweep=30.0)
    stiff = aeroelastic.flexed_point(fin, SPEED, 8.0, material="ppa-cf")
    soft = aeroelastic.flexed_point(fin, SPEED, 8.0, material="pet-cf")
    assert stiff.twist_deg[-1] < 0.0
    assert soft.twist_deg[-1] < stiff.twist_deg[-1]
    assert soft.report.tip_deflection_mm > stiff.report.tip_deflection_mm


def test_camber_twists_the_blade_where_it_carries_no_lift():
    # the section's own moment: a cambered blade at its zero-lift angle is turned nose
    # down by the stream alone, a symmetric one is not
    cambered = _fin()
    _, a0, _ = bladehydro.lift_curve(cambered, SPEED, "v1")
    p = aeroelastic.flexed_point(cambered, SPEED, a0, material="pet-cf")
    assert p.twist_deg[-1] < -0.2
    symmetric = _fin(family=FoilFamily.SYMMETRIC)
    s = aeroelastic.flexed_point(symmetric, SPEED, 0.0, material="pet-cf")
    assert abs(s.twist_deg[-1]) < 0.02
    assert abs(s.force_n) < 0.5


def test_twisting_off_moves_the_knee_to_a_larger_angle():
    fin = _fin(sweep=30.0)
    a, _ = bladehydro.knee(fin, SPEED, "v1")
    af, _ = aeroelastic.knee(fin, SPEED, material="pet-cf")
    assert af > a


def test_point_is_cached_context_untouched():
    # the coupled solve turns a copy of the blade; the rigid context stays as it was
    fin = _fin()
    before = bladehydro.point(fin, SPEED, 6.0, "v1")[0].cl
    aeroelastic.flexed_point(fin, SPEED, 6.0, material="pet-cf")
    blade, _ = bladehydro._context(fin, round(SPEED * 1e3), "v1")
    assert dataclasses.is_dataclass(blade)
    assert bladehydro.point(fin, SPEED, 6.0, "v1")[0].cl == before
