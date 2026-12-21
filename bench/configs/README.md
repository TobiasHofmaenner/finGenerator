# The other setups, and scoring the set (2026-11-30 and 2026-12-01)

> **Correction, 2026-12-07.** Every "drag at the turn's force" in this record for a set searched or scored on the placed set between 2026-12-02 and 2026-12-07, and every score built on it, is too low for a set that holds under 1: by 13 to 40 N for the generation-3 sets, 13 N for gen 2. The turn's force was priced at the set's knee, and the searches parked the outside fin's let-go just behind it. With it goes the preference for the low side fin over the tall one. Drag going straight and at the working force, hold, the tabs and every set simulation stand. See "The drag at the turn's force was priced at the knee" near the end; numbers before that section are as filed.

Question. Generation 3 designs one blade and holds it against an assumed share of the turn's force (`sizing.CONFIG_DOMINANT_SHARE`: 0.6 of the fins' force for a thruster's side fin, 0.75 for a twin's, 0.45 for a quad's front fin, 0.65 for the side fin of a 2 + 1, 1 for a single). The quiz offers all five setups. What does each lack before it can be offered, and is the one-blade reading the right base for them?

Answer in short. It is not. Read as mounted, a set's shares are not the assumed ones, the fin on the outside of the turn is most of the set's drag and is not in the one-blade score, and a centre fin reaches its mark before the side fins do. Decided (Tobias, `docs/GEN3-PLAN.md` D14): the set is scored (`fingen.sethydro`, `RiderSpec.hydro_model = "lattice-set"`), every fin taken as in the water. It is opt-in; the one-blade models and everything shipped are unchanged.

What stands after two days, and what does not:

- **The lattice set is right fin by fin** where a fin is attached, or stalled from the start (two set simulations, sixteen of eighteen forces within 8 % on the second).
- **A fin on the outside of the turn lets go at the knee criterion's mark the other way round and then holds its lift** (one fin alone at negative incidence on two meshes). That is in the lattice with no new fitted number.
- **A thicker section (t/c 0.10 and more, against 0.07) is worth about ten newtons at the working force**: the outside fin stays attached there. Every search on the set finds it, and the set simulation of one such fin has it (15 N against 28 N at 4° of leeway).
- **In a hard turn the gain is small** (0.75–0.80 of the one-blade set's drag at 8° and 11°, 0.86–0.96 per newton), and the model's number for it is its least certain one.
- **Which fin the search on the set should make is not settled.** Eight seeds end in two kinds of fin per setup, half a step to two steps of turn drag apart. A set simulation of both thruster kinds is running (`set-sim/plan-round5.json`).

Files: `set_reading.py` (sets at one rider's turn; `set-reading.json`) and the six set files `*.json`; `thruster_set_check.py` and `set_check.py` (the lattice set beside a set simulation); `set-sim/` (plans and results of the set simulations); `outside-fin/` (the fin alone at negative incidence: plans, results, `polar_check.py`); `symmetric_limit.py`; `hold_anchor_set.py`; `winners.py` (the fins of `fins/` on the set measure); `draw.py` (`outlines.png`); `forecast.txt` (every forecast written before its run, and how it came out).

## How the set is read

- **Knee.** The first leeway at which a fin loaded on its working side has its most loaded strip at the knee criterion's mark (`bladehydro.KNEE_FRACTION` of its section's limit): the rule of the one-blade model, fin by fin, each in the others' wash.
- **Hold.** The side force the set holds there over what the turn asks of the fins together (`sizing.turn_force_n`), every fin counted up to its own mark and no further. A stalled outside fin's push is force past a break and is left out, as every force past a break is.
- **The outside fin.** Driven the other way round, it is attached until its most loaded strip is at the criterion's mark that way (the same share of what its section carries attached that way, `SectionPolar.cl_limit_lower`), then every strip holds what it carries and its drag is that of a section that has lost its nose suction (`lattice.hold_at_mark`, `let_go_below`, `sethydro.solved_polars`; the section below). A section whose stalled branch carries more than it ever does attached that way (a flat inside face, 5 % of camber on a thin section) keeps the section table, with `lattice.held_below`.
- **Drag.** The set's, with the outside fin's in full: going straight, at the working force (the scoring's working force of a side blade over the share it was calibrated at, the same for every setup), and at the turn's force, or at the knee where the set cannot make it, priced at the drag-to-force ratio it has there (plan item 1.3).
- **Floor and aim for hold**, D11's anchor read on this measure (`hold_anchor_set.py`; riders by weight and level, level setting lean and speed):

| set | side fin mm² | 60 kg pro | 65 kg intermediate | 65 kg pro | 75 kg intermediate | 75 kg pro | 80 kg intermediate | 80 kg pro | 90 kg pro | first fin |
|---|---|---|---|---|---|---|---|---|---|---|
| commercial medium thruster (tunnel fin [BW04], own symmetric centre) | 9566 | 0.90 | 0.77 | 0.84 | 0.67 | 0.73 | 0.63 | 0.68 | 0.61 | center (13.0°; side 15.5°); center (13.7°; side 15.9°) |
| gen-2 sides as shipped, gen-1 centre | 9734 | 0.64 | 0.57 | 0.59 | 0.50 | 0.52 | 0.47 | 0.49 | 0.43 | center (9.8°; side 10.5°); center (9.8°; side 10.7°) |
| gen-1 sides as ridden, gen-1 centre | 6611 | 0.51 | 0.45 | 0.47 | 0.40 | 0.41 | 0.37 | 0.39 | 0.35 | center (9.0°; side 10.5°); center (9.0°; side 10.6°) |

  The gen-2 set that holds reads 0.64 for its rider, the gen-1 set that slid 0.51, a commercial medium set 0.63–0.84 over its size-chart band: the order and nearly the spacing of the one-blade measure (0.70, 0.57, 0.65–0.85). `HOLD_FLOOR_SET = 0.64`, `HOLD_ASPIRATION_SET = 0.74`; to be confirmed by Tobias.
- **What is refused**: a blade whose thickness lies outside the section table (the table ends at t/c 0.16 for cambered sections; past it thickness is free in the model), and a set whose goods would be read from a solve that ended more than 0.1 from its sections' lift.

## The first check: the lattice set beside the thruster simulation on file

The shipped gen-2 side fins with the ridden gen-1 centre at the default placement (toe 3.5°, cant 8°), 8.5 m/s, on a flat wall (`../mount/`, 2026-11-13, mesh level 2: a coarse mesh, good for the split between fins and not for absolute drag). The lattice with a perfect mirror. Forces in newtons per fin; "left" is the fin on the outside of the turn.

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 0 | right | +0.3 / +3.0 | 12.2 / 13.3 |
| 0 | left | -0.3 / -2.8 | 12.2 / 13.3 |
| 0 | center | +0.0 / +4.4 | 3.1 / 4.2 |
| 0 | **set** | +0.0 / +4.5 | 27.5 / 30.8; the outside fin's part 0.44 / 0.43 |
| 5 | right | +116.0 / +110.0 | 9.0 / 9.7 |
| 5 | left | +95.5 / +99.1 | 30.5 / 32.6 |
| 5 | center | +53.1 / +48.2 | 5.0 / 6.9 |
| 5 | **set** | +264.6 / +257.3 | 44.5 / 49.1; the outside fin's part 0.69 / 0.66 |
| 10 | right | +234.9 / +214.3 | 18.0 / 19.1 |
| 10 | left | +106.1 / +99.0 | 62.0 / 48.7 |
| 10 | center | +116.6 / +105.4 | 11.2 / 19.5 |
| 10 | **set** | +457.5 / +418.7 | 91.2 / 87.3; the outside fin's part 0.68 / 0.56 |

- At 5° of leeway the lattice has the set's side force within 3 % and its drag 9 % low; both side fins are within 7 % in force and drag.
- **In the simulation the fin on the outside of the turn is two thirds of the set's drag at 5° (32.6 of 49.1 N).** It sits at minus (leeway + toe), its flat face on the suction side, and it still pushes the way the turn needs: 99 N of the set's 257 N.

## Six sets at one turn

60 kg, 7.5 m/s, 48° of lean: the turn asks 412 N of the fins together; the working force is 155 N for the set. Default placement. The gen-3 side fin is the one-blade search's fin for this turn (8 700 mm², 5 % camber); the centre is the ridden gen-1 centre (t/c 0.046); the single is the stand-in 240 mm longboard fin. `set-reading.json` has every number.

| set | knee: leeway °, first fin | held there N | hold | the solve there N | loaded fin's share at the working force | drag going straight N | at the working force N | at the turn's force N | of it the outside fins' |
|---|---|---|---|---|---|---|---|---|---|
| thruster, gen-3 sides, gen-1 centre | 9.9, centre | 257 | 0.62 | 347 | 0.55 | 10.2 | 24.6 | 66.8 | 0.59 |
| thruster, gen-2 sides, gen-1 centre | 9.8, centre | 264 | 0.64 | 327 | 0.43 | 22.3 | 30.0 | 85.1 | 0.68 |
| twin, two gen-3 sides | 11.7, loaded side | 198 | 0.48 | 297 | 0.66 | 7.7 | 25.7 | 75.2 | 0.68 |
| quad, four gen-3 sides | 11.1, loaded front | 337 | 0.82 | 498 | 0.51 front, 0.44 rear | 16.5 | 26.2 | 73.6 | 0.61 |
| 2 + 1, longboard centre, gen-3 sides | 7.6, centre | 419 | 1.02 | 496 | 0.55 centre | 16.7 | 21.5 | 49.1 | 0.47 |
| single, longboard fin | 7.0 | 311 | 0.76 | 311 | 1 | 9.0 | 11.8 | 27.7 | none |

- **The drag of a turn is mostly the outside fin's, and the one-blade score does not count it.** "Drag at the working force" there is the loaded blade's alone (about 6 N for the gen-3 side). The set pays 24.6 N; at the turn's force 67 N, three fifths of it outside. A single has no outside fin and costs less than half.
- **The shares are results and move with leeway.** A thruster's loaded side fin carries 0.43–0.55 of the set at the working force against the assumed 0.6, a twin's 0.66 against 0.75; in a 2 + 1 the centre carries 0.55, where the library sizes the small side fin as the main one.
- **In a set with a centre fin the centre reaches its mark first**: the thin ridden centre at 9.8–9.9° of leeway, the loaded side fin at 10.6° (gen 2) and 11.6° (gen 3).
- **A strongly cambered side fin is not trimmed by the default toe.** Going straight each gen-3 side fin pulls 26.5 N outward at 3.5° of toe (the gen-2 flat-inside fin: 0.3 N). Toe and cant belong to the board's boxes, so the search can only choose a camber that suits them.

## Thin symmetric sections: the criterion's mark is the kink

The knee criterion takes 0.606 of the most lift a section carries attached. Table v1 ends the attached range of a thin symmetric section where a bubble opens at its nose (t/c 0.046–0.05: 4.6–5.3°, lift 0.47–0.55), and 0.606 of that put the knee of thin symmetric blades 3.5–5° before the 5 % point of their 3-D polars (`docs/GEN3-PLAN.md` 2b.1). The measurement ([MG51], NACA TN 2502, read in full for this): the 6 % NACA 64A006 leaves its line at 4.5–5° with a lift of 0.50 and goes on to a flat top of 0.83 at 9° (wall-corrected; the 4.2 % double wedge 0.81). The table's kink is the measured one; a thin section's top is not its kink. `bladehydro.THIN_SECTION_LIMIT = 0.83` counts a section's limit as no less than that top, so the mark on a thin symmetric section is 0.606 × 0.83 = 0.50, the kink itself.

| blade | lowest section limit in the table | polar: 2 % below its line ° | 5 % below ° | criterion on the table's own limits ° | with the limit at 0.83 ° |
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
- The deep single raked 45° is still read 4.8° before its 5 % point: the low side, and a planform no check so far covers.
- It rests on one tunnel report at a Reynolds number of 5.8 million, fifteen to thirty times a fin's, and on our own wall-function polars.

## The set simulation: a set-searched thruster beside the one-blade one (2026-12-01)

`set-sim/plan.json`, `set-sim/results.json`; finGenerator-cfd `scripts/mount_sensitivity.py`. Two thruster sets on one recipe: the set the fourth round of searches made (side 8 276 mm², 2.2 % camber, t/c 0.120, its own centre; `fins/set-thruster-*.json`) and the one-blade side (8 700 mm², 5.0 % camber, t/c 0.071) with the ridden centre. 7.5 m/s, default placement, mesh level 5 (1 354 298 cells), steady, wall functions, no board. Forecast and scoring in `forecast.txt`. The lattice column is the lattice as it is now, with the outside-fin rule that came out of this run and the next; when the run was made the lattice followed the section table to its 2-D end and had the searched set's outside fin at 81, 139 and 184 N for 5.8, 11.3 and 23.2 N of drag.

### searched-on-the-set

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 0 | right | -19.8 / -18.5 | 3.4 / 3.3 |
| 0 | left | +19.8 / +18.6 | 3.4 / 3.3 |
| 0 | center | +0.2 / +0.1 | 2.4 / 2.4 |
| 0 | **set** | +0.2 / +0.1 | 9.1 / 9.0; the outside fin's part 0.37 / 0.37 |
| 4 | right | +42.9 / +40.4 | 3.9 / 3.6 |
| 4 | left | +80.9 / +71.9 | 5.8 / 8.0 |
| 4 | center | +33.9 / +34.0 | 3.2 / 3.6 |
| 4 | **set** | +157.6 / +146.3 | 12.9 / 15.2; the outside fin's part 0.45 / 0.52 |
| 8 | right | +108.0 / +101.1 | 7.3 / 6.8 |
| 8 | left | +92.1 / +83.1 | 21.2 / 22.5 |
| 8 | center | +73.2 / +68.9 | 5.8 / 7.4 |
| 8 | **set** | +273.3 / +253.1 | 34.3 / 36.7; the outside fin's part 0.62 / 0.61 |
| 11 | right | +157.1 / +135.6 | 11.7 / 11.7 |
| 11 | left | +93.0 / +85.8 | 26.4 / 31.4 |
| 11 | center | +103.2 / +86.8 | 8.9 / 14.0 |
| 11 | **set** | +353.3 / +308.2 | 47.0 / 57.1; the outside fin's part 0.56 / 0.55 |

### one-blade

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 0 | right | +28.9 / +25.4 | 3.7 / 6.6 |
| 0 | left | -28.9 / -25.4 | 3.7 / 6.5 |
| 0 | center | +0.0 / +0.0 | 2.5 / 2.7 |
| 0 | **set** | +0.0 / +0.0 | 9.9 / 15.8; the outside fin's part 0.37 / 0.41 |
| 4 | right | +93.2 / +94.6 | 5.9 / 6.2 |
| 4 | left | +43.4 / +45.0 | 15.9 / 18.0 |
| 4 | center | +33.3 / +30.8 | 3.4 / 4.1 |
| 4 | **set** | +169.9 / +170.4 | 25.2 / 28.3; the outside fin's part 0.63 / 0.63 |
| 8 | right | +159.5 / +159.0 | 11.3 / 11.3 |
| 8 | left | +79.0 / +61.5 | 28.4 / 27.7 |
| 8 | center | +70.1 / +71.2 | 6.2 / 9.9 |
| 8 | **set** | +308.5 / +291.7 | 45.9 / 49.0; the outside fin's part 0.62 / 0.57 |
| 11 | right | +209.1 / +198.7 | 17.1 / 16.9 |
| 11 | left | +94.8 / +72.4 | 37.3 / 35.9 |
| 11 | center | +97.9 / +98.1 | 10.6 / 18.8 |
| 11 | **set** | +401.7 / +369.2 | 65.0 / 71.6; the outside fin's part 0.57 / 0.50 |

- **Where a fin is attached, or stalled from the start, the lattice set has it.** The one-blade set's side force is within 0.3 %, 5 % and 8 % at 4°, 8° and 11°, its drag 6–11 % low; the loaded fins of both sets are within 6 % in force and drag to 8°; the searched set going straight is 9.0 N against 9.1 N.
- **The searched fin's gain is real at the working leeway and mostly gone in a hard turn.** Its set costs 0.54 of the one-blade set's drag at 4° (15.2 against 28.3 N), 0.75 at 8° and 0.80 at 11°; per newton of side force 0.63, 0.86 and 0.96.
- **Why: its outside fin lets go between 4° and 8° of leeway, before its section's 2-D end.** It carries 72, 83 and 86 N at 4°, 8° and 11°. The search had scored this set at 38 N of drag at the turn's force; neither set makes the turn's 412 N by 11°, and at the ratio each has there the turn costs about 76 and 80 N.
- **With its outside fin gone the searched set is the looser one**: 253 against 292 N at 8°, 308 against 369 N at 11°.
- **Going straight the one-blade set reads 15.8 N against the lattice's 9.9 N.** Its side fins are thin (t/c 0.071) and this mesh has two cells on their nose radius: the reading the record has as mesh-limited for thin noses (`docs/CFD-BENCH.md`), not a verdict on the lattice there.
- The centre fins' drag is 13–77 % above the lattice from 4° on (the ridden centre past its kink at 8° and 11°).

## The outside fin alone: where it lets go, and what it does then (2026-12-01)

Asked for by Tobias after the set simulation. `outside-fin/plan-L6.json`, `plan-L7.json`, `results-L6.json`, `results-L7.json`; finGenerator-cfd `scripts/polar_angles.py`. The side fin of the simulated set (8 276 mm², 2.2 % camber, t/c 0.120) alone at 7.5 m/s on the exact surface, own incidence −3.5° to −14.5°: what the outside fin of a set at 3.5° of toe sees from going straight to 11° of leeway. Level 6: 1 160 035 cells, snap residual 0.48 µm; level 7 (the control, five rows): 1 324 475 cells, 0.89 µm; no flagged faces on either. Lift and drag on the fin's area; rows from −7.5° at the iteration cap, flat at −7.5° and swinging by 5 % at −8.5° and 15–18 % beyond (window means in `forecast.txt`).

| angle ° | results-L6: lift, drag | results-L7: lift, drag | lattice on the table | lattice with the rule |
|---|---|---|---|---|
| -3.5 | -0.077, 0.0125 |  | -0.079, 0.0142 | -0.079, 0.0142 |
| -5.5 | -0.205, 0.0172 | -0.199, 0.0169 | -0.213, 0.0176 | -0.213, 0.0176 |
| -6.5 | -0.268, 0.0212 |  | -0.280, 0.0203 | -0.280, 0.0203 |
| -7.5 | -0.329, 0.0283 | -0.323, 0.0278 | -0.346, 0.0238 | -0.346, 0.0238 |
| -8.5 | -0.381, 0.0406 | -0.377, 0.0427 | -0.412, 0.0280 | -0.387, 0.0663 |
| -9.5 | -0.378, 0.0693 | -0.379, 0.0683 | -0.477, 0.0329 | -0.388, 0.0730 |
| -10.5 | -0.370, 0.0857 |  | -0.541, 0.0385 | -0.389, 0.0797 |
| -11.5 | -0.379, 0.0981 | -0.366, 0.0947 | -0.604, 0.0448 | -0.391, 0.0864 |
| -12.5 | -0.354, 0.1091 |  | -0.666, 0.0520 | -0.392, 0.0931 |
| -13.5 | -0.364, 0.1224 |  | -0.731, 0.0771 | -0.393, 0.0999 |
| -14.5 | -0.371, 0.1336 |  | -0.808, 0.1062 | -0.395, 0.1066 |

- **On its line to −7.5°, 5 % below it at −8.7° on both meshes** (level 6: 2.6 % below at −8.5°, 16.6 % at −9.5°; level 7: 2.0 % and 14.9 %; one line for both, through each mesh's −5.5° and −7.5° rows). The section table would keep it attached to −11.8°.
- **The knee criterion's mark the other way round is at −8.1°**: the lattice's most loaded strip at 0.606 of what its section carries attached that way. The blade lets go half a degree past it. On the loaded side the mark sits 1.0–2.6° before the 5 % point.
- **After the break the lift holds**: −0.35 to −0.40 from −9.5° to −14.5°, where the lattice's lift at the mark is −0.383. So the rule needs no number of its own for the lift.
- **The drag after it** is within 5–12 % of the least drag plus |lift| × tan|incidence| (the resultant square to the chord, the nose suction lost) for three degrees past the break and 15–20 % above it further out. These are rows past a break, read for their kind.
- The blade lets go as a whole. Holding strip by strip, each at its own mark, leaves the fin's lift growing 15–30 % past the simulation's.
- With the rule the lattice has the simulated set's outside fin at 92 and 93 N at 8° and 11° (simulation 83 and 86) for 21.2 and 26.4 N of drag (22.5 and 31.4), and the set at 273 and 353 N for 34.3 and 47.0 N (253 and 308, 36.7 and 57.1): still 7–18 % kind to a hard turn, where it had been 34–50 %.
- Not covered by a simulation: a section between the two kinds, such as 4 % of camber on t/c 0.10. The rule gives it a small held lift and the suction-lost drag, half the drag the thin 5 % section's stalled branch costs.

## The two kinds of thruster side fin, simulated as sets (2026-12-01)

`set-sim/plan-round5.json`, `set-sim/results-round5.json`, histories with `set-sim/hist_set.py`. The same recipe as the first set simulation (level 5, no wall layers, 7.5 m/s, default placement): 1 390 115 cells for the upright set, 1 268 603 for the low one. Every row's last three windows agree within 1 % except the low set's outside fin at 8°, whose drag looked to be rising at the cap. Continued to 4 500 iterations on 2026-12-02 it swings without a trend: 15.3 N, the set 29.7 N at 256.6 N of side force (the row in the file is the continued one). Forecast and scoring in `forecast.txt`.

### upright (4.3 % camber, t/c 0.102, 9 235 mm², 140 mm deep; its centre)

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 4 | right | +87.1 / +86.6 | 5.9 / 5.7 |
| 4 | left | +48.4 / +39.6 | 9.2 / 10.7 |
| 4 | center | +32.6 / +32.0 | 3.1 / 3.7 |
| 4 | **set** | +168.1 / +158.3 | 18.1 / 20.1; the outside fin's part 0.51 / 0.53 |
| 8 | right | +159.0 / +153.8 | 11.4 / 11.0 |
| 8 | left | +49.0 / +62.6 | 13.5 / 26.1 |
| 8 | center | +72.9 / +66.5 | 5.8 / 7.8 |
| 8 | **set** | +280.8 / +282.9 | 30.7 / 45.0; the outside fin's part 0.44 / 0.58 |
| 11 | right | +212.6 / +182.3 | 17.6 / 18.5 |
| 11 | left | +49.4 / +65.5 | 16.3 / 34.0 |
| 11 | center | +103.1 / +88.8 | 9.2 / 15.5 |
| 11 | **set** | +365.0 / +336.5 | 43.1 / 68.0; the outside fin's part 0.38 / 0.50 |

### low (1.9 % camber, t/c 0.102, 8 884 mm², 104 mm deep, swept 35°; its centre)

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 4 | right | +30.5 / +31.4 | 3.8 / 3.4 |
| 4 | left | +68.7 / +62.1 | 6.0 / 5.6 |
| 4 | center | +34.9 / +34.7 | 3.2 / 3.7 |
| 4 | **set** | +134.1 / +128.2 | 13.0 / 12.7; the outside fin's part 0.46 / 0.44 |
| 8 | right | +81.4 / +79.5 | 7.0 / 6.8 |
| 8 | left | +115.8 / +111.5 | 11.6 / 15.8 |
| 8 | center | +69.0 / +66.0 | 5.7 / 7.6 |
| 8 | **set** | +266.2 / +257.0 | 24.2 / 30.2; the outside fin's part 0.48 / 0.52 |
| 11 | right | +120.5 / +118.8 | 11.3 / 11.6 |
| 11 | left | +129.6 / +105.7 | 33.1 / 29.8 |
| 11 | center | +96.6 / +88.8 | 8.7 / 14.1 |
| 11 | **set** | +346.8 / +313.4 | 53.1 / 55.5; the outside fin's part 0.62 / 0.54 |

**Drag at equal side force**, between the rows of each of the four simulated sets (N):

| side force N | one-blade set | round four (2.2 % camber) | upright | low |
|---|---|---|---|---|
| 155 (the working force) | 27.2 at 3.6° | 17.0 at 4.3° | 19.4 at 3.9° | 16.3 at 4.8° |
| 200 | 33.4 at 5.0° | 26.0 at 6.0° | 28.4 at 5.3° | 22.5 at 6.2° |
| 250 | 41.9 at 6.6° | 36.1 at 7.9° | 38.4 at 6.9° | 29.2 at 7.8° |
| 300 | 51.4 at 8.3° | 54.1 at 10.6° | 52.3 at 9.0° | 49.5 at 10.3° |

- **The low kind is the one the simulation supports** (2026-12-01; superseded by the section "The outside fin as measured sections have it" below: the simulation is early on the outside fin, and among the three set-searched fins no order is established). It is the cheapest of the four sets at every force up to 250 N: 0.60 of the one-blade set's drag at the working force, 0.70 at 250 N. By 300 N the four sets are within 5 % of each other (rows near and past a break for all of them).
- **The lattice reads the low set right where its fins are attached:** every fin within 11 % in force through 8°, the set's drag within 3 % at 4° and 5 % at 11°, a fifth low at 8° on a row still moving.
- **The lattice reads the upright set's drag a third low** (30.7 against 45.0 N at 8°, 43.1 against 68.0 N at 11°), nearly all of it on the outside fin: 13.5 and 16.3 N in the lattice, 26.1 and 34.0 N in the simulation. That fin does not hold its lift from its mark as the rule has it: it carries less than the lattice at 4° (40 against 48 N) and a third more at 8° and 11° (63 and 66 against 49 N). Five of eight seeds ended at this kind on that under-reading.
- **The low kind's price is leeway.** It gives the same force about a degree further round than the upright and the one-blade set (4.8° against 3.6–3.9° at the working force). Nothing in the score asks about that yet.
- **Once the low set's outside fin has let go (11°) it holds less than the lattice:** 106 N against 130 N, at 29.8 against 33.1 N of drag.
- **The centre's drag is under-read at 8° and 11° in both sets** (7.6–7.8 against 5.7–5.8 N; 14.1–15.5 against 8.7–9.2 N). The set model has the centre as the first fin at its mark, at 9.6–10.1°; level 5 also over-reads a thin nose's drag. Not separated here.

## What the searches make

Ten one-blade searches (five setups, two seeds, 6 000 evaluations, the test rider's gates: bending 1.5, washout 1.5 %, no tab gate) and five rounds of searches on the set for the thruster and the twin, all for 60 kg, 7.5 m/s, 48°; eight seeds in the last round. Representative fins are in `fins/`; every one read on the set measure as it is now (`winners.py`):

| set | designed fin | hold | first to its mark, leeway ° | drag going straight N | at the working force N | at the turn's force N (leeway °) | of it the outside fins' | score |
|---|---|---|---|---|---|---|---|---|
| thruster, gen-2 sides as shipped, ridden centre | 9,734 mm², 140 deep, t/c 0.092 | 0.64 | center, 9.8 | 22.3 | 29.9 | 85.1 (9.8) | 0.68 | +6.73 |
| thruster, one-blade side, ridden centre | 8,700 mm², 140 deep, 5.0 % camber, t/c 0.071 | 0.62 | center, 9.9 | 10.2 | 24.4 | 66.8 (9.9) | 0.59 | +5.59 (not feasible) |
| thruster on the set: upright side, its centre (5 of 8 seeds) | 9,235 mm², 140 deep, 4.3 % camber, t/c 0.102 | 0.74 | center, 9.6 | 10.0 | 13.8 | 49.0 (9.6) | 0.40 | -0.12 |
| thruster on the set: low side, its centre (3 of 8 seeds) | 8,884 mm², 104 deep, 1.9 % camber, t/c 0.102 | 0.76 | center, 10.1 | 9.4 | 14.9 | 43.2 (10.1) | 0.47 | -0.31 |
| thruster on the set, round four: the set that was simulated | 8,276 mm², 139 deep, 2.2 % camber, t/c 0.120 | 0.73 | center, 9.7 | 9.4 | 13.2 | 54.7 (9.7) | 0.58 | +0.78 |
| twin, one-blade | 10,957 mm², 150 deep, 4.0 % camber, t/c 0.076 | 0.66 | right, 12.5 | 8.6 | 20.5 | 84.7 (12.5) | 0.70 | +6.27 |
| twin on the set: large (4 of 8 seeds) | 15,218 mm², 140 deep, 2.2 % camber, t/c 0.110 | 1.49 | right, 20.2 | 11.5 | 15.5 | 42.3 (10.6) | 0.59 | -0.30 |
| twin on the set: upright, 5 % camber (4 of 8 seeds) | 12,798 mm², 150 deep, 5.0 % camber, t/c 0.105 | 0.68 | right, 10.7 | 10.8 | 17.9 | 51.2 (10.7) | 0.34 | +0.28 |
| quad, one blade front and rear | 7,664 mm², 135 deep, 4.6 % camber, t/c 0.071 | 0.71 | front right, 10.5 | 13.9 | 23.9 | 75.9 (10.2) | 0.62 | +4.82 |
| 2 + 1, one-blade sides, template centre | 9,263 mm², 140 deep, 4.8 % camber, t/c 0.070 | 0.68 | center, 10.5 | 10.7 | 23.8 | 68.8 (10.5) | 0.59 | +3.51 |
| single, one-blade | 16,484 mm², 180 deep, t/c 0.104 | 0.75 | center, 11.0 | 5.9 | 11.0 | 35.4 (11.0) | 0.00 | -0.55 |

![outlines of the one-blade fins and the two kinds of fin the search on the set ends in](outlines.png)

- **Thruster, eight seeds, two kinds of side fin.** Five end at an upright fin: 9 100–9 290 mm², 140 mm deep, 4.3–4.4 % camber, t/c 0.10–0.13 (scores −0.09 to −0.12). Three end at a low fin: 8 750–9 510 mm², 103–119 mm deep, 1.2–2.1 % camber, t/c 0.10–0.12 (−0.19 to −0.31), whose own mark is at 19–21° of leeway. On the model they differ by half a step to two steps of drag at the turn's force. Simulated as sets (above), the low kind is the cheaper one at every force up to 250 N, and the upright kind's outside fin drags twice what the model has.
- **Both beat the one-blade fin by the same means: a thicker section.** 13.8–15.6 N at the working force against 24.4 N, hold 0.73–0.76 against 0.62.
- **The centre searched for either** is 6 240–7 480 mm² and 108–122 mm deep; its thickness is not determined (0.063 to 0.123 over the eight seeds).
- **Twin, eight seeds, two kinds.** Four end at large fins of 14 900–15 750 mm² with hold 1.43–1.52 (three of them swept 60°, the slider's end; one at 9°, the one filed). Four end at upright fins of 5.0 % camber, 10 570–12 800 mm², hold 0.67–0.68. The large kind is ahead by 0.6 in score, most of it paid for hold beyond the aim (the frontier score pays for surplus, plan item 1.2).
- **The fourth round's fin, the one that was simulated,** scores +0.78 on the model as it is now: with its outside fin letting go at its mark its drag at the turn's force reads 54.7 N, not 37.7 N.
- Quad, 2 + 1 and single have not been searched on the set as it is now (below).

### The rounds, and what each exposed

`forecast.txt` has the forecast written before each round and its scoring; the raw results of every round are kept on the laptop.

1. **Hold followed the outside fin past its stall.** The first measure extended every fin's line to the loaded fin's mark; a set credited with 0.95 reached 0.78 in the model's own solves. Fixed: a fin is credited only up to its own mark, on either side.
2. **Nothing asked at what leeway, or at what drag, the held force comes.** Both twins ran to the shallowest fin allowed, a keel making the turn's force at 21–24° of leeway. Fixed in part: the drag at the turn's force is a fourth good on the set. The leeway itself is still not asked about.
3. **Sections outside the section table**, where thickness is free in the model. Gated on the set. The one-blade searches have the same strays (a quad seed at t/c 0.22).
4. Stable, and wrong where it mattered: the set simulation showed the outside fin of that round's fin letting go before the section table says.
5. **With the outside-fin rule in the lattice, two kinds of fin per setup.** Also since: a set scored off a solve that had not closed (a quad's 25 N at the turn's force, with a negative drag on one fin) is refused; `sethydro.at_force` brackets the leeway instead of extrapolating to it; a quad's rear pair can be a blade of its own (`FinSetParams.rear`).

Also found on the way: where the outside fin crosses the lower end of its section's range the section table has a step in lift and drag, and the lattice's strip iteration did not close there. `lattice.solve_viscous` now finishes such solves with Newton steps on the exact Jacobian; a solve the iteration closed is untouched.

## What this rests on, and what is open

- The set-scored fins are a model's proposal. Three have been simulated as sets: the fourth round's, and the two kinds of the last round. All three are cheaper than the one-blade fin at the working force and in a hard turn, in the simulation and under every reading of the model; which of the three is cheapest is not established (2026-12-02, the section on the outside fin as measured).
- The drag at the turn's force is the good the model reads worst, on rows near and past a break: 7–18 % low on the fourth round's set, 32–37 % low on the upright set, within 5 % to a fifth low on the low set. The gap is the outside fin once it has let go. Since 2026-12-02 that fin is read as measured sections are, not as the simulated fins (the section "The outside fin as measured sections have it" below); the simulation is the upper reading of its drag.
- Every fin is fully under water, as on the flat wall of the set simulations (decided: assumed so).
- The gates are still the blade's own, against its assumed share (plan 3.4).
- Outside what was checked, and the search goes there: sweep past 40° (three of four large twins at 60°), and blades as deep as their base is long (the low thruster side, own mark at 19–21° of leeway; the criterion has been checked to about 14°).
- Asked of Tobias and answered on 2026-12-02 (the next section): the floor and aim on this measure, the pay for hold beyond its aim, and how far the board slips before the fins give their force (a thruster makes the turn's force, or its knee, at 10°, the large twin at 11–12°, the first keels at 21–24°).

## Three answers from Tobias, and what a board pays for slip (2026-12-02)

- **The floor on hold** is a working value per generation (0.64 / 0.74 here), not a constant: it may move as long as the move is quantified, each generation's set simulated beside the one before on one mesh level and read at equal side force (`docs/GEN3-PLAN.md`, D11). What a simulation cannot say is whether a rider feels it; below the gen-2 level only the water has evidence.
- **Hold is paid up to its aim and no further** on the set (`RiderSpec.resolved_hold_surplus`; `hold_surplus=True` restores the pay for a comparison). A rider who wants more hold raises the aim by a known amount. The large twin is not forbidden by this: it has to win on drag (15.5 against 17.9 N at the working force, 42 against 51 N in the turn, 11.5 against 10.8 N going straight).
- **Force per degree of slip as a rider's choice** ("direct" against "drawn out"), a taste band beside yaw stiffness and roll damping: his proposal, to be shown by a lever study (three settings, the fins drawn, what each costs) and scaled by a ridden pair before the quiz offers it. The simulated thruster sets (level 5) make 43 (one-blade), 40 (upright), 37 (round four) and 32 N per degree (low) at small leeway, and the working force of 155 N at 3.6°, 3.9°, 4.3° and 4.8°.

What the board itself pays when the fins need more slip is not in the score, and has no sign yet. A planing bottom makes no side force in its own plane when yawed ([SPL58], measured on a flat plate in yaw and roll: the force stays normal to the bottom), so the hull does not share the fins' load by slipping. What changes is where the planing force points: on a banked board its horizontal part, the weight × tan(bank), is square to the heading, and a heading yawed into the turn turns the share sin(yaw) of it aft, 12 N per degree at 48° of bank for 63 kg. [SPL58] has that term to the third figure at 15° of roll (drag coefficient +0.016 to +0.020 at a lift coefficient of 0.5 for 10° of yaw at 18° to 30° of trim, −0.022 to −0.024 with the roll the other way; the turned normal force gives ±0.023). But the same yaw is planing incidence on a banked bottom: the wetted area shrinks and friction with it, and at 6° of trim, the lowest tested and the nearest to a board, the drag per lift FELL with yaw (0.22 to 0.19). So slip costs the board nothing, or pays, while the board runs below its best planing incidence, and costs up to 12 N per degree above it; which of the two a surfboard is at in the design turn needs a planing model of the board (plan item 3.3b's yardstick is the same model). Against that, the thruster kinds differ by 1 to 11 N of fin drag and 0.5° to 1.2° of slip at the working force: the hull term can be as large as what separates them, either way. An earlier estimate of mine (the immersed rail as a slender body, about 1 N per degree and a wash) counted a force the measurement says is not there and missed this one.

## The outside fin as measured sections have it (2026-12-02)

The rule of 2026-12-01 (the blade lets go as a whole at the knee criterion's mark and holds its lift) was fitted to simulated fins. Three things happened to it in a day.

**The fins' own polars and the sets.** `outside-fin/results-upright-L6.json`, `results-low-L6.json`, `results-low-L5.json`; `polar_check.py`. A set's outside fin is its own polar at minus (leeway + toe): eight of nine set rows within about 1 N of drag. The ninth, the low set at 8°, was continued and is settled at 15.3 N where the fin alone has 23.9 N on level 6 and 19.5 N on level 5: half of that gap is the mesh level, the rest the set. On all three fins the simulated drag leaves the attached line one to five degrees before the lift does.

**The recipe on measured wings** (`../js37-wing/README.md`). At −8° the simulation loses the nose's suction on the NACA 4409, 4412 and 2412 wings; the tunnel loses it on the 4409 only, and the simulation's lift is 14–48 % under the measured. So a simulated outside fin is an upper reading in drag and a lower one in lift, and nothing is fitted to it any more.

**Measured sections, four tunnels** (same README; [JS37], [ON85], [Hof96], [LS49]). The suction at the nose goes at 0.70 of what the section table has the section carry attached that way (0.65 kept, 0.73 gone, at 4 % of camber; 0.64–0.68 kept on the one 2 % section driven that far); the drag is then the least drag plus |lift| × tan|incidence|; the lift goes on along its line and levels near −8.5° of incidence. That is `lattice.suction_lost_below`, strip by strip, and `fingen.sethydro` solves on it. The hold is credited as before, each fin up to the knee criterion's mark on its side.

The old reading stays callable (`FINGEN_OUTSIDE_FIN_RULE=blade`, or `sethydro.outside_fin_rule("blade")`), because one thing is not measured: whether a tapered, swept blade lets go strip by strip or as a whole.

The four simulated thruster sets at equal side force, 7.5 m/s (`outside_rule_check.py`): leeway and the fins' drag.

| set | reading | 155 N | 250 N |
|---|---|---|---|
| one-blade | simulation, level 5 | 3.6°, 27.2 N | 6.6°, 41.9 N |
| | on the table | 3.7°, 23.3 N | 6.2°, 36.3 N |
| | blade | 3.7°, 23.3 N | 6.2°, 36.3 N |
| | sections | 3.7°, 23.3 N | 6.1°, 33.3 N |
| round four (2.2 % camber, t/c 0.12) | simulation, level 5 | 4.3°, 16.9 N | 7.9°, 36.0 N |
| | on the table | 3.9°, 12.7 N | 6.4°, 18.7 N |
| | blade | 3.9°, 12.7 N | 7.1°, 31.1 N |
| | sections | 3.9°, 12.7 N | 6.4°, 22.7 N |
| upright (4.3 %, t/c 0.10) | simulation, level 5 | 3.9°, 19.6 N | 6.9°, 38.4 N |
| | on the table | 3.7°, 13.4 N | 5.9°, 19.3 N |
| | blade | 3.7°, 14.8 N | 6.9°, 27.0 N |
| | sections | 3.7°, 13.4 N | 5.9°, 25.3 N |
| low (1.9 %, t/c 0.10, swept 35°) | simulation, level 5 | 4.8°, 16.3 N | 7.8°, 28.8 N |
| | on the table | 4.6°, 14.2 N | 7.5°, 22.4 N |
| | blade | 4.6°, 14.2 N | 7.5°, 22.4 N |
| | sections | 4.6°, 14.2 N | 7.5°, 22.4 N |

- **At the working force the reading of the outside fin does not matter**: 1.4 N on one set, nothing on the others.
- These forces are on the simulation's perfect mirror, where 250 N comes at 6–8° of leeway. The score reads the turn's force on the board's weakened mirror at the set's knee (10–11°), deeper into what is not measured. There the two readings are up to 15 N apart, in either direction (`winners.py` under each; blade / sections): one-blade 66.8 / 60.9 N, upright 49.0 / 58.3 N, round four 54.7 / 52.7 N, low 43.2 / 42.9 N; the twins 84.7 / 69.8 (one-blade), 42.3 / 41.8 (large), 51.2 / 62.7 N (upright). Part of that is the knee itself moving (9.6° to 10.5° on the upright set), since the turn's drag is read at it.
- **In a hard turn it moves a set's drag by up to 8 N** (round four: 22.7 N strip by strip, 31.1 N as a whole blade), and the order of the three set-searched fins with it.
- **All three set-searched fins are cheaper than the one-blade fin under every reading and in the simulation**: by 9–11 N at the working force, by 9–13 N at 250 N.
- **The model reads 13–32 % under the level-5 simulation at the working force and 18–37 % under it at 250 N.** The simulation is the upper reading (it loses the suction early on measured wings, and level 5 over-reads a thin nose's drag); how far under it the truth lies waits for a measured blade.
- The fins alone under the new reading (`outside-fin/polar_check.py`): the round-four fin's lift goes on to −0.58…−0.65 where the simulation holds −0.37, its drag under the simulation's to −10.5° and within 8 % of it from there; the upright fin's lift goes on to −0.38…−0.44 against −0.27…−0.29, at 8–40 % less drag; the low fin is on the table to −14.5°, where the simulation's drag has left it from −9.5°.

Open, in the order they would move a result: a tapered blade letting go as a whole or by strips (both readings are quoted for a hard turn); sections with less than 1.8 % of camber (the share is drawn in a line from the symmetric section's, unmeasured between); a sanded and coated fin's nose between the tunnels' smooth and rough (rough is earlier); sweep past 40° and blades as deep as their base is long.

## Thruster searches on the outside fin as measured (2026-12-02)

`set_search.py` (the launcher, in the repo from here on), `set-search/` (sixteen result files), `set_search_read.py` (each winner under both readings), `draw_search.py` and `set-search/outlines.png`. Eight seeds, budget 6 000, on "sections", then the same seeds on "blade"; hold paid to its aim in both. Forecast and scoring in `forecast.txt`.

![what the two batches end in](set-search/outlines.png)

Hold, drag at the working force and its slip, drag at the turn's force (read at the set's knee, 9–10.5° of slip), score; on the reading the fin was searched on, then on the other.

| kind of side fin | seeds | as searched | on the other reading |
|---|---|---|---|
| swept 57–60°, 123–126 deep, 8 750–9 050 mm², camber 1.9–2.3 %, t/c 0.116–0.141 | 5 of 8 on sections | 0.73, 14.0 N at 4.7°, 36.0–36.4 N, −0.28 to −0.29 | 52.9–54.5 N, +0.5 to +0.8 |
| swept 60°, 113–116 deep, 9 000–9 050 mm², 1.8–2.0 %, t/c 0.106–0.130 | 3 of 8 on blade (one with a centre that does not fit it) | 0.73–0.74, 14.6–14.7 N at 5.0–5.1°, 39.2–39.9 N, −0.24 and −0.27 | 39.2–39.6 N, −0.24 and −0.28 |
| low, not swept (8° and 14°), 105 and 114 deep, 7 860–8 120 mm², 1.3 and 2.2 %, t/c 0.12 | 2 of 8 on sections | 0.74, 14.3 N at 4.5–4.6°, 39.4–39.9 N, −0.29 | 56.8–57.1 N, +1.2 |
| upright, 140 deep, 8 450–8 680 mm², 4.1–4.3 %, t/c 0.098–0.119 | 5 of 8 on blade | 0.74, 13.5–14.7 N at 3.8–3.9° (one 17.9 N), 45.7–47.9 N, −0.10 to −0.18 | 51.7–57.5 N, +0.3 to +1.3 |
| upright on a thick section, 140 deep, 7 790 mm², 4.3 %, t/c 0.157 | 1 of 8 on sections | 0.74, 13.5 N at 4.1°, 46.3 N, −0.19 | 48.7 N, −0.12 |

- **The fin both readings agree on is swept 60°**, the search's bound: a blade whose tip lies 100 mm behind the end of its base, of aspect ratio 1.45. It reads the same on both because its outside fin, with a lift slope of 0.045 per degree, is nowhere near its mark at the set's knee. Nothing in the model has been checked past 40° of sweep (item 57: fins swept 5, 26 and 40°). Whether this is the model's gap or the fin's merit was simulated the same evening (`swept-fin/`, the fin alone both ways round on level 6; `sweep_drag.py`): **a gap.** The simulation's lift is the lattice's within 5–10 % and on its line through 14°, but its drag leaves the lattice's from 6° on: +14 %, +27 %, +39 %, +49 %, +58 % at 6°, 8°, 10°, 12°, 14°. Read for drag at equal ANGLE, the fins of item 57 gave −3 % at an outline sweep of 5°, +7 to +8 % at 40°, +39 % at 60° at 9–11°; that compares two different lifts (the simulated lift is 5 % under the lattice's on the first and 3–10 % over it on the swept ones). At equal LIFT (`sweep_drag.py`, 2026-12-03) the fin swept 40° shows nothing up to a lift of 1.0 (0 and +3 %) and the one swept 60° +27 % at 10°, not +39 %. The lattice had no term for what sweep does to the suction at the leading edge; it has one since 2026-12-03 (the section below). In the set, the swept fin's low drag rests on its OUTSIDE fin: with 3.5° of toe and a lift slope this low it carries more than the loaded one at the turn's slip (116 N against 93 N, at −13.6° of own incidence), on the table's attached drag, where the simulation has half its suction gone by −12° (twice the drag). With the simulated polar on both side fins the set's 39.6 N becomes about 55–58 N. The swept fin is not offered. The level-7 control (`swept-fin/results-L7.json`, 1.33 million cells, snap residual 1.0 µm mean, twice level 6's; laptop, peak 5.3 GiB) has the three rows within 1 % of level 6: +10° 0.572 / 0.0651, +6° 0.389 / 0.0323, −9° −0.326 / 0.0387. The measured record ([Pol96], its part on sweptback wings, read in full the same night) has the rule this needs: on a swept wing the leading-edge separation starts where a strip's lift reaches the section's two-dimensional maximum times cos² of the leading-edge sweep (over the strip's nose loading), and past 30–40° of sweep the lift then does not fall, it steepens, while the suction is gone. That fits what the simulation shows at 60° (cos² = 0.25: a strip lift of about 0.35, the fin's drag leaving the lattice between a lift of 0.30 and 0.39, its lift going on), and it is why the knee, read on the lift, had no sweep term to 40° (item 57). That onset is in the term; what follows the onset is not a sudden loss (the section below).
- **Inside the checked sweep range the two readings prefer different fins**, and each batch's winners lose 5 to 17 N at the turn's force under the other reading: low fins of about 2 % camber on "sections", upright ones of 4 % on "blade".
- **One fin inside the checked range is steady under both**: the upright one on a section 15.7 % thick (46.3 and 48.7 N). Thick sections are the ones the tunnels have keeping their nose suction longest the other way round ([Hof96], [ON85]); the table's reach at that thickness is the thing to check before it is quoted further.
- **Every kind is at a bound**: depth 140 or sweep 60° or the 104 mm base; and every fin rides one of two kinks of the score, the drag going straight at its aim (9.89 N, 8 % of the board's drag) or the hold at its aim (0.74).
- **The 1.3 % fin's lead rests on the drawn part of the rule**: with the measured share held at every camber it reads 42.3 N in place of 39.4 N (−0.25 in place of −0.29).
- **Slip.** At the working force the swept fins need 4.7–5.1° and the upright ones 3.8–4.1°: the degree of difference Tobias proposed as a slider of its own.
- One "blade" seed ended with a side fin and a centre that do not fit (hold 1.16, +1.85): the side and the centre are searched in turn.

### A what-if: the same searches with sweep held to 40°

`set-search-sweep40/` (`set_search.py --sweep-max 40`), drawn in `set-search-sweep40/outlines.png`. Not a result: it asks where the search goes next inside the range the model was checked in.

![the what-if with sweep held to 40°](set-search-sweep40/outlines.png)

| kind of side fin | seeds | as searched | measured share at every camber | on the other reading |
|---|---|---|---|---|
| swept 40° (the bound), 127–128 deep, camber 1.0–1.1 % | 3 of 8 on sections | 37.0–37.2 N, −0.27 | 46.8–47.6 N, −0.11 | 56.4–56.6 N, +1.1 |
| swept 39–40°, 113–114 deep, 1.5 % | 2 of 8 on sections | 39.4–40.0 N, −0.25 | 42.2–42.7 N, −0.21 | 57.5–58.0 N, +1.3 |
| swept 30–33°, 121–122 deep, 0.7–0.8 % | 2 of 8 on sections | 39.3–39.4 N, −0.27 | 49.8–50.0 N, −0.05 | 58.3–58.6 N, +1.5 |
| not swept (7°), 105 deep, 2.2 %, wide flat top | 1 of 8 on sections | 40.4 N, −0.28 | 40.4 N, −0.28 | 57.6 N, +1.3 |
| upright, 140 deep, swept 14–23°, 4.0–4.3 %, t/c 0.11–0.12 | 8 of 8 on blade | 46.0–47.3 N, −0.13 to −0.19 | | 51.0–55.1 N, +0.2 to +0.9 |

- **With sweep held, the search on "sections" moves to the next soft place: camber under 1.5 %**, where the suction share is a line drawn from the symmetric section's and nothing is measured for this thickness form. It is worth 3 to 10 N there. The one measured section in that range ([LS49], 64₁A212, 1.1 %) already has the low limit of the 2 % ones, on a sharper nose than the fins'.
- **Five of eight seeds still sit at the sweep bound**: the pull towards sweep is a slope. (Written here on 12-02: "so the sweep term has to act below 40° as well". Read at equal lift the simulated fin swept 40° loses nothing up to a lift of 1.0, and the term as measured gives the fins of this what-if swept 40° 4 to 8 N at the turn's force, those swept 30° 2 N; the section below.)
- **Set both aside and a pair is left**: the low fin that is not swept (105 deep, 2.2 %) and the upright one (140 deep, 4.2 %). Each is the better by 6 N on one reading and the worse by 5–11 N on the other, and they differ by a degree of slip at the working force (4.7° against 3.9°). The model cannot rank them; a measured blade can, or the water.


## What sweep costs: the suction at the leading edge (2026-12-03)

The searches above end at the slider's 60° because the lattice had no cost for sweep. It has one now (`lattice.sweep_suction_lost`, in `fingen.sethydro` by default; `FINGEN_SWEEP_TERM=off` or `sethydro.sweep_term(False)` is the model every result above was made on).

**Measured basis.** [LG46] (`swept-fin/lg46-wings.csv`, read off the report's figures): plain untapered wings swept 0°, 30°, 45° and 60°, NACA 23012 square to the leading edge, Reynolds numbers 1 to 2 million, low speed. `swept-fin/suction_measured.py` puts each row's drag between the polar with all its suction (the lattice's far-wake drag) and the resultant square to the chord:

| wing | share of the suction gone, by lift |
|---|---|
| 60° | 3 % at 0.32, 7 % at 0.41, 14 % at 0.53, 28 % at 0.64, 45 % at 0.77 |
| 45° | 4 % at 0.58–0.70, 7 % at 0.84, 14 % at 1.0 (stalling at 1.08) |
| 30° | 1 % to 0.83, 3–4 % at 0.95–1.06, 8 % at 1.19 |
| 0° | 0 % to 0.73, 4 % at 0.87–1.0, 8 % at 1.13 (its section's own drag rise) |
| 48.5°, [KB51], Mach number 0.08 | 4–5 % from 0.41 to 0.62, 7 % at 0.72, 13 % at 0.75 |

The 60° wing's lift steepens from 0.4 and the 45° one's from about 0.75, as the report says; driven the other way round the 60° wing's drag leaves its polar by a lift of −0.19 (that side of the data carries the 23012's own drag rise and is not used for the fit).

**The term.** Strip by strip. The onset is the classical one: the section square to the leading edge is at its limit, which is the table's limit of that section times cos² of the leading-edge sweep in the strip's lift ([Pol96]); the other way round the same with the lower limit as measured sections have it. Past the onset the strip loses a growing share of the thrust its nose carries,

$$
\Delta c_d = \frac{a^2}{2\pi\cos\Lambda}\left[1-\left(\frac{a_{on}}{|a|}\right)^{r}\right],\qquad a = c_l - c_{l,i}\cos\Lambda ,
$$

less what the strip's own section has already lost by the table, so that it is nothing on an unswept strip. One fitted number, r = 0.8, on the DRAG of [LG46]'s three swept wings (0.006 rms in the drag coefficient, 0.004 on the 60° wing; reading error 0.002–0.003). The lift is not touched.

**Checked, not fitted** (`swept-fin/sweep_term_check.py`): the three simulated fins at the simulation's lift, drag over the lattice's without the term.

| fin | simulation | the term |
|---|---|---|
| outline sweep 5°, 4° to 13° | −4 to +7 % | 0 |
| outline sweep 40°, 9° to 15° | 0, +3, +9, +12, +15 % | +2, +6, +11, +13, +15 % |
| outline sweep 60°, 2° to 14° | −12, −5, +6, +18, +27, +36, +46 % | +2, +9, +20, +32, +43, +52, +58 % |
| the same the other way round, −6°, −9°, −12° | +12, +49, +86 % | +27, +64, +91 % |

The 60° fin's rise from 2° to 14° is 58 points in the simulation and 56 in the term; the level differs by 14 points all along, from the first row on (the simulated section drag is under the table's before anything is lost). [KB51]'s wing, also not fitted: the term has 0.007, 0.021, 0.025 at lifts of 0.62, 0.72, 0.75 where the wing has 0.005, 0.009, 0.019; its Reynolds number is four times the table's edge.

**And on measured wings shaped like fins** ([PS47], `swept-fin/ps47-wings.csv`, found and read the same afternoon, not fitted): tapered wings whose NACA 23012 sections are cut along the flow, as a fin's are, at Reynolds numbers of 0.6 to 1.25 million, solved here as the fin model solves a fin. The drag's rise over the polar with all its suction, measured / the term, in 0.001 of the drag coefficient (reading error 2):

| wing | the right way round | the other way round |
|---|---|---|
| leading edge swept 59°, aspect ratio 2.1, tip chord 0.4 of the root | 3 / 0 at a lift of 0.39, 7 / 4 at 0.47, 14 / 13 at 0.57, 22 / 29 at 0.67 | 2 / 1 at −0.15, 9 / 9 at −0.23, 18 / 24 at −0.33 |
| leading edge swept 41°, aspect ratio 3, tip chord 0.49 of the root | 0 to 3 up to 0.73, 8 / 0 at 0.84 | 4 / 0 at −0.18, 6 / 0 at −0.29 |

| untapered, swept 60°, NACA 0015 square to the edge, aspect ratio 1.5 | 8 / 2 at 0.32, 14 / 10 at 0.40, 26 / 21 at 0.48, 42 / 37 at 0.57, 62 / 52 at 0.64 | |
| the same, aspect ratio 3 | 15 / 9 at 0.40, 43 / 28 at 0.53, 74 / 48 at 0.62, 106 / 64 at 0.69 | |

The 41° wing's small rises are what the unswept wing of [LG46] has at those lifts (its section's own). On the symmetric section the term is a sixth low at an aspect ratio of 1.5 and a third low at 3: the report's own remark is that at 60° the wing of higher aspect ratio has the higher drag at high lift, which nothing in the term knows; a fin's aspect ratio is the lower one's. The other way round is the outside fin's case, and here it is measured on a cambered section cut as a fin's is: the wing swept 59° has lost as much at a lift of −0.23 as at +0.52.

![the sweep term beside the measured wings and the simulated fins](swept-fin/sweep-term.png)

(`swept-fin/draw_term.py`. Left, fitted: one number for all three swept wings. Right, not fitted.)

**What went wrong on the way** (forecast.txt has it in order). The first term I wrote kept the nose's thrust at its onset value and seemed to match [KB51]: I had read that wing's polar at a Mach number of 0.25, where compressibility at the nose already acts; at 0.08 the same wing keeps its suction to a lift of 0.72. That term was two to three times too strong against the simulated fins, and I had compared those at equal angle, not equal lift. And the first fit of the exponent compared shares on two different scales (0.5); in drag it is 0.8.

**Not in it.** The lift a leading-edge vortex adds past the onset (the 60° wing steepens by a third; the simulated fin does not). The lattice's lift slope is 7 % under [LG46]'s at 45° and 60°. Both read a swept fin's drag at a given force a little high. Flat-inside sections (no camber line the theory can use; half the limit stands in, unchecked). Strips whose section square to the edge is thicker than 16 % or more cambered than 5 % (every strip swept past about 50°) are read at the table's edge, an upper reading of the loss.

**The filed winners with the term** (`sweep_term_read.py`, "sections" reading; hold, drag going straight, at the working force, at the turn's force):

| side fin | without | with |
|---|---|---|
| swept 57–60° (five of eight on sections, sweep free) | 0.73, 9.9 N, 14.0 N, 36.0–36.4 N | 0.73, 10.2 N, 16.7–17.2 N, 50.5–51.8 N |
| swept 40° (what-if), camber 1.0–1.1 % | 37.0–37.2 N at the turn's force | 45.2–45.5 N |
| swept 39–40°, 1.5 % | 39.4–40.0 N | 43.9–44.1 N |
| swept 30–33°, 0.7–0.8 % | 39.3–39.4 N | 41.5 N |
| low, not swept (7°, 8°, 14°) | 39.4–40.4 N | 39.5–40.5 N |
| upright, 140 deep, swept 14–23° | 46.3–57.5 N | the same within 0.3 N |

The 60° fin's 51–52 N with the term is what the simulated polars gave it by hand on 12-02 (55–58 N on the blade reading; 56.6 N with the term there). Sweep no longer pays: among the fins on file the low one that is not swept is in front on "sections". A search with the term has to say where it goes now.


## Searches with the sweep term (2026-12-03)

`set-search-sweepterm/` (`set_search.py`, eight seeds, budget 6000; thruster on the EPYC under each reading of the outside fin, twin on the laptop on "sections" with hold paid to its aim). Every winner drawn (`draw_search.py … thruster-sweepterm`, `twin-sweepterm`) and read under the other readings (`set_search_read.py`): as searched, with the measured share 0.70 at every camber (a constant nose load the other way round, no line up to the symmetric section's), and on the other reading. Forecasts and their scoring: `forecast.txt`.

![thruster side fins with the sweep term](set-search-sweepterm/thruster-outlines.png)

![twin fins with the sweep term](set-search-sweepterm/twin-outlines.png)

Drag at the turn's force, N (hold is 0.74 on every thruster winner; slip at the working force in brackets):

| what the search ends in | seeds | on sections | share 0.70 at every camber | on blade |
|---|---|---|---|---|
| **thruster**, low and not swept: 113–121 deep, swept 6–16°, tip width 0.60, camber 0.7–1.3 %, t/c 0.11–0.15, 7 700–8 020 mm² (4.5–4.7°) | 7 of 8 on sections | 39.6–43.4 | 43.6 (the one of 1.3 %), 48.9–53.2 | 57.3–62.4 |
| thruster, upright and thick: 140 deep, 4.4 %, t/c 0.157 (4.1°) | 1 of 8 on sections | 46.6 | 46.6 | 48.8 |
| thruster, upright: 140 deep, swept 14–25°, 4.0–4.4 %, t/c 0.10–0.12, 8 360–8 780 mm² (3.9–4.0°) | 7 of 8 on blade | 53.7–56.2 | the same | 46.6–48.1 |
| thruster, low with 2 % of camber: 98 deep, swept 28°, tip width 0.60, 2.0 %, t/c 0.116, 8 190 mm², a centre 140 deep (4.7°) | 1 of 8 on blade, its best | 41.7 | 41.7 | 41.6 |
| **twin**, tall and nearly symmetric: 141–147 deep on a 104–113 base, swept 14–18°, tip width 0.60, camber 0.5–1.5 %, t/c 0.11–0.13, 10 560–11 890 mm², hold 0.84–1.08 (4.3–4.5°) | 7 of 8 | 39.7–41.4 | 55.3–64.9 | 74.5–77.6 |
| twin, thick: 150 deep, 4.3 %, t/c 0.155, hold 0.73 (4.2°) | 1 of 8 | 49.7 | 49.7 | 58.8 |

- **Sweep is gone.** No winner is swept more than 28°, and the term costs them 0.1 to 0.4 N. The searches of 12-02 ended at 57–60°.
- **On "sections" both setups go to side fins that are nearly symmetric**, and that rests on the one drawn line of the outside-fin rule: how much lift a section of under 2 % of camber carries the other way round before its nose lets go, between the two measured ends (the symmetric section and 2 %). The twin's whole lead is on that line (10 N in front of the thick fin on it, 6 to 15 N behind off it). On the thruster the line is worth 4 to 10 N to those fins: off it the one of 1.3 % reads 43.6 N, still 3 N in front of the thick upright fin and 2 N behind the low fin of 2 % below.
- **One thruster fin reads the same on every reading**: the low one with 2.0 % of camber that one seed of the "blade" batch found (41.6–41.7 N, score −0.25 on all three; the low-camber ones are 2 N in front of it on "sections" and 16–20 N behind it on "blade"). Its camber is where the rule is measured, and its outside fin, 98 deep on a 104 base, does not reach its mark before the set's knee on either reading. It slips 4.7° at the working force where the upright ones slip 3.9–4.1°. A blade as deep as its base is long is at the edge of what the knee criterion was checked on.
- **Every winner is at the tip width's bound** (0.60), new with the term: the lever the simulations confirmed (a wider tip holds more per area), now with nothing pulling the other way.
- **The twin's hold is 0.84–1.08, over the aim of 0.74, and nothing is paid for it**: the same fin scores −0.295 with the surplus unpaid and −0.348 with it paid (seed 3). It comes with the depth and area the two drags of the turn ask for. Areas are 10 600–11 900 mm² where the twin of 12-01, paid for its surplus, had 15 000.
- Cost: 2.9 GiB on the EPYC (eight seeds in one container), 4.9 GiB on the laptop summed over the eight processes and their launchers; 18 to 23 minutes a batch.

### Single

`set-search-sweepterm/single-*.json`, eight seeds (laptop, 4.7 GiB summed, 10 minutes). One fin on the centreline, symmetric: no fin is driven the other way round, so the outside-fin readings do not enter.

![single fins with the sweep term](set-search-sweepterm/single-outlines.png)

- **All eight seeds end at one fin, within 0.004 of score**: 229–241 deep on a base of 115–153, swept 19–23°, tip width 0.44–0.60, t/c 0.074–0.111, 20 100–22 400 mm². Hold 0.74, 7.1–7.6 N going straight, 10.2–10.4 N at the working force at 3.6–3.9° of slip, 25.9–26.7 N at the turn's force at 7.1–7.8°. Base and thickness trade against each other along a flat optimum (a base of 153 with t/c 0.074, or 115 with 0.111).
- What sets it: the bending gate in roll (safety factor 1.50, the gate's value) and the hold at its aim. **Its tab reads a safety factor of 0.35** with the tab gate off as in every search here: on the tab model as it is, a single fin of this depth does not hold the turn's 412 N in its box. That is the single's open structural case (D13), not a result of the search.

**On the box tab (2026-12-04).** The 0.35 was the wrong tab: those searches ran on the long single tab, a Futures-type tab that no centre box takes. The library now has the box tab of a US centre box (`TabSystem.BOX_TAB`, `docs/TAB-SYSTEMS.md`: one tab as long as the base, 9 mm thick; a 10.5″ channel takes bases to 228 mm), and the single is searched on it with the tab gate off and on at 1.0 (`set-search-single-box/`, four seeds each, `set_search.py --tab-sf`):

![single fins on the box tab](set-search-single-box/outlines.png)

| | tab gate off | tab gate on at 1.0 |
|---|---|---|
| fin | 231–235 deep on a base of 130–148, 20 500–21 200 mm², tip width 0.51–0.59, t/c 0.075–0.093 | 234–241 deep on a base of 185–189, 21 000–22 400 mm², tip width 0.39–0.48, t/c 0.081–0.111 |
| tab safety factor | 0.65–0.76 | 1.00 |
| going straight | 7.0–7.3 N | 7.5–7.7 N |
| at the working force | 10.1–10.2 N | 10.4–10.6 N |
| at the turn's force | 26.3–26.7 N | 26.3–26.9 N |
| score | −0.610 to −0.613 | −0.595 to −0.601 |

- **The tab asks for a long base and the long base costs 0.3 to 0.5 N going straight, nothing in the turn.** The fin it makes is the familiar one: a base flared to 185–189 mm under a narrower tip. So the tab gate can be on for a single whatever is decided for the other setups (D13).
- The box tab's thickness and length are well sourced; the heights of its pin and screw ear are not (one maker's figure, and US-made and Australian-made boxes differ). A fin for a board waits for five caliper readings from a fin that fits it.

### Quad: a defect found, searched again

The first quad searches (EPYC, both readings) came back with scores of −3 to −157: a drag at the turn's force of −25 to −9 670 N, every solve closed. At the leeway that lines a quad's front fin up with its rear fin (about 11° with the default boxes) the front fin's wake runs through the rear fin, and the lattice read a bare vortex line at whatever distance it happened to pass a point: −7 782 N of induced drag on one fin, and a rear fin whose force went 30, 8, 43 N within three degrees. The search took every seed there. None of those sixteen results is read; one is kept as the record of the defect (`set-search-sweepterm/quad-singular-wake-seed7.json`).

Fixed in `lattice.py` (`_other_blade_core`, and the same in `far_wake_drag`): a vortex line of another blade has a core of half the width of the strip that sheds it, which is what the line stands for. A blade's own lines are untouched, and the thruster and twin winners above move by at most 0.03 N. The quad is searched again on the corrected model:

`set-search-sweepterm/quad-{sections,blade}-*.json` (EPYC, eight seeds each, one round; no good is negative, and three winners swept through the lining-up leeway in quarter degrees rise without a dip, largest step of a set's drag 6.7 N). Drawn and read under every reading with `set_search_read.py` (hold, drag at the turn's force; in brackets the drag at the working force where it moves):

![quad fins the searches end in](set-search-sweepterm/quad-outlines.png)

| what the search ends in | seeds | on sections | sections, share 0.70 throughout | on blade |
|---|---|---|---|---|
| fronts 112–129 deep, 5 600–6 500 mm², swept 8–20°, camber 0.2–1.5 % on seven (2.5 % on one); rears 116–123 deep, 1.0–2.2 %; hold 0.71–0.73 | 8 of 8 on sections | 48.4–50.3 (14.9–15.8) | 53.4–59.5 (50.3 for the one of 2.5 %) | 61.6–68.0 (20.4–22.2) |
| fronts 113–116 deep, 10 300–10 600 mm², swept 34–41°, 1.0–1.4 %; rears 5 600–6 500 mm²; hold 0.74–1.23 | 3 of 8 on blade | 48.9–52.4 | 49.5–52.6 | 47.7–51.1 |
| fronts and rears 133–135 deep, 3–4 %, 6 800–9 800 mm²; hold 0.67–1.26 | 5 of 8 on blade | 51.3–58.7 | the same | 49.7–57.7 |

- **The quad repeats the thruster's pattern, larger**: what the search makes on "sections" reads 12 to 19 N more on "blade", and there its two outside fins are past their mark at the working force already (6 N more drag at 4.8°). Seven of its eight front fins are under 1.5 % of camber, where the outside-fin rule is the drawn line (worth 3 to 11 N to them).
- **One kind reads the same on every reading** (48 to 52 N): a large front fin swept 34–41° with 1.0–1.4 % of camber and a small rear fin. Its sweep is at the edge of what the sweep term was checked on, and its outline is a hatchet (the tip overhangs the base's trailing edge).
- Not a result to build on yet: one round (side and rear searched in turn), no search on the worse of the two readings, no camber-from-2-% run, no set simulation (the simulation kit does not place a rear fin of its own yet). It waits behind the thruster.

### A what-if: camber held to 2 % and up

`set-search-camber2/` (`set_search.py --camber-min 0.02`; thruster and twin, "sections", the sweep term, eight seeds each; laptop, 16 processes, 9.5 GiB summed, 34 minutes). From 2 % up the outside-fin rule is the measured one, so nothing here leans on the drawn line. Not a result: it asks what the low-camber fins above are worth beyond the line.

![side fins with camber held to 2 % and up](set-search-camber2/outlines.png)

| what the search ends in | seeds | on sections | on blade |
|---|---|---|---|
| **thruster**, low: 105–108 deep, swept 6–11°, tip width 0.60, camber 2.2–2.5 %, t/c 0.12–0.16 (4.5–4.7°) | 6 of 8 (4 with a centre that fits: 39.9–40.3 N; the other 2 at 44.1 and 51.5 N with the same side fin) | 39.9–40.3 | 47.4 (the one with t/c 0.141), 57.2–57.7 |
| thruster, upright and thick: 134 deep, 3.5–3.6 %, t/c 0.160 (4.1–4.2°) | 2 of 8 | 46.0 | 51.4 |
| **twin**, wide tip: 131–135 deep, tip width 0.60, 2.2 %, t/c 0.11–0.12, 12 800–12 900 mm², hold 1.23 (4.4–4.6°) | 2 of 8, the best | 43.2–44.9 | 75.9–77.3 |
| twin, tall: 145–150 deep, tip width 0.15–0.47, 2.2–2.6 %, t/c 0.13–0.14, hold 0.74–1.05 (4.0–4.2°) | 4 of 8 | 45.9–48.4 | 61.4–74.1 |
| twin, thick: 150 deep, 4.0–4.6 %, t/c 0.159 | 2 of 8 | 49.7–51.7 | 56.5–60.0 |

- **For the thruster the drawn line is worth half a newton.** With camber from 2 % the search ends at 39.9–40.3 N at the turn's force where the low-camber fins have 39.6 N; the camber it picks is 2.2–2.5 %, not the 2.0 % it was held to. So the thruster's low fin stands on measured sections, and the question below 2 % does not decide it.
- **For the twin the line is worth 3 to 4 N** (43.2–44.9 N against 39.7–41.4 N), and from 2 % up its best fin is 5 to 6 N in front of the thick one.
- **What is left is strips or whole blade, and it is large for the twin**: the twin's best fins read 43–48 N on "sections" and 61–77 N on "blade"; the thruster's low fins 40 N and 47–58 N, except the one of the "blade" batch above (98 deep, swept 28°: 41.7 N on both).
- **The outlines**: with a cost on the leading edge's sweep and nothing asking for rake, the search stands the leading edge upright and takes the taper at the trailing edge. Nothing in the four goods pays for what a surfer has rake for (a tail that holds its line); the rider's tail lever does, and the sweep term is now the price it is paid at.
- Side and centre are still searched in turn: two thruster seeds end with the common side fin and a centre that does not fit it (hold 1.27 with 51.5 N, hold 0.70 with 44.1 N).

### Two of the low thruster fins simulated as sets (2026-12-03)

`set-sim/plan-round7.json`, `set-sim/results-round7.json`; the recipe, mesh level (5) and kit of the sets of 12-01, 7.5 m/s, perfect mirror; laptop, two containers (3.2 and 2.8 GiB). "low-98" is the fin that reads the same on both readings (98 deep, swept 28°, 2.0 %, t/c 0.116; `fins/set7-thruster-low98-*.json`), "low-105" one of the camber-from-2-% winners (105 deep, swept 8°, 2.2 %, t/c 0.118; `fins/set7-thruster-low105-*.json`; the 108-deep one first planned has a section the simulation image does not build). Forecasts and scoring in `forecast.txt`.

Rows: side force for drag, N; in brackets the side force of the centre / inside / outside fin.

| leeway | low-98 | low-105 |
|---|---|---|
| 4° | 133 for 13.0 (51 / 28 / 54) | 128 for 13.0 (46 / 29 / 53) |
| 8° | 265 for 29.4 (99 / 71 / 96) | 241 for 34.9 (90 / 74 / 78): **not settled**, the outside fin's lift swings between 0.26 and 0.40 at the cap |
| 11° | 315 for 57.2 (125 / 107 / 84) | 303 for 56.6 (112 / 109 / 83) |

At equal force, leeway and drag, beside every set simulated on this mesh (`outside_rule_check.py` prints the model's readings beside them):

| set | 155 N | 250 N | 300 N |
|---|---|---|---|
| one-blade | 3.6°, 27.2 N | 6.6°, 41.9 N | 8.3°, 51.4 N |
| round four | 4.3°, 16.9 N | 7.9°, 36.0 N | 10.6°, 54.1 N |
| upright | 3.9°, 19.6 N | 6.9°, 38.4 N | 9.0°, 52.3 N |
| low (12-01) | 4.8°, 16.3 N | 7.8°, 28.8 N | 10.3°, 49.4 N |
| low-98 | 4.7°, 15.7 N | 7.5°, 27.5 N | 10.1°, 48.7 N |
| low-105 | 4.9°, 18.2 N | 8.4°, 38.0 N | 10.8°, 55.5 N |
| model, low-98 ("sections" and "blade") | 4.4°, 14.3 N | 7.1°, 22.2 N | 8.5°, 27.9 N |
| model, low-105 ("sections") | 4.3°, 13.8 N | 7.0°, 21.3 N | 26.7 N ("blade": 40.0 N) |

- **Before any break the three low sets are one**: at 4° 128–133 N for 12.7–13.0 N (model 134–143 N for 13.1–13.5 N; the outside fin carries 10–17 % less than the model has, as on every set so far).
- **What sets them apart is where the outside fin lets go**, and the model's "blade" reading has the order: it leaves the "sections" reading at 8.5° of leeway on low-105 (285 N of set force), at 9.5° on the low set of 12-01 (298 N) and at 10.0° on low-98 (331 N). In the simulation low-105's outside fin lets go at about 8° (its row swings between held and gone) and the other two between 8° and 11°. The simulation is the "blade" reading half a degree earlier, which is what that reading was drawn from: it is no second witness for it. On the measured wing with 2 % of camber the recipe has lost the nose's suction between −6.1° and −8.2° where the tunnel keeps it (`../js37-wing/`), and that is where these strips work at 8°.
- **So low-105's 38 N at 250 N is an upper reading and the model's 21 N on "sections" the lower one; for low-98 the two are 27.5 and 22 N.** A fin picked on "sections" alone can sit 1.5° of leeway nearer its outside fin's mark on the other reading for 2 N of the model's turn drag.
- **What follows for a fin to print**: it is picked on the worse of the two readings (`FINGEN_OUTSIDE_FIN_RULE=worse`: `optimize.evaluate` reads the set on each and scores every good at the worse one) until a measured blade says which holds. That is a hydrodynamic measurement (a low-aspect cambered wing taken through its negative stall, in print or in a tank); a bench test of a printed fin's flex does not say it.
- At 300 N the six simulated sets are within 7 N of one another (48.7–55.5 N) and the two low ones 1.75 and 2.1 times the model on "sections": rows past a break, not read as forces.

### The thruster to print: three design turns (2026-12-03)

**Corrected 2026-12-04, read this first.** (a) The three design turns below are one turn: 311 N at 6.5 m/s, 412 N at 7.5 m/s and 530 N at 8.5 m/s are 414, 412 and 413 N at one speed, the same force over dynamic pressure (my stand-ins scale speed with the square root of the lean's tangent). The three searches were one hydrodynamic problem under three sets of structural gates; "small", "mid" and "big" are one design at three strength levels, not a quiver. (b) The small turn's set simulated as a set (round 8) costs 33 N at 250 N with its outside fin gone by 7° of leeway, where low-98 costs 27.5 N: across the five low sets simulated, the outside fin holds where the leading edge is swept 23° and more over the outer half of the depth and lets go early where it is nearly upright (table below), and neither of the model's readings knows that. **One set is put forward: low-98.** The small and the big turn's sets, and every low fin with an upright leading edge, are not shown worse by this (below); they have the wider bracket.

| simulated set (side fin) | leading edge over the outer half | outside fin at 8° of leeway: lift, drag coefficient on its own area | at 250 N |
|---|---|---|---|
| low 12-01 (1.9 %, 104 deep) | 36–50° | 0.433, 0.060 | 28.8 N |
| low-98 (2.0 %, 98 deep) | 23–34° | 0.405, 0.053 | 27.5 N |
| round four (2.2 %, 139 deep) | 11–24° | 0.348, 0.094 | 36.0 N |
| low-105 (2.2 %, 105 deep) | 1–7° | 0.332, 0.082 | 38.0 N |
| small-5 (2.4 %, 108 deep) | 7–14° | gone by 7°: 0.328, 0.066 there | 33 N |
| small-4 (2.2 %, 103 deep; run after the pattern was stated) | 23–25° | on its line at 7° (0.343, 0.040), going at 8° (0.335, 0.067, still falling) | 26.4 N |

With all of the nose's suction gone a fin at a lift of 0.34 and 11.5° of its own incidence reads 0.089: the lower three have lost it all, the upper two about half. In the recipe an upright leading edge lets go along its whole length and a swept one from the tip inward; the model's "blade" and "sections" readings are those two behaviours without the sweep that chooses between them. **The recipe does the same on a measured wing of this section, and the tunnel does not**: the NACA 2412 wing of [JS37] driven the other way round at −8° is attached in the tunnel (lift 0.44, drag 0.015) and has let go in the recipe (0.36, 0.048; `../js37-wing/`), at the lift at which the recipe has these upright outside fins letting go. So the lower three rows are upper readings of drag, as that record says of every simulated outside fin, and they are not evidence against an upright low fin: for small-5 the bracket at 250 N is 22 N (the model, which follows measured sections) to 33 N (the recipe), with the one measured wing on the model's side; for low-98 it is 22 to 27.5 N. low-98 is put forward because its bracket is the narrow one. Whether real water is as kind to a swept blade as the recipe is, nothing measured says.

Tobias's order of work: the thruster first, to fins he can print and tune the print on. Three design turns for the 60 kg rider (the mid turn is this directory's; the other two are stand-ins for a small-wave and a big-wave set until the rider's own hardest turns are known), two rounds, camber from 2 %, eight seeds each, the tab gate off:

| turn | speed, lean | turn's force | bending, washout gates |
|---|---|---|---|
| small | 6.5 m/s, 40° | 311 N | 1.3, 5 % |
| mid | 7.5 m/s, 48° | 412 N | 1.5, 1.5 % |
| big | 8.5 m/s, 55° | 530 N | 1.7, 1.5 % |

**On "sections"** (`set-search-print-sections/`, drawn in its `outlines.png`): every winner reads 12 to 25 N more on "blade" (mid 39.3–41.2 N against 55.6–56.9 N; small 29.5–30.6 against 41.7–42.8; big 48.2–51.1 against 68.5–73.8). None is a fin to build while the two readings are open.

**On the worse of the two readings** (`FINGEN_OUTSIDE_FIN_RULE=worse`; `set-search-print-worse/`, every result read with `print_read.py`, all 24 sets can be built):

![thruster sets on the worse reading](set-search-print-worse/outlines.png)

| turn | low kind (90–108 deep, 2.0–2.8 %) | upright kind (130–140 deep, 4.0–5 %) |
|---|---|---|
| small | 4 of 8: 30.3–31.2 N on both readings (one 33–34) | 4 of 8: 35.6–37.4 N |
| mid | none of 8 | 7 of 8: 48.6–49.3 N (the eighth did not settle) |
| big | 3 of 8: 48.8–52.0 N | 4 of 8: 53.4–56.5 N (the eighth did not settle) |

At the mid turn no seed found the low fin, though low-98 (above; on file from the "blade" batch) scores better than all eight on this very score (41.7 N on both readings). The first round searches the side fin in a template centre, and with that centre a low fin's outside fin is past its mark on "blade", so every seed settles upright and the second round starts from there. `set_search.py --start` begins the first round at a set on file; the mid turn was searched again from low-98 and from the best "sections" set, eight seeds each (`set-search-print-worse2/`):

![the mid turn searched again from two sets](set-search-print-worse2/outlines.png)

Six of sixteen end low at 40.5–41.7 N on both readings (14.6–14.9 N at the working force at 4.6–4.7° of slip), ten upright at 47.4–48.5 N (13.3–13.7 N at 3.8–3.9°). The best is 0.9 N under low-98 at the turn's force. **The low kind's floor at this turn is 40.5 to 41 N, and low-98 is on it.**

The three sets put forward (`print_read.py`; model output; side / centre):

| | small turn (`set-search-print-worse/thruster-small-5`) | mid turn (low-98, `set-search-sweepterm/thruster-blade-7`) | big turn (`set-search-print-worse/thruster-big-4`) |
|---|---|---|---|
| side fin | 8 809 mm², 108 on 104, swept 10°, tip 0.60, 2.4 %, t/c 0.123 | 8 190 mm², 98 on 104, swept 28°, tip 0.60, 2.0 %, t/c 0.116 | 7 989 mm², 106 on 104, swept 19°, tip 0.60, 2.8 %, t/c 0.126 |
| centre fin | 140 on 109, swept 14°, t/c 0.086 | 140 on 105, swept 24°, t/c 0.086 | 140 on 104, swept 23°, t/c 0.077 |
| hold (floor 0.64, aim 0.74) | 0.74 | 0.74 | 0.67 |
| going straight | 7.9 N | 9.6 N | 11.9 N |
| at the working force | 14.3 N at 5.7° | 14.8 N at 4.7° | 15.5 N at 3.5° |
| at the turn's force, "sections" / "blade" | 30.3 / 30.4 N at 8.4° | 41.7 / 41.5 N at 9.3° | 48.8 / 48.8 N at 8.1° |
| bending safety factor in roll | 8.6 / 4.8 | 6.3 / 2.0 | 5.3 / 2.0 |
| tab safety factor (read, not gated) | 1.26 / 1.24 | 1.03 / 0.89 | 0.73 / 0.71 |
| washout | 0.7 / 3.6 % | 0.3 / 1.1 % | 1.0 / 1.4 % |
| centre fin's tip deflection at the turn's force | 5.1 mm | | 9.6 mm |
| leading edge ahead of the base's front end | 6.6 mm at 26 mm of height / 3.5 mm | 1.2 mm / none | none / 7.3 mm at 29 mm |

- **One kind at all three turns**: a side fin about as deep as its base is long, tip width at its bound (0.60), 2.0 to 2.8 % of camber, with a 140 mm centre fin (the corridor's bound). The small and the big turn's have a nearly upright leading edge (swept 10–19°); low-98 is swept 28°.
- **The mid candidate stays low-98**: within 1 N of the best of sixteen, simulated as a set (27.5 N at 250 N, the least of six sets on that mesh), its files with Tobias already. The best of the restart (`thruster-mid-sections-3`: 100 on 104, swept 12°, 40.7 / 40.8 N) is of the small turn's kind and the next to simulate if that kind holds its numbers in round 8 (`set-sim/plan-round8.json`: small-5 and big-4, with rows at 6° and 7°).
- **Leading edges that lean forward at the root**: with the sweep term pricing the leading edge's sweep and nothing asking where the edge stands, the small turn's side fin and the big turn's centre carry their leading edge 7 mm ahead of the base's front end at a quarter of the depth. Nothing in the lattice or the gates speaks about it (junction, weed, a leash); `print_read.py` prints it. It is not outside what the library's own templates do (0.3 to 3.2 mm on five of the six, 9.5 mm on the fish keel), and 108 of the 319 fins in this directory's result files lean more than 3 mm. Whether a fin may do that is the builder's call, not a result.
- **The big turn's set gives hold away** (0.67 of an aim of 0.74) and its tabs read 0.71–0.73 with the tab gate off: the gates decision (D13) decides whether it stands as it is.
- **The upright kind is the better fin at the working force** (1.2 N less at 0.8° less slip at the mid turn) and the worse by 7 N in the hard turn. The score takes the low one; a rider's response lever would move between them.
- **Defects of the search found on the way and fixed** (2026-12-03): a fin thinner at the base than its tab passed with the tab gate off (now `sizing.tab_overhang_mm`, a penalty whatever the gate); a search started at a set never scored the start, and set its camber back to 0.6 of the range (3.8 % here) at every round (now `optimize.start_from`, and `set_search.py` keeps the start unless a round betters it); the centre search began at the side fin's shape and replaced the set's centre whatever it found (now it begins at the set's own centre and keeps it where nothing found is better); a quad result that kept an earlier round's rear fin was written without it.
- Still one search after the other, side then centre: the two-basin score at the mid turn (ten seeds upright, six low) is what a joint search has to be measured on.

### The generation's reference: gen 2 on the same mesh (2026-12-04)

`set-sim/plan-round9.json`, `results-round9.json` (EPYC, 8 processes, 2.6 GiB; 1 224 389 cells, no faces flagged). The shipped gen-2 side fins (flat inside, t/c 0.092, 140 deep on 123.5) with the ridden gen-1 centre, the recipe, level, speed and kit of every set above. This is the simulation a generation's working values and its gain are to be quantified by. All five rows at the iteration cap with settled means (`forecast.txt`).

| leeway | side force, drag N | centre / inside / outside fin: force | drag | the model |
|---|---|---|---|---|
| 4° | 161, 31.7 | 31 / 68 / 62 | 4.1 / 6.6 / 21.0 | 167, 30.6 |
| 6° | 232, 41.6 | 48 / 104 / 79 | 6.1 / 7.7 / 27.8 | 238, 41.2 |
| 7° | 263, 47.2 | 58 / 122 / 83 | 7.6 / 8.7 / 30.9 | 268, 48.3 |
| 8° | 294, 53.8 | 68 / 140 / 87 | 9.6 / 10.1 / 34.0 | 296, 55.7 |
| 11° | 371, 75.5 | 95 / 190 / 86 | 18.2 / 16.0 / 41.3 | 382, 80.9 |

| at equal side force | gen 2, simulated | gen 2, model | low-98, simulated (an upper reading) | low-98, model |
|---|---|---|---|---|
| 155 N | 3.8°, 31.0 N | 3.7°, 29.4 N | 4.7°, 15.7 N | 4.4°, 14.3 N |
| 250 N | 6.6°, 44.9 N | 6.4°, 43.9 N | 7.5°, 27.5 N | 7.1°, 22.2 N |
| 300 N | 8.2°, 55.5 N | 8.1°, 56.5 N | 10.1°, 50 N | 8.5°, 27.9 N |

- **The generation's gain on one mesh: 15.3 N at the working force and 17.4 N at a hard turn's 250 N** (half, and four tenths), for 0.9° more slip at the same force. Two thirds of gen 2's drag at the working force is its outside fin: a flat inside face at 3.5° of toe working against the flow.
- **For gen 2 the model is the simulation within 2 to 5 %**, row by row within 4 % in force and drag: a flat inside face on the outside of the turn is where the recipe, the table and the tunnel agree. The gen-2 side of the comparison is solid.
- low-98's rows are now 4°, 8°, 9°, 10° and 11° (`results-round7.json`, `results-round10.json`: 133 N for 13.0 N, 265 for 29.4, 290 for 41.0, 298 for 49.2, 315 for 57.2): the recipe lets go of its outside fin between 8° and 9° (drag coefficient 0.053, then 0.085). Even on that upper reading it is under gen 2 at every force.

### The tab gate, setup by setup (2026-12-04, for D13)

`set_search.py --tab-sf 1.0`, each setup refined from its best set on file (`set-search-tabgate/`, `set-search-single-box/`):

| setup | tabs without the gate | with the gate at 1.0 |
|---|---|---|
| thruster (from low-98, click tabs) | 1.03 side, 0.89 centre | free: 41.8 N at the turn's force on both readings (41.7 / 41.5), 9.7 N straight, 14.9 N at the working force; side 101 on 113, swept 26°, 2.8 %; centre 134 on 112; both tabs 1.00 |
| single (box tab) | 0.65–0.76 | 0.3–0.5 N going straight, nothing in the turn (base 185–189 mm) |
| twin (from its large fin, click tabs) | 0.46 | no feasible fin: the search ends at 95 deep on 123, tab 0.95, hold at its floor, 76 / 88 N at the turn's force |

- The tab's number is a model's: the whole root moment on the tab's own section, a stress concentration of 2.5 at its shoulder, the print's allowable (`sizing.tab_neck_stress_mpa`). None of it is measured. A printed fin clamped by its tabs and loaded at the tip to failure would say whether the twin's 0.46 is real; that is what the gate should rest on.
- The gated thruster set is simulated as a set in round 11 (`plan-round11.json`).

### Twin and quad on the worse reading (2026-12-03)

`set-search-worse/` (EPYC, eight seeds each, camber from 2 %; twin one round, quad two), read with `set_search_read.py` and the stored goods. Behind the thruster: read and filed, not put forward.

![twin fins on the worse reading](set-search-worse/twin-outlines.png)

| what the search ends in | seeds | hold | going straight | at the turn's force, "sections" / "blade" |
|---|---|---|---|---|
| **twin**, large: 15 724 mm², 149 on 117, swept 10°, tip 0.60, 2.4 %, t/c 0.114 | 1 of 8, the best (+0.10) | 1.51 | 12.0 N | 39.6 / 39.6 N |
| twin, tall and thick: 150 on 113–123, 9 950–12 200 mm², 4.7–5.0 %, t/c 0.129–0.160 | 7 of 8 (+0.47 to +0.64) | 0.64–0.65 | 9.1–10.9 N | 51.1–53.4 / 51.8–53.5 N |

- **A twin that reads the same on both readings exists**: the thruster's low fin at the twin's depth, a third to a half more area than the others and twice the hold the score pays for, 12 to 14 N less in the hard turn for 1 to 3 N more going straight. One seed of eight found it; the batch is searched again started from it. Its tab reads 0.46 with the tab gate off (the other seven 0.53–0.55), its washout is at its gate.
- Its leading edge stands ahead of the base's front end by 8 mm at a quarter of its depth: an outline no gate asks about. Drawn before anything is made of it.

![quad fins on the worse reading](set-search-worse/quad-outlines.png)

| what the search ends in | seeds | hold | going straight | at the turn's force, "sections" / "blade" |
|---|---|---|---|---|
| **quad**, low front (9 964 mm², 108 on 104, swept 12°, 2.0 %) with a small hooked rear (5 820 mm², 118 deep, tip 0.25, 3.0 %) | 1 of 8 (+0.33) | 0.82 | 12.2 N | 49.0 / 49.0 N |
| quad, low front (96 deep) with a tall rear (135 deep, 9 638 mm²) | 1 of 8 (+0.67) | 1.25 | 13.7 N | 51.7 / 53.2 N |
| quad, upright fronts of 3.7–5 %, 124–135 deep | 6 of 8 (+0.29 to +1.06) | 0.65–0.74 | 11.8–15.5 N | 49.0–55.0 / 50.4–53.8 N |

- No good is negative; three winners swept from 7° to 14° of leeway in quarter degrees rise without a fall on both readings (largest step 5.9 N on "sections"; on "blade" 8.6 and 10.6 N at 11–11.75°, one front fin's own drag past its mark on that reading, a degree past the set's knee).
- The best score (seed 7, +0.29) cannot be read again: its second round kept the first round's rear fin and the file was written without it (fixed, above). The quad is searched again on the fixed tool.

**Again on the fixed tool** (`set-search-worse-run8/`, 2026-12-03 night; every file reads back at its stored score):

![quad fins on the worse reading, the fixed tool](set-search-worse-run8/quad-outlines.png)

| what the search ends in | seeds | hold | going straight | at the turn's force, "sections" / "blade" |
|---|---|---|---|---|
| **quad**, low front (7 784 mm², 104 on 104, swept 8°, 2.0 %) with a tall narrow rear (7 443 mm², 135 deep, tip 0.26, 3.0 %) | 1 of 8, the best (+0.28) | 0.67 | 12.2 N | 43.8 / 44.6 N |
| quad, upright fronts of 3.7–4.8 %, 132–135 deep | 5 of 8 (+0.39 to +1.15) | 0.65–1.31 | 12.0–15.9 N | 48.8–55.4 / 48.8–55.6 N |
| quad, low front of 17° sweep (10 325 mm²) with a 130 mm rear | 1 of 8 (+0.56) | 1.09 | 13.1 N | 50.8 / 52.4 N |

- The best quad is 5 N under the first batch's in the hard turn. Its front fin is the low kind with a nearly upright leading edge, the kind whose outside fin the thruster's set simulation has letting go early (round 8): it is not put forward before that is settled.
- **The twin searched again from its one large fin** (`twin-from3-*.json`): all eight seeds end at the start. Their own searches, before the start was put back, ended at the same fin once and at +0.22 to +2.36 seven times: the fin sits in a narrow basin that the search leaves at its usual width. The same shows at the thruster's mid turn. Refining near a set on file needs a narrower search than starting cold.

## From a quiz file to print files: the thruster's pipeline (2026-12-05)

Tobias's bar for a fin to print: made by the optimizer from a quiz result, the whole chain, with no set of mine to start from. Every thruster above was started from a result file or picked by hand and does not meet it. The chain as it stands on the three development branches:

1. **Quiz** (T-FINS-web `quiz-wizard`, `fins/quiz.py`): the saved answers are validated and become a job: the rider's facts, the design turn (speed and lean), the model (`lattice-set`), and the grip aim on the set's scale (the quiz's number less 0.06). Only a thruster with both feel settings in the middle is queued for now.
2. **Worker** (finGenerator-cfd `gen3`, `service/worker/optimizer.py`): for a job on a set model it adds the policy a built fin is searched with (bending 1.3, washout 3 %, the tab gate at 1.0, camber from 2 %, each good at the worse of the two readings of the outside fin: `RiderSpec.camber_min`, `outside_fin_rule`) and calls the library.
3. **Library** (`optimize.design_set`): starting sets built from its own template (`cold_starts`), each searched side then centre, the best refined with both fins at once, and again from its own result while that still moves the design (by more than a tenth of a felt step, or from outside the gates to inside; at most four times); the ledger of what every start and every refinement ended at goes into the result.
4. **Files**: the web app's own `/api/fin.step` and `/api/fin.stl`, as the generator page calls them (`scripts/design_files.py` there does it without a browser).

`design_job.py` here runs step 3 as the worker would, timed; finGenerator-cfd `scripts/quiz_job.py` runs steps 1 to 3 on a saved quiz file without the queue.

### What makes a cold search find the low fin

Called cold, the search used to end at the tall fin on every seed, and the low one was found only from a file. Three things were measured for the test rider under the worker's policy (`set-search-policy/`, `forecast.txt`):

| the search | low fin found |
|---|---|
| side then centre from the library's start, two rounds, the tab gate at 1.0 | 2 of 8 seeds (−0.23, −0.25); five end at the tall fin cut down to what its tab carries (113–115 mm, 5 %, 48–50 N) |
| the same side start, one round, with **the template centre at 140 mm in the starting set** | 6 of 8 seeds (−0.17 to −0.18, 40.9–42.2 N) |
| `design_set` (five such starts, each with the deep centre, then the refinement) | every run so far |

The first search of a set fixes its basin, and it is made in a set that still has a template centre: with the template's own 115 mm centre the low side fin looks bad there, with a centre as deep as the corridor allows it does not. That one ingredient is what the recipe carries.

### What the evaluations buy

`design-jobs/test-rider-*.json` (the fixed code; "before-fix" files are the first runs, in which a centre handed to a search was kept without counting its own tab gate, so every start ended "not feasible"):

| evaluations a start | the design | at the turn's force | wall time |
|---|---|---|---|
| 1 500 | −0.146 | 42.1 / 42.5 N | 972 s, 6 workers |
| 3 000 | −0.220 | 42.6 / 42.9 N | 783 s, 12 workers (each start 155 s) |
| 6 000, starts at a width of 0.12 | −0.180 | 41.4 N | 3 025 s, 4 workers |
| 6 000, starts at 0.25 | −0.195 | 41.2 N | 3 021 s, 4 workers |

Every row is the low fin at 41–43 N; the scores differ by under a tenth of a felt step and in no order. What a rider would feel is the 6–8 N between the low fin and the cut-down tall one, and that is decided by the starts, not by the budget. So the recipe is 3 000 evaluations a start: about 2.5 core-hours a job with five starts and the refinement.

### The recipe across the quiz's range (2026-12-05)

Thirteen riders the quiz can produce, each through `design_job.py` as the worker runs a job (its policy, the tab gate at 1.0, 3 000 evaluations a search): `design-jobs/range/`, every set drawn in `range/outlines.png` (`draw_range.py`), tabulated by `design_jobs_table.py`; forecasts and what was found in `forecast.txt`. By the force of the design turn:

| | rider | force of the turn | the design | side fin | grip | drag at the turn's force | tabs, side / centre |
|---|---|---|---|---|---|---|---|
| r10 | 30 kg, 5 m/s, 30° | 112 N | inside every gate | 90 on 104, 2.3 % | 0.82 | 10.5 N | 4.38 / 3.38 |
| r02 | 45 kg, 6.5 m/s, 42° | 254 N | inside | 93 on 111, 2.4 % | 0.74 | 24.1 N | 1.86 / 1.46 |
| r07 | 60 kg, 5.5 m/s, 38° | 290 N | inside | 111 on 108, 2.4 % | 0.74 | 32.4 N | 1.28 / 1.30 |
| r01 | 60 kg, 7.5 m/s, 48° | 412 N | inside | 97 on 115, 2.0 % | 0.75 | 44.8 N | 1.06 / 1.07 |
| r09 | the same, grip aim 0.94 (the quiz's 1.00) | 412 N | inside, short of its aim | 104 on 123, 2.5 % | 0.78 | 44.1 N | 1.00 / 1.00 |
| r13 | the same in PET-CF | 412 N | inside, at the hold floor | 92 on 122, 2.9 % | 0.64 | 60.0 N | 1.00 / 1.00 |
| r12 | the same on dual tabs | 412 N | none | | | | 0.68 / 1.00 |
| r03 | 75 kg, 7.5 m/s, 48° | 510 N | inside, at the hold floor | 94 on 123, 3.8 %, t/c 0.151 | 0.64 | 81.0 N | 1.00 / 1.00 |
| r06 | 60 kg, 9.5 m/s, 55° | 530 N | inside, at the hold floor | 99 on 123, 4.2 %, t/c 0.148 | 0.64 | 62.8 N | 1.00 / 1.00 |
| r08 | 75 kg, 6 m/s, 50° | 547 N | none | | | | 0.79 / 1.00 |
| r04 | 90 kg, 7.5 m/s, 50° | 652 N | none | | | | 0.74 / 1.00 |
| r05 | 110 kg, 7 m/s, 45° | 665 N | none | | | | 0.68 / 0.92 |
| r11 | 150 kg, 6 m/s, 50° | 1 073 N | none | | | | 0.27 / 0.38 |

(r03, r07 and r13 as the recipe now ends, `design-jobs/range-recipe2/`; the first runs are in `range/`. "None": the search ends outside its gates with the tabs as listed, and the worker answers "no feasible design found for this profile".)

- **The tab gate bounds the force of the turn, not the rider's weight or speed.** The tab carries the root moment, and that follows the force: 60 kg at 9.5 m/s and 55° (530 N) lands where 75 kg at 7.5 m/s and 48° does (510 N). My forecast sized the tab's reach by the loading (the force at one speed) and missed r06 for it.
- **To 412 N the tab does not bind** and the set holds its aim: low side fins of 90 to 111 mm with 2.0 to 2.4 % of camber, a centre of 127 to 140 mm. The 30 kg rider's side fin sits on the corridor's smallest depth (90 mm) and holds more than its aim for it.
- **At 510 to 530 N both tabs sit at 1.00 and the hold at its floor.** The side fin turns into a low triangle with its area near the board (tip 0.16 to 0.22 of the base, 3.8 to 4.5 % of camber, t/c 0.15) and the hard turn costs 63 to 81 N. This is the gate shaping the fin: what carries the force with the least moment at the root.
- **From 547 N there is no design** on click tabs with the gate at 1.0; on dual tabs or with a grip aim over 0.78 there is none at 412 N, and in PET-CF the 60 kg rider is on the hold floor.
- Where both the tab and the hold floor bind, runs of the recipe differ by 0.2 of a felt step: the 75 kg rider's set has been reached at +2.64, +2.83 and +2.85 (79.7 to 81.0 N).

**Two defects of the search found here and fixed** (`forecast.txt`, 2026-12-05):

1. *A design a hair outside its gates.* A gate is a slope in the score, so a search that ends on a gate ends just outside it as readily as inside: the 75 kg rider was first filed as "no feasible fin" with a tab of 1.00002 and a hold of 0.639996 against a floor of 0.64. `optimize_joint` now hands back the best candidate inside every gate where it scored one (`_run_cma(feasible_first=True)`), and ranks its start against its find gates first. On the same run that is +2.845 inside against +2.841 outside.
2. *One refinement is not always enough.* Where the tabs bind, every start ends far outside its gates (+15 to +17 for r06) and the refinement travels instead of polishing. Run a second time from three filed designs (`design-jobs/refine-again/`) it gained nothing for a settled rider (r06), 0.05 for the test rider and 0.2 for the 75 kg rider. `design_set` repeats it while it moves the design (`REFINE_GAIN` 0.1, `REFINE_MOST` 4): one pass for the test rider as before, two for r03 (0.015 gained), three for r13 (0.18) and two for r07, a rider the tab does not bind (0.10 and 5.7 N in the hard turn: its first run held 0.81 where 0.74 is asked, and paid for it). Passes three and four move nothing (`design-jobs/passes/`: r07 0 and 0, the test rider 0 and 0.012): what the rule leaves behind when it stops after one pass is 0.05 of a felt step or less.

**The recipe's own spread** (`design-jobs/seeds/`, `outlines.png` there): the test rider at four seeds ends at the same kind of set every time, a low side fin of 97 to 103 mm and a centre of 127 to 138 mm, within 0.04 of a felt step (−0.164 to −0.202) and 41.6 to 44.8 N at the turn's force. One job is what a rider gets. What the score does not pin, read off the four: the side fin's thickness (t/c 0.102 to 0.138), its base (112 to 123 mm), its camber (2.0 to 2.9 %) and the centre's thickness (0.083 to 0.131), with bending safety factors of 5 to 12 against the policy's 1.3.

#### The same riders with the tab gate off

`design_job.py --no-tab-gate`, the tab read and not gated (`design-jobs/range-nogate/`, `outlines.png` there):

| | rider | force of the turn | side fin | centre fin | grip | drag at the turn's force | tabs, side / centre | with the gate at 1.0 |
|---|---|---|---|---|---|---|---|---|
| r01 | 60 kg, 7.5 m/s, 48° | 412 N | 105 on 104, 2.2 % | 140 on 118 | 0.74 | 40.3 N | 0.96 / 0.93 | 0.75, 44.8 N |
| r12 | the same on dual tabs | 412 N | 107 on 93, 2.6 % | 140 on 80 | 0.74 | 39.6 N | 0.47 / 0.44 | none |
| r03 | 75 kg, 7.5 m/s, 48° | 510 N | 120 on 105, 2.0 % | 140 on 109 | 0.74 | 51.4 N | 0.65 / 0.74 | 0.64, 81.0 N |
| r08 | 75 kg, 6 m/s, 50° | 547 N | 133 on 122, 2.0 % | 140 on 116 | 0.64 | 65.0 N | 0.52 / 0.68 | none |
| r04 | 90 kg, 7.5 m/s, 50° | 652 N | 137 on 113, 2.1 % | 140 on 107 | 0.74 | 68.7 N | 0.42 / 0.62 | none |
| r05 | 110 kg, 7 m/s, 45° | 665 N | 140 on 121, 2.9 % | 140 on 122 | 0.64 | 100.2 N | 0.46 / 0.59 | none |

- **At 60 kg the gate is nearly free**: 40.3 N against 41 to 45 N with it (0.05 to 0.1 of a felt step). **At 75 kg it costs 30 N in the hard turn and a tenth of hold**; from 90 kg it is the difference between a set at its aim and no set.
- **Without the gate the search goes deep**: side fins of 105 to 140 mm and every centre fin at 140 mm, the deep end of the corridor. The centre's depth is set by that bound and by nothing in the model.
- **The range has a second bound, the fin's size.** The 110 kg rider and the 75 kg rider at 6 m/s sit at the hold floor without the tab gate, on the largest fin the corridor and the box allow (133 to 140 mm deep on a base of 121 to 122 mm). Refined again twice, neither moves (`range-nogate/again/`).
- Bending and washout stop nobody: the lowest bending safety factor is 1.5 (a centre fin, dual tabs) against the policy's 1.3, the largest washout 2.5 % against 3 %.

#### What the tab break test decides

The tab's reading is the print's allowable over the stress the model has at the tab's shoulder, and of that only the stress concentration (`sizing.KT_TAB` = 2.5, a handbook value for a filleted shoulder) and the print's strength are open to a bench test. A fin clamped by its tabs and folded over sideways until the tabs break gives both at once. With the model's numbers the dry tab lets go at 29.7 N m (74 N m with no stress concentration at all), and every tab reading above scales with the measured torque over 29.7. For the gated search to give a rider the set of the table above, the dry break torque has to reach:

| rider | lowest tab without the gate | dry break torque for it to read 1.0 |
|---|---|---|
| 60 kg, 7.5 m/s, 48° | 0.93 | 32 N m |
| 75 kg, 7.5 m/s, 48° | 0.65 | 46 N m |
| 75 kg, 6 m/s, 50° | 0.52 | 57 N m |
| 110 kg, 7 m/s, 45° | 0.46 | 65 N m |
| 90 kg, 7.5 m/s, 50° | 0.42 | 70 N m |

**What a tab reading of 1.0 is made of** (the chain's set, PPA-CF, checked 2026-12-05):

| step | value | from |
|---|---|---|
| bending strength | 178 MPa | the filament's data sheet (ISO 178, not annealed) |
| wet | × 0.82 | an estimate from the sheet's water uptake (band 0.72 to 0.92); a soak test replaces it |
| as printed | × 0.85 | measured on another filament's coupons, inherited |
| safety factor | ÷ 2.0 | `sizing.STRUCTURAL_SF`, the one number that is policy |
| **allowable** | **62 MPa** | 2.9 under the data sheet |
| stress concentration at the tab's shoulder | × 2.5 | a handbook value (`KT_TAB`); the solid model has 1.5 to 2.1 |
| the load | 247 N on a side fin, 185 N on the centre, plus a roll transient (267 and 218 N) | 0.60 and 0.45 of the turn's 412 N: the one-blade shares (`sizing.CONFIG_DOMINANT_SHARE`, `CONFIG_CENTER_SHARE`) |

At 1.0 the root moment is 12.2 N m against a predicted dry break of 29.7 N m. The load is the row to look at: the structural gates still take the one-blade shares, and the set's own solve has this set's fins at 113, 105 and 88 N at its knee (0.37, 0.34 and 0.29 of what it makes there), where gen 2's loaded side fin carries about half (140 of 294 N at 8° in its set simulation). So the tab of a gen-3 side fin is checked at 2.4 times what the steady turn puts on it by the same model. That is not wrong by itself: 267 N is about what this fin can carry at 7.5 m/s at a lift coefficient of 1 (dynamic pressure times area is 248 N), the load of a snap or a slide and not of the turn. But it is a second, unwritten factor, and which load a tab is checked at belongs to the gates decision (D13) beside the break test.

**Decided 2026-12-05 (D13, the tab).** Tobias: drop the gate at the peak-event load, make sure the tabs survive normal riding, show the rider the tab's safety factor. The worker now holds a quiz job to `RiderSpec.tab_turn_sf_min` = 1.5: the tab's wet as-printed strength over the stress in the rider's own hardest turn (the whole of the turn's force at the designed fin's share in the set's own solve; `tab_load.py` prints it for a set on file). On the gate-off sets above, most loaded fin first:

| rider | load on the fin in his hardest turn | the tab holds, dry / wet | a tab breaks at (side fin, dry) |
|---|---|---|---|
| 60 kg, 7.5 m/s, 48° | 148 N | 3.5 / 2.9 | 640 N |
| 75 kg, 7.5 m/s, 48° | 207 N | 2.6 / 2.2 | 540 N |
| 75 kg, 6 m/s, 50° | 228 N | 2.1 / 1.7 | 480 N |
| 110 kg, 7 m/s, 45° | 243 N | 2.0 / 1.7 | 490 N |
| 95 kg, 7.5 m/s, 48° (`design-jobs/r95/`) | 274 N | 1.7 / 1.4 | 475 N |
| 90 kg, 7.5 m/s, 50° | 281 N | 1.7 / 1.4 | 470 N |

The range on this policy is in `design-jobs/range2/` (below, when it is in).

The effective stress concentration of 1.5 to 2.1 that the solid model found (`docs/FEM-BENCH.md`) would be 35 to 50 N m. The test does not touch the other half of the reading, where on the fin the water's force acts (taken at 0.45 of the depth; the solid model has 0.375, which would raise every reading by a fifth).

#### A quiz file through the whole chain

`design-jobs/pipeline/test-rider.json` (the quiz's answers, the job the quiz builds from them, the worker's result) and `test-rider.png`: the test rider's answers (60 kg, thruster, click tabs, PPA-CF, 7.5 m/s, 48°, grip 0.80, both feel settings in the middle) through finGenerator-cfd `scripts/quiz_job.py` and T-FINS-web `scripts/design_files.py` on the development branches (worker 69a6038, fingen dc15b65). 1 056 s with twelve processes; the set is r01's bit for bit, so `design_job.py` is the worker's rider and the table above stands for the worker.

- Side fin 8 610 mm², 97 on 115, swept 17°, 2.0 % (the policy's lower bound), t/c 0.138; centre 8 595 mm², 127 on 107, t/c 0.131. Hold 0.75, 10.0 N going straight, 15.6 N at the working force (4.9°), 44.5 / 44.8 N at the turn's force on the two readings of the outside fin (9.9°). Bending 12.2 / 9.3, tabs 1.06 / 1.07, washout 0.4 / 1.1 %. The leading edge of both fins stands 6.6 mm ahead of the front end of the base.
- STEP and STL for the right and left side fin, the centre fin and its two halves; the three STL files are closed surfaces (every edge shared by exactly two triangles), 121 × 16 × 109 mm and 114 × 14 × 139 mm with their 12 mm of tab.
- It is at the upper end of this rider's runs: the budget study ended at 41 to 43 N, the same design refined once more at 43.4 N (−0.210). Found on the way: the result's generation stamp named the worker repository's commit as the library's (fixed, `generation._git`).

#### The response lever through the recipe

`design_job.py --response` (`design-jobs/response/`, `outlines.png` there): the test rider held to 0.8, 0.9, 1.1 and 1.2 of his balanced sets' 34 N of side force per degree of slip at the working force, with the tab gate at 1.0 and without it. The quiz's two feel settings are not searched on the set yet; this is their audit.

| band | tab gate at 1.0 | tab gate off |
|---|---|---|
| to 27.2 (0.8) | reached, +0.38: hold 0.66, 8.6 / 18.1 / 51.9 N | reached, −0.14: 9.2 / 15.7 / 47.8 N |
| to 30.6 (0.9) | reached, −0.23: 9.5 / 14.9 / 42.9 N | reached, −0.25: 9.1 / 14.6 / 42.3 N |
| balanced, 34 | −0.16 to −0.20: 10.0 to 10.3 / 15.1 to 15.6 / 41.6 to 44.8 N | −0.27: 9.9 / 14.7 / 40.3 N |
| from 37.4 (1.1) | not reached: 34.4, +0.08 | reached at 40.3, −0.17: 9.8 / 13.5 / 47.8 N, tabs 0.75 / 0.89 |
| from 40.8 (1.2) | not reached: 34.4, +0.35 | reached at 40.8, −0.14: 10.1 / 13.6 / 46.9 N, tabs 0.73 / 0.84 |

(drag going straight / at the working force / at the turn's force)

- **With the tab gate on the lever goes down only.** 34.4 N per degree is the ceiling: base and depth are at what the tab carries. A tenth less is free; two tenths less cost half a felt step and the hold.
- **Without the gate 27 to 41 N per degree is in reach for a tenth of a felt step either way**, but the way up is a switch, not a dial: the set jumps from the low side fin to a tall one (140 on 104 with 3.2 to 3.6 % of camber), lands at 40 and nothing ends between 35 and 40. The tall set slips less at the working force (3.8° against 4.5°) for 1.2 N less drag there and 7 N more in the hard turn.
- **Roll damping goes with it**: 0.52 to 0.61 N m s at 0.8, 0.77 balanced, 1.29 to 1.32 on the tall set. Tail and roll are one lever on the set.
- **A balanced job does not pin the feel**: four seeds of one score read 31.3 to 34.1 N per degree. A setting of a tenth is the size of that scatter, so the balanced set itself will need a band once the lever is offered.
- Whether a rider feels a fifth in response is not in any of this: a ridden pair says.

#### The chain's set on the generation's mesh (round 12)

`set-sim/plan-round12.json`, `results-round12.json` ("pipe-1": the set above; EPYC, 8 processes, 2.6 GiB; 1 147 696 cells, no faces flagged; the recipe, level, speed and kit of gen 2's reference). All five rows at the iteration cap; from 7° the outside fin swings and the set's drag means stay within 3 %.

| leeway | side force, drag N | centre / inside / outside fin: force | drag | the model |
|---|---|---|---|---|
| 4° | 124, 13.1 | 45 / 27 / 53 | 4.6 / 3.2 / 5.3 | 137, 13.8 |
| 6° | 186, 19.8 | 66 / 47 / 73 | 6.6 / 4.3 / 8.8 | 205, 18.7 |
| 7° | 217, 25.0 | 76 / 58 / 84 | 8.0 / 5.2 / 11.9 | 238, 22.0 |
| 8° | 243, 34.2 | 86 / 69 / 89 | 9.5 / 6.2 / 18.4 | 272, 25.7 |
| 9° | 271, 40.8 | 94 / 80 / 97 | 11.7 / 7.4 / 21.7 | 305, 29.9 |

| at equal side force | gen 2 | pipe-1 (an upper reading from 8°) | the other low sets on this mesh |
|---|---|---|---|
| 155 N | 3.8°, 31.0 N | 5.0°, 16.4 N | 15.4 to 16.2 N |
| 250 N | 6.6°, 44.9 N | 8.2°, 35.7 N | 26.4 to 33.0 N |

- **Under gen 2 at both forces, by 14.6 N and 9.2 N**, for 1.2° and 1.6° more slip. As forecast.
- **The recipe lets its outside fin go between 7° and 8°**, as it does every low fin whose leading edge is swept under about 23° over its outer half (19.5° here). That is the recipe's own reading and an upper one (`js37-wing`): the measured sections have 23 N at 250 N.
- **The set makes 9 to 11 % less force per degree than the model has**, from the first row, where everything is settled and attached (its outside fin 53 N against 62). tab-1 read 8 % under, low-98 about 6 %, gen 2 2 to 4 %: one direction, most for the thickest side fin (t/c 0.138 here). Which is right is not known; level 5 is the mesh on which friction reads a third low, and there is no measured set.
- It is the weakest of the six low sets on this mesh at 250 N. The chain's other three seeds for this rider (thinner side fins, on the tab limit, 3 N less at the turn's force on the model) are not simulated.

## The drag at the turn's force was priced at the knee (2026-12-07)

**How it showed.** On the agreed tab policy two riders of the range, both slow turns (60 kg at 5.5 m/s and 38°; 75 kg at 6 m/s and 50°), ended 0.21 and 3.5 felt steps short of sets already on file for them, on every seed. Three cures for the search were forecast and failed (`forecast.txt`: a start at the largest fin, every start searched with both fins at once, two thick starts). Read fin by fin, the "better" sets had the outside fin's own let-go 0.2 to 0.3° behind the set's knee; so had every other set on file that holds under 1 (8.9° against 8.8° for the test rider's).

**The defect.** `optimize._set_goods` asked `sethydro.at_force` for the turn's force with the set's knee as its cap ("so the strips are not asked about separated flow"). A set that holds under 1 does not make the turn's force by its knee, so it was priced at the lift over drag it has at the knee. The knee is the onset, a loaded strip at 0.606 of its section's limit; the set goes on making force by its sections' own attached data well past it, and the fin on the outside of the turn lets go where it lets go. A search had only to put that step behind the knee.

**What the lattice has at the turn's force** (`turn_point.py`; each set solved where it makes the whole force, "sections" / "blade"):

| set | as scored until now | solved at the turn's force |
|---|---|---|
| the test rider's set of 12-07 (side 105 on 104) | 40.3 N | 53.9 / 65.4 N at 12.1–13.0° |
| the test rider's set of 12-05 (side 97 on 115; round 12's "pipe-1") | 44.8 N | 61.0 / 71.8 N |
| 75 kg, 7.5 m/s, 48° on the agreed policy | 49.0 N | 70.1 / 89.8 N |
| gen 2's reference set | 84.8 N | 97.9 / 97.9 N |
| 60 kg slow turn: the low set that scored −0.43 | 32.4 N | 49.2 / 52.6 N |
| 60 kg slow turn: the tall set the recipe finds (holds 1.02) | 46.5 N | 46.5 / 45.0 N |
| 75 kg slow turn: the set that scored +0.47 | 65.0 N | 126.0 / 125.6 N |
| 75 kg slow turn: the set the recipe finds | 89.3 N | 120.6 / 115.1 N |

The recipe had both slow-turn riders right. The sets it "missed" were the exploit at its purest.

**The cure** (`baa7cda`): the turn's force is solved where the set makes it, capped where the first loaded strip reaches the whole of its section's limit (`SetKnee.limit_leeway_deg`) and priced at the lift over drag there only where the set still cannot make it. No cap, gate or weight was added; the good is now what its name says. Hold is unchanged (the force at the knee over the turn's).

**The test rider on the corrected score** (`design-jobs/fixed/r01.json`, `r01.png`): +0.14, a tall side fin (9 015 mm², 140 on 109, leading edge swept 11°, tip 0.24, 3.6 %, t/c 0.138) with a centre of 140 on 104. Hold 0.71; 10.9 N going straight, 17.9 N at the working force on the worse reading (14.8 on sections: the outside fin has let go from 2.3° of leeway), 50.4 N at the turn's force; 42.5 N of side force per degree, as direct as gen 2; tabs 2.8 / 3.1 in the turn. The low set of the same morning scores +2.72 on the same score. This is the kind of fin the cold searches of 12-03 ended at and that was set aside for the low one. Its set simulation is round 13.

**One rider, two kinds of set, level** (`design-jobs/fixed/`, `test-rider-kinds.png`). Five runs of the hydrodynamic problem of 60 kg at 7.5 m/s and 48° (three seeds; the PET-CF and the dual-tab rider, whose gates differ in structure only):

| run | side fin | score | hold | drag straight / working / turn | side force per degree | roll damping |
|---|---|---|---|---|---|---|
| PET-CF | LOW: 101 on 106, 2.1 %, t/c 0.128 | +0.04 | 0.74 | 10.6 / 15.6 / 50.1 N | 34.5 N | 0.79 N m s |
| dual tabs | LOW: 100 on 108, 2.0 %, t/c 0.116 | +0.06 | 0.74 | 10.7 / 15.8 / 50.3 N | 34.4 N | 0.77 |
| seed 2 | TALL: 140 on 107, 4.7 %, t/c 0.160 | +0.08 | 0.76 | 11.0 / 14.5 / 50.5 N | 41.1 N | |
| seed 1 | TALL: 140 on 110, 4.8 %, t/c 0.160 | +0.09 | 0.74 | 11.0 / 14.9 / 50.5 N | 41.2 N | 1.26 |
| seed 0 | TALL: 140 on 109, 3.6 %, t/c 0.138 | +0.14 | 0.71 | 10.9 / 17.9 / 50.4 N | 42.5 N | 1.28 |

The hard turn costs 50.1 to 50.5 N on all five (gen 2: 97.9 N), and the scores are a tenth of a felt step apart. In the low sets the fin on the outside of the turn stays attached up to the turn's own leeway (12.0° for a turn at 12.1°); in the tall ones it lets go at 2 to 4° and the set makes the turn at 10 to 12.5°. They differ by a fifth in side force per degree and by 60 % in roll damping: the two ends of the feel lever, at one price. Which end a job with both feel settings in the middle returns is the luck of the run and needs a rule. The low sets here are not the low sets of 12-05 and 12-07 (those score +2.7 and +3.9: their outside fin lets go at 9 to 10°, before the turn).

**The range on the corrected score** (the agreed tab policy; `design-jobs/fixed/`):

| | rider | force of the turn | side fin | hold | drag straight / working / turn | score | tabs in the turn |
|---|---|---|---|---|---|---|---|
| r10 | 30 kg, 5 m/s, 30° | 112 N | 128 on 109, 4.3 % | 0.84 | 4.1 / 7.6 / 11.6 N | −0.60 | 12.9 / 9.3 |
| r02 | 45 kg, 6.5 m/s, 42° | 254 N | 134 on 104, 4.6 % | 0.76 | 7.4 / 10.2 / 30.3 N | −0.30 | 4.2 / 4.2 |
| r07 | 60 kg, 5.5 m/s, 38° | 290 N | 140 on 119, 3.3 % | 1.02 | 7.7 / 14.4 / 45.2 N | −0.23 | 3.0 / 3.8 |
| r01 | 60 kg, 7.5 m/s, 48° | 412 N | (above) | 0.71 to 0.76 | 10.6 to 11.0 / 14.5 to 17.9 / 50.1 to 50.5 N | +0.04 to +0.14 | 1.8 to 2.8 / 1.5 to 3.1 |
| r09 | the same, grip aim 0.94 | 412 N | 137 on 104, 4.9 % | 0.88 | 11.8 / 15.4 / 51.3 N | +0.29 | 2.1 / 2.4 |
| r03 | 75 kg, 7.5 m/s, 48° | 510 N | 139 on 123, 4.0 % | 0.68 | 14.1 / 23.8 / 69.9 N | +1.26 | 1.6 / 1.8 |
| r06 | 60 kg, 9.5 m/s, 55° | 530 N | 140 on 123, 5.0 % | 0.76 | 15.8 / 17.8 / 55.6 N | +1.12 | 2.0 / 2.1 |
| r08 | 75 kg, 6 m/s, 50° | 547 N | 140 on 118, 3.2 % | 0.85 | 10.4 / 19.1 / 117.7 N | +7.99 | 1.6 / 2.3 |
| r95 | 95 kg, 7.5 m/s, 48° | 641 N | 134 on 123, 2.0 % | 1.23 | 17.9 / 28.9 / 100.3 N | +2.65 | 1.6 / 2.0 |
| r04 | 90 kg, 7.5 m/s, 50° | 652 N | 140 on 123, 2.7 % | 0.81 | 14.2 / 22.1 / 110.4 N | +4.39 | 1.6 / 2.1 |
| r05 | 110 kg, 7 m/s, 45° | 665 N | 140 on 123, 2.5 % | 1.04 | 14.2 / 28.1 / 132.3 N | +4.19 | 1.5 / 2.1 |

- **Every start of a rider ends near the others again** for the riders up to 530 N (the test rider's starts +0.19 to +0.46, r03's +1.26 to +1.80, r07's −0.20 to −0.22): the step that split the starts is no longer behind the pricing point.
- **The heavy riders are not settled.** r95's set scores +3.68 for r04's rider, 0.7 better than the set r04's own job found (+4.39): two answers (hold 0.81 and hold 1.2) for one loading. Where the tab floor and the fin's size both bind the recipe still scatters, by less than before.
- **Depth is at the corridor's end almost everywhere** (side fins of 128 to 140 mm even for 30 and 45 kg, every centre at 140 mm). Span is cheap in every good the score has, and nothing in it knows a small board or a small rider.
- **Hold goes past its aim for slow and heavy turns** (1.02 to 1.23): with the turn priced where it is made, more fin puts the turn's force before the strips and the outside fin cost most.
- r06 is on the blade's bending gate (1.4 / 1.3 with the roll transient), at the one-blade peak load.

**The tall set as a set simulation** (round 13, `set-sim/results-round13.json`, "fix-1": seed 0's set; 1 398 295 cells, no faces flagged, every row's means settled):

| leeway | side force, drag N | centre / inside / outside fin: force | drag | the model (sections) |
|---|---|---|---|---|
| 3° | 127, 14.8 | 39 / 50 / 39 | 4.4 / 4.2 / 6.2 | 137, 13.5 |
| 4° | 167, 19.1 | 52 / 65 / 50 | 5.3 / 4.7 / 9.0 | 182, 15.8 |
| 6° | 238, 31.2 | 79 / 96 / 63 | 7.9 / 6.4 / 16.9 | 271, 24.1 |
| 8° | 297, 43.6 | 109 / 127 / 61 | 11.7 / 8.8 / 23.1 | 354, 36.4 |
| 10° | 354, 58.8 | 136 / 154 / 64 | 18.2 / 11.9 / 28.7 | 429, 53.7 |

| at equal side force | gen 2 | low-98 (12-03) | pipe-1 (12-05) | fix-1, the tall set |
|---|---|---|---|---|
| 155 N | 31.0 N | 15.7 N | 16.4 N | 17.8 N at 3.7° |
| 250 N | 44.9 N | 27.5 N | 35.7 N | 33.7 N at 6.4° |
| 300 N | 55.5 N | 50 N | | 44.5 N at 8.1° |

- **The tall set gains a steady 11 to 13 N on gen 2 from the working force to 300 N**, slipping about as little (3.7° against 3.8° at 155 N). Against the low sets it costs 1.4 to 2 N more at the working force and less from 300 N up.
- **Its outside fin lets go between 4° and 6° and then holds 61 to 64 N**: between the model's two readings in force ("sections" has it rising to 128 N, "blade" at 33 to 36 N) and over both in drag from 4° to 8°. The inside fin and the centre are the model's within a tenth.
- **The model's worse reading is the simulation's at the working force** (17.9 against 17.8 N). From 250 N the simulation reads half as much again as "sections" (33.7 against 21.9 N), and the score's 50 N at the turn's force is low by it: 354 N already cost 58.8 N.

**The low set as a set simulation** (round 14, `results-round14.json`, "fix-low": the PET-CF run's set; 1 425 646 cells, no faces flagged): 136 N for 14.1 N at 4°, 206 for 23.7 at 6°, 271 for 36.3 at 8°, 328 for 57.0 at 10°, 375 for 76.2 at 12°. Its outside fin lets go between 6° and 8° on this recipe (the model keeps it to 12°).

| the two kinds on one mesh, at equal side force | gen 2 | the tall set | the low set |
|---|---|---|---|
| 155 N | 31.0 N at 3.8° | 17.8 N at 3.7° | 16.7 N at 4.5° |
| 250 N | 44.9 N at 6.6° | 33.7 N at 6.4° | 32.2 N at 7.3° |
| 300 N | 55.5 N at 8.2° | 44.5 N at 8.1° | 46.8 N at 9.0° |

**Level, as the corrected score has them**: within 1 to 2.3 N at every force to 300 N, both 11 to 14 N under gen 2 at 155 and 250 N. The low set slips 0.8 to 0.9° more for the same force. Past 300 N the tall set pulls ahead on this recipe (354 N for 58.8 N against about 68 N), by the low set's outside fin going early here; the recipe's reading of that fin is an upper one.

**What stands and what does not.** Stands: drag going straight and at the working force, hold, the tab readings, every set simulation and the comparison with gen 2 on the mesh, the two search fixes of 12-05 and the tab decision. Does not: any drag at the turn's force or score of a set that holds under 1 filed before this section; the low side fin as this generation's thruster; the starting-set work of 12-05 that made cold searches find it (the deep template centre is still in the starts, and the corrected score ends at the tall fin from every start); the range tables above (rerun in `design-jobs/fixed/`); the response lever's table (its "tall kind" was priced at the knee as well).

## Which of two level sets a job returns, and the blade in the rider's own turn (2026-12-17)

Three decisions of Tobias's on the points left open on 12-08: a job with both feel settings in the middle returns the tall, direct kind of set, and the low kind is what a looser tail and a quicker roll ask for; no size rule for light riders; the blade's bending gets the tab's treatment (no gate at the peak-event load, a floor of 1.5 in the rider's own hardest turn, the factor shown).

**The blade binds nowhere.** On the fifteen sets of `design-jobs/fixed/`, read with the new margins: the blade's wet as-printed strength is 4.4 to 31 times its worst bending stress in the rider's own turn; the tabs hold 1.5 to 4.2 times (9 to 13 for the 30 kg rider). The tab stays the weaker part of every fin. The old gate bound one rider (9.5 m/s, 55°), and dropping it gained that rider nothing (below).

**Six jobs on the new policy** (`design-jobs/kind/`, `kind.png`; 3 000 evaluations a search, nine laptop workers, 31 to 48 min; read again with `feel_read.py`):

| job | score | side fin | centre fin | grip | drag straight / working / turn | slip at the working force | response (on each reading of the outside fin) | roll damping as placed | tabs / blades in the turn |
|---|---|---|---|---|---|---|---|---|---|
| test rider, seed 0 | +0.172 | 140 on 120, 5.0 %, t/c 0.160 | 140 on 104, t/c 0.069 | 0.74 | 11.4 / 15.7 / 50.3 N | 3.70° | 42.0 N/° (42.1, 42.0) | 1.56 N m s | 2.0, 2.5 / 18, 5.5 |
| test rider, seed 1 | +0.117 | 139 on 106, 4.1 %, t/c 0.155 | 140 on 104, t/c 0.072 | 0.71 | 10.8 / 17.7 / 50.3 N | 4.13° | 37.8 N/° (41.5, 37.8) | 1.48 | 2.2, 2.2 / 22, 5.5 |
| test rider, seed 2 | +0.086 | 140 on 114, 4.8 %, t/c 0.159 | 140 on 110, t/c 0.086 | 0.74 | 11.0 / 14.6 / 50.5 N | 3.80° | 41.1 N/° (41.1, 41.1) | 1.49 | 2.3, 2.3 / 12, 9.1 |
| PET-CF | +0.135 | 138 on 107, 4.1 %, t/c 0.148 | 140 on 104, t/c 0.087 | 0.71 | 10.9 / 17.9 / 50.4 N | 4.00° | 38.8 N/° (42.0, 38.8) | 1.50 | 2.0, 2.3 / 19, 7.9 |
| PET-CF, the kind not chosen | +0.029 | 102 on 107, 2.0 %, t/c 0.126 | 140 on 104, t/c 0.082 | 0.74 | 10.6 / 15.6 / 50.1 N | 4.52° | 34.3 N/° (34.3, 34.3) | 0.99 | |
| dual tabs | +0.049 | 103 on 116, 2.0 %, t/c 0.111 | 139 on 80, t/c 0.074 | 0.74 | 10.7 / 15.7 / 49.6 N | 4.44° | 34.9 N/° (34.9, 34.9) | 1.02 | 1.8, 1.5 / 27, 3.7 |
| 9.5 m/s, 55° | +1.136 | 140 on 123, 5.0 %, t/c 0.144 | 140 on 106, t/c 0.086 | 0.80 | 15.7 / 17.8 / 55.7 N | 2.50° | 62.1 N/° (62.1, 62.1) | 1.71 | 2.0, 2.1 / 4.6, 6.6 |

- **The test rider gets the tall kind at every seed**, from all fifteen starts: +0.09 to +0.17 (the recipe's spread for one rider is 0.09 of a felt step, not the 0.06 of 12-07).
- **PET-CF now returns the tall set** (+0.135) with the low one (+0.029) kept beside it; on 12-07 the same rider got the low one because one start found it. **Dual tabs stay low**: no tall set is level with it there (three of five starts end outside the tab's floor; the nearest tall-ish set is 0.40 behind).
- **Dropping the bending gate gained the fast hard turn nothing**: +1.136 against +1.122, the same set a hair thinner. Its washout (2.94 % on 3) is the gate nearest binding now.
- **One set's response read 37.8 or 42.0 N per degree by 0.01 N.** The policy for built fins reads the outside fin both ways and scores every good at the worse; the working point's margins came with whichever reading had the larger drag at the turn's force. Seed 1's set and the PET-CF set are the same within a millimetre, and one took each reading. On a tall side fin with a short base at 4 % the outside fin passes its lower mark before the working force on the "blade" reading (it holds 30 N from 3° on) and not on "sections" (43 N and rising at 3.7°). The response is now that of the reading on which the set answers less directly, both on file. In the set simulation of a tall set (round 13, above) the outside fin was still rising at 4° (39 N at 3°, 50 N at 4°) and let go between 4° and 6°, so for these sets the lesser reading is the cautious one at the working force, not the likely one.
- **The rule for two kinds was changed on these six.** As first built it asked only the best start for a more direct neighbour (the dual-tab job's best start was not the low fin, its refinement was), on 8 % of response, where low and tall sets turn out 8 to 22 % apart and 45 to 58 % apart in roll damping. Now: two kinds are sets a rider would tell apart by feel (more than 15 % ahead in response or roll damping, not as much behind in the other), read on the refined design; the more direct chain is refined held to its kind. None of the six outcomes changes on its own searches.

## The quiz's tail and roll on the placed set (2026-12-17)

With the tall, direct kind as the balanced set, the quiz's two feel settings needed something to hold on the set. The tail is the set's side force per degree of slip at the working force (`response_n_per_deg`); the roll is the roll damping of the set as placed (`set_roll_damping_nm_s`). `optimize.design_set_with_tastes` runs the recipe for the rider and then again, held to the bands the rider's multiples make of the first run's set ("at most" below 1, "at least" above 1), on the score alone.

**The audit, for the test rider** (60 kg, 7.5 m/s, 48°; `design-jobs/feel/`, `feel.png`, `low.png`). One setting moved at a time from the balanced set of `design-jobs/kind/r01.json` (+0.172, 42.0 N per degree, 1.56 N m s); 3 000 evaluations a search, 35 to 75 min with nine laptop workers; read again with `feel_read.py --over`. Scores are the goods alone, without a band's penalty; the two multiples are of the balanced set's.

| asked | score | side fin | centre fin | grip | drag straight / working / turn | slip at the working force | side fin inside / outside of the turn / centre, there | tail | roll | reached |
|---|---|---|---|---|---|---|---|---|---|---|
| tail 0.85 (`low-tail-0.85`) | +0.026 | 102 on 108, 2.0 %, t/c 0.120 | 140 on 104, t/c 0.095 | 0.74 | 10.6 / 15.6 / 50.1 N | 4.53° | 35 / 69 / 51 N | 0.81 | 0.64 | yes |
| tail 0.70 (`low-tail-0.70`) | +0.038 | 100 on 106, 2.0 %, t/c 0.160 | 140 on 106, t/c 0.080 | 0.74 | 10.6 / 15.8 / 50.2 N | 4.74° | 35 / 67 / 53 N | 0.78 | 0.60 | no |
| tail 1.15 | +0.275 | 140 on 117, 3.8 %, t/c 0.116 | 140 on 119, t/c 0.091 | 0.91 | 11.9 / 15.6 / 51.4 N | 3.42° | 64 / 46 / 45 N | 1.08 | 1.08 | no |
| tail 1.30 | +0.307 | 140 on 104, 4.0 %, t/c 0.120 | 140 on 114, t/c 0.059 | 0.83 | 12.0 / 15.5 / 51.5 N | 3.36° | 69 / 44 / 42 N | 1.10 | 1.14 | no |
| roll 0.70 | +0.033 | 99 on 106, 2.0 %, t/c 0.120 | 140 on 104, t/c 0.090 | 0.74 | 10.6 / 15.7 / 50.1 N | 4.52° | 33 / 64 / 58 N | 0.82 | 0.61 | yes |
| roll 0.50 | +1.372 | 99 on 123, 3.7 %, t/c 0.155 | 140 on 120, t/c 0.087 | 0.64 | 8.6 / 16.7 / 57.5 N | 5.40° | 46 / 25 / 85 N | 0.68 | 0.50 | yes |
| roll 1.20 | +0.238 | 136 on 105, 2.1 %, t/c 0.112 | 140 on 104, t/c 0.076 | 0.96 | 12.6 / 16.1 / 40.6 N | 3.46° | 36 / 85 / 34 N | 1.07 | 1.20 | yes |
| roll 1.40 | +0.540 | 140 on 111, 3.9 %, t/c 0.131 | 140 on 106, t/c 0.102 | 0.87 | 13.6 / 17.0 / 47.6 N | 3.21° | 74 / 47 / 35 N | 1.15 | 1.34 | no |

- **Looser or quicker is one other set, the low kind.** Asked by the tail or by the roll, the answer is the same fin within a few millimetres (side 99 to 102 on 106 to 108 at 2.0 %, tip width 0.59 to 0.60 of the base, full edges): the tail 18 to 22 % looser and the roll 36 to 40 % quicker together, with goods 0.13 to 0.15 of a felt step better than the balanced set's. A request "at most" lands there because that set is the cheapest inside the band. Sets in between exist: see "asked apart" below (corrected 2026-12-18; this line said nothing lay between).
- **Past the low set it gets expensive or stops.** Tail 0.70 is not reached (0.78, by a thicker section). Roll 0.50 is reached for 1.2 felt steps: a side fin of 55 cm² with the centre at its full depth carrying 85 of the 155 N, grip on its floor, 57.5 N in the turn, the centre's tab at 1.55.
- **Calmer costs little.** Roll damping +20 % for 0.07 of a felt step: a side fin of 124 cm² at 2.1 % (the balanced one has 91 cm²), grip 0.96, 40.6 N in the turn against 12.6 N going straight; the tail is 7 % stiffer with it. +34 % for 0.37, the tail 15 % stiffer. The +20 % set's centre is on the tip-deflection bound read at the peak-event load (14.8 on 15 % of span).
- **A stiffer tail alone stops at +8 to +10 %** for 0.10 to 0.14; neither 1.15 nor 1.30 is reached.
- **The quiz's ranges follow this:** tail −20 to +10 %, roll −35 to +35 % (`fins/quiz.py` in the web app). The ranges of the one-blade audit (tail −40 to +50 %, roll −55 to +60 %) are gone.
- **Which side fin carries the working force differs between the kinds** (the model's reading, not simulated): the low sets make 64 to 69 of the 155 N on the side fin on the outside of the turn and 33 to 35 on the inside one; the tall cambered sets 44 to 47 and 64 to 74. Both readings of the outside fin agree for the low sets at their 4.5° (34.2 and 34.2 N per degree), and in the set simulations of low fins (above) that fin let go at 6 to 8°.

**Three flaws found on the way; each was fixed in the model or the recipe, none by a cap.**

1. **A band was met by making the two readings of the outside fin disagree.** The first run of tail 0.85 (`tail-0.85.json`) returned a tall set (137 on 105 at 3.1 %) whose response is 0.80 of the balanced set's on the "blade" reading and 1.04 on "sections" (33.6 against 43.9 N per degree); tail 0.70 the same, further (32.4 against 44.6). The band was held on the one reported number. Now a band is held on both readings of a setting that has two, "at most" by the more direct and "at least" by the less direct (`frontier_achievement(taste_range=)`), and what a result says was reached is judged the same way (`set_feel`).
2. **The recipe's starts do not end at the low kind.** With the band right, tail 0.85 still returned a tall set (`tail-0.85b.json`: 0.96, not reached, +0.509 with the band's 0.41) although the low set is inside that band at +0.03. All five starts ended tall, the "100 mm, 2.2 %" start too, which begins beside the low fin. The balanced runs miss the low kind at all three seeds; it had been found only where a tall set is more than a felt step outside a band (roll 0.70) or by one start's luck (PET-CF, the dual-tab refinement). Searching the starts at half the width (0.06, `width-0.06-*.json`, 61 min each) changes nothing: every start still ends at 140 mm. The depth slider runs from 40 to 300 mm, so a width of 0.12 is 31 mm of depth and 0.06 is 16 mm, on the 40 mm between the kinds; and the template's outline at 100 mm is not the low fin, so from there more depth pays at once.
3. **A template-shaped start held low ends at the hold.** `RiderSpec.start_depth_max_mm` holds a start's side fin under a depth while it is searched (graded like the corridor's upper end; a design is scored, refined and returned without it). The two 100 mm starts held under 117.5 mm ended at 115 to 118 mm with 4.0 to 4.5 % of camber, at +1.13 to +1.98 (`held-*.json`): worse than the tall starts and nowhere near the low fin. The low fin's proportions, from the five sets of it on file: depth 99 to 103 mm, base 106 to 116, sweep 12 to 25°, tip width 0.59 to 0.60 of the base, leading-edge fullness 0.8 to 1.0, trailing-edge shape +0.57 to +0.98, t/c 0.11 to 0.13, camber 2.0 % (its floor). The template has tip width 0.4, fullness 0.65, trailing-edge shape −0.3, 33° and 9 %.

**The low kind's own start** (`optimize.held_low_starts`): 100 mm deep, tip width 0.55, full edges (0.9 and +0.6), swept 20°, 12 % thick, 2.2 % of camber, on the template's centre, held under 117.5 mm while it is searched. It ends at 111 mm and 2.1 %, the best of six starts by 0.4, and its free refinement is the low set (`low-tail-0.85.json`, the first row of the table). `design_set_with_tastes` adds it where a multiple is below 1.

**Through the whole chain.** The test rider's quiz file with the roll 30 % quicker, through the quiz's job, the worker (both passes) and the web app's print files: the balanced set of `kind/r01.json` to the digit, then the low set (side 101 on 106 at 2.1 %, t/c 0.123; centre 140 on 107; +0.025; roll 0.65, reached; tail 0.82; grip 0.74; 10.6 / 15.6 / 49.9 N; tabs 3.6 / 2.8 in the rider's own turn). 2 121 s for both passes with 16 processes. The worker's record of what was reached is the margins' own. Side fins whole and split, centre whole and as halves: nine closed meshes.

**Open.**

- **A second rider** (2026-12-18, the one the quiz opens with: 75 kg, 40° at 6.5 m/s; `design-jobs/feel2/`, on the library with the flex gates on the anchored beam). Balanced −0.306: side 140 on 123 at 2.0 %, grip 1.16, 46.1 N at the turn's force, roll damping 1.91 N m s. Loose and quick: reached (roll 0.70, tail 0.87) with a side fin of 128 on 123 at 4.4 %, 0.16 of a felt step worse and 15 N more at the turn's force: not the test rider's low set and not for nothing. Calmer and calmest: not reached, 1.09 and 1.10 on one and the same set, 0.18 worse and 12 N more at the turn's force: both fins are at 140 mm on the longest base already. So the positions are a light rider's; for this one "calmer" returns a set that is worse by more than its feel moved. Open: such a set should not replace the balanced one (a feel that moved under 15 % is not felt).
- **Not audited still:** faster riders, and a rider whose balanced set is already the low kind (dual tabs), who has nothing below it on file.
- **One control, decided 2026-12-18** (Tobias left it to me). The quiz asks the feel as one choice of four positions, each a request on the roll damping of the set as placed: loose and quick (at most 0.70 of the balanced set's), balanced, calmer (at least 1.20), calmest (at least 1.30). The tail is not asked: toward loose it comes with the roll, and alone it reaches +8 to +10 %, a third of a felt step of a feel setting. **The fourth position was run** (`roll-1.30.json`, `calm.png`, drawn with `feel_draw.py`): reached, side 139 on 106 at 2.4 %, 129 cm², roll 1.30, tail 1.13, +0.325 (0.15 over the balanced set), 13.1 / 16.4 / 39.8 N. It is the family of the 1.20 set; the 1.40 run of 12-17 (3.9 % of camber, +0.540) had ended in a worse one, so its price was not the price of that much damping.
- **Asked apart, neither moves alone** (2026-12-18, Tobias: "are those two coupled this directly?"; `apart-tail-0.85.json`, `apart-roll-0.75.json`). Every run before had asked one and left the other free. A looser tail (at most 0.85) with the roll held (at least 1.03): not reached, the tail stays at 1.00 on a tall set; the loosest start that kept the roll is at 0.93. A quicker roll (at most 0.75) with the tail held (at least 1.03): the search keeps the roll and gives up the tail, 0.91, on a side fin of 110 on 111 at 2.5 % with goods of +0.128. So the tail has no reach without the roll, and a quicker roll takes the tail with it (9 % for 25 %, 18 % for 35 %). That second set sits between the balanced one (+0.172) and the low one (+0.026): the loose side is a slope, not a step, and the in-between fins that scored a felt step worse on 12-17 were template-shaped starts held by depth, not this.
- **The calm sets are a third shape of side fin and have not been simulated.** Tall and full: the low fin's wide tip and upright leading edge at 136 to 139 mm, a third more area than the balanced fin, with 79 to 85 of the 155 N at the working force on the side fin on the outside of the turn. Their grip (0.96 and 1.03 on the set's scale) and their 10 N less at the turn's force rest on that fin holding. The low kind and the tall raked kind have been through set simulations; this one has not.
- **Every low set sits on the widest tip the sliders allow** (0.60). That bound is shaping the fin; it is one for the gates review, with the tip-deflection bound still read at the peak-event load.
- **A balanced job sees the low kind only by luck**, since its starts do not end there. By the decision of 12-17 the balanced answer is the tall kind, so no outcome depends on it; the second kind kept beside a result (`alternative`) is there for PET-CF and absent for the test rider for that reason alone.

## The calmer set and the balanced set on one mesh (rounds 15 and 16, 2026-12-18)

Asked before the lock: the score has the calm sets 10 N under the balanced one at the turn's force, on a side fin of a shape no simulation had seen (tall and full: 136 on 105 at 2.1 %, 124 cm²). `set-sim/plan-round15.json` ("calm-1", the set of `design-jobs/feel/roll-1.20.json`) and `plan-round16.json` ("bal-2", today's balanced set, `design-jobs/kind/r01.json`: side 140 on 120 at 5.0 %, t/c 0.160). The recipe, level, speed and kit of rounds 12 to 14; 1 581 427 and 1 182 408 cells, no face flagged. Round 16 needed one bound of the image's August fingen set to today's (a section over t/c 0.15 was refused); nothing else differs between the two runs. Rows at the iteration cap: calm-1 from 6°, bal-2 all six; the set's means over the last three windows agree within 1 % on every row.

| leeway | calm-1: side force, drag N | centre / inside / outside fin | bal-2: side force, drag N | centre / inside / outside fin |
|---|---|---|---|---|
| 3° | 131, 14.7 | 31 / 27 / 72 | 125, 15.4 | 37 / 73 / 15 |
| 4° | 175, 17.3 | 41 / 45 / 89 | 162, 18.9 | 49 / 88 / 25 |
| 6° | 257, 32.6 | 61 / 81 / 115 | 234, 29.2 | 75 / 118 / 41 |
| 8° | 324, 49.7 | 84 / 119 / 120 | 291, 44.8 | 103 / 148 / 40 |
| 10° | 388, 68.2 | 105 / 158 / 124 | 307, 65.3 | 127 / 138 / 43 |
| 12° | 435, 87.5 | 114 / 198 / 122 | 347, 86.0 | 140 / 152 / 54 |

| at equal side force | the calmer set | the balanced set |
|---|---|---|
| 155 N | 16.1 N at 3.6° | 18.2 N at 3.8° |
| 250 N | 31.3 N at 5.8° | 33.6 N at 6.6° |
| 291 N | 41.3 N at 7.0° | 44.8 N at 8.0° (its last row before its loaded fin lets go) |
| 412 N, the turn's force | about 78 N at 11° | not made by 12° (347 N) |

- **The two sets let go where the model says they do.** The balanced set's loaded side fin lets go between 8° and 10° in the recipe, at about 300 N of set force; the model has its knee at 0.74 of the turn's force, 305 N. The calm set's loaded fin is still rising at 12° and 435 N; the model has its knee at 0.96, 395 N. Grip is the one thing both agree on.
- **Up to the balanced set's knee the calm set drags 2 to 3.5 N less at equal force** and slips 0.2 to 1.0° less. Past it the two are not a pair to compare: the balanced set's rows at 10° and 12° are past a break.
- **The calm set's outside fin goes from 6°** (0.95 of its line at 6°, 0.78 at 8°, 0.56 at 12°), as an upright low-camber fin does on this recipe; the balanced set's carries little from the start (15 N at 3°) and stops at 41 N. From there the simulation's drag runs away from the model's on both: 31 against 22 N at 250 N for the calm set, about 78 against the score's 41 N at the turn's force.
- **What it means for the quiz.** "Calmer" is also "holds more": that is supported. The 10 N the score gives the calm set at the turn's force is not a number the simulation has; the quiz does not quote it. The balanced set is the one the rider's grip setting asks for (hold is paid up to its aim and no further, 2026-12-02): it starts to let go at three quarters of the hardest turn's force by choice, not by a defect of the search.

## Which starts a job refines (2026-12-19 to 12-21)

The gates review left one thing about the recipe: for the 90 kg rider it returned +5.10
to +5.20 where a set of +4.39 is on file and inside every gate. Three tries, each
forecast and scored in `forecast.txt`:

1. **Thick starts** (`design-jobs/flexed/r04-thick`): not the cure (+5.202). The first
   reading of the gates review (thin starts end in a thin-section basin) was wrong.
2. **The largest side fin as a sixth start** (140 mm, the longest base the board takes,
   the widest tip, the lesser camber): for a rider on both size limits it is the one start
   that ends inside its gates, and its refinement reaches +4.367. Added to the five and
   run for four more riders it looked harmful for two of them, but those were read
   against files searched before the capacity gate came off, which is not a reading of
   the start: any change of scoring or gates sends every start down another path.
3. **With and without the start on one library** (`design-jobs/onelib/`, run 27): the
   five shared starts end the same to the printed digit on two machines and two worker
   counts. The start gains the 90 kg rider 0.84 and costs the 75 kg rider 0.24: it is
   the best of six by 0.013 as found and its refinement does not move, while the
   template start it displaced gains 0.25 when refined.

What that shows is about the refinement, not the start. Which start a job refines was
decided by the starts' scores as found, 0.004 to 0.013 apart at the top, while a
refinement moved its start by nothing (three times), 0.01, 0.06, 0.25, 0.39 and 0.95 of
a felt step. **The recipe since 2026-12-21: six starts (`optimize.LARGEST_START` last),
the two best refined (`REFINE_STARTS`), the better end is the design.** Run 28
(`design-jobs/tworefined/`, drawn in `riders.png` and `test-rider.png`):

| rider | five starts, one refined | six starts, one refined | six starts, two refined | minutes (8 workers) |
|---|---|---|---|---|
| 60 kg, 7.5 m/s, 48° (test rider) | +0.112 | +0.112 | **+0.083** | 29 → 44 |
| 75 kg, 6.5 m/s, 40° (the quiz's default) | −0.220 | −0.214 | **−0.220** | 27 → 36 |
| 75 kg, 7.5 m/s, 48° | +1.215 | +1.453 | **+1.215** | 32 → 41 |
| 90 kg, 7.5 m/s, 50° | +5.202 | +4.367 | **+4.367** | 30 → 44 |
| 110 kg, 7.0 m/s, 45° | +4.046 (not run) | +4.046 | **+4.046** | 29 → 38 |

The 110 kg rider's first column was not run: the sixth start is not the one refined
there, so the job is the same. A job costs a third more (eight searches for six, and
what is run again). A feel's second search refines two as well.

**What stays: the search's scatter.** Two sets a job could have returned lie up to a
tenth of a felt step apart and can look different:

- the quiz's default rider: −0.220 here (side 110 cm², upright, 3.4 % of camber, grip
  0.77, 9.6 / 17.0 / 57.5 N); the set of 12-18 read on today's library is −0.306 and
  inside every gate (150 cm², swept 37°, 2.0 %, grip 1.16, 11.9 / 19.6 / 46.1 N). One
  start of five found it then, none of six now.
- the 110 kg rider: +4.046 here with a side fin swept 50° (167 cm², its tip 70 mm behind
  the rear end of its base); the upright set of 12-19 is +3.997. Both read 130 N at the
  turn's force; the swept one is charged the worse of its two readings (119.6 and
  130.1 N).

The refinement does not cross from one of these to the other, and nothing in the model
says the pairs differ by something a rider would notice. A result is the set the search
found, within about a tenth of a felt step of the best it could have found.

## Per setup: what is still missing

| setup | on the set today | still missing |
|---|---|---|
| thruster | searched with the sweep term under both readings of the outside fin and on the worse of the two (2026-12-03), every winner drawn and cross-read; **one set put forward to print: low-98** (98 deep, leading edge swept 23–34° over its outer half, 2.0 % of camber: 41.7 / 41.5 N on the two readings and 27.5 N at 250 N in the set simulation, the least of seven sets on that mesh, against gen 2's 44.9 N there); with the tab gate at 1.0 the same set costs 0.1 N more; the low fins with an upright leading edge lose their outside fin early in the simulation (33–38 N at 250 N) | the rider's own hardest turns (the three stand-ins were one turn); a let-go rule for the outside fin that knows the leading edge's sweep, and a measured wing to say whether an upright fin lets go as early as the recipe has it; the gates decision (D13), now with the range's numbers and waiting for the tab break test; the two feel settings for riders other than the test rider; the chain's own set as a set simulation (round 12); what the rider's tail lever asks for in rake, and its price; the snap case (Phase 2) is not in the score. **Done 2026-12-05: a set made by the whole chain from a quiz file** (`design-jobs/pipeline/`), the recipe across the quiz's range; **done 2026-12-17: the two feel settings on the set**, audited for the test rider and run through the chain (section above) |
| twin | searched with the sweep term on "sections" and on the worse of the two readings (2026-12-03); one seed of eight on the worse reading found a large fin of 2.4 % camber (15 724 mm², 149 deep) that reads 39.6 N on both, the other seven are tall and thick at 51–53 N | the batch searched again from that fin; its outline (leading edge ahead of the base) and its tab (0.46 with the gate off); whether the fins under 2 % of camber are as good as the drawn line has them (3–4 N); a set simulation |
| quad | front and rear blades searched in turn (`FinSetParams.rear`) on both readings and on the worse of the two (2026-12-03, two rounds, again on the fixed tool); a low front fin of 8° sweep with a tall narrow rear reads 43.8 / 44.6 N | whether a low front fin with a nearly upright leading edge keeps its outside fin (the thruster's simulation says not); both fins searched at once (`optimize_joint` takes a quad); a set simulation (the kit does not place a rear fin of its own yet); rear toe is the board's |
| 2 + 1 | read with a template centre | the roles put right (the centre is the main fin) and a tab system per fin; then as a thruster |
| single | searched with the sweep term: one fin on every seed, 26 N at the turn's force; on the box tab of a centre box since 2026-12-04, and with the tab gate on at 1.0 the base grows to 185–189 mm for 0.3–0.5 N going straight | the box's pin-track heights measured on a fin that fits (the tab's thickness and length are sourced); a 3-D polar of the searched fin (the stand-in single read 20–38 % over the lattice in drag from 6°); its hold anchor on commercial singles |
