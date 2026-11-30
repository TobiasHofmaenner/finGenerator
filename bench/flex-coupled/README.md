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
- **Twice the twist the one-way estimate gave** (`../knee/one-degree/flex_knee_whatif.py`:
  +0.2° on the gen-2 side, −1.1° on the gen-3 side), and the gen-2 side's sign is the other
  way. The difference is the centre of pressure. A cambered or flat-inside section carries
  its lift near 0.35-0.40 of the chord at these loads, not at the quarter chord, which is
  about where the elastic axis lies; the nose-up torsion the one-way model had from lift at
  the quarter chord is mostly not there, and the rake's washout is left alone.
- **A cambered blade twists where it carries no lift.** The section's moment does not go to
  zero with the lift. At the rigid blade's zero-lift angle and 8.5 m/s the gen-3 side's tip
  is turned by −1.2° in PPA-CF (−1.8° in PET-CF), which makes 13 N (18 N) of side force the
  wrong way and 3 % (6 %) more drag; at 5 m/s −0.4° and 2 N. The gen-2 side: −0.7° and 5 N
  more side force at 8.5 m/s. So the toe angle that trims a flexing cambered fin is not one
  angle: it moves with the square of the speed. Small in drag at these stiffnesses; a
  softer blade would make it a first-order matter.
- The lift line's slope changes by 1 % or less: the washout from the rake and what is left
  of the nose-up torsion nearly cancel in the slope.
