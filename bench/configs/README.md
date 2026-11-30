# The other setups: what a whole set shows that one blade does not (2026-11-30)

Question. Generation 3 designs one blade and holds it against an assumed share of the turn's force (`sizing.CONFIG_DOMINANT_SHARE`: 0.6 of the fins' force for a thruster's side fin, 0.75 for a twin's, 0.45 for a quad's front fin, 0.65 for the side fin of a 2 + 1, 1 for a single). The quiz offers all five setups. What does each lack before it can be offered, and is the one-blade reading the right base for them?

What was done. A new module, `fingen.sethydro`, reads the placed set with the viscous lattice the way `fingen.bladehydro` reads one blade: every fin in the wash of the others, on section table v1 and the board's weakened mirror. It gives the set's knee (the first fin to reach the knee criterion's mark), the side force there, each fin's share, and the set's drag going straight and at a given side force. Nothing in the scoring uses it yet. No simulation was run for this; the check below is against a set simulation already on file.

Files: `set_reading.py` (one or more sets at one rider's turn; `set-reading.json`), the six set files `*.json`, `thruster_set_check.py` (the lattice set beside the stored thruster simulation), `symmetric_limit.py` (the knee criterion on the stored symmetric polars).

## The check: the lattice set beside the thruster simulation on file

The shipped gen-2 side fins with the ridden gen-1 centre at the default placement (toe 3.5°, cant 8°), 8.5 m/s, on a flat wall (`../mount/`, 2026-11-13, mesh level 2: a coarse mesh, good for the split between fins and not for absolute drag). The lattice with a perfect mirror. Forces in newtons per fin; "left" is the fin on the outside of the turn.

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 0 | right | +0.3 / +3.0 | 12.2 / 13.3 |
| 0 | left | -0.3 / -2.8 | 12.2 / 13.3 |
| 0 | center | +0.0 / +4.4 | 3.1 / 4.2 |
| 0 | **set** | +0.0 / +4.5 | 27.5 / 30.8; the outside fin's part 0.44 / 0.43 |
| 5 | right | +116.0 / +110.0 | 9.0 / 9.7 |
| 5 | left | +95.6 / +99.1 | 30.6 / 32.6 |
| 5 | center | +53.1 / +48.2 | 5.0 / 6.9 |
| 5 | **set** | +264.7 / +257.3 | 44.6 / 49.1; the outside fin's part 0.69 / 0.66 |
| 10 | right | +234.9 / +214.3 | 18.0 / 19.1 |
| 10 | left | +106.2 / +99.0 | 62.0 / 48.7 |
| 10 | center | +116.5 / +105.4 | 11.2 / 19.5 |
| 10 | **set** | +457.6 / +418.7 | 91.3 / 87.3; the outside fin's part 0.68 / 0.56 |

- At 5° of leeway the lattice has the set's side force within 3 % and its drag 9 % low; both side fins are within 7 % in force and drag, the centre 10 % high in force and 28 % low in drag.
- At 10° the set's side force is 9 % high and its drag 5 % high, with the outside fin's drag 27 % high and the centre's 43 % low. The centre's thin sections are past their kink there.
- **In the simulation itself the fin on the outside of the turn is two thirds of the set's drag at 5° (32.6 of 49.1 N) and more than half at 10°.** It sits at minus (leeway + toe), its flat face on the suction side, and from about 5.5° of leeway it is stalled on that face. It still pushes the way the turn needs: 99 N of the set's 257 N at 5°.

## Six sets at one turn

60 kg, 7.5 m/s, 48° of lean: the turn asks 412 N of the fins together. The working force is `sizing`'s sustained load, 138 N for the set. Default placement for every set. The gen-3 side fin is the search's fin for this turn (`../design-points/fins/sliders-v7.5-lean48.json`, 8 700 mm², 5 % camber); the centre is the ridden gen-1 centre (t/c 0.046); the single is the stand-in 240 mm longboard fin. Hold here is the set's force at its knee over 412 N, which is not the one-blade hold of the scoring (a blade's force at its knee over its assumed share).

| set | knee of the set: leeway °, first fin | each fin's own knee ° | force at the knee N | hold on the set | shares at the knee | shares at the working force | drag going straight N | drag at the working force N | of it the outside fins' |
|---|---|---|---|---|---|---|---|---|---|
| thruster, gen-3 sides, gen-1 centre | 9.9, centre | centre 9.9, loaded side 11.6 | 348 | 0.84 | side 0.51, outside side 0.25, centre 0.24 | 0.57, 0.22, 0.21 | 10.2 | 21.5 | 0.60 |
| thruster, gen-2 sides, gen-1 centre | 9.8, centre | centre 9.8, loaded side 10.6 | 330 | 0.80 | 0.49, 0.25, 0.25 | 0.42, 0.37, 0.21 | 22.3 | 28.2 | 0.64 |
| twin, two gen-3 sides | 11.7, loaded side | 11.7 | 300 | 0.73 | 0.67, 0.33 | 0.68, 0.32 | 7.7 | 23.4 | 0.73 |
| quad, four gen-3 sides | 11.1, loaded front | front 11.1, rear 15.4 | 503 | 1.22 | front 0.41, rear 0.29, outside front 0.19, outside rear 0.12 | 0.54, 0.48, 0.12, −0.13 | 16.5 | 23.5 | 0.51 |
| 2 + 1, longboard centre, gen-3 sides | 7.6, centre | centre 7.6, loaded side 11.4 | 494 | 1.20 | centre 0.56, side 0.29, outside side 0.15 | 0.55, 0.42, 0.03 | 16.7 | 20.0 | 0.29 |
| single, longboard fin | 7.0 | 7.0 | 311 | 0.76 | 1 | 1 | 9.0 | 11.2 | none |

Reading.

- **The drag of a turn is mostly the outside fin's, and the scoring does not count it.** "Drag at the working force" in the score is the loaded blade's alone (5.5 N for the gen-3 side here). The set pays 21.5 N, 12.8 N of it on the outside side fin. On a twin it is 17.1 of 23.4 N. The outside fin of a cambered pair is past its section's lower end from 2° of leeway (toe 3.5° against a lower end near −5.5°), a flat-inside one from the start. The lattice's number for a stalled outside fin is the weak part of this reading (6 % low to 27 % high against the simulation above; `lattice.held_below` and the record of `../phase2b/outside-fin/`).
- **The shares are results, not the assumed numbers, and they move with leeway.** A thruster's loaded side fin: 0.42–0.57 at the working force and 0.49–0.51 at the knee, against 0.6. A twin's: 0.67–0.68 against 0.75. A quad's front fin with the same blade behind it: 0.54 falling to 0.41, against 0.45. In a 2 + 1 the centre carries 0.55, where the library sizes the small side fin as the main one.
- **In a set with a centre fin the centre reaches its mark first.** The thin ridden centre in the sides' wash gets there at 9.8–9.9° of leeway, the loaded side fin at 10.6° (gen 2) and 11.6° (gen 3). For a thin symmetric section the mark is the kink of its lift line (next section), behind which its lift goes on rising at a lower slope: a milder event than a side fin leaving its line. A thicker centre moves it later (`tests/test_sethydro.py`).
- **A strongly cambered side fin is not trimmed by the default toe.** Going straight each gen-3 side fin pulls 26.5 N outward at 3.5° of toe (the gen-2 flat-inside fin: 0.3 N; the mount study's "toe = the foil's zero-lift angle"); the quad's rear pair at 2° of toe 40.6 N each. That is in the trim drag the search already pays; with the set scored, toe becomes something the search can set against the outside fin's drag in the turn.
- A quad of four full-size fins and a 2 + 1 around a longboard fin hold far more than the turn asks (1.2): sets nobody would mount, read here only to show the split.

## Thin symmetric sections: the criterion's mark is the kink

The knee criterion takes 0.606 of the most lift a section carries attached. Table v1 ends the attached range of a thin symmetric section where a bubble opens at its nose (t/c 0.046–0.05: 4.6–5.3°, lift 0.47–0.55), and 0.606 of that put the knee of thin symmetric blades 3.5–5° before the 5 % point of their 3-D polars (`docs/GEN3-PLAN.md` 2b.1, open since 2026-11-22). The measurement ([MG51], NACA TN 2502, read in full for this): the 6 % NACA 64A006 leaves its line at 4.5–5° with a lift of 0.50 and goes on to a flat top of 0.83 at 9° (wall-corrected; the 4.2 % double wedge 0.81). So the table's kink is the measured one, and what was missing is that a thin section's top is not its kink. `sethydro.THIN_SECTION_LIMIT = 0.83` counts a section's limit as no less than that top; the mark on a thin symmetric section then is 0.606 × 0.83 = 0.50, the kink itself.

| blade | lowest section limit in the table | polar: 2 % below its line ° | 5 % below ° | criterion today ° | with the limit at 0.83 ° |
|---|---|---|---|---|---|
| gen-1 centre as ridden, symmetric | 0.51 | 8–12 (≈ 9) | 8–12 (≈ 10) | 4.9 | 7.2 |
| gen-1 centre as ridden, symmetric, mesh level 5, one-degree steps | 0.51 | 8–9 (≈ 8.2) | 9–10 (≈ 9.9) | 4.9 | 7.2 |
| gen-1 centre as ridden, symmetric, mesh level 6, one-degree steps | 0.51 | 9–10 (≈ 9.2) | 9–10 (≈ 9.8) | 4.9 | 7.2 |
| longboard single (stand-in, 240 mm, raked 45°), symmetric t/c 0.08, mesh level 5 | 0.63 | 9–10 (≈ 9.6) | 11–12 (≈ 11.6) | 6.1 | 6.8 |
| gen-1 centre with t/c 0.09 instead of 0.046, mesh level 5 | 0.88 | 9–10 (≈ 9.1) | 9–10 (≈ 9.4) | 9.5 | 9.5 |
| gen-2 side's planform with a symmetric foil of t/c 0.05, mesh level 5, one-degree steps | 0.47 | 7–8 (≈ 7.1) | 8–9 (≈ 8.1) | 3.8 | 6.0 |
| the same, mesh level 6 | 0.47 | 7–8 (≈ 7.2) | 7–8 (≈ 8.0) | 3.8 | 6.0 |
| gen-2 side's planform, symmetric t/c 0.066, mesh level 5, one-degree steps | 0.59 | 7–8 (≈ 7.2) | 8–9 (≈ 8.5) | 5.0 | 5.9 |
| gen-2 side's planform, symmetric t/c 0.080, mesh level 5, one-degree steps | 0.79 | 7–8 (≈ 7.3) | 8–9 (≈ 8.7) | 6.9 | 6.9 |
| the same, mesh level 6 | 0.79 | 8–9 (≈ 8.0) | 8–9 (≈ 8.7) | 6.9 | 6.9 |
| the same, mesh level 7 (level 6 with the nose split once more) | 0.79 | 8–9 (≈ 8.8) | 9–10 (≈ 9.5) | 6.9 | 6.9 |
| gen-2 side's planform, symmetric t/c 0.066, mesh level 5, at 5 m/s | 0.59 | 7–8 (≈ 7.2) | 8–9 (≈ 8.3) | 4.5 | 5.9 |

- The three blades the limit moves (t/c 0.046, 0.050, 0.066) come to 2.0–2.7° before their 5 % points, from 3.5–5.0°. Side fins sit 1.0–2.6° before theirs on the same meshes.
- The t/c 0.080 blade and the thick centre do not move (their most loaded strips are above 0.83).
- The deep single raked 45° is still read 4.8° before its 5 % point: the low side, and a planform no check so far covers.
- Flat-inside sections (limits from 0.99) and cambered ones from 3 % of camber (from 0.92) are above the limit, so no side fin searched or shipped moves.
- What this rests on: one tunnel report at a Reynolds number of 5.8 million, fifteen to thirty times a fin's, and our own wall-function polars, where a thin nose on mesh levels 5 and 6 is a lower reading. `bladehydro.knee` does not have the limit yet.

## What this is not

- Not a result on any set of gen-3 fins: no such set has been simulated. The one check is a gen-2 thruster on a coarse mesh.
- Every fin is fully under water, as on the flat wall of the set simulations. Whether the outside fin of a hard, banked turn is, the model does not know. If it is not, its drag and its quarter to a third of the side force go with it.
- The scoring is unchanged. Whether hold and drag are read on the set, and what the hold floor is on that measure, are open.
