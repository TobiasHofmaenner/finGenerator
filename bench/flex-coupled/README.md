# The blade under its own load: lattice and beam solved together (2026-11-30)

`fingen.aeroelastic` (opt-in, nothing in the scoring uses it yet). Until now the flex model
(`fingen.flex`) bent and twisted a blade under a load whose shape it assumed (lift in
proportion to the chord, acting at the quarter chord), and the lattice always saw the blade as
moulded. Here the lattice's strip loads and the sections' own moments about their quarter
chords drive the beam, the beam's incidence change per station turns the lattice's strips, and
the two are iterated to agreement (6-7 passes, 0.15 s for a knee).

**What this is and is not.** Static and attached only. The beam's bending and torsion carry
factors fitted on a finite-element model; its twist has a sign check and no measurement. The
numbers below are the beam's reading of these blades, to be checked before anything is built
on them: a finite-element run under these loads, a bench measurement of twist under a tip
load, and one simulation of a flexed shape below the knee.

`coupled_knee.py <fin.json> <speed> [material ...]`, 8.5 m/s:

| | knee, rigid | flexed, PPA-CF | flexed, PET-CF | twist at the tip at the knee | tip deflection |
|---|---|---|---|---|---|
| shipped gen-2 side | 7.06°, 224 N | 7.26°, 226 N | 7.36°, 227 N | −0.5° / −0.7° | 5.7 / 8.5 mm |
| gen-3 side | 7.89°, 250 N | 8.65°, 255 N | 9.01°, 257 N | −2.3° / −3.5° | 8.8 / 13.1 mm |
| the tunnel fin's shape | 12.30°, 292 N | 12.31°, 292 N | | −0.2° | 2.9 mm |

- **The knee's force hardly moves (1-3 %); its angle does** on the gen-3 side, by 0.8° in
  PPA-CF and 1.1° in PET-CF: the blade has to be turned further for the same force.
- **Twice the twist the one-way estimate gave**, and on the gen-2 side the other sign
  (tip at the knee's force, PPA-CF):

  | | one-way, load ∝ chord at the quarter chord | lattice loads, no section moment | coupled, with the section moment |
  |---|---|---|---|
  | gen-2 side | +0.21° | +0.27° | −0.47° |
  | gen-3 side | −1.09° | −0.99° | −2.32° |

  The lattice's load shape changes little. The section moment does the rest: these sections
  carry their lift at 0.32-0.43 of the chord at the knee (section moment −0.06 to −0.07 on
  the flat-inside side, −0.11 on the cambered one), against an elastic axis at 0.43-0.46.
  The nose-up torsion the one-way model takes from lift at the quarter chord is mostly not
  there, and the rake's washout is left alone.
- **A cambered blade twists where it carries no lift.** The section's moment does not go to
  zero with the lift. At the rigid blade's zero-lift angle and 8.5 m/s the gen-3 side's tip
  is turned by −1.2° in PPA-CF (−1.8° in PET-CF), which makes 13 N (18 N) of side force the
  wrong way and 3 % (6 %) more drag; at 5 m/s −0.4° and 2 N. The gen-2 side: −0.7° and 5 N
  more side force at 8.5 m/s. So the toe angle that trims a flexing cambered fin is not one
  angle: it moves with the square of the speed. Small in drag at these stiffnesses; a
  softer blade would make it a first-order matter.
- The lift line's slope changes by 1 % or less: the washout from the rake and what is left
  of the nose-up torsion nearly cancel in the slope.

## The beam against a finite-element model under the same load (2026-11-30)

`scripts/flex_load_check.py`: the coupled point's strip lift and section moment put on a
CalculiX model of the blade (isotropic, the card's modulus, root plane clamped, the last
2.5 % of the depth cut off for the mesher), and on the beam, one way. Elements of 1.8 mm,
second order. On elements of 1.2 mm (255 000 against 135 000) the gen-3 side's
deflection moves by 0.6 % and its incidence change by 3 % (−1.11° against −1.15°): the
finite-element numbers are settled to that.

| at 0.94 of the depth | deflection, FEM | beam | incidence change, FEM | beam |
|---|---|---|---|---|
| gen-2 side, 225 N, PPA-CF | 3.41 mm | 4.55 mm | −0.41° | −0.40° |
| gen-3 side, 254 N, PPA-CF | 5.46 mm | 7.40 mm | −1.15° | −2.09° |

- **The beam bends a third too much on both blades** (1.33 and 1.36 at the tip, 1.5-1.7
  inboard). Its bending carries a root-compliance factor of 1.4-1.5 fitted on tip-load
  cases; without it the beam would be within 5 % of these two. Under a load spread along
  the span that factor is not wanted, or far smaller.
- **The twist is right on the gen-2 side and 1.8 times too large on the gen-3 side.** The
  rake's washout goes with the bending slope, so it inherits the bending's error; on the
  gen-2 side that is offset, on the thin cambered gen-3 side it is not.
- **So the table at the top overstates the gen-3 side's flex**: its tip turns by about 1.2°
  at the knee, not 2.3°, and its knee moves by roughly half of what is printed there. The
  numbers stay as computed until the beam is anchored again on loads of this kind; the
  direction of every statement above stands, the sizes do not.
