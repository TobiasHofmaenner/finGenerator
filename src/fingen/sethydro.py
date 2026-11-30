"""A fin SET's hydrodynamics as mounted, from the viscous lattice.

`fingen.bladehydro` answers for one blade, and the scoring then holds that blade
against an assumed share of the turn's force (`sizing.CONFIG_DOMINANT_SHARE`). This
module asks the same questions of the placed set, every fin in the wash of the others
(`lattice.set_blades`, `lattice.solve_viscous` on section table v1, the board's weakened
mirror):

  point        every fin's loads at one leeway;
  knee         the leeway at which the first fin reaches the knee criterion's mark, the
               side force the set makes there, and which fin it is;
  trim_drag_n  the set's drag going straight;
  at_force     the leeway at which the set makes a given side force, with its drag and
               what each fin carries.

What the set shows that one blade cannot. The shares are results, and they move with
leeway (a thruster's loaded side fin: 0.57 of the set at a working force, 0.51 at the
knee, with the gen-3 side fin of 7.5 m/s and 48 deg of lean; a twin's: 0.67). The fin
on the OUTSIDE of the turn sits at minus (leeway + toe): past the lower end of its
section's attached range from a few degrees of leeway, it still pushes the right way
(a fifth to a third of the set's force) and it drags two to three times what the loaded
fin does. A set simulation of the shipped gen-2 thruster has 33 N of the set's 49 N on
that fin at 5 deg of leeway and 8.5 m/s (bench/mount, mesh level 2; the lattice has
both side fins within 7 % in lift and drag there, the outside fin's drag 27 % high at
10 deg, the centre's 28-43 % low).

The knee is the strip criterion of `bladehydro.knee`, fin by fin: a fin's most loaded
strip at KNEE_FRACTION of its section's limit, each strip followed along its own line
between two solves. One addition, which only thin symmetric sections feel
(THIN_SECTION_LIMIT). Strips at falling lift are left out: they are the outside fin's,
and what it does past its lower end is `lattice.held_below`'s to say.

Every fin is taken as fully under water, as on the flat wall of the set simulations.
Whether the outside fin of a hard, banked turn is, the model does not know.
"""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass

import numpy as np

from fingen import bladehydro, lattice
from fingen.hydro import RHO_SEAWATER
from fingen.lattice import ViscousLoads
from fingen.params import FinParams, FinSetParams

# The least a section's limit counts as, in the knee criterion. A thin symmetric section
# leaves its lift line where a bubble opens at the nose, near 5 deg and a lift of 0.5, and
# its lift goes on rising behind that to a flat top: measured on the 6 % NACA 64A006
# (kink at 4.5-5 deg, highest lift 0.89 uncorrected at 9 deg, 0.83 with the report's wall
# correction) and the 4.2 % double wedge (0.81) at a Reynolds number of 5.8 million [MG51].
# Table v1 ends the attached range of its thin symmetric sections at that same kink
# (t/c 0.046-0.066: 4.6-7 deg, lift 0.47-0.74), and the criterion's share of THAT put the
# knee of thin symmetric blades 3-5 deg before their 3-D polars. With the limit no lower
# than the measured top, the mark is 0.606 x 0.83 = 0.50, the kink itself, and the
# criterion sits 2.0-2.7 deg before the 5 % point of the stored polars of the three blades
# it moves (t/c 0.046, 0.050, 0.066; before: 3.5-5.0 deg), where side fins sit 1.0-2.6 deg
# before theirs. The deep single raked 45 deg stays 4.8 deg before its (bench/configs/).
# Flat-inside sections (limits from 0.99) and cambered ones from 3 % of camber (from 0.92)
# are above it, so no side fin searched or shipped so far moves; a thin section with 1-2 %
# of camber (t/c under 0.065) is a nearly symmetric one and is read the same way. The
# measurement is at a Reynolds number fifteen to thirty times a fin's; the kink is set by
# the nose, and the table has it at the same angle at 2e5 to 4e5.
THIN_SECTION_LIMIT = 0.83


@dataclass(frozen=True)
class SetPoint:
    """A placed set at one speed and leeway."""

    leeway_deg: float
    loads: dict[str, ViscousLoads]    # per fin, coefficients on the fin's own area
    force_n: dict[str, float]         # side force per fin, across the flow in the board plane
    drag_n: dict[str, float]          # along the flow
    converged: bool
    residual: float                   # largest |section cl - strip cl| at exit

    @property
    def total_force_n(self) -> float:
        return sum(self.force_n.values())

    @property
    def total_drag_n(self) -> float:
        return sum(self.drag_n.values())

    def share(self) -> dict[str, float]:
        """Each fin's part of the set's side force."""
        total = self.total_force_n
        return {n: f / total for n, f in self.force_n.items()}


@dataclass(frozen=True)
class SetKnee:
    """Where the set leaves its lift line: the first fin to reach the criterion's mark."""

    leeway_deg: float
    force_n: float                    # the set's side force there, on its line
    first: str                        # the fin whose strip reaches the mark first
    by_fin_deg: dict[str, float]      # each fin's own knee in leeway (inf: never on this side)
    share: dict[str, float]           # each fin's part of the set's force at the knee


def fin_of(sp: FinSetParams, name: str) -> FinParams:
    """The blade in the slot `name` (`lattice.set_blades` names: center, right, left,
    front_right, ...)."""
    return sp.center if name == "center" else sp.side


def toe_of(sp: FinSetParams, name: str) -> float:
    if name == "center":
        return 0.0
    return sp.rear_toe if name.startswith("rear_") else sp.toe


@functools.lru_cache(maxsize=64)
def _context(sp: FinSetParams, speed_key: int, table: str):
    speed = speed_key * 1e-3
    blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
    polars = {b.name: lattice.held_below(
        lattice.strip_sections(fin_of(sp, b.name), b, speed, table)) for b in blades}
    limit = {b.name: np.maximum([p.cl_limit for p in polars[b.name]], THIN_SECTION_LIMIT)
             for b in blades}
    return blades, polars, limit


@functools.lru_cache(maxsize=2048)
def _point(sp: FinSetParams, speed_key: int, leeway_key: int, table: str) -> SetPoint:
    blades, polars, _ = _context(sp, speed_key, table)
    speed, leeway = speed_key * 1e-3, leeway_key * 1e-3
    sol = lattice.solve_viscous(blades, polars, speed, leeway,
                                mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH)
    q = 0.5 * RHO_SEAWATER * speed**2
    return SetPoint(leeway_deg=leeway, loads=sol.loads,
                    force_n={b.name: sol.loads[b.name].cl * q * b.area for b in blades},
                    drag_n={b.name: sol.loads[b.name].cd * q * b.area for b in blades},
                    converged=sol.converged, residual=sol.residual)


def point(sp: FinSetParams, speed: float, leeway_deg: float, table: str = "v1") -> SetPoint:
    """The set at `leeway_deg` (positive loads the right-hand fins)."""
    return _point(sp, round(speed * 1e3), round(leeway_deg * 1e3), table)


def _line_points(sp: FinSetParams) -> tuple[float, float]:
    """Two leeways that put the loaded fin where `bladehydro` reads a blade's line: at 2
    and 6 deg of own incidence (leeway less its toe)."""
    toe = sp.toe if sp.side is not None and sp.config.value != "single" else 0.0
    return toe + bladehydro._LIN_LO_DEG, toe + bladehydro._LIN_HI_DEG


def knee(sp: FinSetParams, speed: float, table: str = "v1") -> SetKnee:
    """The set's knee: the first leeway at which a strip of any fin reaches KNEE_FRACTION
    of its section's limit, each strip followed along its own line through two solves."""
    _, _, limit = _context(sp, round(speed * 1e3), table)
    a, b = _line_points(sp)
    lo, hi = point(sp, speed, a, table), point(sp, speed, b, table)
    by_fin: dict[str, float] = {}
    for name in lo.loads:
        rate = (hi.loads[name].cl_local - lo.loads[name].cl_local) / (b - a)
        rising = rate > 1e-6
        reach = np.full(len(rate), np.inf)
        reach[rising] = a + ((bladehydro.KNEE_FRACTION * limit[name][rising]
                              - lo.loads[name].cl_local[rising]) / rate[rising])
        by_fin[name] = float(reach.min())
    first = min(by_fin, key=by_fin.get)
    leeway = by_fin[first]
    if not math.isfinite(leeway):
        raise ValueError("no fin of the set reaches the knee criterion on this side")
    t = (leeway - a) / (b - a)
    force = {n: lo.force_n[n] + t * (hi.force_n[n] - lo.force_n[n]) for n in lo.force_n}
    total = sum(force.values())
    return SetKnee(leeway_deg=leeway, force_n=total, first=first, by_fin_deg=by_fin,
                   share={n: f / total for n, f in force.items()})


def trim_drag_n(sp: FinSetParams, speed: float, table: str = "v1") -> float:
    """The set's drag going straight, at the trim leeway `bladehydro` uses for a pair
    (the set is symmetric, so one side of the leeway says both)."""
    return point(sp, speed, bladehydro.TRIM_LEEWAY_DEG, table).total_drag_n


def at_force(sp: FinSetParams, speed: float, force_n: float, leeway_max_deg: float,
             table: str = "v1") -> SetPoint:
    """The set making the side force `force_n`, its leeway capped at `leeway_max_deg`
    (the caller's knee, so the strips are not asked about separated flow).

    The set's force is not a line from zero: the outside fin passes the lower end of its
    attached range in the first degrees. So the leeway is found by secant steps from the
    two solves the knee already has, at most three more."""
    if force_n <= 0.0:
        raise ValueError(f"force {force_n} N must be positive")
    a, b = _line_points(sp)
    p0, p1 = point(sp, speed, a, table), point(sp, speed, b, table)
    best = p0
    for _ in range(4):
        f0, f1 = p0.total_force_n, p1.total_force_n
        if abs(f1 - f0) < 1e-9:
            break
        x = p1.leeway_deg + (force_n - f1) * (p1.leeway_deg - p0.leeway_deg) / (f1 - f0)
        x = min(max(x, 0.0), leeway_max_deg)
        best = point(sp, speed, x, table)
        if abs(best.total_force_n - force_n) <= 0.01 * force_n or x in (0.0, leeway_max_deg):
            break
        p0, p1 = p1, best
    return best
