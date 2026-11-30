"""The blade under its own load: the lattice and the beam solved together.

`fingen.flex` bends and twists a blade under a load whose shape it assumes (lift in
proportion to the chord, at the quarter chord), and the lattice (`fingen.lattice`,
`fingen.bladehydro`) sees the blade as moulded. Here each feeds the other until they
agree: the lattice's strip loads and the sections' own moments drive the beam, the
incidence change the beam returns per station (rake coupling plus torsion) turns the
lattice's strips, and the loads are read again.

Static and attached only. While every strip is on its line the coupled system is linear
in the incidence, so a flexed blade still has a lift line and the knee is read off two
solves as for the rigid one (`knee`). Nothing here knows the blade's motion: no added
mass, no damping, no oscillation. The beam is `fingen.flex`'s with its three 3-D factors
set here (BEND_FACTOR, TORSION_FACTOR, RAKE_FACTOR), anchored on finite-element models
under this kind of load. Those models are isotropic and clamped across the whole root; a
print is neither isotropic nor held that way, and no printed blade has been measured, so
every number from this module is a model's reading of the blade, not a measurement.
"""

from __future__ import annotations

import dataclasses
import math
from dataclasses import dataclass

import numpy as np

from fingen import bladehydro, flex, lattice
from fingen.hydro import RHO_SEAWATER
from fingen.lattice import Blade, ViscousLoads
from fingen.params import FinParams

# The beam's 3-D factors under loads spread along the span, as a fin carries them
# (bench/flex-coupled/: thirteen blades, two finite-element cases each, read slab by slab
# against the raw beam). `fingen.flex` has 1.2-1.7 on bending and 1.3-1.8 on torsion, from
# a uniform-pressure demo read at the tip and from tip couples; under a spread load the
# raw beam is nearly right. With these three the beam is within 16 % of the finite-element
# deflection on every blade (mean -1 %) and within 0.25 deg of its tip twist on the
# fin-shaped ones (root chord over depth 0.7-1.0); a blade twice as slender is off by more.
BEND_FACTOR = 1.09      # bending compliance over the raw beam's
TORSION_FACTOR = 1.03   # torsional compliance over the raw beam's
RAKE_FACTOR = 0.87      # the rake term over (softened bending slope x sin of the axis sweep)
BEAM = {"root_factor": BEND_FACTOR, "torsion_factor": TORSION_FACTOR,
        "rake_factor": RAKE_FACTOR}

RELAX = 0.7             # share of each new twist taken; 1.0 also converges on the shipped fins
TOL_DEG = 0.002         # largest change of a strip's twist between two passes
MAX_ITER = 40


@dataclass(frozen=True)
class FlexedPoint:
    """One blade at one speed and own incidence, in equilibrium with its own load."""

    loads: ViscousLoads
    twist_deg: np.ndarray         # (nz,) incidence change per strip; negative = twists off
    deflection_mm: np.ndarray     # (nz,) lateral deflection at the strips
    report: flex.FlexReport       # the beam at the converged load
    force_n: float                # lift across the flow at that point
    iterations: int
    converged: bool


def twisted(blade: Blade, twist_rad: np.ndarray) -> Blade:
    """`blade` with every strip's panels turned about the span by its own angle
    (positive = more incidence for a flow onto the inside face, as `bladehydro.point`
    counts it). Small angles: the panels keep their places, their normals turn."""
    t = np.asarray(twist_rad, dtype=float)[blade.strip]
    n = blade.normal.copy()
    n[:, 0] = blade.normal[:, 0] * np.cos(t) + blade.normal[:, 1] * np.sin(t)
    n[:, 1] = -blade.normal[:, 0] * np.sin(t) + blade.normal[:, 1] * np.cos(t)
    return dataclasses.replace(blade, normal=n)


def flexed_point(fin: FinParams, speed: float, alpha_deg: float, *,
                 material: str = "pet-cf", e_mpa: float | None = None, table: str = "v1",
                 relax: float = RELAX, tol_deg: float = TOL_DEG,
                 max_iter: int = MAX_ITER) -> FlexedPoint:
    """The blade alone at its own incidence `alpha_deg`, flexed by the load it makes.

    Each pass: the lattice on the twisted strips (every strip on its section polar),
    then the beam under those strip loads and the sections' moments about their quarter
    chords, then the beam's incidence change back onto the strips."""
    blade, polars = bladehydro._context(fin, round(speed * 1e3), table)
    pol = polars["blade"]
    inp = flex.flex_inputs(fin, material, e_mpa)
    q = 0.5 * RHO_SEAWATER * speed**2
    z_strip = blade.z_mid * 1e3
    area = blade.area
    twist = np.zeros(len(z_strip))
    decamber = None
    rep, loads, converged, passes = None, None, False, 0
    while passes < max_iter:
        passes += 1
        sol = lattice.solve_viscous([twisted(blade, twist)], polars, speed, alpha_deg,
                                    mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH,
                                    decamber0=decamber)
        decamber, loads = sol.decamber, sol.loads["blade"]
        w = loads.cl_local * q * blade.chord                       # N per metre of span
        cm = np.array([p.cm_at(a) for p, a in zip(pol, loads.alpha_eff_deg, strict=True)])
        m0 = cm * q * blade.chord**2                               # N·m per metre, nose-up +
        force = loads.cl * q * area
        rep = inp.solve(force, speed, load_abs=lambda z, w=w: np.interp(z, z_strip, w),
                        couple=lambda z, m0=m0: np.interp(z, z_strip, m0), **BEAM)
        new = np.radians(np.interp(z_strip, rep.z_mm, rep.twist_deg))
        step = float(np.max(np.abs(new - twist)))
        twist = twist + relax * (new - twist)
        if math.degrees(step) < tol_deg:
            converged = True
            break
    return FlexedPoint(loads=loads, twist_deg=np.degrees(twist),
                       deflection_mm=np.interp(z_strip, rep.z_mm, rep.deflection_mm),
                       report=rep, force_n=loads.cl * q * area, iterations=passes,
                       converged=converged)


def knee(fin: FinParams, speed: float, *, material: str = "pet-cf",
         e_mpa: float | None = None, table: str = "v1") -> tuple[float, float]:
    """(own incidence in degrees, CL) at which the flexed blade leaves its lift line:
    `bladehydro.knee` with both of its solves taken on the blade in equilibrium with
    its load. A blade that twists off under load reaches the mark later in angle."""
    lo_deg, hi_deg = bladehydro._LIN_LO_DEG, bladehydro._LIN_HI_DEG
    lo = flexed_point(fin, speed, lo_deg, material=material, e_mpa=e_mpa, table=table).loads
    hi = flexed_point(fin, speed, hi_deg, material=material, e_mpa=e_mpa, table=table).loads
    _, polars = bladehydro._context(fin, round(speed * 1e3), table)
    cl_limit = np.array([p.cl_limit for p in polars["blade"]])
    span = hi_deg - lo_deg
    rate = (hi.cl_local - lo.cl_local) / span
    reach = np.full(len(rate), np.inf)
    rising = rate > 1e-6
    reach[rising] = lo_deg + ((bladehydro.KNEE_FRACTION * cl_limit[rising]
                               - lo.cl_local[rising]) / rate[rising])
    alpha = float(reach.min())
    if not math.isfinite(alpha):
        raise ValueError("lattice lift curve is not usable for this blade")
    return alpha, lo.cl + (hi.cl - lo.cl) / span * (alpha - lo_deg)
