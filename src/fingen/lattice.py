"""Vortex-lattice layer: what the planform and the placement do to the loading.

Tier-0's closed forms (hydro.py) see a blade through four numbers — area,
aspect ratio, half-chord sweep, section thickness — so outline shape, tip
thickness, toe, cant and the wash of one fin on another are invisible to them
(docs/MODEL-REACH.md). This module is the next layer of the fast model
(docs/MODEL-EXTENSION.md): a linear, inviscid lifting-surface solve on the
blade's ACTUAL planform, cheap enough for the optimizer loop (≈ 3 ms per blade
at 36 panels, ≈ 7 ms for a three-fin set at 60, plain numpy).

Method. Horseshoe vortices on a spanwise-by-chordwise panel grid: the bound leg
on each panel's quarter chord, the two legs running in the blade plane to the
trailing edge and from there downstream along the freestream; flow tangency at
the panel three-quarter-chord points; Kutta–Joukowski forces on the bound legs
[KP01]. The board is a mirror plane at z = 0 (every vortex has an image), which
is exactly what our CFD does (symmetryPlane) — tier-0's softer factor 1.7 for a
real, finite board is NOT applied here (see `scripts/board_edge_probe.py`:
≈ 5–7 % on a centre fin, 7–12 % on a side fin). Section camber enters as a
per-strip incidence offset: thin-airfoil alpha_0 of the root section, scaled
along the span with the local thickness on a FLAT_INSIDE foil (camber = t/2
there, so a thinner tip is a less cambered one). Blades are placed exactly as
`fingen.assembly.place_fin` places the solids — toe about z, cant about x,
right and left hands — so one code path solves a single fin or a whole set,
each blade in the others' wash.

Validated (scripts/vlm_probe.py, tests/test_lattice.py):
  * rectangular wings AR 2 / 4 / 6: lift slope within 2 % of lifting-surface
    theory;
  * isolated lift slope against our CFD polars: 1.00 and 1.02 on the two side
    fins, 1.13 on the 4.6 % centre (the method is inviscid; thin sections lose
    more than it knows);
  * the 48-point set CFD of bench/mount: per-fin correlation 0.91–1.00 at 5°,
    level 9–17 % high; centre interference 0.64 against 0.67 and its trends
    with side offset and side blade; zero-net-force toe 3.68° against 3.65°.

Limits, by construction: linear and attached — no stall, no viscous drag, no
thickness. `peak_ratio` says WHERE a blade is loaded hardest, hence where it
separates first; how much lift that allows needs section data, which this
module does not have.
"""

from __future__ import annotations

import dataclasses
import functools
import math
from dataclasses import dataclass

import numpy as np

from fingen import sections
from fingen.hydro import RHO_SEAWATER, zero_lift_alpha_deg
from fingen.outline import metrics, planform
from fingen.params import FinConfig, FinParams, FinSetParams, FoilFamily
from fingen.sections import SectionPolar

_FOUR_PI = 4.0 * math.pi
_CORE = 1e-14          # m²: regularises the Biot–Savart kernel on a vortex line
_TIP_CHORD_MIN = 2.0   # mm: the lattice stops where the rounded tip gets thinner than this
_MIRROR = np.array([1.0, 1.0, -1.0])


# --------------------------------------------------------------- Biot–Savart
def _seg(P: np.ndarray, P1: np.ndarray, P2: np.ndarray,
         core2: np.ndarray | float = 0.0) -> np.ndarray:
    """Velocity at P (N,1,3) of unit-strength straight vortex segments P1→P2 (1,M,3).
    `core2` (N,M): the square of a core radius, m², per pair (see `_other_blade_core`)."""
    r1, r2, r0 = P - P1, P - P2, P2 - P1
    cr = np.cross(r1, r2)
    k = ((r0 * r1).sum(-1) / (np.linalg.norm(r1, axis=-1) + 1e-12)
         - (r0 * r2).sum(-1) / (np.linalg.norm(r2, axis=-1) + 1e-12))
    den = (cr**2).sum(-1) + _CORE
    if not isinstance(core2, float):
        den = den + core2 * (r0**2).sum(-1)
    k = k / (_FOUR_PI * den)
    return cr * k[..., None]


def _semi(P: np.ndarray, P1: np.ndarray, d: np.ndarray,
          core2: np.ndarray | float = 0.0) -> np.ndarray:
    """Unit-strength semi-infinite vortex from P1 to infinity along the unit vector d."""
    r1 = P - P1
    cr = np.cross(np.broadcast_to(d, r1.shape), r1)
    k = 1.0 + (r1 * d).sum(-1) / (np.linalg.norm(r1, axis=-1) + 1e-12)
    k = k / (_FOUR_PI * ((cr**2).sum(-1) + core2 + _CORE))
    return cr * k[..., None]


def _horseshoe(P, A, B, ATE, BTE, d, core2: np.ndarray | float = 0.0) -> np.ndarray:
    """∞ → ATE → A → B → BTE → ∞: bound leg A→B, in-plane legs to the trailing
    edge, wake along d."""
    return (-_semi(P, ATE, d, core2) + _seg(P, ATE, A, core2) + _seg(P, A, B, core2)
            + _seg(P, B, BTE, core2) + _semi(P, BTE, d, core2))


def _other_blade_core(blades: list) -> np.ndarray:
    """(n, n) square of the core radius each vortex has for the points of OTHER blades:
    half the width of the strip it belongs to; nothing within a blade.

    A vortex line of the lattice stands for what a strip carries over its width. A
    blade's own points sit between its own lines by construction; another blade's do
    not, and where one fin's wake runs through another fin (a quad's front fin over its
    rear fin at the leeway that lines them up) a bare line gives that fin whatever the
    distance to one line happens to be. The core spreads the line over its strip for
    such pairs only. Fins a hand's width apart (a thruster's) do not notice it."""
    group = np.concatenate([np.full(b.n_panels, k) for k, b in enumerate(blades)])
    width = np.concatenate([np.linalg.norm(b.BTE - b.ATE, axis=-1) for b in blades])
    return np.where(group[:, None] != group[None, :], (0.5 * width[None, :]) ** 2, 0.0)


# -------------------------------------------------------------------- blades
@dataclass(frozen=True)
class Blade:
    """One blade's lattice, in metres, already placed in the set frame
    (x aft, y to the right, z from the board into the water)."""

    name: str
    A: np.ndarray           # (n,3) inboard end of each bound leg
    B: np.ndarray           # (n,3) outboard end
    ATE: np.ndarray         # (n,3) trailing-edge points the legs run to
    BTE: np.ndarray
    CP: np.ndarray          # (n,3) control points
    normal: np.ndarray      # (n,3) panel normal; outboard for a side blade
    camber: np.ndarray      # (n,) |alpha_0| of the panel's strip, rad
    strip: np.ndarray       # (n,) strip index of each panel
    z_mid: np.ndarray       # (nz,) local span station of each strip
    dz: np.ndarray          # (nz,) strip width
    chord: np.ndarray       # (nz,) mean strip chord
    area: float             # reference (planform) area, m²
    xq_local: np.ndarray    # (n,) chordwise position of each bound-leg midpoint, blade frame
    depth: float            # blade depth, m
    cp_frac: np.ndarray     # (nz,) where across each strip its control points sit, 0 inboard … 1
    # (nz,) sweep of the leading edge across each strip, rad, in the blade's own plane;
    # None on a blade built by hand reads as no sweep
    sweep_le: np.ndarray | None = None

    @property
    def n_panels(self) -> int:
        return len(self.strip)

    @property
    def z_cp(self) -> np.ndarray:
        """(nz,) local span station of each strip's control points — where the
        far wake of that strip is read as well."""
        return np.concatenate([[0.0], np.cumsum(self.dz)[:-1]]) + self.cp_frac * self.dz


def _rot(toe_deg: float, cant_deg: float) -> np.ndarray:
    """`assembly.place_fin` for the right hand: rotate about z by +toe, then about x by −cant."""
    t, c = math.radians(toe_deg), math.radians(-cant_deg)
    ct, st, cc, sc = math.cos(t), math.sin(t), math.cos(c), math.sin(c)
    rz = np.array([[ct, -st, 0.0], [st, ct, 0.0], [0.0, 0.0, 1.0]])
    rx = np.array([[1.0, 0.0, 0.0], [0.0, cc, -sc], [0.0, sc, cc]])
    return rx @ rz


def blade_from_planform(name: str, z_mm: np.ndarray, x_le_mm: np.ndarray,
                        chord_mm: np.ndarray, *, alpha0_deg: float = 0.0,
                        alpha0_tip_scale: float = 1.0, x_ref_mm: float = 0.0,
                        area_mm2: float | None = None, nz: int = 12, nx: int = 3,
                        hand: str = "right", toe_deg: float = 0.0, cant_deg: float = 0.0,
                        xy_mm: tuple[float, float] = (0.0, 0.0)) -> Blade:
    """Lattice on a planform given as dense (z, x_le, chord) arrays in mm.

    Strips are clustered toward the tip (z = z_tip·sin θ, θ in equal steps) and
    every strip's control points sit at the middle of its θ step, not of its
    width: with that the lift and the far-wake drag are within half a percent
    of their fine-lattice values at ten strips (at the strip's middle the lift
    is 2–3 % high and converges slowly). `x_ref_mm` is the
    chordwise point the blade is placed about (the base centre for a fin).
    `alpha0_deg` is the root section's zero-lift angle; `alpha0_tip_scale` its
    multiplier at the tip (linear in between). hand="left" mirrors the blade
    and reverses toe and cant, as the assembly does."""
    if hand not in ("right", "left"):
        raise ValueError(f"hand must be 'right' or 'left', got {hand!r}")
    if nz < 3 or nx < 1:
        raise ValueError(f"lattice needs nz >= 3 and nx >= 1, got {nz} x {nx}")
    z_mm, x_le_mm, chord_mm = (np.asarray(v, dtype=float)
                               for v in (z_mm, x_le_mm, chord_mm))
    live = chord_mm >= _TIP_CHORD_MIN
    if not live.any():
        raise ValueError("planform has no chord above the lattice minimum")
    z_tip = float(z_mm[live][-1])
    theta = 0.5 * math.pi * np.arange(nz + 1) / nz
    ze = z_tip * np.sin(theta)
    xle = np.interp(ze, z_mm, x_le_mm) - x_ref_mm
    c = np.interp(ze, z_mm, chord_mm)
    zc = 0.5 * (ze[:-1] + ze[1:])
    zq = z_tip * np.sin(0.5 * (theta[:-1] + theta[1:]))
    t = (zq - ze[:-1]) / (ze[1:] - ze[:-1])
    zero = np.zeros(nz)
    pts: dict[str, list[np.ndarray]] = {k: [] for k in ("A", "B", "ATE", "BTE", "CP")}
    strip, xq = [], []
    for i in range(nx):
        fb, fc = (i + 0.25) / nx, (i + 0.75) / nx
        pts["A"].append(np.column_stack([xle[:-1] + fb * c[:-1], zero, ze[:-1]]))
        pts["B"].append(np.column_stack([xle[1:] + fb * c[1:], zero, ze[1:]]))
        pts["ATE"].append(np.column_stack([xle[:-1] + c[:-1], zero, ze[:-1]]))
        pts["BTE"].append(np.column_stack([xle[1:] + c[1:], zero, ze[1:]]))
        x_mid, c_mid = 0.5 * (xle[:-1] + xle[1:]), 0.5 * (c[:-1] + c[1:])
        pts["CP"].append(np.column_stack(
            [(1.0 - t) * (xle[:-1] + fc * c[:-1]) + t * (xle[1:] + fc * c[1:]), zero, zq]))
        strip.append(np.arange(nz))
        xq.append(x_mid + fb * c_mid)
    sgn = 1.0 if hand == "right" else -1.0
    rot = _rot(sgn * toe_deg, sgn * cant_deg)
    shift = np.array([xy_mm[0], xy_mm[1], 0.0]) * 1e-3
    P = {k: np.vstack(v) * 1e-3 @ rot.T + shift for k, v in pts.items()}
    strip_idx = np.concatenate(strip)
    a0 = abs(math.radians(alpha0_deg)) * (1.0 + (alpha0_tip_scale - 1.0) * zc / z_tip)
    area = (float(np.trapezoid(chord_mm, z_mm)) if area_mm2 is None else area_mm2) * 1e-6
    return Blade(name=name, A=P["A"], B=P["B"], ATE=P["ATE"], BTE=P["BTE"], CP=P["CP"],
                 normal=np.tile(rot @ np.array([0.0, sgn, 0.0]), (len(strip_idx), 1)),
                 camber=a0[strip_idx], strip=strip_idx, z_mid=zc * 1e-3,
                 dz=np.diff(ze) * 1e-3, chord=0.5 * (c[:-1] + c[1:]) * 1e-3, area=area,
                 xq_local=np.concatenate(xq) * 1e-3, depth=float(z_mm[-1]) * 1e-3, cp_frac=t,
                 sweep_le=np.arctan2(np.diff(xle), np.diff(ze)))


def blade_from_fin(name: str, fin: FinParams, **kw) -> Blade:
    """Lattice of a fingen blade, placed about its base centre. Keyword arguments
    are those of `blade_from_planform` (nz, nx, hand, toe_deg, cant_deg, xy_mm)."""
    z, x_le, chord = planform(fin.outline)
    # On a flat-inside foil camber IS half the thickness, so it follows the
    # spanwise thickness schedule; an explicit camber line (CAMBERED) does not.
    flat = fin.foil.family is FoilFamily.FLAT_INSIDE
    return blade_from_planform(name, z, x_le, chord, alpha0_deg=zero_lift_alpha_deg(fin),
                               alpha0_tip_scale=fin.thickness_tip_factor if flat else 1.0,
                               x_ref_mm=fin.outline.base / 2.0,
                               area_mm2=metrics(fin.outline).area, **kw)


def set_blades(set_params: FinSetParams, *, nz: int = 10, nx: int = 2) -> list[Blade]:
    """Every blade of a set, named and placed as `assembly.fin_set` places them
    (slot names: center, right, left, front_right, …)."""
    cfg, sp = set_params.config, set_params
    out: list[Blade] = []

    def pair(prefix: str, toe: float, cant: float, x: float, y: float,
             fin: FinParams | None = None) -> None:
        for hand, yy in (("right", y), ("left", -y)):
            out.append(blade_from_fin(f"{prefix}{hand}", fin or sp.side, nz=nz, nx=nx, hand=hand,
                                      toe_deg=toe, cant_deg=cant, xy_mm=(x, yy)))

    if cfg in (FinConfig.SINGLE, FinConfig.THRUSTER, FinConfig.TWO_PLUS_ONE):
        out.append(blade_from_fin("center", sp.center, nz=nz, nx=nx))
    if cfg in (FinConfig.TWIN, FinConfig.THRUSTER, FinConfig.TWO_PLUS_ONE):
        pair("", sp.toe, sp.cant, sp.side_x, sp.side_y)
    if cfg is FinConfig.QUAD:
        pair("front_", sp.toe, sp.cant, sp.side_x, sp.side_y)
        pair("rear_", sp.rear_toe, sp.rear_cant, sp.rear_x, sp.rear_y, sp.rear_blade)
    return out


# --------------------------------------------------------------------- solve
@dataclass(frozen=True)
class BladeLoads:
    """Loads on one blade from `solve`. Coefficients use the blade's own area."""

    cl: float                 # force across the flow, in the board plane, / (q·S)
    cdi: float                # near-field force along the flow / (q·S); indicative only
    cl_local: np.ndarray      # (nz,) strip lift / (q · strip chord · strip width)
    z: np.ndarray             # (nz,) strip stations, m
    z_wake: np.ndarray        # (nz,) control stations, m: read the far wake here (`trefftz_cdi`)
    dz: np.ndarray            # (nz,) strip widths, m
    gamma_strip: np.ndarray   # (nz,) circulation per strip, m²/s
    x_cp_m: float             # chordwise centre of pressure, blade frame (base centre = 0)
    z_cp_m: float             # spanwise centre of pressure


def solve(blades: list[Blade], speed: float, leeway_deg: float, *,
          mirror: bool = True, mirror_strength: float = 1.0) -> dict[str, BladeLoads]:
    """Solve the placed blades together at one speed [m/s] and leeway [deg].

    The freestream is (cos β, sin β, 0); lift is counted along (−sin β, cos β, 0)
    and drag along the flow — the force-coefficient convention of the CFD cases
    (fincfd.setcase). A side blade whose outboard face is to leeward works WITH
    its camber. mirror=False removes the board (a free blade, for checks);
    `mirror_strength` < 1 weakens the image for a real board (BOARD_MIRROR)."""
    if not blades:
        raise ValueError("solve needs at least one blade")
    if speed <= 0.0:
        raise ValueError(f"speed {speed} must be positive")
    cat = lambda k: np.vstack([getattr(b, k) for b in blades])  # noqa: E731
    A, B, ATE, BTE, CP, N = (cat(k) for k in ("A", "B", "ATE", "BTE", "CP", "normal"))
    camber = np.concatenate([b.camber for b in blades])
    beta = math.radians(leeway_deg)
    d = np.array([math.cos(beta), math.sin(beta), 0.0])
    v_inf = speed * d

    core2 = _other_blade_core(blades) if len(blades) > 1 else 0.0

    def influence(P: np.ndarray) -> np.ndarray:
        P = P[:, None, :]
        v = _horseshoe(P, A[None], B[None], ATE[None], BTE[None], d, core2)
        if mirror:
            # Image in z = 0 with the orientation reversed, so the circulation
            # runs continuously from the image tip through the root to the tip.
            v = v + mirror_strength * _horseshoe(
                P, (B * _MIRROR)[None], (A * _MIRROR)[None],
                (BTE * _MIRROR)[None], (ATE * _MIRROR)[None], d, core2)
        return v

    aic = (influence(CP) * N[:, None, :]).sum(-1)
    gamma = np.linalg.solve(aic, -(N @ v_inf) - speed * camber)
    v_ind = (influence(0.5 * (A + B)) * gamma[None, :, None]).sum(1)
    force = RHO_SEAWATER * gamma[:, None] * np.cross(v_inf + v_ind, B - A)
    q = 0.5 * RHO_SEAWATER * speed**2
    lift_dir = np.array([-math.sin(beta), math.cos(beta), 0.0])
    out: dict[str, BladeLoads] = {}
    i0 = 0
    for b in blades:
        n, nz = b.n_panels, len(b.z_mid)
        f, g = force[i0:i0 + n], gamma[i0:i0 + n]
        lift = f @ lift_dir
        strip_lift = np.bincount(b.strip, weights=lift, minlength=nz)
        total = float(lift.sum())
        ok = abs(total) > 1e-12
        out[b.name] = BladeLoads(
            cl=total / (q * b.area), cdi=float((f @ d).sum()) / (q * b.area),
            cl_local=strip_lift / (q * b.chord * b.dz), z=b.z_mid, z_wake=b.z_cp, dz=b.dz,
            gamma_strip=np.bincount(b.strip, weights=g, minlength=nz),
            x_cp_m=float((lift * b.xq_local).sum() / total) if ok else float("nan"),
            z_cp_m=float((strip_lift * b.z_mid).sum() / total) if ok else float("nan"))
        i0 += n
    return out


def trefftz_cdi(gamma_strip: np.ndarray, dz: np.ndarray, z: np.ndarray, area: float,
                speed: float) -> float:
    """Induced-drag coefficient of ONE planar blade on the mirror, from its far wake.

    The strip circulations are a step function of span; every step sheds a line
    vortex, the image sheds its mirror, and the drag is (ρ/2)·Σ Γ·w·Δz with w the
    wake-plane normal velocity at the stations `z` — pass the control stations
    (`BladeLoads.z_wake`), not the strip middles. Unlike the near-field force
    sum (`BladeLoads.cdi`) this is the right number for a span efficiency;
    `far_wake_drag` is the same reading for placed blades and a partial image."""
    ze = np.cumsum(dz)                    # edges that shed (the root edge carries none)
    jump = np.concatenate([np.diff(gamma_strip), [-gamma_strip[-1]]])
    kern = 1.0 / (z[:, None] - ze[None, :]) - 1.0 / (z[:, None] + ze[None, :])
    w = (jump[None, :] * kern).sum(1) / (2.0 * math.pi)
    drag = 0.5 * RHO_SEAWATER * abs(float((gamma_strip * w * dz).sum()))
    return drag / (0.5 * RHO_SEAWATER * speed**2 * area)


def far_wake_drag(gamma: np.ndarray, ATE: np.ndarray, BTE: np.ndarray, d: np.ndarray,
                  frac: np.ndarray | float = 0.5, *,
                  mirror: bool = True, mirror_strength: float = 1.0,
                  group: np.ndarray | None = None) -> np.ndarray:
    """Induced drag [N] of every panel's share of the wake, read in the far wake.

    Far downstream each horseshoe is a pair of line vortices along the flow `d`:
    +Γ through its outboard trailing-edge point, −Γ through the inboard one (the
    image pair reversed, weakened by `mirror_strength`). The drag is
    −(ρ/2)·Σ Γ·(v·n)·Δs over the wake's trace, with v the velocity all those
    lines induce at one point of each panel's piece of the trace — `frac` of the
    way across it, the blade's `cp_frac` for a tip-clustered lattice — and
    n·Δs = d × (BTE − ATE). This is `trefftz_cdi` for any number of placed
    blades and a partial image. The force sum on the bound legs, which it
    replaces, reads 10–18 % less drag on a swept blade at any lattice density.
    The total is the system's induced drag; its split between blades follows
    whose wake carries it.

    `group` (the blade each panel belongs to) gives the lines of OTHER blades a core of
    half the width of the strip that sheds them. A line stands for the vorticity a strip
    sheds over its width; where one blade's wake passes through another's (a quad's
    front fin over its rear fin at the leeway that lines them up, about 11 deg), a bare
    line makes the drag whatever the distance of that line from one point happens to be:
    a search found -7 800 N on one fin there (2026-12-03). A blade's own lines and its
    own image are left as they are: the points they are read at lie between them by
    construction, and that reading is the one checked against fine lattices."""
    def across(v: np.ndarray) -> np.ndarray:
        return v - (v @ d)[..., None] * d

    frac = np.broadcast_to(np.asarray(frac, dtype=float), gamma.shape)[:, None]
    mid = across(ATE + frac * (BTE - ATE))
    core2 = 0.0
    if group is not None:
        width = np.linalg.norm(across(BTE - ATE), axis=-1)
        core2 = np.where(group[:, None] != group[None, :], (0.5 * width[None, :]) ** 2, 0.0)

    def velocity(through: np.ndarray, sign: float) -> np.ndarray:
        r = mid[:, None, :] - across(through)[None, :, :]
        return ((sign * gamma)[None, :, None] * np.cross(d, r)
                / ((r * r).sum(-1) + core2)[..., None]).sum(1) / (2.0 * math.pi)

    v = velocity(BTE, 1.0) + velocity(ATE, -1.0)
    if mirror:
        v = v + mirror_strength * (velocity(ATE * _MIRROR, 1.0) + velocity(BTE * _MIRROR, -1.0))
    return -0.5 * RHO_SEAWATER * gamma * (v * np.cross(d, BTE - ATE)).sum(-1)


@dataclass(frozen=True)
class Isolated:
    """Linear characteristics of one blade alone on the mirror (`isolated`)."""

    slope: float            # CL per radian
    cl0: float              # CL at zero leeway (camber)
    alpha0_deg: float       # zero-lift angle of the whole blade
    span_efficiency: float  # e of the incidence loading, far-wake, on the full-mirror aspect ratio
    x_cp_mm: float          # chordwise centre of pressure from the base centre, + aft
    z_cp_frac: float        # spanwise centre of pressure / depth
    peak_ratio: float       # max over span of (local cl / blade CL) for the incidence loading
    peak_z_frac: float      # where that peak sits, / depth
    cl_local: np.ndarray    # (nz,) local cl per unit blade CL of the incidence loading
    z_frac: np.ndarray      # (nz,) strip stations / depth


def isolated(fin: FinParams, speed: float = 7.0, *, nz: int = 12, nx: int = 3,
             probe_deg: float = 4.0) -> Isolated:
    """One blade alone: lift slope, zero-lift angle, where it carries its load.

    `peak_ratio` is the planform's stall-onset indicator: the station where the
    local lift coefficient exceeds the blade's own by the most is where the
    section reaches its limit first; a blade with a low peak carries more total
    lift before any station gives up, and the peak's position says whether it
    lets go from the tip or all along the span."""
    b = blade_from_fin("blade", fin, nz=nz, nx=nx)
    r0, r1 = solve([b], speed, 0.0)["blade"], solve([b], speed, probe_deg)["blade"]
    d_cl = r1.cl - r0.cl
    slope = d_cl / math.radians(probe_deg)
    ar_full = 2.0 * fin.outline.depth**2 / metrics(fin.outline).area
    cdi = trefftz_cdi(r1.gamma_strip - r0.gamma_strip, b.dz, b.z_cp, b.area, speed)
    shape = (r1.cl_local - r0.cl_local) / d_cl
    k = int(np.argmax(shape))
    depth = fin.outline.depth * 1e-3
    return Isolated(slope=slope, cl0=r0.cl, alpha0_deg=-math.degrees(r0.cl / slope),
                    span_efficiency=(d_cl**2 / (math.pi * ar_full * cdi) if cdi > 0
                                     else float("nan")),
                    x_cp_mm=r1.x_cp_m * 1e3, z_cp_frac=r1.z_cp_m / depth,
                    peak_ratio=float(shape[k]), peak_z_frac=float(b.z_mid[k] / depth),
                    cl_local=shape, z_frac=b.z_mid / depth)


# ----------------------------------------------------------- viscous coupling
# The linear lattice treats every strip as a flat plate with a camber offset:
# strip lift = 2π · (effective incidence + offset). A real section follows its
# polar instead — its slope is not 2π, it rolls off toward the break, and a
# flat inside face misbehaves at negative incidence. The coupling below is the
# standard "decambering" iteration of nonlinear lifting-surface methods: give
# every strip an extra incidence offset δ, read the effective incidence the
# strip works at off its own circulation (α_eff = cl/2π − δ), look up what the
# section would really lift there, and move δ until the two agree. The lattice
# keeps doing the 3-D part (induced angles, interference, the mirror); the
# table does the 2-D viscous part. Profile drag comes from the same lookup.
#
# What this cannot know: three-dimensional separation (spanwise boundary-layer
# flow, a leading-edge vortex on a low, swept blade). Past the first strip's
# break the result is an estimate, flagged per strip in `separated`.


@dataclass(frozen=True)
class ViscousLoads:
    """Loads on one blade from `solve_viscous`. Coefficients use the blade's own area."""

    cl: float                   # force across the flow, in the board plane, / (q·S)
    cd: float                   # induced + profile, along the flow
    cd_induced: float           # from the far wake (`far_wake_drag`)
    cd_induced_near: float      # force sum on the bound legs; 10–18 % low on a swept blade
    cd_profile: float           # from the section table at each strip's incidence
    cl_local: np.ndarray        # (nz,) strip lift along the blade normal / (q · c · dz)
    alpha_eff_deg: np.ndarray   # (nz,) section incidence each strip works at
    separated: np.ndarray       # (nz,) strip past its section's break
    z: np.ndarray               # (nz,) strip stations, m
    x_cp_m: float
    z_cp_m: float
    cd_sweep: float = 0.0       # leading-edge suction lost to sweep (`sweep_suction_lost`), in cd


@dataclass(frozen=True)
class ViscousSolution:
    loads: dict[str, ViscousLoads]
    converged: bool
    iterations: int
    residual: float             # largest |section cl − strip cl| at exit
    decamber: np.ndarray        # (all strips,) converged offsets, rad — a warm start


def strip_sections(fin: FinParams, blade: Blade, speed: float,
                   table: str = "v0") -> list[SectionPolar]:
    """The section polar of every strip of `blade`: local thickness from the
    spanwise schedule, Reynolds number on the local chord at `speed`, read from
    the shipped section `table` (sections.TABLES)."""
    return [sections.for_station(fin, speed, c * 1e3, z / blade.depth, table)
            for z, c in zip(blade.z_mid, blade.chord, strict=True)]


# The fin on the outside of a turn is driven from its curved side: its flat inside
# face is the suction side, and from a few degrees of leeway its strips are past the
# lower end of their sections' attached range. The 2-D referee's lift goes on growing
# there (rows that never settle); a blade does not. Alone on mesh levels 5 and 6 the
# shipped gen-2 side levels off from -9 deg of own incidence at a lift of -0.29 to
# -0.35, where the strips on the table carry it on to -0.51 (bench/phase2b/outside-fin).
# One fitted number: a flat-inside strip's lift is HELD at its value LOWER_HOLD_DEG
# past the lower end. 1.5 deg puts the lattice within 4 % rms of that polar from -6 to
# -16 deg. Checked, not fitted: the four-fin set's outside fins (within 6 % at the
# front, 13 % at the rear, from 36-94 % above) and the twin keel's (13 % above at 12
# deg of leeway, from 35 %). Flat-inside sections only: a cambered section's table
# already loses its lift behind the lower end, and holding it too reads the one
# cambered set 21-23 % LOW.
LOWER_HOLD_DEG = 1.5


def held_below(polars: list[SectionPolar],
               delta_deg: float = LOWER_HOLD_DEG) -> list[SectionPolar]:
    """`polars` with the lift of every flat-inside section held at its value
    `delta_deg` past the lower end of its attached range, for a blade that may be
    driven from its curved side (the outside fin of a set). Drag and moment are the
    table's. A polar without an attached range (table v0) is returned as it is."""
    out = []
    for p in polars:
        if p.family is FoilFamily.FLAT_INSIDE and p.attached_deg is not None:
            a0 = p.attached_deg[0] - delta_deg
            p = dataclasses.replace(p, cl=np.where(p.alpha_deg < a0, p.cl_at(a0), p.cl))
        out.append(p)
    return out


# A section that does carry lift the other way round (a few percent of camber on a
# round nose: attached to -10 deg with a lift of -0.7) is a different case, and the first
# searches on the set went for it. Alone at -3.5 to -14.5 deg on mesh level 6 the fin
# they made (2.2 % camber, t/c 0.12) follows its line to -7.5 deg, is 5 % below it at
# -8.6 deg, where the table keeps it attached to -11.8, and from there holds its lift:
# -0.35 to -0.40 through -14.5 deg (bench/configs/outside-fin). The lattice's lift at the
# knee criterion's mark the other way round, its most loaded strip at KNEE_FRACTION of
# `SectionPolar.cl_limit_lower`, is -0.383. So no new number for the lift: a blade driven
# the other way round is attached until its most loaded strip is at that mark, and then
# every strip holds what it carries (the blade lets go as a whole: holding strip by
# strip, each at its own mark, leaves the fin's lift growing 15-30 % past the simulation's).
# Its drag after it is that of a section that has lost the suction at its nose, the
# resultant square to the chord: the section's least drag plus |lift| x tan|incidence|.
# On that fin: within 9 % of the simulation for three degrees past the break, 17-19 %
# low from four degrees on (rows past a break, read for their kind).
# Where the stalled section carries more than it ever does attached that way (a flat
# inside face, 5 % of camber on a thin section: their lift the other way round is all on
# the stalled branch, behind a bubble) the table stands as it is, lift and drag, with
# `held_below` for the first. Their sets are read as before.


def hold_at_mark(cl_a: np.ndarray, cl_b: np.ndarray, x_a: float, x_b: float,
                 lower: np.ndarray, share: float) -> tuple[float, np.ndarray] | None:
    """Where a blade driven the other way round lets go, and what each strip then holds.

    `cl_a`, `cl_b`: its strips' lift at two points `x_a` < `x_b` of whatever is being
    turned (a leeway, an incidence), both on the attached line; `lower`: the strips'
    limits the other way round (`SectionPolar.cl_limit_lower`, at or below zero). The
    blade lets go, as a whole, where its most loaded strip is at `share` of its limit:
    returned are that point and every strip's lift there. None if the strips' lift is not
    falling along the whole blade (it is loaded on its working side, or not at all)."""
    rate = (np.asarray(cl_b) - np.asarray(cl_a)) / (x_b - x_a)
    if not (rate < -1e-6).all():
        return None
    x = x_a + float(np.clip((share * np.asarray(lower) - cl_a) / rate, 0.0, None).min())
    return x, cl_a + rate * (x - x_a)


def let_go_below(polars: list[SectionPolar], hold_cl: np.ndarray) -> list[SectionPolar]:
    """`polars` for a blade driven the other way round that has let go: `held_below`, and
    below the angle at which a strip's section carries `hold_cl` (its lift when the blade
    let go, `hold_at_mark`) the lift stays there and the drag is the suction-lost one,
    unless the section's stalled branch carries more than its attached limit that way. A
    strip that held nothing to speak of (`hold_cl` above -0.001) keeps the table."""
    out = []
    for p, q, hold in zip(polars, held_below(polars), hold_cl, strict=True):
        if p.attached_deg is None or hold > -1e-3:
            out.append(q)
            continue
        a, lo = p.alpha_deg, p.attached_deg[0]
        # the attached branch rises with the angle: the angle at which it carries `hold`
        branch = np.linspace(lo, p.alpha0_deg, 33)
        a_hold = float(np.interp(hold, np.maximum.accumulate(p.cl_at(branch)), branch))
        below = a < a_hold
        # a section whose stalled branch carries more than it ever does attached that way
        # (a flat inside face: the bubble kind) is on the table there
        table = below & (a < lo) & (q.cl < p.cl_limit_lower)
        held = below & ~table
        lost = p.cd_min + abs(hold) * np.tan(np.radians(np.abs(a)))
        out.append(dataclasses.replace(
            q, cl=np.where(held, hold, q.cl),
            cd=np.where(held, np.maximum(lost, float(p.cd_at(a_hold))), q.cd)))
    return out


# 2026-12-02: the reading above was fitted to simulated fins, and the same simulation
# recipe, run on three measured wings the other way round ([JS37]: NACA 4409, 4412 and
# 2412 at -8 deg), loses the nose's suction on all three where the tunnel loses it on the
# 9 % one only, with 14 to 48 % less lift than measured (bench/js37-wing). So the rule
# follows measured sections instead. Four tunnels on one yardstick, the lift as a share
# of the table's `cl_limit_lower` at the point's Reynolds number ([JS37] wings, [ON85]
# blades, [Hof96] and [LS49] sections; bench/js37-wing/lower_side.py and README):
#   - the suction at the nose is kept up to 0.65 of that limit and gone by 0.73 on the
#     9 % and the 12 % section with 4 % of camber: LOWER_SUCTION_SHARE. The knee
#     criterion's 0.606 is about half a degree earlier. With 2 % of camber the one
#     measured section of the fins' thickness form ([LS49], NACA 23012) keeps it at
#     0.64 to 0.68 and has its most lift that way at 0.72.
#   - past it the drag is the section's least drag plus |lift| x tan|incidence| with the
#     lift the section HAS (eight measured points within -13 to +30 %),
#   - and the lift does not stop there: it goes on along its line and levels where that
#     line is at about LOWER_LEVEL_DEG of incidence (4409: -0.5; 4412: -0.37 to -0.47),
#     or at the mark where that comes later. On 12 % sections the two nearly coincide;
#     on the 9 % one the suction goes well before the lift levels.
# Without camber the other way round IS the working side, where the table stands up to
# its limit, and [LS49]'s most lift that way falls in a line with camber (NACA 0012,
# 23012, 4412 at 1.5 million: -0.95, -0.68, -0.37) where the table's limit falls slowly
# at first (-0.94 at 2 %, -0.57 at 4 %). So the share runs from 1 at no camber to the
# measured one at LOWER_SHARE_CAMBER and stays there (`lower_suction_share`). Nothing
# measured lies between no camber and 1.8 %.
# Strip by strip, each at its own mark: a section's property, so a set's every blade is
# read with it. Not measured: whether a tapered blade lets go strip by strip or as a
# whole, as the simulated fins do. `let_go_below` stays for that second reading
# (`sethydro.OUTSIDE_FIN_RULE`), and the two bracket a hard turn's drag. A 15 % section
# keeps its suction past 0.84: the rule is early for sections that thick. A rough nose
# is earlier ([LS49] with its standard roughness: the drag doubled at 0.6 of the limit).
LOWER_SUCTION_SHARE = 0.70
LOWER_SHARE_CAMBER = 0.02
LOWER_LEVEL_DEG = -8.5


def lower_suction_share(camber_ratio: float) -> float:
    """The share of `cl_limit_lower` at which a section of this camber, driven from its
    curved side, loses the suction at its nose."""
    return 1.0 - (1.0 - LOWER_SUCTION_SHARE) * min(abs(camber_ratio) / LOWER_SHARE_CAMBER, 1.0)


def suction_lost_below(polars: list[SectionPolar], share: float | None = None,
                       level_deg: float = LOWER_LEVEL_DEG) -> list[SectionPolar]:
    """`polars` with every cambered section read the other way round as measured ones
    are: `held_below`, and below the angle at which its attached branch carries `share`
    of `cl_limit_lower` (default: `lower_suction_share` of its camber) the lift goes on
    along the attached line to `level_deg` of incidence, or to that mark if it comes
    later, and stays there; the drag there is the suction-lost one with that lift, the
    section's least drag plus |lift| x tan|incidence|. Where the table's stalled branch
    carries more than that, the table stands, lift and drag. A flat-inside or symmetric
    section, or one that carries nothing attached that way, is the table's throughout."""
    out = []
    for p, q in zip(polars, held_below(polars), strict=True):
        if (p.family is not FoilFamily.CAMBERED or p.attached_deg is None
                or p.cl_limit_lower > -1e-3):
            out.append(q)
            continue
        a, lo = p.alpha_deg, p.attached_deg[0]
        branch = np.linspace(lo, p.alpha0_deg, 257)
        s_p = lower_suction_share(p.camber_ratio) if share is None else share
        a_mark = float(np.interp(s_p * p.cl_limit_lower,
                                 np.maximum.accumulate(p.cl_at(branch)), branch))
        # the attached line, carried on behind its lower end at the section's own slope
        # (the working side's: a section may be attached this way for a hundredth of a
        # degree only, which gives no slope)
        slope = math.radians(p.slope_per_rad)
        a_level = min(level_deg, a_mark)
        at = np.maximum(a, a_level)
        line = np.where(at >= lo, p.cl_at(np.maximum(at, lo)),
                        float(p.cl_at(lo)) + slope * (at - lo))
        below = a < a_mark
        # Behind the lower end the table's stalled branch stands, lift and drag, wherever
        # it carries more than that (the bubble kind of section, and any section deep in
        # its stall): the two meet at the lower end, so the lift has no step. Where the
        # level is reached before the lower end, what is left of the attached branch is
        # not taken for it: the table counts again only once it has fallen under the level.
        if lo >= a_level:
            a_from = lo
        else:
            less = (a < lo) & (q.cl >= line)
            a_from = a[less].max() if less.any() else -np.inf
        table = below & (a < a_from) & (q.cl < line)
        cl = np.where(table, q.cl, np.where(below, line, q.cl))
        # elsewhere the resultant is square to the chord, with the lift the strip has.
        # Not the table's drag: its rows behind a lower end whose lift has collapsed (the
        # 4412 at -12 deg: 0.22 with a lift of -0.07) are a two-dimensional stall that
        # never settled, at twice what the tunnels have there
        lost = p.cd_min + np.abs(cl) * np.tan(np.radians(np.abs(a)))
        cd = np.where(table, np.maximum(q.cd, lost), np.where(below, lost, q.cd))
        out.append(dataclasses.replace(q, cl=cl, cd=cd))
    return out


# What sweep does to the suction at the leading edge. The lattice's drag is its far wake's
# (all of the suction a thin wing has at its nose) plus each strip's section drag from the
# table, and the table knows a section in a flow square to its leading edge. On a swept
# blade the section that meets the flow that way is the one cut square to the leading edge:
# shorter by cos S, so thicker and more cambered by 1/cos S, in a flow slower by cos S. It
# reaches its limit when the strip's lift is that limit times cos^2 S (Betz; the onset rule
# of [Pol96] for swept wings), a quarter of the section's at 60 deg. What happens then is
# measured, and is not what an unswept section does: the lift goes on (a vortex along the
# edge) and the suction goes gradually.
#
# Measured ([LG46]: untapered wings of NACA 23012 swept 0, 30, 45 and 60 deg, Reynolds
# numbers 1 to 2 million; bench/configs/swept-fin/lg46-wings.csv): of the way from the drag
# with all its suction to the resultant square to the chord, the 60 deg wing has gone 7 %
# at a lift of 0.41, 14 % at 0.53, 28 % at 0.64 and 45 % at 0.77; the 45 deg wing 4 % at
# 0.70, 7 % at 0.84 and 14 % at 1.0; the 30 deg wing 4 % at 1.06; the unswept one 4 % at
# 0.87 to 1.0 (its section's own drag rise, which the table has). [KB51]'s wing of 48.5 deg
# (NACA 64A010, 4 million) keeps 93-95 % to a lift of 0.72 at a Mach number of 0.08.
#
# The term, strip by strip. Nose load a = cl - cl_i cos S, with cl_i the lift the strip's
# section carries without a suction peak (thin-aerofoil theory on its camber line; it is
# cl_i / cos S for the section square to the edge, in a flow of cos^2 S the pressure).
# Onset where that section is at its limit: a_on = (L - cl_i') cos^2 S, L the table's
# limit of the section square to the edge and cl_i' its own no-peak lift; the other way
# round (the outside fin) the same with the lower limit as measured sections have it
# (`lower_suction_share`). Past the onset the strip has lost 1 - (a_on / |a|)^r of the
# thrust a^2 / (2 pi cos S) a swept strip's nose carries (with the strip's nose loading
# that expression adds up to the lattice's own total, lift x incidence less the far-wake
# drag, within 4 % on rectangles, sheared and tapered swept wings and three fins; the nose
# loading changes nothing on the measured wings and is left out). ONE fitted number,
# r = 0.8, on the drag of [LG46]'s three swept wings (0.006 rms in the drag coefficient,
# 0.004 on the 60 deg wing, where the reading error is 0.002 to 0.003; r = 2, a nose that
# keeps what it had at the onset, is 0.017 out). What the strip's own section has already
# lost by the table (its drag over its least) is not counted twice: the term is what the
# sweep loses beyond it, so it is nothing on an unswept strip.
#
# Checked, not fitted (bench/configs/swept-fin/sweep_term_check.py): the three simulated
# fins at the simulation's lift, drag over the lattice's without the term. Outline sweep
# 5 deg: nothing. 40 deg: +2, +6, +11, +13, +15 % at 9 to 15 deg (simulation 0, +3, +9,
# +12, +15). 60 deg: a rise of 56 points from 2 to 14 deg (simulation 58), its level 14
# points over the simulation's all along (the simulated section drag is under the table's
# from the first row); the other way round +27, +64, +91 % at -6, -9, -12 deg (+12, +49,
# +86). [KB51]'s wing: 0.007, 0.021, 0.025 at lifts of 0.62, 0.72, 0.75 where it has
# 0.005, 0.009, 0.019 (its Reynolds number is four times the table's edge, and a higher
# one delays the loss). And the measured wings most like a fin, [PS47]'s tapered ones of
# NACA 23012 cut along the flow at 0.6 to 1.25 million: leading edge swept 59 deg, aspect
# ratio 2.1: 0.004, 0.013, 0.029 at lifts of 0.47, 0.57, 0.67 where it has 0.007, 0.014,
# 0.022, and the other way round 0.001, 0.009, 0.024 at -0.15, -0.23, -0.33 where it has
# 0.002, 0.009, 0.018; swept 41 deg, aspect ratio 3: nothing to 0.84, as measured.
#
# Not in it: the lift the vortex adds past the onset ([LG46]'s 60 deg wing steepens by a
# third from a lift of 0.4; the simulated fin does not), and the lattice's lift slope is
# 7 % under [LG46]'s at 45 and 60 deg. Both make a swept fin's drag at a given force a
# little high here. Flat-inside sections have no camber line thin-aerofoil theory can use
# (their nose slope is not finite): half their limit stands in for cl_i, unchecked. Past
# 80 deg of sweep (a rounded tip's edge) the strip is read as 80. The section square to
# the edge is read at the table's edge where it is thicker than 16 % or more cambered
# than 5 %, which is every strip swept more than about 50 deg; a blunter nose keeps its
# suction longer, so the term is an upper reading there.
SWEEP_LOSS_EXPONENT = 0.8
SWEEP_CLIP_DEG = 80.0


@dataclass(frozen=True)
class NoseLimits:
    """Per strip of one blade, what `sweep_suction_lost` needs (`nose_limits`)."""

    shift: np.ndarray       # (nz,) lift the strip carries without a suction peak, cl_i cos S
    upper: np.ndarray       # (nz,) nose load with the section square to the edge at its limit
    lower: np.ndarray       # (nz,) the same the other way round, as a magnitude
    cos_sweep: np.ndarray   # (nz,)


def ideal_lift(family: FoilFamily, camber_ratio: float, camber_position: float,
               limit: float) -> float:
    """Lift coefficient at which a section has no suction peak at its nose: thin-aerofoil
    theory on a cambered section's camber line (2 x the integral of its slope times
    cos(theta)), nothing for a symmetric one. A flat-inside section's mean line starts
    square to the chord, where that integral does not exist: half its `limit` stands in."""
    if family is FoilFamily.FLAT_INSIDE:
        return 0.5 * limit
    if family is not FoilFamily.CAMBERED or camber_ratio <= 0.0:
        return 0.0
    return camber_ratio * _ideal_per_camber(round(camber_position * 1e3))


@functools.lru_cache(maxsize=64)
def _ideal_per_camber(position_key: int) -> float:
    from fingen.foil import _camber

    theta = np.linspace(0.0, math.pi, 2001)
    x = 0.5 * (1.0 - np.cos(theta))
    return float(2.0 * np.trapezoid(_camber(x, 1.0, position_key * 1e-3)[1] * np.cos(theta),
                                    theta))


def nose_limits_of(polars: list[SectionPolar], sweep_le: np.ndarray, camber_position: float,
                   table: str, measured_lower: bool = True) -> NoseLimits:
    """`NoseLimits` of strips whose own (streamwise) sections are `polars`, swept `sweep_le`
    [rad] at their leading edges. `measured_lower`: the other way round a cambered section
    keeps its suction to `lower_suction_share` of the table's limit, as the strips' polars
    have it after `suction_lost_below`; False where the strips are solved on the table's own
    lower end (the term is then nothing on an unswept strip on those polars too)."""
    lo_tc, hi_tc = {}, {}
    shift, upper, lower, cos_s = [], [], [], []
    for p, s in zip(polars, sweep_le, strict=True):
        c = math.cos(min(abs(float(s)), math.radians(SWEEP_CLIP_DEG)))
        if p.family not in lo_tc:
            lo_tc[p.family], hi_tc[p.family] = sections.thickness_range(p.family, table)
        cambered = p.family is FoilFamily.CAMBERED
        camber_n = min(p.camber_ratio / c, sections.camber_range(table)[1]) if cambered else 0.0
        q = sections.polar(p.family, min(max(p.thickness_ratio / c, lo_tc[p.family]),
                                         hi_tc[p.family]), p.reynolds, camber_n, table)
        own = ideal_lift(p.family, p.camber_ratio, camber_position, p.cl_limit)
        square = ideal_lift(q.family, q.camber_ratio, camber_position, q.cl_limit)
        share = lower_suction_share(q.camber_ratio) if cambered and measured_lower else 1.0
        shift.append(own * c)
        upper.append(max(q.cl_limit - square, 0.0) * c * c)
        lower.append(max(-share * q.cl_limit_lower + square, 0.0) * c * c)
        cos_s.append(c)
    return NoseLimits(shift=np.array(shift), upper=np.array(upper), lower=np.array(lower),
                      cos_sweep=np.array(cos_s))


def nose_limits(fin: FinParams, blade: Blade, speed: float, table: str = "v1",
                measured_lower: bool = True) -> NoseLimits:
    """`NoseLimits` of every strip of `blade`, the lattice of `fin`, at `speed` [m/s]."""
    sweep = np.zeros(len(blade.z_mid)) if blade.sweep_le is None else blade.sweep_le
    return nose_limits_of(strip_sections(fin, blade, speed, table), sweep,
                          fin.foil.camber_position, table, measured_lower)


def sweep_suction_lost(nose: NoseLimits, polars: list[SectionPolar], cl_local: np.ndarray,
                       alpha_eff_deg: np.ndarray,
                       exponent: float = SWEEP_LOSS_EXPONENT) -> np.ndarray:
    """(nz,) drag coefficient, on each strip's chord, of the leading-edge suction a strip
    has lost to its sweep beyond what its own section has lost by `polars` (see the block
    above). Nothing where the strip is not swept. A strip past the upper end of its
    section's attached range (either end, for a symmetric section) is read with the lift
    it had at the limit: the strip model's lift falls there, a swept strip's does not, and
    its drag does not come back."""
    cl = np.asarray(cl_local, dtype=float).copy()
    for k, (p, x) in enumerate(zip(polars, alpha_eff_deg, strict=True)):
        if p.attached_deg is None:
            continue
        if x > p.attached_deg[1]:
            cl[k] = max(cl[k], p.cl_limit)
        elif x < p.attached_deg[0] and p.family is FoilFamily.SYMMETRIC:
            cl[k] = min(cl[k], p.cl_limit_lower)
    a = cl - nose.shift
    on = np.where(a >= 0.0, nose.upper, nose.lower)
    mag = np.maximum(np.abs(a), 1e-12)
    share = np.where(mag > on, 1.0 - (on / mag) ** exponent, 0.0)
    thrust = a * a / (2.0 * math.pi * nose.cos_sweep)
    own = np.array([float(p.cd_at(x)) - p.cd_min
                    for p, x in zip(polars, alpha_eff_deg, strict=True)])
    return np.maximum(thrust * share - own, 0.0)


def solve_viscous(blades: list[Blade], polars: dict[str, list[SectionPolar]], speed: float,
                  leeway_deg: float, *, mirror: bool = True, mirror_strength: float = 1.0,
                  relax: float = 0.5, tol: float = 2e-3, max_iter: int = 120,
                  decamber0: np.ndarray | None = None,
                  nose: dict[str, NoseLimits] | None = None) -> ViscousSolution:
    """`solve` with every strip following its section polar (see the block above).

    `polars[blade.name]` holds one SectionPolar per strip (`strip_sections`).
    `nose[blade.name]` (`nose_limits`), where given, adds the leading-edge suction a
    swept strip loses (`sweep_suction_lost`) to that blade's drag; the lift is not touched.
    `decamber0` warm-starts the iteration from a neighbouring angle. Not
    converged does not raise: past the break several solutions can exist and
    the iteration may hunt between them; `converged` and `residual` say so."""
    if not blades:
        raise ValueError("solve_viscous needs at least one blade")
    cat = lambda k: np.vstack([getattr(b, k) for b in blades])  # noqa: E731
    A, B, ATE, BTE, CP, N = (cat(k) for k in ("A", "B", "ATE", "BTE", "CP", "normal"))
    offsets = np.cumsum([0] + [len(b.z_mid) for b in blades])
    strip = np.concatenate([b.strip + o for b, o in zip(blades, offsets[:-1], strict=True)])
    chord = np.concatenate([b.chord for b in blades])
    dz = np.concatenate([b.dz for b in blades])
    pol = [p for b in blades for p in polars[b.name]]
    if len(pol) != len(chord):
        raise ValueError("polars must hold one SectionPolar per strip of every blade")
    beta = math.radians(leeway_deg)
    d = np.array([math.cos(beta), math.sin(beta), 0.0])
    v_inf = speed * d
    q = 0.5 * RHO_SEAWATER * speed**2

    core2 = _other_blade_core(blades) if len(blades) > 1 else 0.0

    def influence(P: np.ndarray) -> np.ndarray:
        P = P[:, None, :]
        v = _horseshoe(P, A[None], B[None], ATE[None], BTE[None], d, core2)
        if mirror:
            v = v + mirror_strength * _horseshoe(
                P, (B * _MIRROR)[None], (A * _MIRROR)[None],
                (BTE * _MIRROR)[None], (ATE * _MIRROR)[None], d, core2)
        return v

    aic_inv = np.linalg.inv((influence(CP) * N[:, None, :]).sum(-1))
    mid = influence(0.5 * (A + B))
    rhs0 = -(N @ v_inf)
    # strip lift along the blade normal per unit circulation (Kutta–Joukowski on the freestream)
    kj_n = RHO_SEAWATER * (np.cross(np.broadcast_to(v_inf, A.shape), B - A) * N).sum(-1)
    n_strip = len(chord)
    delta = (np.array([-math.radians(p.alpha0_deg) for p in pol]) if decamber0 is None
             else np.asarray(decamber0, dtype=float).copy())
    two_pi = 2.0 * math.pi
    a_lo, a_hi = math.radians(float(pol[0].alpha_deg[0])), math.radians(float(pol[0].alpha_deg[-1]))
    step_max = math.radians(1.0)
    # Spanwise smoothing of the update, blade by blade. Past the break a strip
    # method has a saw-tooth mode — one strip stalls, its neighbour is driven
    # the other way by the shed vorticity, and the pair runs away. Spreading a
    # quarter of each strip's correction to its neighbours (a discrete
    # diffusion of the UPDATE, not of the solution) removes it and vanishes at
    # convergence, where the update is zero.
    smooth = np.zeros((n_strip, n_strip))
    for o0, o1 in zip(offsets[:-1], offsets[1:], strict=True):
        for k in range(o0, o1):
            lo_k, hi_k = max(k - 1, o0), min(k + 1, o1 - 1)
            smooth[k, k] += 0.5
            smooth[k, lo_k] += 0.25
            smooth[k, hi_k] += 0.25

    def state(dl: np.ndarray):
        g = aic_inv @ (rhs0 - speed * dl[strip])
        c = np.bincount(strip, weights=kj_n * g, minlength=n_strip) / (q * chord * dz)
        a = np.clip(c / two_pi - dl, a_lo, a_hi)
        cv = np.array([float(p.cl_at(math.degrees(x))) for p, x in zip(pol, a, strict=True)])
        return g, c, a, cv - c

    gamma, cl_k, a_eff, resid = state(delta)
    best = (float(np.abs(resid).max()), delta.copy())
    omega, it = relax, 0
    while it < max_iter and best[0] >= tol:
        it += 1
        trial = delta + np.clip(smooth @ (omega * resid / two_pi), -step_max, step_max)
        g2, c2, a2, r2 = state(trial)
        r_max = float(np.abs(r2).max())
        if r_max < best[0]:
            delta, gamma, cl_k, a_eff, resid = trial, g2, c2, a2, r2
            best = (r_max, trial.copy())
            omega = min(omega * 1.15, relax)
        else:                              # overshoot: keep the iterate, shorten the step
            omega *= 0.5
            if omega < 1e-3:
                break
    if best[0] >= tol:
        # The fixed-point update above assumes a section slope near 2 pi. Where a section's
        # lift steps (the lower end of a cambered section's attached range, where the flow
        # lets go on the flat side and the table has three times that slope over half a
        # degree; the fin on the outside of a turn sits there) it hunts and stops short.
        # Strip lift is linear in the offsets, so the exact Jacobian of the residual is at
        # hand: Newton steps with the sections' local slopes, each kept only if it lowers
        # the largest residual. A solve the loop above already closed never gets here.
        unit = np.zeros((len(strip), n_strip))
        unit[np.arange(len(strip)), strip] = 1.0
        dc = (unit.T * kj_n) @ aic_inv @ unit * (speed / (q * chord * dz))[:, None]
        h = math.radians(0.05)
        eye = np.eye(n_strip)
        for _ in range(max_iter):
            cl_m, cl_0, cl_p = (np.array([float(p.cl_at(math.degrees(x + d)))
                                          for p, x in zip(pol, a_eff, strict=True)])
                                for d in (-h, 0.0, h))
            accepted = False
            # a strip on a corner of its section's curve has two slopes: the mean first,
            # then either side
            for slope in ((cl_p - cl_m) / (2.0 * h), (cl_p - cl_0) / h, (cl_0 - cl_m) / h):
                jac = slope[:, None] * (-dc / two_pi - eye) + dc
                try:
                    step = np.clip(np.linalg.solve(jac, -resid), -step_max, step_max)
                except np.linalg.LinAlgError:
                    continue
                t = 1.0
                while t > 0.01:
                    trial = delta + t * step
                    g2, c2, a2, r2 = state(trial)
                    r_max = float(np.abs(r2).max())
                    if r_max < best[0]:
                        accepted = True
                        break
                    t *= 0.5
                if accepted:
                    break
            if not accepted:
                break
            it += 1
            delta, gamma, cl_k, a_eff, resid = trial, g2, c2, a2, r2
            best = (r_max, trial.copy())
            if r_max < tol:
                break
    resid_max = best[0]
    converged = resid_max < tol

    v_local = v_inf + (mid * gamma[None, :, None]).sum(1)
    force = RHO_SEAWATER * gamma[:, None] * np.cross(v_local, B - A)
    lift_dir = np.array([-math.sin(beta), math.cos(beta), 0.0])
    wake = far_wake_drag(gamma, ATE, BTE, d, np.concatenate([b.cp_frac[b.strip] for b in blades]),
                         mirror=mirror, mirror_strength=mirror_strength,
                         group=(np.concatenate([np.full(b.n_panels, k)
                                                for k, b in enumerate(blades)])
                                if len(blades) > 1 else None))
    a_deg = np.degrees(a_eff)
    cd_k = np.array([float(p.cd_at(a)) for p, a in zip(pol, a_deg, strict=True)])
    sep = np.array([a > p.alpha_break_deg for p, a in zip(pol, a_deg, strict=True)])
    out: dict[str, ViscousLoads] = {}
    i0 = 0
    for b, o in zip(blades, offsets[:-1], strict=True):
        n, nz = b.n_panels, len(b.z_mid)
        f = force[i0:i0 + n]
        lift = f @ lift_dir
        strip_lift = np.bincount(b.strip, weights=lift, minlength=nz)
        total = float(lift.sum())
        ok = abs(total) > 1e-12
        cdi = float(wake[i0:i0 + n].sum()) / (q * b.area)
        cdp = float((cd_k[o:o + nz] * b.chord * b.dz).sum()) / b.area
        cds = 0.0
        if nose is not None and b.name in nose:
            lost = sweep_suction_lost(nose[b.name], pol[o:o + nz], cl_k[o:o + nz],
                                      a_deg[o:o + nz])
            cds = float((lost * b.chord * b.dz).sum()) / b.area
        out[b.name] = ViscousLoads(
            cl=total / (q * b.area), cd=cdi + cdp + cds, cd_induced=cdi,
            cd_induced_near=float((f @ d).sum()) / (q * b.area), cd_profile=cdp,
            cl_local=cl_k[o:o + nz].copy(), alpha_eff_deg=a_deg[o:o + nz].copy(),
            separated=sep[o:o + nz].copy(), z=b.z_mid,
            x_cp_m=float((lift * b.xq_local).sum() / total) if ok else float("nan"),
            z_cp_m=float((strip_lift * b.z_mid).sum() / total) if ok else float("nan"),
            cd_sweep=cds)
        i0 += n
    return ViscousSolution(loads=out, converged=converged, iterations=it, residual=resid_max,
                           decamber=delta)


def viscous_polar(fin: FinParams, speed: float, angles_deg, *, nz: int = 12, nx: int = 3,
                  table: str = "v0", mirror_strength: float = 1.0,
                  ) -> list[tuple[float, ViscousLoads, bool]]:
    """Polar of one blade alone on the mirror: (angle, loads, converged) per angle,
    each angle warm-started from the one before."""
    b = blade_from_fin("blade", fin, nz=nz, nx=nx)
    pol = {"blade": strip_sections(fin, b, speed, table)}
    rows, warm = [], None
    for a in angles_deg:
        sol = solve_viscous([b], pol, speed, float(a), decamber0=warm,
                            mirror_strength=mirror_strength)
        warm = sol.decamber
        rows.append((float(a), sol.loads["blade"], sol.converged))
    return rows
