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
leeway (a thruster's loaded side fin carries 0.43-0.55 of the set at a working force,
against the 0.6 assumed; a twin's 0.66 against 0.75). The fin
on the OUTSIDE of the turn sits at minus (leeway + toe): past the lower end of its
section's attached range from a few degrees of leeway, it still pushes the right way
(a fifth to a third of the set's force) and it drags two to three times what the loaded
fin does. A set simulation of the shipped gen-2 thruster has 33 N of the set's 49 N on
that fin at 5 deg of leeway and 8.5 m/s (bench/mount, mesh level 2; the lattice has
both side fins within 7 % in lift and drag there, the outside fin's drag 27 % high at
10 deg, the centre's 28-43 % low).

The knee is the strip criterion of `bladehydro.knee`, fin by fin: a fin's most loaded
strip at KNEE_FRACTION of its section's limit, each strip followed along its own line
between two solves. The set's knee is the first such mark among the fins the turn loads
on their working side. The force the set HOLDS there counts every fin up to its own
mark and no further, on whichever side it is loaded: the fin on the outside of the turn
is driven the other way round, and its mark is the same share of what its section
carries attached that way (`SectionPolar.cl_limit_lower`). Past that mark it is credited
with what it carried at it. For a flat inside face or 5 % of camber that is next to
nothing; a thicker section of 3 % camber keeps it working, and the first searches on the
set went straight for such a fin, with a hold number that followed the outside fin's line
five degrees past the leeway at which the same model has it stalled (bench/configs).
What a stalled outside fin still pushes (a quarter to a third of the set, by the lattice
and the set simulation alike) is force past a break, and is left out of hold as every
force past a break is; its drag is counted in full.

Every fin is taken as fully under water, as on the flat wall of the set simulations.
Whether the outside fin of a hard, banked turn is, the model does not know.
"""

from __future__ import annotations

import contextlib
import functools
import math
import os
from dataclasses import dataclass

import numpy as np

from fingen import bladehydro, lattice
from fingen.hydro import RHO_SEAWATER
from fingen.lattice import ViscousLoads
from fingen.params import FinParams, FinSetParams, FoilFamily

THIN_SECTION_LIMIT = bladehydro.THIN_SECTION_LIMIT   # see there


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
        if abs(total) < 1e-9:             # going straight: the fins cancel, no shares
            return dict.fromkeys(self.force_n, 0.0)
        return {n: f / total for n, f in self.force_n.items()}


@dataclass(frozen=True)
class SetKnee:
    """Where the set leaves its lift line: the first fin to reach the criterion's mark on
    its working side, and the force the set holds there."""

    leeway_deg: float
    force_n: float                    # the side force the set holds there (see `credited_n`)
    first: str                        # the fin whose strip reaches the mark first
    by_fin_deg: dict[str, float]      # each fin's own knee in leeway (inf: never on this side)
    share: dict[str, float]           # each fin's part of the held force
    credited_n: dict[str, float]      # per fin: its force on its line at the knee, or at its
    #                                   own mark on the other side where that came first
    lower_by_fin_deg: dict[str, float]  # leeway of that mark, for fins driven the other way round
    # the leeway at which the first strip of a fin loaded on its working side reaches the
    # WHOLE of its section's limit, along the same lines: as far as the strips are asked
    # about attached flow. Between the knee and here the set still makes force by its
    # sections' own data (`at_force` for the turn's force is capped here, not at the knee).
    limit_leeway_deg: float = math.inf


def fin_of(sp: FinSetParams, name: str) -> FinParams:
    """The blade in the slot `name` (`lattice.set_blades` names: center, right, left,
    front_right, ...)."""
    if name == "center":
        return sp.center
    return sp.rear_blade if name.startswith("rear_") else sp.side


def toe_of(sp: FinSetParams, name: str) -> float:
    if name == "center":
        return 0.0
    return sp.rear_toe if name.startswith("rear_") else sp.toe


def lower_limits(polars: list) -> np.ndarray:
    """What each strip's section carries attached the other way round (at or below zero): a
    symmetric section the same as on its working side, thin ones included."""
    return np.array([-max(p.cl_limit, THIN_SECTION_LIMIT)
                     if p.family is FoilFamily.SYMMETRIC else p.cl_limit_lower for p in polars])


# How a fin driven the other way round (the outside of the turn) is read past its mark.
# "sections": strip by strip as measured sections are (`lattice.suction_lost_below`).
# "blade": as the simulated fins have it, the blade letting go as a whole at the knee
# criterion's mark and holding its lift (`lattice.let_go_below`), the reading every set
# result up to 2026-12-02 was made on. The simulation is early on measured wings, a
# measured blade of this kind does not exist: the two bracket a hard turn's drag, and
# the second stays callable for it (the environment variable, for a search's workers,
# or `outside_fin_rule` in one process). The hold credits that fin up to the same mark
# under both; it moves by a few percent with the rule all the same, through what the
# outside fin's wash does to the loaded fins' lines.
#
# "worse" is a search's setting, not a third reading: `optimize.evaluate` reads the set on
# each of the two and scores every good at the worse one (`readings`). A fin searched on
# "sections" alone can stand 1.5 deg of leeway nearer its outside fin's mark on "blade"
# for 2 N of turn drag (bench/configs, the low thruster sets simulated 2026-12-03); until
# a measured blade says which reading holds, a fin to be built is picked on both.
OUTSIDE_FIN_RULES = ("sections", "blade")
WORSE_OF_BOTH = "worse"
OUTSIDE_FIN_RULE = os.environ.get("FINGEN_OUTSIDE_FIN_RULE", "sections")
if OUTSIDE_FIN_RULE not in (*OUTSIDE_FIN_RULES, WORSE_OF_BOTH):
    raise ValueError(f"FINGEN_OUTSIDE_FIN_RULE={OUTSIDE_FIN_RULE!r}: one of "
                     f"{(*OUTSIDE_FIN_RULES, WORSE_OF_BOTH)}")


def readings(rule: str | None = None) -> tuple[str, ...]:
    """The readings of the outside fin a score is made on: `rule` (None: the one in
    force), or both where that is "worse". Read the set on each inside
    `outside_fin_rule`."""
    rule = OUTSIDE_FIN_RULE if rule is None else rule
    return OUTSIDE_FIN_RULES if rule == WORSE_OF_BOTH else (rule,)


@contextlib.contextmanager
def outside_fin_rule(rule: str):
    """The set model on `rule` (OUTSIDE_FIN_RULES) inside the block, in this process."""
    global OUTSIDE_FIN_RULE
    if rule not in OUTSIDE_FIN_RULES:
        raise ValueError(f"outside-fin rule {rule!r}: one of {OUTSIDE_FIN_RULES}")
    was, OUTSIDE_FIN_RULE = OUTSIDE_FIN_RULE, rule
    try:
        yield
    finally:
        OUTSIDE_FIN_RULE = was


# What sweep does to the suction at a fin's leading edge (`lattice.sweep_suction_lost`:
# the onset of the section square to the edge, the loss as measured swept wings have it)
# is in every fin's drag since 2026-12-03. Without it the lattice has no cost for sweep
# and a set search ends at the slider's 60 deg. Off (the environment variable set to
# "off", for a search's workers, or `sweep_term(False)` in one process) is the model
# every set result up to then was made on.
SWEEP_TERM = os.environ.get("FINGEN_SWEEP_TERM", "on") != "off"


@contextlib.contextmanager
def sweep_term(on: bool):
    """The set model with or without the sweep term inside the block, in this process."""
    global SWEEP_TERM
    was, SWEEP_TERM = SWEEP_TERM, bool(on)
    try:
        yield
    finally:
        SWEEP_TERM = was


def solved_polars(blades: list, table_polars: dict[str, list], speed: float,
                  mirror_strength: float = bladehydro.BOARD_MIRROR_STRENGTH,
                  rule: str | None = None,
                  ) -> tuple[dict[str, list], dict[str, float]]:
    """The polars a set's strips are solved on, and the leeway at which each fin driven the
    other way round reaches the knee criterion's mark that way (its most loaded strip at
    KNEE_FRACTION of what its section carries attached; `lattice.hold_at_mark`): read on
    the line it leaves going straight, between no leeway and the trim leeway. That leeway
    is what `knee` credits such a fin up to, under either rule.

    `rule` (default OUTSIDE_FIN_RULE): on "sections" every blade's cambered strips are
    read as measured sections are (`lattice.suction_lost_below`); on "blade" a fin driven
    the other way round holds what it carries at that mark (`lattice.let_go_below`) and
    every other fin is on the table (with `lattice.held_below`)."""
    rule = OUTSIDE_FIN_RULE if rule is None else rule
    if rule == WORSE_OF_BOTH:
        raise ValueError('"worse" is two readings: read the set on each of `readings()` '
                         "inside `outside_fin_rule`")
    if rule not in OUTSIDE_FIN_RULES:
        raise ValueError(f"outside-fin rule {rule!r}: one of {OUTSIDE_FIN_RULES}")
    polars = {n: lattice.held_below(ps) for n, ps in table_polars.items()}
    d1 = bladehydro.TRIM_LEEWAY_DEG
    s0, s1 = (lattice.solve_viscous(blades, polars, speed, x,
                                    mirror_strength=mirror_strength).loads for x in (0.0, d1))
    let_go: dict[str, float] = {}
    for n, ps in table_polars.items():
        found = lattice.hold_at_mark(s0[n].cl_local, s1[n].cl_local, 0.0, d1,
                                     lower_limits(ps), bladehydro.KNEE_FRACTION)
        if found is not None:
            let_go[n] = found[0]
            if rule == "blade":
                polars[n] = lattice.let_go_below(ps, found[1])
    if rule == "sections":
        polars = {n: lattice.suction_lost_below(ps) for n, ps in table_polars.items()}
    return polars, let_go


@functools.lru_cache(maxsize=64)
def _context(sp: FinSetParams, speed_key: int, table: str, rule: str, sweep: bool = True):
    speed = speed_key * 1e-3
    blades = lattice.set_blades(sp, nz=bladehydro.NZ, nx=bladehydro.NX)
    table_polars = {b.name: lattice.strip_sections(fin_of(sp, b.name), b, speed, table)
                    for b in blades}
    limit = {n: np.maximum([p.cl_limit for p in ps], THIN_SECTION_LIMIT)
             for n, ps in table_polars.items()}
    polars, let_go = solved_polars(blades, table_polars, speed, rule=rule)
    # the sweep term reads each strip's own section as the table has it and takes off
    # what the solved polar has already lost
    nose = ({b.name: lattice.nose_limits_of(
                 table_polars[b.name],
                 np.zeros(len(b.z_mid)) if b.sweep_le is None else b.sweep_le,
                 fin_of(sp, b.name).foil.camber_position, table,
                 measured_lower=rule == "sections") for b in blades}
            if sweep else None)
    return blades, polars, limit, let_go, nose


@functools.lru_cache(maxsize=2048)
def _point(sp: FinSetParams, speed_key: int, leeway_key: int, table: str,
           rule: str, sweep: bool = True) -> SetPoint:
    blades, polars, _, _, nose = _context(sp, speed_key, table, rule, sweep)
    speed, leeway = speed_key * 1e-3, leeway_key * 1e-3
    sol = lattice.solve_viscous(blades, polars, speed, leeway,
                                mirror_strength=bladehydro.BOARD_MIRROR_STRENGTH, nose=nose)
    q = 0.5 * RHO_SEAWATER * speed**2
    return SetPoint(leeway_deg=leeway, loads=sol.loads,
                    force_n={b.name: sol.loads[b.name].cl * q * b.area for b in blades},
                    drag_n={b.name: sol.loads[b.name].cd * q * b.area for b in blades},
                    converged=sol.converged, residual=sol.residual)


def point(sp: FinSetParams, speed: float, leeway_deg: float, table: str = "v1") -> SetPoint:
    """The set at `leeway_deg` (positive loads the right-hand fins)."""
    return _point(sp, round(speed * 1e3), round(leeway_deg * 1e3), table, OUTSIDE_FIN_RULE,
                  SWEEP_TERM)


def line_points(sp: FinSetParams) -> tuple[float, float]:
    """Two leeways that put the loaded fin where `bladehydro` reads a blade's line: at 2
    and 6 deg of own incidence (leeway less its toe)."""
    toe = sp.toe if sp.side is not None and sp.config.value != "single" else 0.0
    return toe + bladehydro._LIN_LO_DEG, toe + bladehydro._LIN_HI_DEG


def knee(sp: FinSetParams, speed: float, table: str = "v1") -> SetKnee:
    """The set's knee and the force it holds there.

    The knee: the first leeway at which a strip of a fin loaded on its working side
    reaches KNEE_FRACTION of its section's limit, each strip followed along its own line
    through two solves. The held force: every such fin on its line at that leeway, and
    every fin driven the other way round (the outside of the turn) on ITS line, from the
    set going straight, up to its own mark on that side or the knee, whichever is first."""
    _, _, limit, let_go, _ = _context(sp, round(speed * 1e3), table, OUTSIDE_FIN_RULE,
                                      SWEEP_TERM)
    a, b = line_points(sp)
    lo, hi = point(sp, speed, a, table), point(sp, speed, b, table)
    by_fin: dict[str, float] = {}
    whole = math.inf
    for name in lo.loads:
        rate = (hi.loads[name].cl_local - lo.loads[name].cl_local) / (b - a)
        rising = rate > 1e-6
        reach = np.full(len(rate), np.inf)
        reach[rising] = a + ((bladehydro.KNEE_FRACTION * limit[name][rising]
                              - lo.loads[name].cl_local[rising]) / rate[rising])
        by_fin[name] = float(reach.min())
        if rising.any():
            whole = min(whole, float((a + (limit[name][rising] - lo.loads[name].cl_local[rising])
                                      / rate[rising]).min()))
    first = min(by_fin, key=by_fin.get)
    leeway = by_fin[first]
    if not math.isfinite(leeway):
        raise ValueError("no fin of the set reaches the knee criterion on this side")
    t = (leeway - a) / (b - a)
    credited = {n: lo.force_n[n] + t * (hi.force_n[n] - lo.force_n[n]) for n in lo.force_n}
    # fins driven the other way round are credited on the line they leave going straight,
    # up to where they let go or the knee, whichever is first
    d1 = bladehydro.TRIM_LEEWAY_DEG
    s0, s1 = point(sp, speed, 0.0, table), point(sp, speed, d1, table)
    for name, own in let_go.items():
        at = min(own, leeway)
        credited[name] = s0.force_n[name] + at / d1 * (s1.force_n[name] - s0.force_n[name])
    total = sum(credited.values())
    return SetKnee(leeway_deg=leeway, force_n=total, first=first, by_fin_deg=by_fin,
                   share={n: f / total for n, f in credited.items()}, credited_n=credited,
                   lower_by_fin_deg=dict(let_go), limit_leeway_deg=max(whole, leeway))


def trim_drag_n(sp: FinSetParams, speed: float, table: str = "v1") -> float:
    """The set's drag going straight, at the trim leeway `bladehydro` uses for a pair
    (the set is symmetric, so one side of the leeway says both)."""
    return point(sp, speed, bladehydro.TRIM_LEEWAY_DEG, table).total_drag_n


def at_force(sp: FinSetParams, speed: float, force_n: float, leeway_max_deg: float,
             table: str = "v1") -> SetPoint:
    """The set making the side force `force_n`, its leeway capped at `leeway_max_deg`
    (the caller's knee for a force that should come before it; `SetKnee.limit_leeway_deg`
    for the turn's force, which a set that holds under 1 makes past its knee: either way
    the strips are not asked about separated flow).

    The set's force is not a line from zero, and need not even rise all the way: the
    outside fin passes the lower end of its attached range on the way, and a set whose
    outside fin carries much loses force where that fin lets go. So the leeway is
    bracketed, not extrapolated: between going straight (no force), the two solves the
    knee already has and the cap, the first pair that encloses the force is narrowed by
    false position, at most four more solves. A set that does not make the force by the
    cap is returned at the cap."""
    if force_n <= 0.0:
        raise ValueError(f"force {force_n} N must be positive")
    cap = point(sp, speed, leeway_max_deg, table)
    if cap.total_force_n <= force_n or leeway_max_deg <= 0.0:
        return cap
    known = {0.0: 0.0, cap.leeway_deg: cap.total_force_n}
    for x in line_points(sp):
        if 0.0 < x < cap.leeway_deg:
            known[x] = point(sp, speed, x, table).total_force_n
    xs = sorted(known)
    lo, hi = next((x0, x1) for x0, x1 in zip(xs[:-1], xs[1:], strict=True)
                  if known[x0] < force_n <= known[x1])
    f_lo, f_hi = known[lo], known[hi]
    best = point(sp, speed, hi, table)
    for _ in range(4):
        x = lo + (force_n - f_lo) * (hi - lo) / (f_hi - f_lo)
        best = point(sp, speed, x, table)
        f = best.total_force_n
        if abs(f - force_n) <= 0.01 * force_n:
            break
        if f < force_n:
            lo, f_lo = best.leeway_deg, f
        else:
            hi, f_hi = best.leeway_deg, f
        if hi - lo < 2e-3 or f_hi <= f_lo:
            break
    return best
