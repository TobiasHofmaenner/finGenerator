# The blade under its own load: lattice and beam solved together (2026-11-30)

`fingen.aeroelastic` (opt-in, nothing in the scoring or the gates uses it). Until now the
flex model (`fingen.flex`) bent and twisted a blade under a load whose shape it assumed (lift
in proportion to the chord, acting at the quarter chord), and the lattice always saw the
blade as moulded. Here the lattice's strip loads and the sections' own moments about their
quarter chords drive the beam, the beam's incidence change per station turns the lattice's
strips, and the two are iterated to agreement (6-7 passes, 0.15-0.3 s for a knee).

**What this is and is not.** Static and attached only. The beam's three 3-D factors are
anchored on finite-element models under this kind of load (below); those models are
isotropic and clamped across the whole root. A print is neither, and no printed blade has
been measured: a bench measurement of deflection and twist under a tip load, with the fin
held as a board holds it, is the check that is still owed.

## Rigid against flexed

`coupled_knee.py <fin.json> <speed> [material ...]`, 8.5 m/s:

| | knee, rigid | flexed, PPA-CF | flexed, PET-CF | twist at the tip at the knee | tip deflection |
|---|---|---|---|---|---|
| shipped gen-2 side | 7.06°, 224 N | 7.16°, 225 N | 7.22°, 225 N | −0.25° / −0.38° | 4.1 / 6.2 mm |
| gen-3 side | 7.89°, 250 N | 8.42°, 253 N | 8.67°, 255 N | −1.6° / −2.4° | 6.7 / 10.1 mm |
| the tunnel fin's shape | 12.30°, 292 N | 12.30°, 292 N | | −0.1° | 2.2 mm |

- **The knee's force hardly moves (1-2 %); its angle does** on the gen-3 side, by 0.5° in
  PPA-CF and 0.8° in PET-CF: the blade has to be turned further for the same force. The
  lift line's slope changes by 1 % or less.
- **The section's own moment is what the one-way model left out.** These sections carry
  their lift at 0.32-0.43 of the chord at the knee (section moment −0.06 to −0.07 on the
  flat-inside side, −0.11 on the cambered one), against an elastic axis at 0.43-0.46. The
  nose-up torsion the one-way model takes from lift at the quarter chord is mostly not
  there, and the rake's washout is left alone: with the old factors, +0.21° at the gen-2
  side's tip one way and −0.47° with the moment; −1.09° and −2.32° on the gen-3 side.
- **A cambered blade twists where it carries no lift.** The section's moment does not go to
  zero with the lift. At the rigid blade's zero-lift angle:

  | | tip twist | side force made | drag |
  |---|---|---|---|
  | gen-3 side, 8.5 m/s, PPA-CF / PET-CF | −0.8° / −1.2° | 7 / 11 N the wrong way | +1.9 % / +3.3 % |
  | gen-3 side, 5 m/s | −0.3° / −0.4° | 1 N | +1 % |
  | gen-2 side, 8.5 m/s | −0.5° / −0.8° | 3 / 5 N | +2.5 % / +3.8 % |

  So the toe angle that trims a flexing cambered fin is not one angle: it moves with the
  square of the speed. Small at these stiffnesses.

## The beam's factors, anchored on loads spread along the span

`fingen.flex` softens the raw beam by 1.2-1.7 in bending and 1.3-1.8 in torsion. Those
factors came from a uniform-pressure demo read at the very tip, and from couples applied at
the tip. `scripts/flex_anchor_distributed.py` runs two finite-element cases per blade on one
mesh (A: the lattice's strip lift at 6° and 8.5 m/s at the quarter chord; B: a couple
alone, spread as the square of the chord) and reads slab by slab what the RAW beam needs
(`anchor-distributed.json`; second-order elements of 1.8 mm; PPA-CF as an isotropic
material; root plane clamped):

| blade | root chord / depth | bending | torsion | rake term | `fingen.flex` has |
|---|---|---|---|---|---|
| gen-2 side | 0.88 | 1.08 | 0.99 | 1.14 | 1.49, 1.50 |
| gen-3 side | 0.74 | 1.00 | 0.91 | 0.83 | 1.41, 1.59 |
| gen-3, tip 0.35 | 0.74 | 1.02 | 0.92 | 0.96 | |
| gen-3, sweep 5° | 0.74 | 1.10 | 0.92 | (0.63) | |
| gen-3, sweep 40° | 0.74 | 1.23 | 1.11 | 1.15 | |
| the tunnel fin's shape | 0.83 | 0.99 | 0.87 | 0.84 | 1.46, 1.53 |
| flat inside, default outline | 0.40 | 1.21 | 1.22 | 1.13 | 1.22, 1.77 |
| | 0.63 | 1.19 | 1.23 | 1.09 | 1.35, 1.65 |
| | 0.96 | 1.13 | 1.13 | 0.89 | 1.53, 1.45 |
| | 1.25 | 1.07 | 1.01 | 0.72 | 1.69, 1.30 |
| cambered, default outline | 0.81 | 1.07 | 1.01 | 0.97 | 1.44, 1.54 |
| symmetric, default outline | 0.81 | 1.03 | 1.05 | 0.91 | |
| | 0.96 | 1.01 | 0.99 | 0.81 | |

- **Under a spread load the raw beam is nearly right.** Bending 0.99-1.23, with no rise
  toward stubby blades (the old slope went from 1.22 to 1.69 over the same range and is
  right only at its slender end, the measured hydrofoil of [Zar14]). Torsion 0.87-1.23.
- **The rake term needs a little less than the bending it is built on** (0.83-1.15 of the
  raw term against 0.99-1.23), and less the stubbier the blade. On the unswept blade the
  term is too small to read a factor from.
- **One set for all, in `fingen.aeroelastic`:** bending 1.09, torsion 1.03, rake 0.95 of
  the raw term. Against the thirteen: deflection −1 % in the mean and 16 % at worst (the
  40° sweep and the most slender blade), where the old factors are +31 % and 57 %; tip
  incidence change within 0.25° on every fin-shaped blade (root chord over depth 0.7-1.0).
  The blade of 0.40 is off by 1.7° in 5.3° and is outside what this is for.
- **A couple alone bends the swept blades a little** (0.2-0.5 mm at the tip where the lift
  case gives 3-7 mm): a coupling the beam does not have.

The gen-3 side at its knee's load, lift and section moment together
(`scripts/flex_load_check.py`, `check-gen3-knee.json`), at 0.94 of the depth:

| | deflection | incidence change |
|---|---|---|
| finite elements (1.8 mm; 1.2 mm gives +0.6 % and −1.11°) | 5.49 mm | −1.15° |
| the beam with the factors above | 5.76 mm | −1.43° |
| the beam with `fingen.flex`'s factors | 7.40 mm | −2.09° |

**What this touches that is not changed here.** The structural gates read `fingen.flex`
with its own factors and its own load: tip deflection a third too large, and a washout that
differs in size and on the gen-2 side in sign from what the blade does under its real load.
Stresses are not affected (the internal moments are exact whatever the stiffness). Whether
the gates move to the anchored beam is a decision for the gates review (plan 3.4).

## The gates read the anchored beam (2026-12-18)

Until now only `fingen.aeroelastic` used the three factors anchored above; the gates in
`optimize.evaluate` (tip deflection, washout) kept `fingen.flex`'s own, flagged here for
the gates review. Under the set models they now pass `aeroelastic.BEAM` to the same solve
(the one-blade path keeps flex's own, so no file of an earlier generation moves). On eight
sets of the test rider and the range: tip deflection 23 % lower on every fin (the "calmer"
set's centre 11.4 % of span where it read 14.8 on a bound of 15); a centre fin's washout
0.7 to 2.0 % where it read 1.4 to 3.0 on a gate of 3 (four centres sat on that gate; none
does now); scores unchanged to the third decimal. Not in the gate: a cambered section's
own pitching moment, which the coupled model has and which twists a side fin further;
side fins read 0.2 to 1.2 % here and are nowhere near the gate. Not measured: the print.

