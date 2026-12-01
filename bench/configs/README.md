# The other setups, and scoring the set (2026-11-30)

Question. Generation 3 designs one blade and holds it against an assumed share of the turn's force (`sizing.CONFIG_DOMINANT_SHARE`: 0.6 of the fins' force for a thruster's side fin, 0.75 for a twin's, 0.45 for a quad's front fin, 0.65 for the side fin of a 2 + 1, 1 for a single). The quiz offers all five setups. What does each lack before it can be offered, and is the one-blade reading the right base for them?

Answer in short. It is not. Read as mounted, a set's shares are not the assumed ones, the fin on the outside of the turn is most of the set's drag and is not in the one-blade score, and a centre fin reaches its mark before the side fins do. Decided the same day (Tobias, `docs/GEN3-PLAN.md` D14): the set is scored (`fingen.sethydro`, `RiderSpec.hydro_model = "lattice-set"`), every fin taken as in the water. It is opt-in; the one-blade models and everything shipped are unchanged. Four rounds of searches on the set followed, each of the first three exposing something the score did not ask; they are recorded below because the corrections are the content. A set simulation of the searched thruster beside the one-blade one (`set-sim/`, 2026-12-01) then confirmed the lattice set fin by fin and cut the search's main claim down: the gain holds at the working leeway and not in a hard turn, because the outside fin lets go earlier than the section table has it. A single-fin run to find where is under way (`outside-fin/`).

Files: `set_reading.py` (sets at one rider's turn; `set-reading.json`), the six set files `*.json`, `thruster_set_check.py` and `set_check.py` (the lattice set beside a set simulation), `symmetric_limit.py`, `hold_anchor_set.py`, `winners.py` (the fins of `fins/` on the set measure), `draw.py` (`outlines.png`), `forecast.txt` (forecasts written before each round, and how they came out), `set-sim/plan.json`.

## The check: the lattice set beside the thruster simulation on file

The shipped gen-2 side fins with the ridden gen-1 centre at the default placement (toe 3.5°, cant 8°), 8.5 m/s, on a flat wall (`../mount/`, 2026-11-13, mesh level 2: a coarse mesh, good for the split between fins and not for absolute drag). The lattice with a perfect mirror. Forces in newtons per fin; "left" is the fin on the outside of the turn.

| leeway ° | fin | side force N: lattice / simulation | drag N: lattice / simulation |
|---|---|---|---|
| 0 | right | +0.3 / +3.0 | 12.2 / 13.3 |
| 0 | left | -0.3 / -2.8 | 12.2 / 13.3 |
| 0 | center | +0.0 / +4.4 | 3.1 / 4.2 |
| 0 | **set** | +0.0 / +4.5 | 27.5 / 30.8; the outside fin's part 0.44 / 0.43 |
| 5 | right | +116.0 / +110.0 | 9.0 / 9.7 |
| 5 | left | +95.3 / +99.1 | 30.5 / 32.6 |
| 5 | center | +53.1 / +48.2 | 5.0 / 6.9 |
| 5 | **set** | +264.4 / +257.3 | 44.5 / 49.1; the outside fin's part 0.69 / 0.66 |
| 10 | right | +234.9 / +214.3 | 18.0 / 19.1 |
| 10 | left | +106.1 / +99.0 | 62.0 / 48.7 |
| 10 | center | +116.6 / +105.4 | 11.2 / 19.5 |
| 10 | **set** | +457.5 / +418.7 | 91.2 / 87.3; the outside fin's part 0.68 / 0.56 |

- At 5° of leeway the lattice has the set's side force within 3 % and its drag 9 % low; both side fins are within 7 % in force and drag, the centre 10 % high in force and 28 % low in drag.
- At 10° the set's side force is 9 % high and its drag 4 % high, with the outside fin's drag 27 % high and the centre's 43 % low. The centre's thin sections are past their kink there.
- **In the simulation itself the fin on the outside of the turn is two thirds of the set's drag at 5° (32.6 of 49.1 N) and more than half at 10°.** It sits at minus (leeway + toe), its flat face on the suction side, and from about 5.5° of leeway it is stalled on that face. It still pushes the way the turn needs: 99 N of the set's 257 N at 5°.

## How the set is read

- **Knee.** The first leeway at which a fin loaded on its working side has its most loaded strip at the knee criterion's mark (`bladehydro.KNEE_FRACTION` of its section's limit): the rule of the one-blade model, fin by fin, each in the others' wash.
- **Hold.** The side force the set holds there over what the turn asks of the fins together (`sizing.turn_force_n`), every fin counted up to its own mark and no further. The outside fin is driven the other way round; its mark is the same share of what its section carries attached that way (`SectionPolar.cl_limit_lower`), read on the line it leaves going straight. A stalled outside fin's push (a quarter to a third of the set by the lattice and the simulation above) is force past a break and is left out, as every force past a break is.
- **Drag.** The set's, with the outside fin's in full: going straight, at the working force (the scoring's working force of a side blade over the share it was calibrated at, the same for every setup), and at the turn's force, or at the knee where the set cannot make it, priced at the drag-to-force ratio it has there.
- **Floor and aim for hold**, D11's anchor read on this measure (`hold_anchor_set.py`; riders by weight and level, level setting lean and speed):

| set | side fin mm² | 60 kg pro | 65 kg intermediate | 65 kg pro | 75 kg intermediate | 75 kg pro | 80 kg intermediate | 80 kg pro | 90 kg pro | first fin |
|---|---|---|---|---|---|---|---|---|---|---|
| commercial medium thruster (tunnel fin [BW04], own symmetric centre) | 9566 | 0.90 | 0.77 | 0.84 | 0.67 | 0.73 | 0.63 | 0.68 | 0.61 | center (13.0°; side 15.5°); center (13.7°; side 15.9°) |
| gen-2 sides as shipped, gen-1 centre | 9734 | 0.64 | 0.57 | 0.59 | 0.50 | 0.52 | 0.47 | 0.49 | 0.43 | center (9.8°; side 10.5°); center (9.8°; side 10.7°) |
| gen-1 sides as ridden, gen-1 centre | 6611 | 0.51 | 0.45 | 0.47 | 0.40 | 0.41 | 0.37 | 0.39 | 0.35 | center (9.0°; side 10.5°); center (9.0°; side 10.6°) |

  The gen-2 set that holds reads 0.64 for its rider, the gen-1 set that slid 0.51, a commercial medium set 0.63–0.84 over its size-chart band: the order and nearly the spacing of the one-blade measure (0.70, 0.57, 0.65–0.85). `HOLD_FLOOR_SET = 0.64`, `HOLD_ASPIRATION_SET = 0.74`; to be confirmed.

## Six sets at one turn

60 kg, 7.5 m/s, 48° of lean: the turn asks 412 N of the fins together; the working force is 155 N for the set. Default placement. The gen-3 side fin is the one-blade search's fin for this turn (8 700 mm², 5 % camber); the centre is the ridden gen-1 centre (t/c 0.046); the single is the stand-in 240 mm longboard fin. `set-reading.json` has every number.

| set | knee: leeway °, first fin | held there N | hold | the solve there N | loaded fin's share at the working force | drag going straight N | at the working force N | at the turn's force N | of it the outside fins' |
|---|---|---|---|---|---|---|---|---|---|
| thruster, gen-3 sides, gen-1 centre | 9.9, centre | 257 | 0.62 | 347 | 0.55 | 10.2 | 23.8 | 66.8 | 0.59 |
| thruster, gen-2 sides, gen-1 centre | 9.8, centre | 264 | 0.64 | 327 | 0.43 | 22.3 | 30.1 | 85.1 | 0.68 |
| twin, two gen-3 sides | 11.7, loaded side | 198 | 0.48 | 297 | 0.66 | 7.7 | 25.6 | 75.2 | 0.68 |
| quad, four gen-3 sides | 11.1, loaded front | 337 | 0.82 | 498 | 0.51 front, 0.44 rear | 16.5 | 26.2 | 73.6 | 0.61 |
| 2 + 1, longboard centre, gen-3 sides | 7.6, centre | 419 | 1.02 | 496 | 0.55 centre | 16.7 | 21.5 | 49.1 | 0.47 |
| single, longboard fin | 7.0 | 311 | 0.76 | 311 | 1 | 9.0 | 11.8 | 27.7 | none |

- **The drag of a turn is mostly the outside fin's, and the one-blade score does not count it.** "Drag at the working force" there is the loaded blade's alone (about 6 N for the gen-3 side). The set pays 23.8 N, 14.6 N of it on the outside side fin; at the turn's force 67 N, three fifths of it outside. A single has no outside fin and costs less than half.
- **The shares are results and move with leeway.** A thruster's loaded side fin carries 0.43–0.55 of the set at the working force against the assumed 0.6, a twin's 0.66 against 0.75; in a 2 + 1 the centre carries 0.55, where the library sizes the small side fin as the main one.
- **In a set with a centre fin the centre reaches its mark first**: the thin ridden centre at 9.8–9.9° of leeway, the loaded side fin at 10.6° (gen 2) and 11.6° (gen 3).
- **A strongly cambered side fin is not trimmed by the default toe.** Going straight each gen-3 side fin pulls 26.5 N outward at 3.5° of toe (the gen-2 flat-inside fin: 0.3 N); a quad's rear pair at 2° of toe 40.6 N each. Toe and cant belong to the board's boxes, so the search can only choose a camber that suits them.

## Thin symmetric sections: the criterion's mark is the kink

The knee criterion takes 0.606 of the most lift a section carries attached. Table v1 ends the attached range of a thin symmetric section where a bubble opens at its nose (t/c 0.046–0.05: 4.6–5.3°, lift 0.47–0.55), and 0.606 of that put the knee of thin symmetric blades 3.5–5° before the 5 % point of their 3-D polars (`docs/GEN3-PLAN.md` 2b.1, open since 2026-11-22). The measurement ([MG51], NACA TN 2502, read in full for this): the 6 % NACA 64A006 leaves its line at 4.5–5° with a lift of 0.50 and goes on to a flat top of 0.83 at 9° (wall-corrected; the 4.2 % double wedge 0.81). The table's kink is the measured one; a thin section's top is not its kink. `bladehydro.THIN_SECTION_LIMIT = 0.83` counts a section's limit as no less than that top, so the mark on a thin symmetric section is 0.606 × 0.83 = 0.50, the kink itself.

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
- Flat-inside sections (limits from 0.99) and cambered ones from 3 % of camber (from 0.92) are above the limit; a thin section with 1–2 % of camber (t/c under 0.065) is read like a symmetric one.
- It rests on one tunnel report at a Reynolds number of 5.8 million, fifteen to thirty times a fin's, and on our own wall-function polars.

## What the searches make

Ten one-blade searches (five setups, two seeds, 6 000 evaluations, the test rider's gates: bending 1.5, washout 1.5 %, no tab gate) and four rounds of searches on the set for the thruster and the twin, all for 60 kg, 7.5 m/s, 48°. The better seed of each is in `fins/`; every one read on the final set measure (`winners.py`):

| set | designed fin | hold | first to its mark, leeway ° | drag going straight N | at the working force N | at the turn's force N (leeway °) | of it the outside fins' | score |
|---|---|---|---|---|---|---|---|---|
| thruster, gen-2 sides as shipped, ridden centre | 9,734 mm², 140 deep, t/c 0.092 | 0.64 | center, 9.8 | 22.3 | 30.1 | 85.1 (9.8) | 0.68 | +6.73 |
| thruster, one-blade side, ridden centre | 8,700 mm², 140 deep, 5.0 % camber, t/c 0.071 | 0.62 | center, 9.9 | 10.2 | 24.0 | 66.8 (9.9) | 0.59 | +5.58 (not feasible) |
| thruster, searched on the set, ridden centre | 8,276 mm², 139 deep, 2.2 % camber, t/c 0.120 | 0.75 | center, 10.7 | 9.5 | 13.5 | 39.0 (10.7) | 0.46 | -0.39 |
| thruster, searched on the set, its own centre | 8,276 mm², 139 deep, 2.2 % camber, t/c 0.120 | 0.76 | center, 10.7 | 9.4 | 13.2 | 37.7 (10.7) | 0.47 | -0.44 |
| twin, one-blade | 10,957 mm², 150 deep, 4.0 % camber, t/c 0.076 | 0.66 | right, 12.5 | 8.6 | 16.4 | 84.7 (12.5) | 0.70 | +6.19 |
| twin, searched on the set (sweep 17°) | 10,100 mm², 136 deep, 2.3 % camber, t/c 0.116 | 0.81 | right, 14.5 | 8.1 | 12.6 | 42.2 (13.0) | 0.58 | -0.63 |
| twin, searched on the set (sweep 50°) | 9,754 mm², 132 deep, 2.5 % camber, t/c 0.128 | 0.81 | right, 17.8 | 7.7 | 12.6 | 43.7 (15.6) | 0.55 | -0.68 |
| quad, one blade front and rear | 7,664 mm², 135 deep, 4.6 % camber, t/c 0.071 | 0.71 | front right, 10.5 | 13.9 | 23.7 | 75.8 (10.2) | 0.62 | +4.79 |
| 2 + 1, one-blade sides, template centre | 9,263 mm², 140 deep, 4.8 % camber, t/c 0.070 | 0.68 | center, 10.5 | 10.7 | 23.8 | 68.8 (10.5) | 0.59 | +3.51 |
| single, one-blade | 16,484 mm², 180 deep, t/c 0.104 | 0.75 | center, 11.0 | 5.9 | 11.0 | 35.4 (11.0) | 0.00 | -0.55 |

![outlines of the one-blade and the set-scored fins](outlines.png)

- **The one-blade fins are not feasible or far from the aims on the set**: the thruster's side holds 0.62 with the ridden centre (floor 0.64) and costs 67 N at the turn's force.
- **The search on the set makes a different side fin: 2.2–2.7 % of camber on a section of t/c 0.11–0.12, upright (sweep 14–21°).** That camber roughly cancels the toe going straight, and the thicker section stays attached the other way round to about −10°, so the fin on the outside of the turn keeps working. The set's drag at the working force falls from 24 to 13 N and at the turn's force from 67 to 38 N, with hold 0.76 against 0.62. The trade sells foils of this kind as 70/30 and 80/20.
- **The centre it searches for that set** is 6 300–7 300 mm² and 111–123 mm deep; its thickness is not determined (0.060 and 0.118 on two seeds at one hold). Side and centre reach their marks within a degree of each other.
- **A twin comes out as two such fins of about 10 000 mm²**, 132–136 mm deep. Two seeds 0.05 apart in score have 17° and 50° of sweep: sweep is a flat direction, 50° is outside what the lattice and the criterion were checked on (5–40°), and the upright one is the one to quote.
- **Seeds.** The thruster's two seeds are 0.04 apart, the twin's 0.05.
- Quad, 2 + 1 and single have not been searched on the set (below).

### The four rounds, and what each exposed

`forecast.txt` has the forecasts written before each round and their scoring; the raw results of every round are kept on the laptop.

1. **Hold followed the outside fin past its stall.** The first measure extended every fin's line to the loaded fin's mark. The search found the thick, lightly cambered section at once and was credited a hold of 0.95; in the model's own solves that set reaches 0.78, the outside fin stalls between 9° and 10° of leeway and the set's force drops. Fixed: a fin is credited only up to its own mark, on either side.
2. **Nothing asked at what leeway, or at what drag, the held force comes.** Both twins ran to the shallowest fin allowed (95 mm): a keel that holds 0.84 by making the turn's force at 21–24° of leeway for 69–85 N. Fixed in part: the drag at the turn's force is a fourth good on the set (plan item 1.3). The leeway itself is still not asked about.
3. **Sections outside the section table.** Two winners had t/c 0.18 and 0.22 where the table ends at 0.16 for cambered sections; past the edge thickness is free in the model. Gated under the set model. The one-blade searches had the same strays (a quad seed at t/c 0.22).
4. Stable: the numbers above.

Also found on the way: where the outside fin crosses the lower end of its section's range the section table has a step in lift and drag, and the lattice's strip iteration did not close there; the set's drag jittered by 5 % from one leeway to the next. `lattice.solve_viscous` now finishes such solves with Newton steps on the exact Jacobian (about 1.5 % left); a solve the iteration closed is untouched.

## The set simulation: the searched thruster beside the one-blade one (2026-12-01)

`set-sim/plan.json`, `set-sim/results.json`; finGenerator-cfd `scripts/mount_sensitivity.py`. Two thruster sets on one recipe: the set searched on the set (side 8 276 mm², 2.2 % camber, t/c 0.120, its own centre) and the one-blade side (8 700 mm², 5.0 % camber, t/c 0.071) with the ridden centre. 7.5 m/s, default placement, mesh level 5 (1 354 298 cells for the searched set), steady, wall functions, no board. The searched set ran on the laptop, the one-blade set on the EPYC. Forecast and scoring in `forecast.txt`. Lattice on a perfect mirror (`set_check.py`); "left" is the fin on the outside of the turn.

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
| 8 | right | +106.2 / +101.1 | 7.3 / 6.8 |
| 8 | left | +138.8 / +83.1 | 11.3 / 22.5 |
| 8 | center | +66.7 / +68.9 | 5.6 / 7.4 |
| 8 | **set** | +311.7 / +253.1 | 24.1 / 36.7; the outside fin's part 0.47 / 0.61 |
| 11 | right | +154.6 / +135.6 | 11.7 / 11.7 |
| 11 | left | +183.8 / +85.8 | 23.2 / 31.4 |
| 11 | center | +90.4 / +86.8 | 8.4 / 14.0 |
| 11 | **set** | +428.8 / +308.2 | 43.4 / 57.1; the outside fin's part 0.54 / 0.55 |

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
- **Why: its outside fin lets go between 4° and 8° of leeway, before its section's 2-D end.** It carries 72, 83 and 86 N at 4°, 8° and 11° where the lattice, following the section table to its end, has 81, 139 and 184 N; its drag is 8.0, 22.5 and 31.4 N against 5.8, 11.3 and 23.2 N. The hold measure already stops crediting that fin at its mark (4.4° of leeway in this set), and the simulation sides with that. The drag at the turn's force does not: the 38 N the search scored for this set is too low. Neither set makes the turn's 412 N by 11°; at the ratio each has there the turn costs about 76 and 80 N.
- **With its outside fin gone the searched set is the looser one**: 253 against 292 N at 8°, 308 against 369 N at 11°.
- **Going straight the one-blade set reads 15.8 N against the lattice's 9.9 N.** Its side fins are thin (t/c 0.071) and this mesh has two cells on their nose radius: the reading the record has as mesh-limited for thin noses (`docs/CFD-BENCH.md`), not a verdict on the lattice there.
- The centre fins' drag is 13–77 % above the lattice from 4° on (the ridden centre past its kink at 8° and 11°: 9.9 and 18.8 N against 6.2 and 10.6 N).

What follows for the score: hold, the drag going straight and the drag at the working force are read as the simulation has them. The drag at the turn's force is not usable for a set whose outside fin is still attached at its mark, until the lattice knows where such a fin lets go: `outside-fin/plan-L6.json`, the searched side fin alone at −3.5° to −14.5° in one-degree steps (asked for by Tobias, 2026-12-01).

## What this rests on, and what it is not

- **Every gain of the set-scored fins comes from the outside fin staying attached.** The set simulation above shows it attached at the working leeway and gone by 8°: the set-scored fins are a proposal for the working range, and their numbers at the turn's force are not to be quoted.
- The lattice's number for a stalled outside fin is its weak part (6 % low to 27 % high in drag against the one simulation on file).
- Every fin is fully under water, as on the flat wall of the set simulations (decided: assumed so).
- The gates are still the blade's own, against its assumed share (plan 3.4).
- The slider ranges of the search exceed what was checked in two more places: sweep past 40° and aspect ratios near 1, where the knee criterion puts a keel's mark at 19–23° of own incidence.

## Per setup: what is still missing

| setup | on the set today | still missing |
|---|---|---|
| thruster | side and centre searched in turn; the centre scored by what it does for the set | the set simulation; side and centre searched together rather than in turn; the snap case (Phase 2) is not in the score |
| twin | one blade, fully described | the set simulation's verdict on the outside fin; an answer on leeway (round 2) |
| quad | read as four of one blade | a second side blade in `FinSetParams` so the rear fin is searched; rear toe is the board's |
| 2 + 1 | read with a template centre | the roles put right (the centre is the main fin); then as a thruster |
| single | the set of one; the thin-section limit applies | its structural case in a US box (the one-blade winner stands 180 mm deep on a 105 mm base with a tab safety factor of 0.44, gate off) |
