# The knee in one-degree steps (mesh level 5, 2026-11-20)

Question: the stored 3-D polars bracket each blade's knee within 4°. Where is it within the bracket, and does the strip criterion (`bladehydro.knee`) rank blades the way the simulation does?

Four blades on mesh level 5 (wall functions), a symmetry plane at the base, in one-degree steps around the expected knee: the [BW04] tunnel fin replica at 7 m/s, the shipped gen-2 side, the best side of the table-v1 model (4.2 % camber, t/c 0.089) and the gen-1 centre at 8.5 m/s. Plans `plan-knee-*.json`, results `results-*.json` (run on the EPYC, `~/bench-results/gen3ladder`). The rows are in `../survey.md`.

## Lift against its own line

| blade | last row on its line (deviation) | next row | 5 % below at | strip criterion, same mirror | C_L at the last row on the line: simulation / criterion |
|---|---|---|---|---|---|
| tunnel fin [BW04] | 12° (−1.9 %) | 13°: −8.2 % | 12.5° | 11.4° | 0.886 / 0.86 |
| gen-2 side, flat inside | 8° (−2.1 %) | 9°: −7.3 % | 8.6° | 7.0° | 0.721 / 0.67 |
| best table-v1 side, 4.2 % camber | 8° (−1.7 %) | 9°: −7.0 % | 8.6° | 7.5° | 0.780 / 0.74 |
| gen-1 centre, symmetric, t/c 0.046 | 8° (−1.5 %) | 9°: −4.1 %, 10°: −5.1 %, 12°: −7.6 % | 9.9° | 7.3° | 0.447 / 0.41 |

## Reading

- **The three side blades break sharply, inside one degree**: within 2 % of the line at one angle, 7–8 % below it at the next, and every row past it runs to the iteration cap. The centre does not: its thin symmetric section lets go gradually (1.5 % at 8°, 5 % at 10°, 8 % at 12°) and its lift keeps climbing at about 80 % of the slope.
- **The criterion ranks the side blades as the simulation does.** The tunnel fin's knee is 4.0° later than either slender side in the simulation (12.5° against 8.6°); the criterion says 4.4° and 3.9°. It puts the flat-inside side 0.5° earlier than the cambered one where the simulation has them level.
- **Its level is early by 1.1–1.6°, evenly** (5 % point; 0.5–1.0° against the last row on the line), and the lift it reads at the knee is 3–7 % below the simulation's last row on the line. That is the fit: `KNEE_FRACTION` puts the tunnel fin at 12.0° on the board mirror, which is 11.4° on the perfect mirror of a tunnel wall and of these runs. A share of 0.745–0.785 instead of 0.715 would put the three on their last attached row, 0.77–0.82 on their 5 % point. The share is left where the tunnel put it: hold is anchored on what the gen-2 side reads with it (D11), so a common shift moves the floor with the blades; and level 5 is itself early (13 % below the line at 14° where the tunnel is 6 % below).
- **The centre's knee is a different thing.** Onset is where the criterion roughly has it (7.3° against 8–9°), but nothing is lost there. Hold for a centre fin needs its own reading when the centre comes up (plan Phase 2).
- **Lift and drag below the knee** (lattice on table v1, perfect mirror, against these rows): lift within 2 % from 4° to the knee on all three side blades; drag at turning load (7–11°) within 1–5 %. At low incidence the flat-inside blades read 11–25 % more drag than level 5 and the cambered one within 4 % down to −3.5° (−18 % at −4.5°, where level 5 has separated early — `bench/section-tables/controls`). Level 5's friction is a third low (docs/CFD-BENCH.md), so the low-incidence gap on the flat-inside blades is not all the model's.

## One mesh level finer, and a pair that differs in tip width alone (2026-11-22)

Two questions the four polars above left open: does the knee move with the mesh, and does the criterion's strongest lever, tip width, exist? (`../../design-points/`: from 0.25 to 0.60 of the base the criterion moves a side fin's knee by three degrees, and no two polars differed in tip width alone.)

- `results-L6-flat.json`: the shipped gen-2 side on mesh level 6 (1 009 370 cells, mean wall y⁺ 49), 6° to 12°, with the rows at 0° and 4° of `../../cambered-candidate/mesh-level-6/`.
- `../../design-points/cfd/sliders-L5.json` and `tip035-L5.json`: the generation-3 side fin for 8.5 m/s and 55° of lean (8 690 mm², 4.5 % camber, tip 0.60 of the base) and the same fin with its tip at 0.35 (8 095 mm²), mesh level 5, one-degree steps.

Lift against each polar's own line through 0° and 6°:

| blade | 7° | 8° | 9° | 10° | 12° | 5 % below at | strip criterion, same mirror |
|---|---|---|---|---|---|---|---|
| gen-2 side, level 5 (above) | −0.7 % | −1.8 % | −7.1 % | −10.5 % | −16.5 % | 8.6° | 6.6° |
| gen-2 side, level 6 | −0.4 % | −1.1 % | −3.4 % | −10.2 % | −15.7 % | 9.2° | 6.6° |
| gen-3 side, tip 0.60 | −0.5 % | −1.4 % | −3.2 % | −15.3 % | −20.0 % | 9.1° | 7.4° |
| the same, tip 0.35 | −1.1 % | −6.7 % | −8.7 % | −14.1 % | −18.8 % | 7.6° | 5.6° |

- **The knee is about half a degree later on the finer mesh.** The gen-2 side is still within 3.4 % of its line at 9° on level 6, where level 5 has it 7 % below and at the iteration cap; from 10° the two agree again. Below the knee the two meshes agree within 1 % in lift. The knees of level 5 above are early by that much on this fin.
- **Tip width does to the knee what the criterion says.** The narrow tip lets go between 7° and 8°, the wide one between 9° and 10°: 1.5° apart in the simulation, 1.8° in the criterion. The aspect-ratio rule has both at 11.7°.
- **The criterion's level is the same on the new fins as on the old**: 1.7° and 2.0° before the 5 % point, against 2.0° on the gen-2 side at the same mesh level. It marks where a blade starts to leave its line (`../../zarruk/lattice.md`).
- The lattice's lift on the generation-3 fin is within 0.2 % of level 5 up to 6° and 1 % at 8°. At their last rows on the line the wide-tipped fin carries 22 % more side force than its twin (C_L 0.881 at 9° on 8 690 mm² against 0.774 at 7° on 8 095 mm²); the model's hold says 25 %.
- **The thin symmetric centre on level 6** (`results-L6-centre.json`, 2026-11-23): on its line to 9° (−0.6 %) and 6.1 % below it at 10°, where level 5 has it leave gradually from 8° (−1.5 %, −4.1 %, −5.1 %). The 5 % point is the same, 9.8° against 9.9°; the onset is a degree later and the break sharper. Neither mesh resolves this fin's nose (radius 0.23 mm at the base, cells of 0.39 and 0.19 mm), and most of the level-6 rows ran to the iteration cap from 6° on. The criterion has this blade at 4.9°: it takes its share of the lift at the end of the thin section's attached range, which is a step in drag and not a limit of lift (`../../section-tables/rerun-held/`, the controls).


## A test with its prediction written first: a thin symmetric foil on the gen-2 side's planform (2026-11-23)

The reading under test came out of the two controls on the thin centre (above, and `../../section-tables/mesh-recipe/`): a thin symmetric blade stays on its lift line until its most loaded strip reaches the END of its section's attached range, a share of one where the criterion takes 0.606, and falls away gradually behind it. A reading fitted on one blade is not tested by that blade. So a second one was made, the shipped gen-2 side's planform with a symmetric foil of t/c 0.05 at every station (`fin-gen2-planform-sym-tc050.json`), and what each reading says about it was written down before the run (`thin-sym-prediction.txt`): a share of one puts the onset at 6.3° and the 5 % point near 8°; the common share puts the onset at 3.8°; the aspect-ratio rule says 12°.

`results-L5-thin-sym.json`, `results-L6-thin-sym.json`: 8.5 m/s, a symmetry plane at the base, mesh levels 5 and 6 (mean wall y⁺ 68 and 46; plans `plan-thin-sym-*.json`). Lift against each polar's own line through its rows up to 4°:

| mesh | 5° | 6° | 7° | 8° | 9° | 10° | 12° | 5 % below at |
|---|---|---|---|---|---|---|---|---|
| level 5 | +0.2 % | −0.9 % | −2.2 % | −5.1 % | −7.6 % | −10.9 % | −17.7 % | 8.0° |
| level 6 | | −0.3 % | −1.6 % | −5.3 % | −7.7 % | | | 7.9° |
| the lattice on table v1, run through its sections' ends | −0.1 % | −0.5 % | −1.8 % | −3.7 % | −7.2 % | −10.7 % | −17.4 % | 8.4° |

- **The prediction held on both meshes.** The blade is on its line to 6° and 5 % below it at 8.0°. The common share would have had it leave before 4°.
- **The 5 % point follows the onset at the distance it has on the side blades**: 1.7° here (6.3° to 8.0°) and on the gen-1 centre (8.1° to 9.8°); on the six one-degree polars of side blades it is 1.0–2.6° behind the common share (2.0° on the gen-2 side at level 5).
- **The rows from 5° up ran to the iteration cap and are still usable.** Each swings about a mean that holds: on level 5 the means of the last four windows of 100 iterations stay within 0.003 at 6° and 7°, 0.004 at 8°, 0.007 at 9° and 0.009 at 10° (lift 0.39 to 0.58), on level 6 within 0.003 at every row; the swing inside a window is 0.01 at 6° and grows to 0.09 at 12°. A deviation of 5 % is 0.026 in lift at 8°.
- **The lattice needs no criterion for this blade.** Run through its sections' ends on table v1 (perfect mirror, `lattice_beside_polar.py`), it has the lift of level 5 within 3 % and of level 6 within 2 % at every row up to 12°, and it leaves its own line where the simulation does, row by row (the third line of the table). The same holds on the gen-1 centre up to 10° (lift within 1.8 % of level 5 and 3.5 % of level 6; own deviation −1.4 %, −3.5 %, −5.2 % at 8°, 9°, 10° against −1.5 %, −4.1 %, −5.1 % on level 5). Past 10° it falls short on that blade (−4.7 % at 11°, −7.5 % at 12° against level 5): the table levels a thin section's lift off three degrees behind its end, where the referee's control has it rising on.
- **Its drag is not checked by these rows.** The lattice reads 9 % (level 6) to 21 % (level 5) less drag at 4° and 26–38 % less from 6° up. On this section in 2-D the fin recipe reads 30–43 % more drag than the resolved referee at 4° and about 10–45 % more from 6° to 9°, where neither settles (`../../section-tables/mesh-recipe/`, the thin symmetric section), so most of that gap is the wall-function mesh on a thin nose; how much is not is open.

### Which blades follow their sections to the end

`../survey.md` now carries both brackets for every blade: where the most loaded strip reaches the end of its section's attached lift (a share of one), and where the lattice's own polar, run through the ends, is 5 % below its line. The 5 % points below are the survey's (lines through 0…6° for a polar, 2° and 6° for the lattice).

| blade | sections of its most loaded strips: t/c, end of the attached range, lift there | common share ° | share of one ° | lattice's own polar 5 % below at ° | simulation 5 % below at ° | lattice lift against the simulation |
|---|---|---|---|---|---|---|
| gen-2 planform, symmetric t/c 0.05 | 0.05; 5.1–5.5°; 0.52–0.57 | 3.8 | 6.3 | 8.6 | 8.0–8.1 | within 3 % to 12° |
| gen-1 centre (t/c 0.046 at the base, 0.055 at the tip) | 0.05; 5.5°; 0.57 | 4.9 | 8.1 | 10.2 | 9.8–9.9 | within 3.5 % to 10° |
| longboard single, raked 45° (t/c 0.08 at the base, 0.068 at the tip) | about 0.07 at Re 2.2–2.7e5; 6.9–7.4°; 0.72–0.77 | 6.1 | 10.1 | 12.8 | 11.6 | within 3.3 % to 14° |
| gen-1 centre planform, t/c 0.09 at the base | 0.09–0.10; 11.3°; 1.1 | 9.5 | 15.7 | beyond 20 | 9.4 | +4 % to 9°, +14 % at 10°, +36 % at 14° |
| side blades, flat inside and cambered (fourteen polars of ten blades) | | 5.6–13.9 | 12.5–25.3 | 16.4 to beyond 20 | 6–14 (the one-degree polars: 7.6–12.5) | |

- **Three symmetric blades follow their sections to the end, and all three have thin sections where the load is highest**: ends at 5–7.5° with a lift of 0.52–0.77 there. The lattice's own polar is 0.4–1.2° late at the 5 % point on them. The longboard single belongs with them, which the record had as unexplained: its base is t/c 0.08, but its thickness tapers and its most loaded strips are short chords near the tip.
- **The thick centre and every side blade leave their line at about 0.6 of what their sections carry**, with every strip still far inside its attached range (the thick centre's most loaded strip is at 6° of its own incidence where its section goes to 11.3°). The tunnel fin does the same in the tunnel, so that is not the simulation's doing alone.
- What separates the two groups is not settled by these polars. Three readings of it, and a thickness series on one planform that tells them apart, are in the next section.

## What separates the two groups: three readings, and a thickness series that tells them apart (2026-11-23, running)

Written before the runs; `sym-series-prediction.txt` is the file as it stood when the container was started (06:20Z).

The two groups differ in how much lift their sections carry at the end of the attached range (0.5–0.8 against 1.0–1.5), and no pair of polars varies that on one planform between a thin and a thick section. Three readings fit all the polars so far:

- **A, what ships**: a blade leaves its line at the common share of its section's own limit, and thin symmetric sections are an exception.
- **B**: a symmetric blade follows its sections to their ends, whatever the thickness, and the thick centre's early break is the wall-function mesh.
- **C**: a strip carries the smaller of two things, its section's own end and a limit that does not depend on the nose: 0.606 of what a thick section of the family carries at that Reynolds number. A thin section ends first; a thick one never reaches its end.

The series: the gen-2 side's planform with symmetric foils of t/c 0.066 and 0.080 (`fin-gen2-planform-sym-tc066.json`, `-tc080.json`; both are referee sections at Re 5.7e5), 8.5 m/s, mesh level 5, beside the t/c 0.05 blade above. Where each reading puts the onset, and the 5 % point 1.6–2.0° later (`series_pred.py`):

| reading | t/c 0.066: onset, 5 % point | t/c 0.080: onset, 5 % point |
|---|---|---|
| A, the common share of its own limit | 5.0°, 6.7° | 6.9°, 8.7° |
| B, a share of one | 8.3°, 10.1° | 11.3°, 13.1° |
| C, the smaller of its own end and 0.606 of the thick section's limit | 7.2°, 9.0° | 7.2°, 9.0° |

A has the t/c 0.066 blade let go earlier than the t/c 0.05 one (6.7° against 8.0°); B and C have it later. B has the t/c 0.080 blade hold four degrees longer than A or C.

### The series on mesh level 5 (in, 2026-11-23 08:15Z)

`results-L5-sym-tc066.json`, `results-L5-sym-tc080.json` (594 000 and 568 000 cells, mean wall y⁺ 70 and 73). Lift against each polar's own line through its rows up to 4°, and the lift the lattice gives the most loaded strip:

| foil | 5° | 6° | 7° | 8° | 9° | 10° | 11° | 5 % below at | most loaded strip: lift at 6° and 7° | its section's lift at the end of the attached range |
|---|---|---|---|---|---|---|---|---|---|---|
| t/c 0.050 (above) | +0.2 % | −0.9 % | −2.2 % | −5.1 % | −7.6 % | −10.9 % | | 8.0° | 0.51, 0.57 | 0.53 |
| t/c 0.066 | 0.0 % | +0.1 % | −1.5 % | −3.5 % | −6.2 % | −11.5 % | −14.5 % | 8.55° | 0.51, 0.60 | 0.71 |
| t/c 0.080 | | −1.1 % | −2.6 % | −3.2 % | −7.0 % | −11.2 % | −14.2 % | 8.5° | 0.52, 0.60 | 0.97 |

| reading | t/c 0.066: said, found | t/c 0.080: said, found |
|---|---|---|
| A, the common share of its own limit | 6.7°, 8.55° | 8.7°, 8.5° |
| B, a share of one | 10.1°, 8.55° | 13.1°, 8.5° |
| C, the smaller of its own end and 0.606 of the thick section's limit | 9.0°, 8.55° | 9.0°, 8.5° |

- **B is out.** The t/c 0.080 blade is 5 % below its line four and a half degrees before a share of one has it there. Its most loaded strip is at 0.53–0.62 of what its section carries where the blade starts to leave (6° to 7°) and at 0.74 at the 5 % point.
- **A is out on the t/c 0.066 blade.** It had that blade let go 1.3° before the t/c 0.050 one; it lets go half a degree after it.
- **C is within half a degree on both, on the late side.**
- **The three blades let go at the same lift of the most loaded strip**, between 0.51 and 0.60, though their sections carry 0.53, 0.71 and 0.97 at the end of the attached range. The thin one is at its section's end there; the other two are cut off at the same level with their sections' ends far away. That is what C says in other words, with the level a little under 0.606 of the thick section's limit (0.59–0.61 at these strips).
- **Not yet a result about blades:** all three meshes have cells of 0.39 mm at a nose whose radius at the most loaded strips is 0.09 to 0.35 mm, so the mesh cannot tell these three noses apart, and a blade that lets go at one level whatever its nose is also what such a mesh would produce. Level 6 on the t/c 0.080 and 0.066 blades is running, with what each outcome would mean written first (`sym-series-controls-prediction.txt`). The same file has a third control, the t/c 0.066 blade at 5 m/s: the longboard single (5 m/s) follows its sections to their ends where this blade (8.5 m/s, sections of the same thickness) lets go at 0.84 of them, and speed and rake are confounded between the two.
- The rows from 6° up ran to the cap; the means of their last four windows of 100 iterations hold within 0.001–0.003 at 6° to 8° on the t/c 0.066 blade and within 0.005 on the t/c 0.080 one (0.013 at 9°).

### The controls: level 6 and half the speed leave the break where it was, a finer nose moves it by 0.7° (2026-11-23)

`results-L6-sym-tc080.json` (1 062 664 cells, mean wall y⁺ 45–47), `results-L5-sym-tc066-5ms.json` (the level-5 mesh at 5 m/s, mean wall y⁺ 42–44 against 70), predictions in `sym-series-controls-prediction.txt`. Then `results-L7-sym-tc080.json`: mesh level 7, which is level 6 with the surface split once more where a level-6 cell still sees more than 30° of it (`finGenerator-cfd`, `fincfd.case`): 1 276 353 cells, mean wall y⁺ 36–37, nose faces of 0.086 mm along the whole leading edge. Prediction in `sym-series-nose-prediction.txt`, written with the two controls read and before the run.

Lift against each polar's own line through 0° and 4°:

| | faces per nose radius at z/depth 0.76 / 0.85 / 0.92 | 6° | 7° | 8° | 9° | 10° | 11° | 5 % below at |
|---|---|---|---|---|---|---|---|---|
| t/c 0.080, level 5 | 0.80 / 0.74 / 0.75 | −1.1 % | −2.6 % | −3.2 % | −7.0 % | −11.2 % | −14.2 % | 8.5° |
| t/c 0.080, level 6 | 1.27 / 1.10 / 0.99 | −0.2 % | −0.6 % | −2.1 % | −6.4 % | −9.6 % | | 8.7° |
| t/c 0.080, level 7 | 3.19 / 2.77 / 2.45 | −0.2 % | −0.3 % | −0.75 % | −2.6 % | −8.4 % (not settled) | −9.2 % | 9.4° |
| t/c 0.066, level 5, 8.5 m/s | 0.61 / 0.49 / 0.40 | +0.1 % | −1.5 % | −3.5 % | −6.2 % | −11.5 % | −14.5 % | 8.55° |
| t/c 0.066, level 5, 5 m/s | the same mesh | +0.2 % | −1.5 % | −3.7 % | −7.6 % | −10.3 % | −13.4 % | 8.3° |

- **Level 6 and half the speed both said "the blade, not the mesh"; level 7 says the mesh is in it.** Level 6 moved the t/c 0.080 blade's 5 % point by 0.2°; at 5 m/s the t/c 0.066 blade has the lift of 8.5 m/s within 0.2 % to 8°. By what was written before them, that was the blade's own break. Level 7 then has the same blade 2.6 % below its line at 9°, where levels 5 and 6 have it 7.0 and 6.4 % below: the branch of its prediction that says the unresolved nose made those strips let go. Its rows at 10° and 11° (written after 9° was read; `nose7-prediction.txt`, item 5) show the break is later, not gone: 8.4 and 9.2 % below, 5 % point at 9.4°. The 5 % points of the three levels are 8.5°, 8.7°, 9.4°, a sequence that has not settled; the lattice run through its sections' ends would have the blade 1.4 % below its line at 10° and 5 % below at 13.2°.
- **Why one level did not show it and two did.** Levels 5 and 6 both put about one face or less on the nose radius of the strips that let go; level 7 puts two and a half to three. Halving the speed changes the wall units of the first cell, not what the mesh sees of the nose. A control one level finer is no control when both levels are on the same side of what has to be resolved: count the faces on the nose radius of the most loaded strips (`strip_loads.py` prints them).
- **So the thickness series on levels 5 and 6 does not carry what was read from it.** The lift at which the outer strips let go rises with the resolution of the nose and has not been shown to settle, so "the same level whatever the thickness" is at least partly the mesh, and none of the three readings above is refuted or supported. What level 7 still shows: the thick blade leaves its line three to four degrees before its sections' ends would have it. The gen-3 side fin's level-5 polar (about one face per nose radius, a sharp break between 9° and 10°) is open in the same way; the flat-inside blades less so, because the curved side of a half-section's nose has four times the radius of a symmetric section of the same thickness.
- Rows: level 6 from 7° up ran to the cap, swinging about means that hold within 0.001 (7°, 8°), 0.004 (9°) and 0.009 (10°) over the last three windows of 150 iterations. On level 7 the rows to 8° stop settled after 146–250 iterations, where 7° and 8° swung on level 6; 9° swings by ±0.02 about 0.554; 10° was still falling at the cap (windows 0.598, 0.595, 0.579: 5.5 to 8.4 % below the line, so the 5 % point is 9.4–9.9°); 11° holds within 0.001.

#### The surface the mesher was given (found 2026-11-23, after level 7 was read)

`stl_nose.py` cuts the fin's STL at a span station and lists the facets around the leading edge. On the surface every 3-D polar so far was meshed on (25 952 triangles):

| span station | chord | nose radius | corner at the leading edge | facets off the section (first 3 % of chord) |
|---|---|---|---|---|
| 60 mm (z/depth 0.43) | 75 mm | 0.53 mm | 16° | up to 0.048 mm |
| 106 mm (0.76) | 37 mm | 0.26 mm | 55° | up to 0.066 mm |
| 119 mm (0.85) | 33 mm | 0.23 mm | 51° and 19° | up to 0.058 mm |

The case builder exported with the library's default tolerance, which is relative: 1e-3 of each face's size, about 0.1 mm on a fin. (This paragraph first blamed a tolerance taken in metres; the export call shows the relative flag.) With 400 points per section and an absolute deflection of 1 µm (`exact_surface` in `fincfd.case`, set by mesh levels 7 and 8; 0.7 million triangles, 14 s, 2.7 GB) the same cuts are within 0.010 mm of the NACA form and no corner exceeds 10°; with the default 100 points per section and fine facets a corner of 31° stays at the leading edge. The reruns below were meshed on the option's first version, which passed 2e-6 to the same relative setting: 2.57 million triangles for the same nose (0.0095 mm, 9°), and a peak of 33 GB while writing it, which is what took the EPYC down on 2026-11-23 when the tunnel fin's case was being written there.

- **What it does to the record above.** Nose faces of 0.31–0.43 mm (level 5) and 0.22 mm (level 6) are three to seven times the facets' error; level 7's (0.086 mm) are the size of it. Both were rerun on the exact surface (`plan-exact-tc080-L6.json`, `plan-exact-tc080-L7.json`; next section): level 6 had read the break 0.3° early on the facets, level 7 up to 0.8° late. Every polar above this section is on the faceted surface; for nose faces of 0.3 mm and more (levels 2 to 5) the error is at most what level 6 shows. Level 8 was stopped before it produced a row.
- **The order was wrong.** `docs/CFD-BENCH.md` has had the rule since 2026-11-21 (the 2-D referee's outline): compare the surface with the analytic shape at the scale of the cells asked for, before refining. The level-7 mesh was run first and the surface looked at after.

#### The thick symmetric blade on the exact surface: levels 6 and 7 agree (2026-11-23, 14:06Z)

`results-exact-L6-sym-tc080.json` (1 057 207 cells, mean wall y⁺ 45), `results-exact-L7-sym-tc080.json` (1 261 916 cells, y⁺ 36). Predictions: `nose7-prediction.txt`, items 10 and 11, and what was found under item 11's date.

**In doubt since 2026-11-24:** this level-7 mesh is not fully on the surface (its last snapping move still wanted 5.4 µm on average and 95 µm at most, a cell being 95 µm; level 6: 0.3 µm). See "Level 7 as it was meshed" below. The agreement of the two levels stands only when the rerun is in (`nose7-prediction.txt`, item 38). **Rerun in, 2026-11-25: it does not stand.** On a level-7 mesh that is on the surface (snap residual 0.72 µm) this blade is 1.3 % below its line at 9° and its 5 % point is at 9.7°, against 9.0° on level 6 ("Four fins against the surface level and the volume" below).

| lift against the line through 0° and 4° | 8° | 9° | 10° | 11° | 5 % below at |
|---|---|---|---|---|---|
| level 6, faceted surface | −2.1 % | −6.4 % | −9.6 % | | 8.7° |
| level 7, faceted surface | −0.75 % | −2.6 % | −8.4 % (not settled) | −9.2 % | 9.4–9.9° |
| **level 6, exact surface** | −1.4 % | −5.0 % | −8.8 % | | **9.0°** |
| **level 7, exact surface** | −0.5 % | −4.8 % | −8.4 % | −10.4 % | **9.1°** |

- **On the exact surface one more level at the nose no longer moves the break.** Lift agrees within 0.8 % at every row between 1.1–1.7 and 2.4–4.1 faces on the nose radius of the outer strips. The 5 % point of this blade is 9.0–9.1°.
- **The faceted surface was visible to both levels, in opposite directions.** Level 6 read the break 0.3° early on it. Level 7 read it late: at 9° the faceted nose carried 2.5 % more lift than the round one, which I had expected the other way round (a corner as the sharper nose). The sequence 8.5°, 8.7°, 9.4° that looked like a mesh not yet converged was a surface changing under the mesh.
- **Rows.** Level 7: 8° stops settled after 177 iterations; 9° holds its mean within 0.002 over three windows; 10° and 11° drift down by 0.02 and 0.01 over the last 450 iterations. Level 6: all rows from 8° at the cap, means within 0.003 (8°), 0.007 (9°), 0.009 (10°).
- **The strips, on both levels:** the ones at z/depth 0.65 to 0.92 are 5 % short of the lattice at blade angles of 8.0° to 8.7°, at a lattice strip lift of 0.56–0.70, which is 0.61–0.72 of what their sections carry and 3.3–4.1° of incidence before their sections' ends. With the nose loading of those strips (1.03, 1.08, 1.14 at z/depth 0.76, 0.85, 0.92) the share is 0.73–0.76 at all three.
- **Reproduced on the surface as it is written now and on another machine** (`results-exact-L6-sym-tc080-laptop.json`; absolute deflection of 1 µm, 0.7 million triangles, 12 processes on the laptop): 0.2527 at 4° and 0.5401 at 9° against 0.2527 and 0.5404, 1 057 339 cells against 1 057 207.
- **What that is and is not.** It is this recipe's answer for this blade, no longer the mesh's or the surface's: wall functions, a boundary layer turbulent from the nose. It is two degrees after the strip criterion's onset (6.9°) and four before the lattice run through its sections' ends (13.2°). Whether the gap to the sections' ends is the blade (three dimensions) or the recipe (wall functions against the table's resolved wall) is not separated by it. The thinner blades of the series have not been rerun on the exact surface, so the three readings stay open.

#### The gen-3 side fin and the gen-2 side on the exact surface (2026-11-24)

`results-exact-L6-gen3-side.json` (1 206 026 cells, mean wall y⁺ 40), `results-exact-L6-gen2-side.json` (1 009 563 cells, y⁺ 48); level 6, 8.5 m/s. Predictions: `nose7-prediction.txt`, items 13, 14 and 16, each with what was found.

| lift against the line through 0° and 4° | 8° | 9° | 10° | 11° | 12° | 13° | 14° | 5 % below at |
|---|---|---|---|---|---|---|---|---|
| gen-3 side, level 5, faceted surface | −2.1 % | −3.9 % | −16.0 % | −17.7 % | −20.6 % | | | 9.1° |
| **gen-3 side, level 6, exact surface** | −0.2 % | −0.6 % | −1.6 % | −3.0 % | −4.0 % | −17.6 % | −24.0 % | **12.1°** |
| **gen-3 side, level 7, exact surface** (line through level 6's 0° and its own 4°; a mesh the mesher flags, below) | | | −1.3 % | −2.2 % | −3.6 % | −4.6 % | −19 % | **13.0–13.1°** |
| gen-2 side, level 6, faceted surface | −1.6 % | −4.0 % | −10.7 % | | −14.3 % | | | 9.2° |
| **gen-2 side, level 6, exact surface** | −1.7 % | −5.7 % | −11.1 % | −14.6 % | | | | **8.8°** |
| **gen-2 side, level 7, exact surface** (against level 6's line; a mesh not fully on the surface, below) | −2.4 % | −4.6 to −7.0 % | −9.8 to −10.9 % | | | | | **8.7°** |
| **gen-2 side, level 7, exact surface, mesh fully on the surface** (threshold scaled, 2026-11-24 17:55Z; line through level 6's 0° and its own 4°) | −2.3 % | −5.7 % | −9.7 % | | | | | **8.8°** |

- **The gen-3 side fin's break at 9° to 10° was the surface and the mesh. On the exact surface it lies between 12° and 13°.** Rows to 11° stop settled after 166–200 iterations. At 12° the row runs to the cap but holds 1.071–1.076 over its last 150 iterations (lift 1.073, 4.0 % below the line). At 13° and 14° it swings (0.91–1.04 and 0.88–1.04) about means of 0.98 and 0.95.
- **In the simulation its lift falls when it breaks: 345 N at 12°, 314 N at 13°, 306 N at 14°.** I had expected a 5 % point at 9.3–9.9° (item 13), and with the rows to 11° in hand wrote here that the fall of lift in one degree seen on level 5 "does not exist on this surface". It does, three degrees later. **It is not evidence of how the fin lets go**: on the tunnel fin the same recipe has a fall after the break that the tunnel does not have (next section).
- **The gen-2 side stays where it was, within 0.4°**: 5 % below at 8.8° (9.2° on the facets), rows from 9° at the cap, their window means within ±1.5 % (8.7–8.9° for the 5 % point). Its lift goes on rising through the break: 260, 272, 277, 286 N at 8° to 11°.
- **So the two fins are much further apart than the strip criterion has them.** Criterion: 6.6° and 7.4°, 234 N and 258 N (10 % apart). Simulation on the exact surface: 8.8° and 12.1°, about 270 N and 345 N (28 % apart), the gen-3 fin on 11 % less area.
- A cambered thin nose is where the faceted surface cost most: three degrees here, against 0.3° on the thick symmetric blade and 0.4° the other way on the flat-inside one. Every earlier polar of a cambered fin in this record (the 3 % camber planform, the candidate, the tip-width pair) is on that surface and is a lower bound on its break by an unknown amount.
- **Level 7 does not confirm level 6 on this fin** (`results-exact-L7-gen3-side.json`; 1 431 211 cells, mean wall y⁺ 31; items 17 and 20). Lift at 4°, 10°, 11°, 12°: 0.5875, 0.9771, 1.0343, 1.0832, which is 0.4–1.4 % above level 6. At 13°, where level 6 swings about 0.93–0.98, level 7 is attached: the row runs to the cap holding 1.1349–1.1377. The break level 6 put between 12° and 13° was the mesh's, as level 5's at 9° to 10° had been. **Rows at 14° and 15° (item 32) bracket it: 1.0225 and 1.0306, both swinging** (window means 1.013–1.020 and 1.005–1.050, inside the last window 0.97–1.06 and 0.94–1.09), after 1.1361 at 13°. The 5 % point on that mesh is 13.0–13.1°, at a lift of 1.14 (366 N), a degree after level 6's. **But that mesh carries 715 693 faces the mesher flags, and the level-8 probe (item 33: flagged faces, solver diverging within 18 iterations) failed for the same reason: a threshold of the recipe, not the level.** See "Level 7 as it was meshed" below. Whether level 7 has this fin's break is open until both are rerun.
- **So "level 6 on the exact surface" is not a recipe for every fin.** It held on the symmetric t/c 0.080 blade (9.0° and 9.1° on levels 6 and 7) with 1.1–1.7 faces on the nose radius of the strips that let go. This fin has 1.8–2.7 and is not settled: the count of faces on the nose radius does not say when a nose is resolved. What differs is where the break is: at 6–7° of strip incidence on the symmetric blade, at 7–8° here, under a deeper suction peak (−4.2 against −3.3 on level 6).
- **Level 7 reads the gen-2 side as level 6 does** (`results-exact-L7-gen2-side.json`; 1 215 487 cells, mean wall y⁺ 39; item 19): 0.4758 and 0.7179 at 4° and 8° (level 6: 0.4764, 0.7226), window means 0.744–0.763 at 9° (0.744–0.755) and 0.771–0.780 at 10° (0.769–0.775). Its 5 % point is 8.7° on level 7 and 8.8° on level 6. **Not a confirmation yet (found the same afternoon):** that level-7 mesh is not fully on the surface (below), so the two levels agreeing says less than I wrote here at noon. Rerun queued (item 37).
- **Withdrawn until those reruns are in: "refinement moves the round nose and not the cornered one".** I read the pair of level checks as a flat-inside corner fixing the break on any mesh and a round nose holding longer the finer it is meshed. One of the two level-7 meshes was unsnapped in places and the other flagged; the reading rests on neither.

#### The tunnel fin on the exact surface (2026-11-24)

`results-exact-L6-bw04.json` (EPYC, 8 processes; 1 269 598 cells, mean wall y⁺ 34; level 6, 7 m/s) and `results-exact-L6-bw04-laptop.json` (the same plan to 14° on 12 processes; its long wall times are the laptop's sleep). The two agree to four digits on every settled row. Predictions: `nose7-prediction.txt`, items 12 and 18.

| | 11° | 12° | 13° | 14° | 15° | 16° | 20° |
|---|---|---|---|---|---|---|---|
| lift, level 6, exact surface | 0.8435 | 0.8977 | 0.9496 | 0.94–1.01 (swings) | 0.89 | 0.86 | 0.75–0.77 (swings) |
| against its line through 0° and 4° (0.2135, 0.4447) | −0.7 % | −1.0 % | −1.6 % | −1.5 to −8 %, about −5 % | −17 % | −25 % | −45 % |
| level 5, faceted surface (`results-L5bw04.json`) | −1.7 % | −1.9 % | −8.2 % | −13.0 % | | −30 % | |
| tunnel [BW04]: lift | | 0.775 | | 0.82 | | 0.89 | 1.02 |
| tunnel, against its stated line (0.05 per degree from −3.5°) | | on it | | −6.3 % | | −8.7 % | −13 % |

(Tunnel points past 12° are read off the paper's figure, ±0.03 in lift, which is ±3.5 % here.)

- Rows at 11° to 13° stop settled after 176–186 iterations. **The row at 14° swings, and its filed value is the mean of its last 150 iterations only.** On the laptop the three windows of 150 iterations before the cap average 1.006, 0.944, 1.000 (range inside the last 0.973–1.021) and the row is filed as 0.9989; on the EPYC they average 0.996, 0.960, 0.944 (0.857–1.014) and it is filed as 0.9448. Rows at 15° and 16° swing by ±0.04 about 0.89–0.91 and 0.84–0.88.
- **With the surface right, the simulation begins to break where the tunnel does**: steady and 1.6 % below its line at 13°, swinging about 5 % below it at 14°, where the tunnel has the fin on its line at 12° and 6 % below at 14°. Level 5 on the facets had it 8 % below at 13° already. I first read the laptop's filed 0.9989 as "2.3 % below at 14°, later than the tunnel"; that was one window of a swing, and the second machine showed it.
- **Past the break the two part, and the simulation is the one that is wrong.** Its lift falls: 0.95 at 13°, 0.89 at 15°, 0.86 at 16°. The tunnel's goes on rising at about two thirds of its slope: 0.82, 0.89, 0.96, 1.02 at 14°, 16°, 18°, 20°. This is the boundary `docs/CFD-BENCH.md` already names (steady, fully turbulent RANS levels off near 0.87 where the measured fin climbs to 1.10 at 24°); the exact surface has not moved it. **So this recipe says where a fin begins to let go. It does not say what the fin carries afterwards, nor how abruptly it lets go.**
- **At 20° the simulation carries 0.76 where the tunnel has 1.02** (item 29; window means 0.754, 0.774, 0.756, inside the last 0.72–0.79). I expected it on the old plateau, 0.84–0.90, which was read on levels 2 and 5 to 16° and on level 2 at 20° (0.862). On this mesh the lift goes on falling past 16°, where level 2 held 0.86: what the simulation carries past the break depends on the mesh as well. The same fin with the volume around it refined (item 30) is in the section after this one: it changes the row at 16°.
- The simulation's line is 16 % steeper than the tunnel's (0.0578 against 0.05 per degree; a third of that is the tunnel wall's boundary layer, `docs/CFD-BENCH.md`), so in lift the simulation carries 0.95 at 13° where the tunnel's line has 0.825.
- **What it means for the other fins.** This is the one break in the record with a measurement beside it, and on level 6 with the exact surface the recipe has its onset within about half a degree (**on this volume mesh; with the volume refined it is about two degrees later, next section**). The 5 % points of the two side fins above stand on the same recipe. Their rows past those points do not: the fall of the gen-3 fin's lift from 12° to 13° and the gen-2 side's lift rising on through its break are both in the regime where this recipe has the tunnel fin falling and the tunnel has it rising.

#### The tunnel fin with the volume around it refined: the break moves two degrees (2026-11-24, 14:40Z)

Tobias asked why the simulation is wrong past a break: the method, how it is applied, or the mesh. The one thing never varied in this record was the volume mesh off the wall: on every level the cells are a quarter of the background cell from 7 mm off the fin and half of it beyond. `CaseSpec.volume_shells` refines it: on the tunnel fin, cells of 0.625 mm to 10 mm off the wall, 1.25 mm to 25 mm, 2.5 mm to 50 mm, on the level-6 surface mesh (`results-exact-L6-bw04-shells.json`; 2 365 973 cells against 1 269 598, mean wall y⁺ 34, mesher clean, peak 5.1 GiB with 8 processes). Predictions: `nose7-prediction.txt`, items 29–31 and 39–41.

| tunnel fin, 7 m/s | 4° | 13° | 14° | 15° | 16° | 18° | 20° |
|---|---|---|---|---|---|---|---|
| level 6, volume as it was | 0.4447 | 0.9496 | 0.97–1.02 (swings) | 0.89 | 0.84–0.88 (swings) | – | 0.75–0.77 (swings) |
| **level 6, volume refined** | 0.4429 | 0.9447 | 1.003 (range 0.992–1.014) | 1.042–1.053 over three windows (range 1.028–1.061) | **1.07–1.08** (range 1.06–1.10) | 1.05–1.07 over three windows (range 0.95–1.09) | 0.78, 0.86, 0.92 over three windows (range 0.71–1.00), not settled |
| against the line through 0.2135 and its own 4° | | −1.5 % | −1.3 % | −1.9 to −3.0 % | −4.2 to −5.1 % | −14 to −16 % | |
| tunnel [BW04]: lift | | about 0.80 (0.775 at 12°) | 0.82 | | 0.89 | 0.96 | 1.02 |
| tunnel, against its stated line | | on it at 12° | −6.3 % | | −8.7 % | −11 % | −13 % |

- **Before the break the volume does not matter**: 0.4 % and 0.5 % at 4° and 13°, as item 30 required.
- **At 16° it decides the row.** On the mesh as it was the fin has broken there (0.86, 25 % below its line, drag 0.189). With the volume refined it carries 1.08, about 5 % below its line, at the same drag (0.186). I had not forecast this row.
- **So where this fin's lift is 5 % below its line depends on the volume mesh: about 14° as meshed, about 16° refined, 13–14° in the tunnel.** The agreement "within about half a degree" on level 6 (above) owed something to a coarse volume. With the volume resolved, the simulation holds the lift about two degrees longer than the tunnel does. That is the direction in which the two-dimensional recipe misses a measured section (`docs/CFD-BENCH.md`: the resolved recipe peaks 19 % high and 2° late against [SK81]). Rows at 14°, 15° and 18° bear it out (in 16:08Z; item 39): the two meshes carry the same lift at 14° and part between 14° and 15°, and on the refined volume the lift is 1.3 % and 2–3 % below its line there, each row swinging by about 1 %. At 18° the row swings between 0.95 and 1.09 about 1.05, below the 16° row. **The 5 % point on the refined volume is at 16.1°, the highest lift about 1.08 at 16–17°; the tunnel's 5 % point is at about 13.6° (12° on its line, 14° at −6.3 ± 3.5 %), so the simulation is two to three degrees late.** Against the forecast: 14° came out 0.7 % above the range given for it, 15° at its upper edge, 18° as said.
- **At 20° neither mesh has the tunnel's 1.02**, and the refined row does not settle: it fell to 0.71 and was climbing through 0.92 at the cap. A steady solver on a flow that is not steady; a time-accurate run on this mesh (item 31) is what could say what the model carries there.
- **Every 5 % point in this record is on the volume mesh as it was.** The gen-2 side and the gen-3 side run next with the same shells (items 40, 41). If both move by about the tunnel fin's two degrees, the ratios between fins may stand while the angles do not. If they move by different amounts, the ratios are the mesh's too.

#### The gen-2 side with the volume refined, and on a sound level 7: it does not move (2026-11-24, 17:17Z and 17:55Z)

The same shells on the shipped gen-2 side, level 6, on the EPYC (`results-exact-L6-gen2-side-shells.json`: 1 559 091 cells against 1 009 563, no flagged faces, snap residual 0.30 µm, mean wall y⁺ 48). Prediction: `nose7-prediction.txt`, item 40 (even odds between "moves as the tunnel fin does" and "its break is its outer noses'").

| gen-2 side, 8.5 m/s | 4° | 8° | 9° | 10° | 11° | 5 % below at |
|---|---|---|---|---|---|---|
| level 6, volume as it was | 0.4765 | 0.7227 | 0.7544 | 0.7690 | 0.7935 | |
| against the line through 0.2177 and its own 4° | | −1.7 % | −5.7 % | −11.1 % | −14.6 % | 8.8° |
| **level 6, volume refined** | 0.4747 | 0.7191 | 0.7434 (range 0.728–0.753) | 0.7822 (0.760–0.809) | 0.8178 (0.772–0.851) | |
| against the line through 0.2177 and its own 4° | | −1.7 % | −6.6 % | −9.1 % | −11.5 % | **8.7°** |

- **The 5 % point is where it was: 8.7° against 8.8°.** Rows at 4° and 8° settle within 0.5 % of the old mesh, the row at 9° is 1.5 % lower and swings as the old one does. The second alternative of item 40.
- **So the volume mesh is not one correction for every fin.** It moved the tunnel fin's 5 % point from about 14° to 16.1°, and leaves this fin's alone. The two differ in where they break: this fin at 8–9° from its outer noses (local t/c 0.077, strips at 0.70 of their limit, nose suction −1.6 to −2.2), the tunnel fin five degrees later. A break that starts at the nose does not ask the cells off the wall.
- Past the break the refined volume carries 2–3 % more (10° and 11°), in rows that swing by ±3 %: not read.
- **Level 7 on a sound mesh has the same break** (laptop, `results-exact-L7y-gen2-side.json`, item 37: 1 215 487 cells, no flagged faces, snap residual 0.55 µm against 3.8 µm on the first level-7 mesh, mean wall y⁺ 41). 0.4796, 0.7244, 0.7609, 0.7882 at 4°, 8°, 9°, 10°: within 0.9 % of level 6 up to 9°, and 2.3 %, 5.7 %, 9.7 % below the line. 5 % point 8.8°.
- **So this fin's 8.8° is the first break angle of the record shown against both the surface level and the volume**: 8.8° on level 6, 8.7° with the volume refined, 8.8° on level 7. It is the number of this recipe (steady, turbulent from the nose, wall functions), not yet of a fin in water: the one measured fin breaks before the refined simulation does. *(2026-11-26: level 8 has 9.3°, and on one common line level 7 was already at 9.0°; "The gen-2 side on level 8" below.)*

#### Four fins against the surface level and the volume (in overnight, read 2026-11-25 08:00Z)

All on the exact surface, level-7 meshes with the threshold scaled and no flagged faces (snap residual 0.4–0.9 µm). EPYC and laptop; predictions `nose7-prediction.txt`, items 35–37, 40, 41, 46, 47.

| lift 5 % below its own line at | level 6 | level 6, volume refined | level 7 |
|---|---|---|---|
| gen-2 side (flat inside) | 8.8° | 8.7° | 8.8°. Level 8 (in 2026-11-26 14:02Z): 9.3°; on one line the three levels read 8.8°, 9.0°, 9.3°, "The gen-2 side on level 8" below |
| gen-3 side, tip 0.60 (cambered) | 12.1° | 12.0° | 12.7°; the drop comes between 13° and 14° (level 6: between 12° and 13°). Level 8: 13.6° with its row at 13.5° (13.3° across the gap before), section below |
| the same, tip 0.35 | 7.9–8.0° | broken at 8° as before (6.3 % below; no rows at 6° and 7° on this mesh) | 8.6°. Level 8 (in 2026-11-26 13:54Z): 9.6°, "The narrow tip on level 8" below |
| tunnel fin (flat inside; tunnel: about 13.6°) | about 14° | 16.1° | on its line at 13° (−2.1 %); at 14° the row falls from 0.98 to 0.86 inside its last 150 iterations (level 6 swings about 1.00 there). Level 8 (in 2026-11-27 09:49Z): steady at 14° (−1.8 %), gone at 14.5°, "The tunnel fin on level 8" below |
| symmetric t/c 0.080 on the gen-2 planform (in 2026-11-25 08:58Z) | 9.0° | not run | 9.7° |
| gen-3 section on the gen-2 planform (in 2026-11-25 11:47Z) | 8.7° | not run | 9.5°. Level 8 (in 2026-11-26 10:46Z): 10.25°, "The swaps" below |
| symmetric t/c 0.066 on the gen-2 planform (in 2026-11-26) | 8.55° on level 5, faceted surface | not run | 9.8° |
| symmetric t/c 0.050 on the gen-2 planform (in 2026-11-26) | 8.0° on levels 5 and 6, faceted surface | not run | 9.45° |

Rows (lift; against the line through the level-6 row at 0° and the mesh's own row at 4°):

- *gen-3 side, volume refined* (`results-exact-L6-gen3-side-shells.json`, 2 116 586 cells, y⁺ 40): 0.5831, 1.0609, 0.9918, 1.0272, 1.0270 at 4°, 12°, 13°, 14°, 15°: −4.5 % at 12° (steady inside 1.051–1.067), then −15.7 %, −17.4 %, −21.5 % in rows that swing by ±5 %. As meshed: −4.0 % and −17.6 % at 12° and 13°.
- *gen-3 side, level 7* (`results-exact-L7y-gen3-side.json`, 1 431 211 cells, y⁺ 34): 0.5901, 1.0838, 1.1367, 1.0100 at 4°, 12°, 13°, 14°: −4.3 %, −5.3 %, −20.3 %. The row at 13° ran to the cap and is steady (1.1356–1.1382). Within 0.4 % of the flagged level-7 mesh at 4°, 12° and 13°: that mesh's rows stand.
- *tip 0.35, volume refined* (`results-exact-L6-gen3-tip035-shells.json`, 2 020 407 cells, y⁺ 39): 0.5884, 0.8000, 0.8456, 0.8914, 0.9402, 0.9346 at 4°, 8°–12°: within 1.6 % of the rows as meshed.
- *tip 0.35, level 7* (`results-exact-L7y-gen3-tip035.json`, 1 385 034 cells, y⁺ 33): 0.5967, 0.8522, 0.8737, 0.9078 at 4°, 8°, 9°, 10°: −2.1 % at 8° (settled after 163 iterations; level 6 swings 5 % below there), −6.9 %, −9.8 %.
- *tunnel fin, level 7* (`results-exact-L7y-bw04.json`, 1 517 854 cells, y⁺ 29): 0.4465, 0.8978, 0.9508 at 4°, 12°, 13°, within 0.4 % of level 6; 14° as in the table.
- *symmetric t/c 0.080, level 7* (laptop, `results-exact-L7y-sym-tc080.json`, 1 262 711 cells, snap residual 0.72 µm, y⁺ 39; item 38): 0.2515, 0.5011, 0.5583, 0.5853 at 4°, 8°, 9°, 10°: against the line through the origin and 4°, −0.4 %, −1.3 %, −6.9 % (the last row falling inside its run, −3.5 % to −7.1 % over three windows). Level 6 and the first level-7 mesh both had 0.5404 at 9°, 5 % below.
- *gen-3 section on the gen-2 planform, level 7* (laptop, `results-swap-gen2-planform-gen3-section-L7y.json`, 1 252 077 cells, snap residual 1.37 µm, y⁺ 37; item 22″): 0.5558, 0.8012, 0.8417, 0.8722 at 4°, 8°, 9°, 10°: −0.8 %, −3.3 %, −6.6 % (level 6: −1.5 %, −6.6 %, −9.8 %). Rows from 9° ran to the cap; their window means agree within 0.4 % and each swings by ±2.5 % inside its window. "The swaps" below has what it changes.

What it says:

- **The volume moves the tunnel fin and no other.** Both side fins and the narrow-tipped one break where they did (items 40, 41, 46). I had leaned to the gen-3 side moving (two in three) and to the narrow tip's break being the volume's: both wrong. The tunnel fin leaves its line slowly and late (−1.5 %, −1.3 %, −2.9 %, −4.4 % from 13° to 16° on the refined volume); the others go in one step.
- **Level 7 moves the round-nosed blades by 0.6–0.8° and not the two flat-inside ones.** The symmetric t/c 0.080 blade goes from 9.0° to 9.7°: "levels 6 and 7 agree" on that blade was the first level-7 mesh's unsnapped points, which held its outer noses where level 6 had them. Gen-3 side 12.1° to 12.7°, with the drop a full degree later; tip 0.35 from 8.0° to 8.6°; gen-2 side 8.8° on both; tunnel fin within 0.4 % to 13° and at its edge at 14° on both. That is the statement withdrawn on 2026-11-24 (refinement moves the round nose and not the cornered one), now on sound meshes. The gen-3 section on the gen-2 planform, in later, moves most (8.7° to 9.5°) and has the fewest faces on its outer noses (0.9–1.1 per nose radius on level 6, 1.6–1.9 on level 7); its lowest pressure at 8° is still 18–24 % deeper on level 7 than on level 6. Whether level 7 is the end of it on the cambered fins is level 8's to say: the gen-3 side (item 33) and this fin (item 50), both started on the laptop 2026-11-25 11:47Z.
- **The tip lever stands at four degrees on every mesh**: 12.1° against 8.0° on level 6, 12.7° against 8.6° on level 7, and the refined volume changes neither. In lift at the 5 % point 1.12 against 0.87 on level 7, a ratio of 0.77 (level 6: 0.76). The strip criterion has 1.8° and 0.86. So the criterion reads half the lever of the tip's width, and the cause is not the meshes checked here. *(Level 8, 2026-11-26: 13.6° against 9.6°, four degrees again, ratio 0.79; and two thirds of the difference in angle is where on the curve the criterion marks, "The narrow tip on level 8" below.)* `bladehydro.knee` is not changed yet: the change has to come with the share's dependence on the nose (`../../smith2021/`) and with `HOLD_FLOOR_KNEE`, the hold anchor and the quiz's hold scale read again.
- **Where the record's angles now stand** (this recipe: steady, turbulent from the nose, wall functions): gen-2 side 8.8°, shown against level and volume *(since: 9.3° on level 8)*. Gen-3 side 12.0–12.7°, tip 0.35 at 8.0–8.6°: the volume does not matter, the level by 0.6–0.7°, level 8 open *(since: 13.6° and 9.6°, another degree each)*. Tunnel fin 14–16°: the level does not matter to 13°, the volume by two degrees, and the tunnel has 13.6°. *(Level 8, 2026-11-27: 14° held, 14.5° gone; the level moves this fin by a few tenths of a degree too.)*

#### Level 8 on the gen-3 side: the rows rise another 1 %, the strips let go in the same degree as on level 7 (2026-11-25, 14:37Z)

Laptop, `results-exact-L8y-gen3-side.json`: 2 151 516 cells, no flagged faces, snap residual 0.69 µm, mean wall y⁺ 22 (0.2 to 75; level 6: 40, level 7: 34). Prediction: `nose7-prediction.txt`, item 33, with a lean added before any row.

| gen-3 side, 8.5 m/s | 4° | 12° | 13° | 14° | 5 % below its own line at | on level 6's line |
|---|---|---|---|---|---|---|
| level 6 | 0.5854 | 1.0729 | 0.9760 (dropped) | 0.9515 | 12.1° | 12.1° |
| level 7 | 0.5901 | 1.0838 | 1.1367 | 1.0100 (dropped) | 12.7° | 13.1° |
| **level 8** | 0.5871 | 1.0937 | 1.1465 | 1.1477 (at the cap; windows 1.170, 1.156, 1.149, range 1.119–1.170) | **13.3°** | 13.35° |

- **Before the break every row rises about 1 % a level.** 12°: +1.0 %, then +0.9 %. 13°: +0.9 % from level 7 to 8. On level 8 the rows at 12° and 13° settle (198 and 301 iterations); level 7 needed the cap at 13°.
- **The strips let go in the same degree on levels 7 and 8** (`strip-loads.txt`, runs `gen3-side-sliders-L7y` and `-L8y`). At 13° every strip is within 5 % of the lattice on both (0.95–0.99 and 0.96–1.00 of its value at 4°); at 14° the outer ones are not. On level 6 that happens between 12° and 13°. At 14° on level 8 the strips from z/depth 0.76 outward have gone and the row is still falling at the cap; on level 7 the whole fin has dropped there. Past the break: not read further.
- **The 5 % point is a poor measure on this fin.** Its curve runs 3–5 % below its line for two degrees before it drops, so half a percent in the row at 4° (0.5854, 0.5901, 0.5871 on the three levels) moves the point by up to half a degree. On each mesh's own line: 12.1°, 12.7°, 13.3°, a steady 0.6° a level. On one line: 12.1°, 13.1°, 13.35°, a degree and then a quarter. Item 33's test was written on the first measure and by its letter the second alternative holds ("0.5° or more: no mesh we can run settles it"). I do not think the measure carries that; what the rows show is a break between 13° and 14° on both levels. Rows at 13.5° on both are queued to say whether the two agree closer than a degree (item 51).
- **The level is also the wall.** These meshes have no layers, so each level thins the wall cell wherever it refines the surface: mean y⁺ 40, 34, 22. The series is one in the wall treatment too, and its direction (the suction peak held longer: lowest pressure at 12° on the strips at z/depth 0.52–0.76 is −4.1 to −4.2, −4.3 to −4.7, −4.6 to −4.8 on levels 6, 7, 8) is the one `docs/CFD-BENCH.md` has for a resolved wall against wall functions. A resolved wall on a round nose is in turn late against tunnels in 2-D (`bench/section-gate/`). So finer is not nearer a fin in water here; it is nearer what this turbulence model does with a wall it resolves. *(Corrected 2026-11-26: that sentence was an inference from the 2-D record and the measured blades do not bear it out. On the [Zar14] foil level 7 is nearer the tunnel than level 6 in every row, and level 6 is early on both measured round-nosed blades; "The recipe against the two measured round-nosed blades" below. What stands: the level series is also a wall series, and where it ends is not known.)*
- **The rows at 13.5° (item 51, in 2026-11-26 12:18Z): the two levels are half a degree apart.** Level 8: 1.1753, at the cap and still to four digits (1.1744–1.1761), 3.9 % below its line, every strip within 3 % of the lattice and the lowest pressures still deepening (−5.8 to −6.1). Level 7, on a fresh mesh on the laptop (`results-exact-L7y-gen3-side-laptop.json`; its 4° row 0.5902 against the EPYC mesh's 0.5901): filed at 1.0877, one sample of a slow swing (means of 50 iterations 1.13, 0.99, 1.11 at iterations 200, 400, 800), 8–19 % below its line. So level 7 breaks between 13° and 13.5° and level 8 between 13.5° and 14°. The forecast for level 8 (1.156–1.178) is met; for level 7 I gave even odds to "holding" and "dropped" and it is let go and unsettled. With the new row the level-8 5 % point reads 13.6°, and its first strips are 5 % short at 13.6° at 0.82–0.88 of their limit. The level has not stopped on this fin either: 12–13°, 13–13.5°, 13.5–14°.
- **Where the gen-3 side's angle stands on this recipe:** the break between 13° and 13.5° on level 7 and between 13.5° and 14° on level 8; the 5 % point 12.7° and 13.6°. Against the gen-2 side's 8.8°, which neither level nor volume moves: four to four and a half degrees (4.8° with the level-8 row at 13.5°, below). The recipe gives the round-nosed cambered fin more with each level and the flat-inside one the same. *(Corrected 2026-11-26 14:02Z: the gen-2 side on level 8 has 9.3°, so like for like the two are 4.3° apart on level 8, and the flat-inside fin moves with the level too, by about a quarter of a degree a level; "The gen-2 side on level 8" below.)*

#### The gen-2 side on level 8: it moves too, a quarter of a degree a level (2026-11-26, 14:02Z)

EPYC, `results-exact-L8y-gen2-side.json`: 1 687 688 cells, no flagged faces, snap residual 0.41 µm, mean wall y⁺ 30 (0.5 to 105); the step peaked at 3.8 GiB. Forecast: `nose7-prediction.txt`, item 56 ("no move, four in five": missed).

| gen-2 side, 8.5 m/s | 4° | 8° | 9° | 10° | 5 % below its own line at | on level 6's line |
|---|---|---|---|---|---|---|
| level 6 | 0.4765 | 0.7227 | 0.7544 | 0.7690 | 8.8° | 8.8° |
| level 7 | 0.4796 | 0.7244 | 0.7609 | 0.7882 | 8.8° | 9.0° |
| level 8 | 0.4766 | 0.7222 | 0.7686 | 0.7992 | 9.3° | 9.3° |

(Lines through 0.2177 at 0° on level 6 and a 4° row. Level 8: 4° and 8° settled after 131–132 iterations; 9° and 10° at the cap, window means 0.7694, 0.7644, 0.7691 and 0.7982, 0.7980, 0.7980, swinging ±1.9 % and ±3.7 % inside the last window. Against its own line −1.8 %, −4.0 %, −7.6 %.)

- **The rows past the bend rise with every level; the rows before it do not.** At 4° and 8° the three levels agree within 0.65 %. At 9°: +0.9 % and +1.0 % a level; at 10°: +2.5 % and +1.4 %.
- **"8.8° on levels 6 and 7" was half a coincidence of the line.** Level 7's own 4° row is 0.65 % above the other two, which steepens its line and takes a quarter of a degree off its 5 % point. On one line the fin reads 8.8°, 9.0°, 9.3°. This fin bends slowly (2 %, 4 %, 8 % below its line over two degrees), so its 5 % point moves 0.4° for 1 % in a row or in the line. The cambered fins on one line: gen-3 side 12.1°, 13.1°, 13.7°; narrow tip 8.0°, 8.9°, 9.8°.
- **Strips** (`strip-loads.txt`, run `flat-inside-L8y`): every strip within 3 % of the lattice at 9°; the strips at z/depth 0.65 to 0.85 are 5 % short at 9.2–9.3° (level 6: 8.2–8.8°) at 0.68, 0.75 and 0.71 of their limit, a strip lift of 0.99–1.06 (level 6: 0.95–0.99). By the rows alone (`share_brackets.py`) the most loaded strip holds at 0.738 and is short at 0.792 (at 0.765 with the row at 9.5°, in 2026-11-27: 0.7819, 6.1 % below its line); on level 6, 0.682 and 0.738.
- **So no fin of this record has a break angle that the level leaves alone.** The flat-inside fin has 16 to 24 faces on the radius of its outer noses on level 8 and still moves, so faces on the nose are not all of it. What every level also does is thin the wall cell (mean y⁺ 49, 39, 30 on this fin; 40, 34, 22 on the gen-3 side). Which of the two moves the break is not separated by anything run so far.
- **The differences hold better than the angles.** Gen-3 side over gen-2 side: 3.3°, 3.9°, 4.3° on levels 6, 7, 8 (3.3°, 4.0°, 4.4° on one line), in lift at the 5 % point ×1.43, ×1.49, ×1.50. Wide tip over narrow: 4.1°, 4.1°, 4.0° (4.1°, 4.2°, 3.9° on one line). Cambered over flat inside on the gen-2 planform: 0° (level 6), +0.7°, +0.95°.

#### Faces or wall cell: the narrow tip at two other speeds (2026-11-26 16:00Z, read 2026-11-27)

Every level halves the faces on the nose and the wall cell together. The speed moves the wall cell's y⁺ on a fixed mesh. The narrow-tipped gen-3 fin on the EPYC (`results-exact-L7y-gen3-tip035-5ms.json`, `results-exact-L8y-gen3-tip035-13ms.json`; the meshes of the 8.5 m/s runs to the cell; forecast `nose7-prediction.txt`, item 58):

| lift over the same mesh's 4° row | y⁺ | 8° | 9° | 10° | 11° | 5 % point |
|---|---|---|---|---|---|---|
| level 7, 8.5 m/s | 33 | 1.428 | 1.464 | 1.521 | | 8.6° (8.8° with this mesh's 0° row) |
| level 7, **5.4 m/s** | 22 | 1.430 | 1.445 (sinking) | 1.524 | | 8.6° |
| level 8, 8.5 m/s | 22 | 1.437 | 1.542 | 1.567 | | 9.6° (9.7°) |
| level 8, **13.3 m/s** | 32 | | 1.542 | 1.563 | 1.626 | 9.7° |

(5.4 m/s: 0.3271, 0.5916, 0.8459, 0.8551, 0.9015 at 0°, 4°, 8°, 9°, 10°; rows to 8° settled, 9° at the cap with window means 0.8674, 0.8596, 0.8551, 10° at the cap and steady. 13.3 m/s: 0.3287, 0.5967, 0.9198, 0.9326, 0.9705 at 0°, 4°, 9°, 10°, 11°; rows to 9° settled, the others at the cap and steady. 5 % points on the line through each run's 0° and 4° rows; the 8.5 m/s runs have no 0° row of their own, and the bracket gives them with the other speed's.)

- **A mesh keeps its break whatever the speed.** Level 7 brought to level 8's y⁺ breaks where level 7 does; level 8 brought to level 7's y⁺ breaks where level 8 does. The last settled row of each mesh is the same at both speeds to 0.1 % (1.430 against 1.428; 1.542 against 1.542), and the lowest pressures there to 2 %. Strips (`strip-loads.txt`, runs `gen3-side-tip035-L7y-5ms`, `-L8y-13ms`): every strip within 5 % of the lattice at 8° on level 7 and at 9° on level 8, short one degree on, at both speeds.
- **"The wall cell alone" is out** (it had 9.1–9.3° and 9.05–9.35°). **So is "the faces, shifted by the section table's Reynolds trend"** (8.1–8.4° and 10.1–10.3°): the table has the strips' limits 5 % lower at 5.4 m/s and 5 % higher at 13.3 m/s, half a degree each way, and the settled rows show none of it.
- **Two readings are left, and no speed can part them**, because on a fixed mesh y⁺ and the Reynolds number are one knob. (i) The mesh's own spacing sets the break, and this recipe has neither a y⁺ effect nor a Reynolds trend there. (ii) A y⁺ effect of half a degree and the table's Reynolds trend cancel, both ways. (i) asks for less; under (ii) layers at a set y⁺ would take half of the level's degree away, under (i) nothing.
- **What it settles.** The level's degree is not y⁺ alone. And on a fixed mesh this recipe's break carries no Reynolds trend over a factor of 1.57 either way, where the resolved-wall sections of the table have 5 %. Shares of the table's limit, compared between strips of different chord, therefore carry a Reynolds term the simulation does not show: between the twins it is 4 % (limits 1.52 and 1.58 at their most loaded strips), which makes their gap in strip lift larger than their gap in share (held at 1.37 on the wide tip, let go by 1.27 on the narrow one).

#### The tunnel fin on level 8: it holds at 14° and is gone by 14.5° (2026-11-27, 09:49Z and 10:49Z)

EPYC, `results-exact-L8y-bw04.json` (plan `plan-exact-bw04-L8.json`): 2 050 432 cells, no flagged faces, snap residual 0.35 µm, mean wall y⁺ 23 (0.3 to 65); the step peaked at 4.8 GiB. Forecast: `nose7-prediction.txt`, item 59 (its first alternative, given 11 in 20: met).

| tunnel fin, 7 m/s | 4° | 13° | 14° | 15° | 5 % below its line at |
|---|---|---|---|---|---|
| level 6 | 0.4447 | 0.9496 | swings: window means 0.94–1.01 | 0.89 | about 14° |
| level 7 | 0.4465 | 0.9508 | falls from 0.98 to 0.86 inside its last window | not run | between 13° and 14° |
| **level 8** | 0.4450 | 0.9499 | **1.0052**, steady (1.002–1.007) | 0.998, 0.967, 0.954 over three windows (0.858–1.019 inside the last) | **between 14° and 14.5°**: the row at 14.5° (item 60) swings about 8 % below its line (0.983, 1.018, 0.910; 0.821–1.022) |
| level 8 against the line through 0.2135 and its own 4° row | | −1.7 % | −1.8 % | −7.7 %, −10.6 %, −11.8 % | |
| level 6, volume refined | 0.4429 | 0.9447 | 1.003 | 1.042–1.053 | 16.1° |
| tunnel [BW04], against its stated line | | on it at 12° | −6.3 ± 3.5 % | (16°: −8.7 %) | about 13.6°; 13.0–14.7° over the reading error of the figure |

(13° settled after 168 iterations; 14°, 14.5° and 15° ran to the cap.)

- **To 13° the level changes nothing**: 0.9496, 0.9508, 0.9499 on levels 6, 7, 8.
- **At 14° level 8 holds where level 6 swung and level 7 fell**, 1.8 % below its line and at the lift the refined volume had on level 6 (1.003). At 14.5° and 15° it is gone, where the refined volume still carried 1.04–1.05 at 15°. So this fin moves with the level as the gen-2 side does, by a few tenths of a degree, and the surface level and the volume are two separate things to it. They have not been run together.
- **Beside the tunnel.** The tunnel's fin is 6.3 ± 3.5 % below its line at 14°; level 8 holds 4.5 % more than that, 1.3 times the reading error. In angle the recipe on level 8 is 0.4–0.9° later than the tunnel's central reading and inside what the figure allows (13.0–14.7°). **On no mesh of this record is the recipe early on this fin**: about on it as meshed on levels 6 to 8, 2.5° late with the volume refined.
- **Strips** (`strip-loads.txt`, run `bw04-L8y`): at 14° every strip inboard of z/depth 0.8 is within 2 % of the lattice. By the rows (`share_brackets.py`) the most loaded strip (z/depth 0.76, table limit 1.53) holds at 0.698 of its limit, a strip lift of 1.07, and is short by 0.716 (1.09) in the row at 14.5°. Level 7: 0.663 held at 13°, 0.698 not held at 14°.
- **The two flat-inside fins on level 8 let go at one strip lift, not at one share** (half-degree rows on both, item 60, in 2026-11-27 10:49Z: the tunnel fin at 14.5° as in the table; the gen-2 side at 9.5° carries 0.7819, 6.1 % below its line, window means 0.786, 0.785, 0.782, with its strips at z/depth 0.76 and 0.85 at 0.81 and 0.90 of the lattice). Most loaded strip, z/depth 0.76 on both:

  | | held | short by | table limit | in strip lift |
  |---|---|---|---|---|
  | tunnel fin (t/c 0.090, strip chord 59 mm, 7 m/s) | 0.698 (14°) | 0.716 (14.5°) | 1.53 | 1.07 to 1.09 |
  | gen-2 side (strip chord 39 mm, 8.5 m/s) | 0.738 (9°) | 0.765 (9.5°) | 1.42 | 1.05 to 1.09 |

  The brackets in strip lift overlap; in share of the table's limit they are apart by 3 % at the least. The 8 % the table puts between the two limits (thicker section, larger chord) is not in the recipe's rows. "Faces or wall cell" above found the same of the table's Reynolds trend on one fin at three speeds. I had leaned to neither one lift nor one share (9 in 20).

#### The recipe against the two measured round-nosed blades: early on both (2026-11-26)

Both measured blades with a round symmetric nose are now on the recipe (level 6 as the fins; records `../../zarruk/knee/` and `../../smith2021/knee/`, forecasts items 42, 43, 48, 49), beside the tunnel fin:

| measured blade | lift 5 % below its line in the tunnel | this recipe, level 6 | volume refined | level 7 |
|---|---|---|---|---|
| tunnel fin [BW04], flat inside, 25° of sweep | about 13.6° (13.0–14.7° over the figure's reading error) | about 14° | 16.1° | on its line to 13°; level 8: between 14° and 14.5° |
| NACA 0009 foil of [Zar14], unswept, Re 0.6·10⁶ | 10.5° | 9.0° | stalled at 10° as before | a quarter of a degree later than level 6 (9.45° against 9.2° on lines through the 8° rows; tunnel 10.6° on that construction) |
| NACA 4409 wing of [JS37], unswept, aspect ratio 6, Re 0.65·10⁶ *(2026-11-30, `../../js37-wing/`; its levels 5, 6, 7 have the nose faces of a fin's 6, 7, 8)* | between 8.3° and 12.4°, the test has no angle between (11.3° on a curve through its points) | 10.9° on its level 6; held to 11.9°, fallen by 12.4°, where the wing carries on to a maximum at 16.5° | not run | its level 7: the same within 0.4 %; its level 5 has fallen by 10.9° |
| short NACA 0012 blade of [Smi21], unswept, a fin's size, Re 1.0·10⁶ | 21.4° | within 2 % of the measured lift at 12°, let go at 13° (lift 10 % under, drag 42 % over), 0.51 against 0.81 at 16° | not run | stalled at 16° as on level 6 (0.50) |

- **The recipe is early on both round-nosed blades and on or late on the flat-inside fin.** On the NACA 0012 blade the suction peak goes first at mid-span, between 12° and 13°, where the load is highest (not at the ceiling); at 16° every strip has lost it, and from a uniform start the solver passes through the attached state at the measured lift before it leaves it. That is `docs/CFD-BENCH.md`'s gate 3 (wall functions lose a third of a NACA 0012's maximum lift in 2-D) on a blade of a fin's size, where the bench record expected the low aspect ratio to dilute it.
- **Finer is nearer the tunnel on the one measured blade run at two levels.** The [Zar14] foil on level 7 is 1.0 %, 2.1 % and 7.3 % short of the measured lift at 8°, 9°, 10°, against 2.7 %, 5.0 %, 11.5 % on level 6: attached at 9° where level 6 has begun to let go, stalled at 10° on both. One level closes about a fifth of the gap. This withdraws the last sentence of the level-8 section above.
- **By strips: what the recipe's strips carry where they let go, against what the section carries in a turbulent stream** ([JS37], section maximum at test Reynolds numbers of 1.7–6.6·10⁵; strip lifts from the surface pressure on the tunnel blades and from the lattice at the row where a strip is first 5 % short on the fins, `strip-loads.txt`):

  | section, blade | recipe: strip lift where the first strips let go | measured section maximum | recipe over measured | the tunnel's own blade by the same count |
  |---|---|---|---|---|
  | NACA 0012, [Smi21] short blade | 0.63–0.68 (level 6) | 0.91–1.18; 1.07 in [SK81] | 0.53–0.75 (0.59–0.64 against [SK81]) | 1.06 at its stall: 0.9–1.16 |
  | NACA 0009, [Zar14] | 0.62–0.71 (level 6), 0.73–0.77 (level 7) | 0.86–0.88 | 0.72–0.83, 0.85–0.89 | 0.86–0.88 at its stall: 1.0 |
  | symmetric 8 %, gen-2 planform | 0.66–0.70 (level 7) | NACA 0009: 0.86 | about 0.8 | no measured blade |
  | NACA 4409, [JS37] wing *(2026-11-30)* | by rows: held at 1.22, gone half a degree on (its levels 6 and 7; 1.11 on its level 5) | 1.29 at this Reynolds number | 0.94–0.95 | 1.29 at its maximum: 1.0, and no fall after it |
  | cambered 8.3 %, camber 4.5 %: gen-3 side | 1.18–1.28, 1.26–1.34, 1.29–1.39 (levels 6, 7, 8) | NACA 4409, the nearest: 1.23–1.29 | 0.94–1.02, 1.0–1.07, 1.02–1.10 | none |
  | the same section on the gen-2 planform | 1.01–1.08, 1.03–1.10, 1.11–1.19 | 1.23–1.26 | 0.81–0.86, 0.82–0.88, 0.89–0.95 | none |
  | the same, narrow-tipped gen-3 fin | 1.01–1.05, 1.09–1.20, 1.17–1.22 (levels 6, 7, 8) | 1.23–1.26 | 0.81–0.84, 0.87–0.96, 0.93–0.99 | none |
  | flat inside 9.2 %, gen-2 side | 0.95–0.99 (level 6), 0.99–1.06 (level 8) | none measured | | tunnel fin, its kind: on or late |
  | flat inside 9 %, tunnel fin | by rows on level 8: held at 1.07, short by 1.09 (gen-2 side by rows: 1.05, 1.09) | none measured | | itself: on or late |

- **What stands of the record's angles.** The flat-inside fins: the gen-2 side's 8.8° is the same on levels 6 and 7 and on the refined volume *(level 8, in later the same day: 9.3°; it moves a quarter of a degree a level on one line)*, and a measured fin of its kind is beside it, on or late. The symmetric blades (9.4–9.8° on level 7) are **lower readings**: the recipe's symmetric strips let go at 0.63–0.77 whatever the thickness from 8 % to 12 %, where measured sections gain with thickness, and both measured blades are early.
- **For the cambered section the direction is not known** *(this replaces "lower readings" for all round-nosed fins, written here earlier the same day)*. Its strips let go at 0.8–1.1 of the nearest measured section's maximum, more with every level, and the gen-3 side on levels 7 and 8 stands at 1.0–1.10: where the two measured blades stall in their tunnel by the same count (0.9–1.16), and above where the recipe has those blades (0.53–0.89). So the gen-3 side's 12.7–13.6° is not shown to be early; it may be at the upper edge. What is missing to say more: a measured blade with this section, the section itself in a tunnel (the NACA 4409 is a neighbour, not it), and what 26° of sweep takes. *(2026-11-30: the measured NACA 4409 wing is in, next section. The recipe is not late on it anywhere, and it lets the wing's root go at a strip lift of 1.22 where the gen-3 side's most loaded strip, nearly the same section, holds 1.37. Sweep takes nothing, item 57.)*
- **The gen-3 side's hold over the gen-2 side** is 3.3°, 3.9° and 4.3° on levels 6, 7 and 8 in the recipe *(this said 4.8° on level 8 until the gen-2 side's own level-8 run came in: 9.3°, not 8.8°)*. The gen-2 end of it moves a quarter of a degree a level, the gen-3 end 0.6–0.9°. The gen-3 end has two readings within 10 % in strip lift of each other (the recipe; a strip at its neighbour section's measured maximum), which is about two degrees of blade angle either way, and no sweep discount in either.
- **For the strip criterion:** this simulation cannot be the anchor of a round nose's break. The measured blades can ([Zar14] and [Smi21] stall about where their most loaded strip reaches the maximum measured for the section alone: 0.88 for the NACA 0009 in [JS37]; 1.07 in [SK81] and 1.18 in [JS37] for the NACA 0012), with the tunnel fin for the flat-inside kind and sweep. `bladehydro.knee`, `HOLD_FLOOR_KNEE`, the hold anchor and the quiz's hold scale are unchanged; they change together or not at all. *(2026-11-30: on the measured cambered wing the criterion's mark, 0.606 of the table's limit, falls near 7.8°, where the measured lift begins to leave its line; next section.)*

#### The measured cambered wing: the recipe follows its bend, then falls where the wing does not (2026-11-30)

The NACA 4409 wing of [JS37] (rectangular, aspect ratio 6, a turbulent tunnel, test Reynolds number 646 000) on the recipe at three levels; record, rows and strips in `../../js37-wing/`, forecasts under item 61. Its section is the gen-3 side's kind: at that fin's most loaded strip the section has t/c 0.092 and 4.5 % of camber, the wing 0.09 and 4 %.

| free-air angle | 4.2° | 8.3° | 10.4° | 10.9° | 11.4° | 11.9° | 12.4° | 16.5° |
|---|---|---|---|---|---|---|---|---|
| measured wing (ranges: between its test angles) | 0.605 | 0.894 | 1.015–1.023 | 1.044–1.052 | 1.074–1.080 | 1.103–1.107 | 1.134 | 1.210 |
| recipe, its level 6 | 0.624 | 0.930 | 1.054 | 1.076 | 1.095 | 1.114 | fallen | fallen |
| recipe, its level 7 | 0.619 | 0.925 | 1.050 | 1.072 | 1.092 | 1.110 | fallen | fallen |
| recipe, its level 5 | 0.613 | 0.897 | 1.011 | fallen | | | fallen | fallen |

- **To 11.9° the recipe is the measured wing within 4 %**, bend included: both leave their line from 8°, and the 5 % point is 10.9° in the recipe against "between 8.3° and 12.4°" in the tunnel.
- **The fall that follows is the recipe's alone.** Its 12.4° row is at the iteration cap and swinging, a sixth under the row before. The wing carries 1.134 at 12.4° and rounds over 1.21 four degrees later, with no fall to 24°. The recipe's highest held lift is 8 % under that maximum, its most loaded strip 5 % under the measured section maximum (1.22 against 1.29). This is the measured case behind the record's rule that rows past a break say nothing of how a blade lets go.
- **So on no measured round-nosed blade is the recipe late:** early on the two symmetric ones, on the tunnel's 5 % point and short of its maximum here. Only the flat-inside tunnel fin has it on or late. *At the wing's second test Reynolds number, 329 000 (item 62, in 2026-11-30), this is not shown: the recipe does not move with the Reynolds number (rows 1.2–1.4 % lower, the same break, 5 % point 10.8°) and the measured wing does (about a degree earlier), so the recipe is 3.5–5 % above the wing from 10.4° to 11.9° and its 5 % point about half a degree after the fitted one, inside the tunnel's bracket. `../../js37-wing/README.md`.*
- **Two levels agree here.** Its levels 6 and 7 (5.7 and 11.4 faces on the nose radius) are within 0.4 % row for row and fall in the same half degree; level 5 (2.9 faces) falls 1–2° earlier. The fins still moved 0.3–0.9° at the same step.
- **The same recipe lets nearly the same section go at two strip lifts.** The wing's root holds 1.22; the gen-3 side's most loaded strip on level 8 holds 1.37 (sweep 5°, 26° and 40° alike). Nor is it one pressure at the nose: the lowest pressure coefficient on the most loaded strips at the last row held is −4.1 on the wing and −5.8 to −7.1 on the three wide-tipped fins (−3.6 to −3.9 on the narrow-tipped one; single faces' values). The fins' rows stay on their line until the row before they fall; the wing's bend first, as the measured wing's do. What the planform does to a strip is in neither count, and "one strip lift" (the two flat-inside fins, level 8) does not carry from a fin to a wing.
- **The section table is on the other side of the tunnel.** Its limit for this section is 1.61, 25 % above the measured maximum; the recipe's strip lets go at 0.76 of it, the wing reaches its maximum at 0.80 of it.
- **The criterion's mark is the measured onset.** The most loaded strip reaches 0.606 of the table's limit (a strip lift of 0.98) at a wing lift of 0.86, near 7.8°: the measured wing is on its line at 4.2° and 1.8 % below it at 8.3°. The mark was fitted on the tunnel fin, a flat-inside low-aspect blade; this is a cambered section on a long wing, with nothing fitted.

#### A measured aspect-ratio series: the count's planform trend holds on square tips and over-rates rounded ones (2026-11-30)

No simulation. [Zim33] measured the maximum lift of Clark Y wings from aspect ratio 6 down to 0.5 in one tunnel, with three tips: cut square, a rounded edge on the same rectangle, and round in plan (a half disc of the chord's diameter on each end). The knee rule has no planform term of its own: one strip limit, and the lattice's load distribution says which strip gets there first. On a wing of one section, the wing lift at which the most loaded strip reaches any fixed strip lift is that limit divided by (peak strip lift / wing lift). Its trend with the planform is therefore the lattice's alone, and can be read against the measured series whatever the limit is. `zim33_series.py`; forecast under item 63. Every figure is relative to the square-tipped wing of aspect ratio 6 (measured maximum 1.240; root strip over wing lift 1.187 in the lattice).

| aspect ratio, both halves | 3 | 2 | 1.5 | 1.25 | 1.0 |
|---|---|---|---|---|---|
| square tips, measured | 0.966 | 0.932 | 0.903 | 0.911 | 1.065 |
| the count on the rectangle | 0.960 | 0.946 | 0.940 | 0.938 | 0.936 |

| rounded tips | edge 3.15 | edge 2.15 | edge 1.65 | plan 3.23 | plan 2.24 | plan 1.74 |
|---|---|---|---|---|---|---|
| measured | 0.919 | 0.869 | 0.815 | 0.988 | 0.958 | 0.948 |
| the count (by the root strip) | 0.963 | 0.948 | 0.942 | 1.029 | 1.055 | 1.095 |
| count over measured | +5 % | +9 % | +16 % | +4 % | +10 % | +16 % |

- **On square tips the count falls with the aspect ratio as the measured wings do, from 6 down to 2:** within 0.6 % at 3 and 1.5 % at 2. At 1.5 the measured wing has lost 4 % more than the count. Below 1.25 the measured maximum rises (to 1.85 on the round planform) and the lattice has none of that. The bench's fins are at 3.0 (the tunnel fin) to 4.9 with their image.
- **Rounded tips carry less than the count says, the same on both kinds, and more the shorter the wing:** 4–5 % at aspect ratio 3.2, 9–10 % at 2.2, 16 % at 1.7. Against the square tip of the same aspect ratio, the rounded edge loses 5 %, 7 % and 11 % of measured maximum lift. The round planform gains 2–3 % where the count gives it 7 %, 11 % and 16 % (it takes lightly loaded area off the ends, so the root strip carries less of the wing's lift).
- **The report has no rounded wing of aspect ratio 6.** How much of the 4–5 % at 3.2 is the tip and how much the aspect ratio it cannot say; every fin has a rounded tip.
- **It is the sign of the narrow-tip over-rating the meshes showed** (the criterion keeps 0.86 of the force on the tip-0.35 fin where the meshes keep 0.76–0.79). That rested on the simulation alone. Here a measured series says the same of a different change: a wing with less tip carries less than the count of its inboard strips says. The series has no taper, so it is not a test of that lever.
- **For what item 61 left open** (the recipe holds a strip lift of 1.37 on the gen-3 side and 1.22 on the wing's root): the measured series gives no ground for a strip to hold more on a wing of aspect ratio 3 to 5 than on one of 6. If the recipe's difference is real it is the taper, the sweep or where the strip sits; otherwise it is the recipe's.
- **What the comparison assumes.** The measured figure is the wing's maximum lift, the count is the first strip at a limit; they are compared as ratios to one wing, as if the gap between the two were the same along the series. The reference wing ran at 609 000 and the short ones at 860 000 (the report holds this does not affect its comparison). The round tips' outer part is not the Clark Y, and the Clark Y is not one of the generator's sections.
- **The lattice's last strip on a tip that closes as a square root is not settled with the strip count** (0.85, 0.88, 0.74 of the wing's lift on 12, 24 and 40 strips at aspect ratio 2.24). On the bench's fins the last three strips carry 0.4–1.06 against peaks of 1.20–1.41 at 0.55–0.80 of the depth on all three lattices, so no knee in this record sits there.

*The recipe on the NACA 4409 wing at aspect ratio 3 (item 64, 2026-11-30, `../../js37-wing/`):* the short wing's root strip holds between 1.09 and 1.20 before the wing breaks (between 12.4° and 14.4°; a bracket), against 1.22 on the long wing. So the recipe, like the measured series, gives a strip no more at a fin's aspect ratio than on a wing of 6. One same-level pair, the recipe against itself.

#### The thin symmetric blades on level 7: later by a degree, and a bend rather than a break (2026-11-26)

EPYC, exact surface: `results-exact-L7y-sym-tc066.json` (1 306 247 cells, snap residual 0.74 µm, y⁺ 39) and `results-exact-L7y-sym-tc050.json` (1 367 727 cells, 0.78 µm), no flagged faces. Forecasts: items 27 and 28. Lift against each polar's line through the origin and its 4° row:

| | faces per nose radius at z/depth 0.76 / 0.85 / 0.92 | 6° | 7° | 8° | 9° | 10° | 11° | 12° | 5 % below at | on level 5 |
|---|---|---|---|---|---|---|---|---|---|---|
| t/c 0.050, level 7 | 1.07 / 0.96 / 0.86 | +0.6 % | +0.7 % | −0.8 % | −3.2 % | −7.2 % | | −15.4 % | 9.45° | 8.0° |
| t/c 0.066, level 7 | 1.70 / 1.58 / 1.41 | | +0.1 % | −2.3 % | −2.8 % | −5.5 % | −8.8 % | −12.0 % | 9.8° | 8.55° |
| t/c 0.080, level 7 (above) | 3.19 / 2.77 / 2.45 | | | −0.4 % | −1.3 % | −6.9 % | | | 9.7° | 8.5° |

- **The three thicknesses still let go within 0.4° of one another, 1.2–1.4° later than on level 5.** Part of the thin blade's move is its line: its 4° row is 2 % lower on level 7 (0.2597, 0.2566, 0.2544 on levels 5, 6, 7), and on level 5's line the level-7 rows give 8.9°. Rows from 6–8° up run to the cap; their window means hold within 1 % and they swing by 1–9 % inside a window (`nose7-prediction.txt` has them).
- **Against the forecasts:** t/c 0.066 lands between the two alternatives, nearer "the level-5 polar was the surface and the mesh" (5 % point later than 9.5°; lift 0.597 and 0.634 at 10° and 11°, just under its 0.60 and 0.64). t/c 0.050: the angle is later, the lift at 12° (0.646) is where level 5 had it (0.641).
- **These blades bend, they do not drop** (`strip-loads.txt`, runs `sym-tc050-gen2-planform-L7y`, `sym-tc066-gen2-planform-L7y`). From 6–7° the outer noses lose their suction peak one strip after the other (t/c 0.050 at z/depth 0.76: lowest pressure −3.4 at 6°, −2.4 at 7°; at 0.65: −4.7 at 7°, −3.0 at 9°) while the same strips go on carrying 1.0–1.2 of the lattice's lift. [Gau57] puts sections this thin with the thin-airfoil stalls, whose measured curves bend where a bubble forms at the nose and go on rising; the simulation has no bubble, so the likeness is of the curve's shape only.
- **Still short of faces**: 0.9–1.7 on the nose radius of the strips that go first, where the t/c 0.080 blade has 2.5–3.2 and the [Zar14] foil eight. With the section above, lower readings.
- **The two section tables, not refereed by this.** At 11–12° the shipped table is 2–3 % under these rows (0.622 against 0.634 at 11° on t/c 0.066; 0.625 against 0.646 at 12° on t/c 0.050) and the rebuilt one, which holds the section's lift behind its end, 5–7 % over (0.664, 0.693). Up to 10° the rebuilt table is within 3 % of the t/c 0.050 rows. But the rows that tell the tables apart are past the 5 % point, where this recipe was 37 % under the measured blade of [Smi21]. The rebuilt table stays unshipped; what a thin section holds behind its end goes to the measured sections ([JS37] has the NACA 0009 in a turbulent stream, with the kind of its peak).

#### The blades by Gault's ordinate (2026-11-25, 10:12Z): a reading of a correlation, not a result

[Gau57] sorts some 700 section stalls measured in quiet two-dimensional tunnels by two numbers: the Reynolds number and the height of the suction side above the chord line at 1.25 % chord. Below an ordinate of about 1.7 % at Re 10⁶ (reaching 2.2 % at 0.7×10⁶) the stall is the nose's, by a laminar bubble (thin-airfoil stall; leading-edge stall from Re 10⁶ up); above about 2.4 % it comes from the trailing edge. Our blades on it (base sections from `fingen.foil`, which gives his Table I values for the NACA 0009 and 0012):

| blade | suction side at 1.25 % chord | Re at the root | [Gau57], quiet stream | 5 % point moved by level 7 | by the refined volume |
|---|---|---|---|---|---|
| symmetric t/c 0.080, gen-2 planform | 1.26 % | 1.0×10⁶ | nose (thin-airfoil stall) | +0.7° | not run |
| NACA 0009 blade of [Zar14] | 1.42 % | 0.8×10⁶ | nose (thin-airfoil stall; his points at 1.41 % at 0.7 and 1.0×10⁶) | +0.25° (in 2026-11-26) | no (stalled at 10° on both) |
| gen-3 side, cambered (both tip widths) | 1.77 % | 0.84×10⁶ | on the border: between his last thin-airfoil stall (1.68 %) and first trailing-edge stall (1.83 %) at 10⁶, the two interleaved at 0.7×10⁶ | +0.6°, +0.6–0.7° | no |
| NACA 0012 blades of [Smi21] | 1.89 % | 1.2×10⁶ (the runs at 10⁶ on the mean chord) | nose: leading-edge stall at 10⁶, thin-airfoil stall at 0.7×10⁶ | short blade: stalled at 16° on level 6 (tunnel 21.4°); level 7 running | not run |
| tunnel fin [BW04], flat inside | 2.84 % | 0.67×10⁶ | trailing edge | no (to 13°) | +2° |
| gen-2 side, flat inside | 2.91 % | 1.0×10⁶ | trailing edge | no | no |

The fins' outer strips run at a fifth to a half of the root's Reynolds number, below the chart's lowest row (0.7×10⁶), where its trend is for the bubble kind of stall to reach ever blunter noses. The chart is for smooth sections in a stream "of very low turbulence"; the sea is neither, and the author calls the ordinate's success "fortuitous".

- **The two groups the mesh checks separated are the chart's two sides.** Every blade whose break moved with the faces on its nose has an ordinate of 1.3–1.8 %; the two that did not have 2.8–2.9 %. "Round nose against cornered nose" (above) can be said with a number: the flat-inside section carries its whole thickness on the suction side, so at 1.25 % chord it stands as high as a NACA 0018.
- **Both measured symmetric blades stall by a mechanism the simulation does not have.** [Smi21] says so of its own blades (a bubble bursting); the chart puts the [Zar14] foil with the thin-airfoil stalls, and its measured curve has that kind's mark, a kink at 4.5–5.5° long before the peak. The simulation is turbulent from the nose: no bubble forms in it. On these two blades a hit or a miss in the break's angle is therefore not a verdict on the recipe's breaks on the fins; what they do test is the lift below the break, the lattice's loading, and whether the simulated nose is resolved. The tunnel fin, a trailing-edge kind by its ordinate, is the one measured blade whose kind of stall the simulation shares. *(2026-11-26: both blades are now run, and the recipe is early on both, by 1.2–1.5° and by more than five degrees. A missing bubble would make a simulation that is turbulent from the nose hold on longer than a quiet tunnel, not let go sooner, so the misses are not the bubble's: the recipe does not carry the suction peak of a round symmetric nose. Section below.)*
- **Correction to "the measured shares go with the nose"** (`../../smith2021/lattice.md`, and the entry of 2026-11-24): by this ordinate the tunnel fin has the bluntest suction side of the three measured blades and the smallest share (about 0.7, against 0.76–0.84 and 0.81–0.97). What orders the three is the kind of stall: a trailing-edge stall leaves its line early and slowly, a nose stall stays on it to the end. The three shares were not read at one kind of point either (the fin's where its lift leaves the line, the other two at their stall); they go onto one definition before anything is built on them.
- **An exposure of the gen-3 section, to be checked and not yet a finding.** Its hold over the gen-2 side (12.7° against 8.8° at level 7) rests on the section that is in the transition-sensitive part of the chart and whose break still moves with the mesh; the gen-2 number rests on the insensitive kind, with a measured fin of that kind beside it. No measured blade of the gen-3 kind in a turbulent stream is in the record.

#### Level 7 as it was meshed: a volume threshold that did not scale (found 2026-11-24, 13:45Z)

The tunnel fin's level-7 run (item 26) stopped in its first row: the mesher ended "with 828882 illegal faces" and the solver diverged. That sent me to the mesher's logs of every exact-surface mesh, which I had not read for the level-7 ones.

The recipe's `minVol` was 1e-13 m³: the smallest volume the mesher accepts for the pyramid from a face to its cell's centre. It is an absolute number, and the mesh scales with the fin's base chord. An untouched cube of edge a has pyramids of a³/6.

| mesh | finest cell | its pyramid over the threshold | faces flagged at the end | what the last snapping move still wanted, mean / largest |
|---|---|---|---|---|
| gen-2 side, level 6 | 0.193 mm | 12 | none | 0.3 µm / 13 µm |
| symmetric t/c 0.080, level 6 | 0.193 mm | 12 | none | 0.3 µm / 24 µm |
| gen-3 side, level 6 | 0.163 mm | 7.3 | none | 0.4 µm / 55 µm |
| tunnel fin, level 6 | 0.156 mm | 6.4 | none | 0.4 µm / 63 µm |
| **gen-2 side, level 7** | 0.096 mm | 1.5 | none | **3.8 µm / 91 µm** |
| **symmetric t/c 0.080, level 7** | 0.096 mm | 1.5 | none | **5.4 µm / 95 µm** |
| **gen-3 side, level 7** | 0.082 mm | 0.91 | **715 693** (12 over 65° of non-orthogonality, 20 collapsed) | 0.2 µm / 7 µm |
| **tunnel fin, level 7** | 0.078 mm | 0.79 | **828 882** (6 and 23); solver diverged | 0.2 µm / 3 µm |
| **gen-3 side, level 8** (probe) | 0.041 mm | 0.11 | **3 115 616** (29 and 26); solver diverged | |

- **Below the threshold every finest cell is an error before snapping starts** (760 836 faces on the gen-3 fin). The mesher accepts a snapping move when it leaves no more errors than it began with, so its quality control is switched off: the surface is snapped in full, and the few dozen cells that the snap collapses or skews pass with the rest. The gen-3 fin's solver ran on them; the tunnel fin's and level 8's did not.
- **Just above it the mesher refuses the snap instead.** With the threshold at two thirds of a cube's pyramid, a move that squeezes a finest cell by a third fails the check and is scaled back, to nothing where it has to be (a scaling of zero appears 25 times in the gen-2 side's log and never in the gen-3 fin's). The mesh ends "without any errors" and part of its surface is not on the fin: ten times the level-6 meshes' residual on average, a whole cell at most. Where on the blade those points are, I have not looked.
- **So no level-7 result in this record stands as it was read**: not the thick symmetric blade's agreement of levels 6 and 7 (9.0° and 9.1°), not the gen-2 side's (8.8° and 8.7°), not the gen-3 side's later break (13.0–13.1° against 12.1°). What I told Tobias at 11:50Z, that levels 6 and 7 end without flagged faces, was wrong for the gen-3 fin. **Level 6 is not touched by this**: the threshold is 8–16 % of its finest cells' pyramids, all four meshes end clean and are on the surface to under half a micrometre on average.
- **Fixed in finGenerator-cfd** (`fincfd.case._min_vol`): a fifth of the finest cube's pyramid, and never above 1e-13, so every mesh up to level 6 is written as it was. The polar driver now prints and files what the mesher says of each mesh (`mesh` in a results file: cells, flagged faces and the failed checks, what the last snapping move still wanted).
- **Rerun with it** (`nose7-prediction.txt`, items 34–38): the tunnel fin, the gen-2 side, the gen-3 side and the thick symmetric blade on level 7; the gen-3 side on level 8 if its mesh is then clean. The thin symmetric blades (items 27, 28) and the first swap on level 7 (item 22″) had not started and get the fixed threshold.

#### Strip loads of the three fins (2026-11-24)

`strip-loads.txt`, runs `gen3-side-sliders-L6x`, `flat-inside-L6x`, `bw04-L6x-laptop` (level 6, exact surface). Prediction: `nose7-prediction.txt`, item 21.

| the strip is 5 % short of the lattice at | z/depth 0.38 | 0.52 | 0.65 | 0.76 | 0.85 | 0.92 |
|---|---|---|---|---|---|---|
| gen-2 side: blade angle | 10.3° | 9.7° | 8.8° | 8.2° | 8.6° | 9.5° |
| lattice strip lift there | 0.87 | 0.92 | 0.97 | 0.99 | 0.95 | 0.85 |
| share of the section's limit | 0.55 | 0.60 | 0.66 | 0.70 | 0.68 | 0.62 |
| gen-3 side: blade angle | 12.7° | 12.2° | 12.1° | 11.7° | 12.0° | 12.2° |
| lattice strip lift there | 1.17 | 1.25 | 1.28 | 1.18 | 1.08 | 0.97 |
| share of the section's limit | 0.72 | 0.78 | 0.81 | 0.75 | 0.69 | 0.63 |
| faces on the nose radius, gen-3 side | 3.2 | 2.7 | 2.4 | 2.3 | 2.1 | 1.8 |

- **Up to its last attached row each fin's strips are on the lattice**: within 1 % inboard on all three, 3–5 % short at z/depth 0.65–0.85 on the gen-3 fin at 11° and 12°. The two strips at the tip gain 10–80 % on the lattice as the angle rises, as on the symmetric blades.
- **The most loaded strip's share of its section's limit at the last attached row** (lattice, same mirror): tunnel fin 0.66 at 13° (0.70 at 14°, where its strips at z/depth 0.76 and 0.85 are the first to lose ground); gen-2 side 0.68 at 8° (0.74 at 9°); symmetric t/c 0.080 blade 0.70–0.72; **gen-3 side 0.81 at 12°**. The two flat-inside fins and the symmetric blade let go at one share, about 0.70, on planforms as different as the tunnel fin's and the gen-2 side's: the strip rule carries the planform. The cambered fin holds to 0.81 or more of a limit that is already the highest of the four (1.58 against 1.42 on the gen-2 side's strip). One share for every section, as `bladehydro.knee` has it, reads the cambered fin early by that ratio.
- **The gen-3 fin lets go all at once, the gen-2 side from the outside in.** On the gen-3 fin every strip from the root to the tip falls 5 % short within 11.7° to 12.8° of blade angle. On the gen-2 side the strips at z/depth 0.65–0.85 go at 8.2° to 8.8°, the ones inboard of them hold to 9.7°, 10.3°, 10.5°, and the root strip is not 5 % short at 11°. In the simulation that is the fall of lift on the one and the flattening on the other; these are rows past the break, which the tunnel fin shows this recipe does not get right (above). The lattice's strips alone do not show it: the angles at which the six strips from z/depth 0.38 to 0.92 reach a common share are spread over 3.7° on the gen-3 fin and 4.7° on the gen-2 side. Once the mid-span strips of the gen-3 fin go, their neighbours go with them.
- **Nose suction before letting go**, lowest pressure coefficient on the strips at z/depth 0.52–0.85: gen-3 side −3.6 to −4.2 (12°), gen-2 side −1.6 to −2.2 (8°), tunnel fin −1.9 to −2.4 (13°), symmetric blade −2.4 to −3.3 (8°). All on level 6, whose faces clip the peak (on the symmetric blade level 7 reads −5.2 where level 6 reads −2.8), so this compares fins only loosely. Both flat-inside fins let go at the same level.
- **A candidate for the flat-inside level, not tested:** the generator draws a right-angle corner where the flat face meets the outer surface at the nose (`fingen.foil`), and the 3-D surface has it. The table's flat-inside sections were run with that corner rounded to 0.5 mm (`../../section-tables/flat-corner/`: no difference at +2°; not compared at high angles), which is what a sanded print has. So on a flat-inside fin the simulation and the table's section do not have the same nose.
- **Nose loading is not the difference**: 1.02, 1.05, 1.09, 1.14 at z/depth 0.65 to 0.92 on the gen-3 planform, 1.03, 1.08, 1.14 at 0.76 to 0.92 on the gen-2 planform (`nose_loading.py`).
- **The face count uses the local section** (corrected 2026-11-24: it had used the base thickness; the gen-3 fin thickens to 1.16 of it at the tip, the gen-2 planform thins to 0.78). The gen-3 fin has 1.8–2.7 level-6 faces on the nose radius of the strips that let go, more than the symmetric blade on which levels 6 and 7 agreed (1.1–1.7). The gen-2 planform with the gen-3 foil has 0.8–1.4: that swap on level 6 is a lower reading until its level-7 run is in.
- **Run since, to take section and planform apart** (laptop, `~/bench-results/levers10`; `nose7-prediction.txt`, items 22–24 and what the strip picture forecasts for them): the gen-2 planform with the gen-3 section and the gen-3 planform with the gen-2 section are in ("The swaps" below); the gen-3 fin with its tip at 0.35 of the base is running. The tunnel fin on level 7 (item 26) failed in the mesher ("Level 7 as it was meshed"). The gen-2 side to 14° (item 25) was dropped: rows past a break.

#### Strip loads from the surface pressure

`strip_loads.py` sums the pressure on the fin patch of a saved row over the lattice's ten strips (`strip-loads.json`: every run; `strip-loads.txt`: the tables; `strip_loads_all.sh` makes both), and sets each strip beside the lattice's strip on table v1, run through its sections' ends.

Corrected 2026-11-24: the case sinks the fin 2 mm below the floor, and the strips were cut 2 mm too far inboard on the fin. With the stations right the numbers of this section moved by 0.03 at most, the face count at the nose is read at the nose of every strip, and the last strip is no longer empty. All runs were extracted again.

- **Until a strip lets go, the lattice has every strip's lift within 1–2 %** on the t/c 0.066 and 0.080 blades, at every angle and on every mesh (the t/c 0.050 blade's inboard strips run 2–5 % above the lattice from 5° on). The two strips at the tip are the exception: the one at z/depth 0.97 gains 5–15 % on the lattice as the angle rises, the last 15–50 %. The lift line of a blade is the sum of strips that each behave as the lattice says.
- **The strips that let go first are at z/depth 0.76 to 0.92**, by a collapse of the suction peak at the nose while the inboard strips' peaks go on rising. The lattice's strip lift where the simulation's strip is 5 % short:

| | z/depth 0.76 | 0.85 | 0.92 | what the section carries there at the end of its attached range |
|---|---|---|---|---|
| t/c 0.050, level 5 | 0.58 | 0.55 | 0.49 | 0.53–0.51 |
| t/c 0.050, level 6 | 0.57 | 0.44 | 0.47 | |
| t/c 0.066, level 5 | 0.61 | 0.48 | 0.46 | 0.71–0.68 |
| t/c 0.066, level 5, 5 m/s | 0.58 | 0.47 | 0.48 | |
| t/c 0.080, level 5 | 0.65 | 0.50 | 0.48 | 0.97–0.92 |
| t/c 0.080, level 6 | 0.63 | 0.57 | 0.50 | |
| t/c 0.080, level 7 | 0.71 | 0.66 | 0.68 | |

  The same level on three thicknesses, two meshes and two speeds is what a nose the mesh cannot see produces; level 7 lifts it at the two strips that go first. (Rows that swing are one instant of the swing: ±0.05 on these numbers.)
- **The suction peak itself was clipped.** Lowest pressure coefficient on the strips at z/depth 0.65–0.92 at 7°, before any of them has let go: −2.2 to −2.9 on level 6, −3.4 to −4.1 on level 7.

#### The swaps: section and planform taken apart (2026-11-24)

Level 6, exact surface, 8.5 m/s, on the laptop (`~/bench-results/levers10`). Predictions: `nose7-prediction.txt`, items 22–24 with the forecasts added under them.

| lift against the line through 0° and 4° | 7° | 8° | 9° | 10° | 11° | 12° | 5 % below at | lift there |
|---|---|---|---|---|---|---|---|---|
| gen-2 side (flat inside, t/c 0.092) | | −1.7 % | −5.7 % | −11.1 % | −14.6 % | | 8.8° | 0.75 |
| **gen-2 planform with the gen-3 section** (4.5 % camber, t/c 0.083; `results-swap-gen2-planform-gen3-section-L6.json`) | −0.5 % | −1.5 % | −6.3 % | −9.9 % | −12.0 % | −13.9 % | **8.7°** | 0.81 |
| **gen-3 planform with the gen-2 section** (flat inside, t/c 0.092; `results-swap-gen3-planform-gen2-section-L6.json`) | | −1.5 % | −2.5 % | −3.4 % | −4.2 % | −14 to −18 % | **11.1°** | 0.98 |
| gen-3 side (the same section on its own planform) | | −0.2 % | −0.6 % | −1.6 % | −3.0 % | −4.0 % | 12.1° | 1.07 |

- **On the gen-2 planform the cambered section breaks at the angle the flat-inside one does, 8 % higher in lift** (1 029 850 cells, mean wall y⁺ 45; rows to 8° settled, from 9° at the cap with window means within ±0.7 %). Neither of item 22's alternatives: not at the gen-2 side's lift (0.75), not above 0.85. The forecast from the gen-3 fin's share (0.81 of the section's limit: 9.3–9.8°) is missed by more than half a degree.
- **Strips** (`strip-loads.txt`, run `gen2-planform-gen3-section-L6x`): the ones at z/depth 0.76 and 0.85 are the first to be 5 % short, at 8.1° of blade angle, at 0.75 and 0.72 of their sections' limit and 5.6° and 5.0° of incidence. Between the flat-inside fins' share (0.70) and the gen-3 fin's (0.81).
- **A lower reading until level 7 is in.** This planform thins to 0.78 of its base thickness at the tip, so the cambered foil is t/c 0.067–0.072 on the strips that let go, with 0.8–1.4 level-6 faces on the nose radius (the gen-3 fin, which thickens to its tip, has 1.8–2.7 on a local t/c of 0.092). Queued behind the other two swaps.
- **Level 7 is in (2026-11-25 11:47Z; item 22″): 9.5° at a lift of 0.86, not 8.7° at 0.81.** Level 6 did not have this fin. The forecast from the gen-3 fin's share (item 22′: 9.3–9.8° at 0.86–0.90), missed on level 6, holds on level 7. Strips (`strip-loads.txt`, run `gen2-planform-gen3-section-L7y`): the ones at z/depth 0.76 and 0.85 are still the first, 5 % short at 8.4° of blade angle (level 6: 8.1°) at 0.76 and 0.74 of their sections' limit. With 1.6–1.9 faces on those noses this is itself a lower reading until level 8 (item 50, running).
- **Level 8 is in (2026-11-26 10:46Z; item 50): 10.25° at a lift of 0.90.** `results-swap-gen2-planform-gen3-section-L8y.json`: 1 820 779 cells, no flagged faces, snap residual 0.79 µm; 0.5539, 0.7992, 0.8577, 0.8888, 0.9205 at 4°, 8°–11°, against its line −0.6 %, −1.0 %, −4.3 %, −7.2 %. The rows to 9° settle (142–155 iterations); 10° and 11° run to the cap (window means 0.906, 0.909, 0.889, the last one lower; 0.928, 0.926, 0.919). The forecast (9.8–10.3° at 0.88–0.92; 9° within 2.5 % of the line) is met at its upper edge. The 4° rows of the three levels agree within 0.35 %, so the 5 % point is a sound measure on this fin: **8.7°, 9.5°, 10.25°, 0.8° and then 0.75° a level, with no sign of an end.** The first strips (z/depth 0.76 and 0.85) are 5 % short at 9.6° of blade angle (8.1°, 8.4° on levels 6, 7) at 0.83 and 0.80 of their sections' limit (0.75 / 0.72, 0.76 / 0.74), with 3.6 and 3.1 faces on the nose radius; their lowest pressure at 9° is −5.3 and −5.2 against −4.0 and −3.8 on level 7.
- **The share at which this section's strips let go follows the faces on the nose, not the planform.** The strip at z/depth 0.76, over every run of the cambered section (faces on its nose radius; share of its section's limit where it is first 5 % short):

  | | swap, level 6 | narrow tip, level 6 | swap, level 7 | gen-3 side, level 6 | narrow tip, level 7 | swap, level 8 | gen-3 side, level 7 | narrow tip, level 8 | gen-3 side, level 8 |
  |---|---|---|---|---|---|---|---|---|---|
  | faces per nose radius | 1.1 | 1.6 | 1.9 | 2.3 | 3.2 | 3.6 | 4.5 | 6.2 | 8.8 |
  | share of the limit | 0.75 | 0.69 | 0.76 | 0.75 | 0.79 | 0.83 | 0.80 | 0.81 | 0.82 |

  Under about three faces 0.69–0.76; from three up 0.79–0.83 on all three planforms. So "the share is not a constant of the section family" (0.70–0.75 on the gen-2 planform against 0.77–0.81 on the gen-3 one, level 6, below) was at least partly the narrow tips' smaller noses on one mesh. It is a share of the table's limit on a recipe that reads round noses early (above), so the number itself is not the fin's; what the row says is that the criterion's form, one share of the section's own limit, holds across planforms here once the nose has three faces. The narrow-tipped fin on level 8 (item 55, in 2026-11-26 13:54Z) fits the row: 0.81 with 6.2 faces. **But this row is one strip position, and the criterion reads the most loaded strip**, which on the gen-3 side is the next one in (z/depth 0.65) and holds 0.87–0.89 there. "The narrow tip on level 8" below has what that does to the form.
- **So the section is worth something in angle on this planform too.** On level 8: flat inside 9.3° at 0.78, cambered 10.25° at 0.90: +0.95° and ×1.16 in lift *(this said +1.45° and ×1.20, against the flat-inside fin's level-6 and level-7 angle, until its own level-8 run came in)*. On level 7: flat inside 8.8° at 0.75, cambered 9.5° at 0.86: +0.7° and ×1.14 in lift. On the gen-3 planform: 12.7° at 1.12 against 11.1° at 0.98 (the flat-inside swap on level 6 only; level 7 moved neither flat-inside fin it was run on): +1.6° and ×1.14. The planform with the cambered section: 9.5° to 12.7°, ×1.30. The criterion has the section at ×1.00 to ×1.02 and the planform at ×1.21 to ×1.24. The sentence below ("nothing in angle") was level 6's.
- **What it already says:** the section alone does not carry the gen-3 fin to 12°. On this planform the same foil is worth 8 % in lift and nothing in angle. The rest is the gen-3 planform and its thickness schedule: the outer sections there are a third thicker (t/c 0.092–0.096 against 0.067–0.072), and its wide tip keeps the outer strips' incidence lower at the same blade angle (7.7° at 12° of blade angle, where the gen-2 planform has 8.9°).

**The planform swap (in 2026-11-24, 13:36Z; item 23).** 1 169 314 cells, mean wall y⁺ 41. Lift 0.2808 and 0.5531 at 0° and 4°; 0.8128, 0.8715, 0.9290 at 8° to 10° (stopped settled after 176–194 iterations), 0.9868 at 11° (at the cap, steady to 0.0001); 12° swings (window means 0.944, 0.901, 0.912), 13° 0.87.

- **The planform carries most of it.** With the gen-2 side's flat-inside section the gen-3 planform breaks at 11.1° at a lift of 0.98 (317 N at 11°), against 8.8° and 0.75 on the gen-2 planform. Item 23's first alternative in lift ("near 1.0"), 0.4° before its range. The forecast from the flat-inside fins' share (item 23′: 9.6–10.2° at 0.89–0.93) is missed by a degree.
- **On level 6 the lift at the 5 % point comes apart into two factors** (level 7 since: the cambered section on the gen-2 planform 0.86 at 9.5°, on the gen-3 planform 1.12 at 12.7°; see above)**:**

| lift at the 5 % point (angle), level 6 | gen-2 planform | gen-3 planform | planform alone |
|---|---|---|---|
| flat inside, t/c 0.092 | 0.75 (8.8°) | 0.98 (11.1°) | ×1.31, +2.3° |
| 4.5 % camber, t/c 0.083 | 0.81 (8.7°) | 1.07 (12.1°) | ×1.32, +3.4° |
| section alone | ×1.08, −0.1° | ×1.09, +1.0° | |
| strip criterion, lift at its knee | 0.649 and 0.650 | 0.788 and 0.803 | ×1.21 to ×1.24; section ×1.00 to ×1.02 |

  The criterion has the planform's direction and two thirds of its size, and the section at nothing where the simulation has 8–9 %.
- **The share at which a strip lets go does not go with the section family alone** (`strip-loads.txt`, run `gen3-planform-gen2-section-L6x`). On this fin every strip is within 4 % of the lattice at 11°; the most loaded one (z/depth 0.65) is then at 0.77 of its section's limit and 7.0° of incidence. The same flat-inside family lets go at 0.70 and 6.0° on the gen-2 planform and on the tunnel fin. By planform, the first strip to go: gen-2 planform 0.70 (flat inside) and 0.75 (cambered); gen-3 planform 0.77 and 0.81. Each section's limit is already read at the strip's own thickness and Reynolds number, so this is something the lattice with its section table does not carry.
- **What differs between the planforms, as candidates and not tested:**
  - *The mesh.* It scales with the base chord, and the gen-2 planform's outer chords are small against its base (tip at 0.37 of it, against 0.60). The strip that lets go first has 200 level-6 cells on its chord on the gen-2 side (38.9 mm) and 290 on the gen-3 planform (47.7 mm). The level-7 check that would rule this out for the gen-2 side is in doubt (below).
  - *Thickness.* Flat inside, the first strip to go is t/c 0.077 on the gen-2 side, 0.090 on the tunnel fin, 0.101 here. The table has the limit and the end of each, and the share should be the same if the table were all.
  - *Not sweep:* 28.0°, 25.9° and 25.0° on the gen-2 side, the gen-3 planform and the tunnel fin.
- Like the gen-3 side, this fin's strips are all 5 % short within one degree of each other (11.1° to 11.8°, read between the rows at 11° and 12°, the second of them past the break).
- **Limits of this table.** Level 6 only. The cambered section on the gen-2 planform is a lower reading (above). On level 7 the gen-3 side reads 13.0–13.1° at 1.14, which would put the section at ×1.16 on the gen-3 planform, on a mesh that is flagged. Nothing in `bladehydro.knee` is changed by it yet.

#### The narrow tip on the exact surface: 8°, and not yet believed (2026-11-24, 16:20Z)

The gen-3 side fin with its tip at 0.35 of the base instead of 0.60 (`fin-gen3-tip035.json`, 8 095 mm²), level 6, exact surface, volume as meshed, on the laptop (`results-exact-L6-gen3-tip035.json`: 1 155 529 cells, no flagged faces, snap residual 0.42 µm, mean wall y⁺ 39). Prediction: `nose7-prediction.txt`, item 24 and the two forecasts under it.

| lift against the line through 0° and 4° | 6° | 7° | 8° | 9° | 10° | 11° | 12° | 13° | 5 % below at | lift there |
|---|---|---|---|---|---|---|---|---|---|---|
| gen-3 side, tip 0.60 (above) | | | −0.2 % | −0.6 % | −1.6 % | −3.0 % | −4.0 % | −17.6 % | 12.1° | 1.07 |
| **the same, tip 0.35** | −0.4 % | −0.8 % | −5.2 % (−3.1 to −5.4 over three windows) | −8.0 % | −10.3 % | −12.1 % | −16.3 % | −18.7 % | 7.9–8.0° | 0.81 |

(0.3234 and 0.5908 at 0° and 4°; 0.7219 and 0.7852 at 6° and 7°, both settled after 170 iterations; 0.8131, 0.8509, 0.8899, 0.9310, 0.9416, 0.9698 from 8° to 13°, every one at the iteration cap and swinging by 1.5–2.5 %. The rows at 6° and 7° came second, item 45: I had expected the fin to bend away from 5°, and it is on its line to 7°.)

- **None of the forecasts.** The criterion's lever said 10–10.5° (1.8° before the wide tip), the strip share 9.3–9.8°, the strip incidence 10.0–10.5°, and "the pair's difference was the facets" within a degree of 12.1°. The fin leaves its line four degrees before its twin, at a lift of 0.81 against 1.07: a ratio of 0.76 where the criterion has 0.86.
- **It is the outer quarter of the span, between 7° and 8°** (`strip-loads.txt`, run `gen3-side-tip035-L6x`). The four strips at z/depth 0.76–0.97 (chords 32 to 18 mm) are on the lattice at 7° (0.98–1.03 of its lift, normalised at 4°) and carry 0.76–0.81 of it at 8°. The two that carry the most are then at 0.68–0.69 of their sections' limit and 5.2–5.6° of section incidence; their nose suction peaks at a pressure coefficient of −2.3 at 7° and falls back at 8°. Inboard of z/depth 0.52 the strips hold to 11–12.6°. (This bullet first said the outer strips go at 5° and 0.42–0.57 of the limit: read between rows at 4° and 8°, before the rows at 6° and 7° existed, and wrong.)
- **That is the share and the suction of the narrow-tipped fins of this record, not of its twin.** First strip to go: tunnel fin 0.66–0.70 (tip 0.45), gen-2 planform 0.70–0.75 (tip 0.37), this fin 0.68–0.69 (tip 0.35), and its wide-tipped twin 0.77–0.81 with the same section, at a nose suction of −3.6 to −4.2. So the share goes with the width of the outer chords.
- **Those strips are also the coarsest in the record, twice over.** Faces per nose radius: 1.6, 1.4, 1.25, 1.0 (the wide tip: 1.8–2.7). And the volume: as meshed the cells are 0.33 mm from 3 mm off the wall and 0.65 mm from 7 mm, a 150th of the root chord and a 50th of these. The volume moved the tunnel fin's break by two degrees with a tip chord of 45 mm (above), though not the gen-2 side's, which is as narrow (above). I had counted neither before the run.
- **The exact surface moved the wide tip and not the narrow one.** On the facets at level 5 the pair read 9.1° and 7.6° (lines through 0° and 6°); on the exact surface at level 6, 12.1° and about 8°. A blade whose noses are still under-resolved after the change would do that.
- **Checked since (2026-11-25, section "Four fins against the surface level and the volume" above): the refined volume leaves this break where it is, level 7 moves it to 8.6°, and its twin moves by the same 0.6°.** The four degrees between the two tips are not the mesh's. The tip lever is about twice what the strip rule reads.

#### The narrow tip on level 8: 9.6°, and the lever is four degrees on a third level (2026-11-26, 13:54Z)

Laptop, `results-exact-L8y-gen3-tip035.json`: 2 086 092 cells, no flagged faces, snap residual 0.71 µm, mean wall y⁺ 22 (0.3 to 75). Forecast: `nose7-prediction.txt`, item 55. Lift 0.5937, 0.8534, 0.9152, 0.9304 at 4°, 8°, 9°, 10° (the first three settled after 151–162 iterations; 10° at the cap and steady, window means 0.9255, 0.9282, 0.9304). Against the line through 0.3234 and its 4° row: −1.2 %, −1.8 %, −6.9 %.

| lift 5 % below its own line at | level 6 | level 7 | level 8 |
|---|---|---|---|
| gen-3 side, tip 0.60 | 12.1° | 12.7° | 13.6° |
| the same, tip 0.35 | 8.0° | 8.6° | 9.6° |
| between them | 4.1° | 4.1° | 4.0° |
| lift at that point, narrow over wide | 0.81 / 1.07 = 0.76 | 0.87 / 1.12 = 0.77 | 0.93 / 1.17 = 0.79 |
| strip criterion (`bladehydro.knee`) | 1.8° and 0.86 | | |

- **The forecast (8.9–9.3°) was low, and so was the alternative I wrote (9.8° or more: "the early break was still resolution").** The fin moved one degree with the level, as its twin did. Neither angle is settled: 0.6° and then 0.9–1.0° a level on both, no end shown, and each level also thins the wall cell (mean y⁺ 39, 33, 22 on this fin). The difference between them has been the same on three levels.
- **Strips** (`strip-loads.txt`, run `gen3-side-tip035-L8y`): the strips at z/depth 0.76 to 0.92 are 5 % short at 9.2–9.3° of blade angle (level 7: 8.2–9.1°, level 6: 7.1–7.2°), at 0.81, 0.78 and 0.69 of their sections' limit, with 6.2, 5.5 and 4.9 faces on the nose radius. On the two that carry the most, the lowest pressure at 8° is the same on levels 7 and 8 (−3.0); at 9° it is −3.9 where level 7 had −3.4.
- **Two thirds of the four degrees is where on the curve the criterion marks, not a disagreement between lattice and mesh.** The criterion marks the onset: the first strip at 0.606 of its section's limit. The meshes' strips let go at 0.8 to 0.9. The angle between two fins grows with the share at which it is read (`lever_by_share.py`, the lattice alone):

  | share of the limit the first strip is read at | 0.606 | 0.70 | 0.80 | 0.85 | 0.90 |
  |---|---|---|---|---|---|
  | gen-3 side, tip 0.60 (its strip at z/depth 0.65) | 7.5° | 9.5° | 11.8° | 13.0° | 14.4° |
  | the same, tip 0.35 (its strip at z/depth 0.76) | 5.6° | 7.3° | 9.2° | 10.3° | 11.4° |
  | between them | 1.9° | 2.2° | 2.6° | 2.8° | 3.0° |

  In lift the ratio does not move with the share (0.85–0.86 at every one).
- **The last third is a difference in share, and it is the part the criterion has no term for.** By the rows alone, no interpolation (`share_brackets.py`): the wide tip holds every strip at 13.5° with its most loaded one (z/depth 0.65) at 0.869 of its limit and is short at 14° (0.887). The narrow tip holds at 9° with its most loaded one (z/depth 0.76) at 0.788 and is short at 10° (0.838); the gen-3 section on the gen-2 planform, 0.795 and 0.847 at the same two angles. The wide tip's bracket does not meet the other two, by 0.02–0.03 in share. On level 7 the three were 0.849–0.887, 0.736–0.788 and 0.741–0.795: 0.05–0.06 apart. That 0.87 against 0.81 is the whole of the difference in lift (0.86 × 0.81 / 0.87 = 0.80, the meshes have 0.79).
- **Two readings of that gap, and this record cannot tell them apart.** (a) Resolution still: the gap narrowed with the level (from 0.05–0.06 to 0.02–0.03 between the bracket edges), and the narrow tips are the coarser at their most loaded strips (6.2 and 3.6 faces on the nose radius against 9.2). (b) The break starts in the outer quarter of the span wherever the most loaded strip is: read at one strip position, z/depth 0.76, the three brackets overlap (0.822–0.840, 0.788–0.838, 0.795–0.847). On the wide tip's last attached row (13.5°) the deepest suction is on that strip too (−6.1, against −5.9 on the most loaded one), so the nose there is loaded harder than its share of the lift says. Classical swept-wing methods carry a sweep term for this; the rule has none. And the local sweep differs between the twins where it matters: the leading edge at the most loaded strip is swept 23° on the wide tip and 31° on the narrow one (26° on the gen-2 planform), and cos 31° / cos 23° = 0.93 where the shares at let-go stand at 0.81 / 0.88 = 0.93. That is one pair and two free choices (which sweep, which power), so it is a reading; the gen-2 planform's bracket sits a little low in it. **The test (item 57, forecast written first, started 2026-11-26): the gen-3 side fin with its outline sweep at 5° and at 40° and nothing else changed** (`fin-gen3-sweep05.json`, `fin-gen3-sweep40.json`), level 8, 8 to 10 faces on every loaded nose. Without a sweep term the lattice has them letting go at 12.9–13.4° and 15.4–16.0°; with the cosine of the local leading-edge sweep, at 15.3° and 11.2°. **Result (2026-11-27): no sweep term; both fins let go where the lattice without one has them, "Sweep varied alone" below. Reading (b)'s sweep part is out.**
- **For the model.** Hold is counted in force (force at the break over the peak turn force), so the ratio is what matters: the criterion rates the narrow tip's hold at 0.86 of the wide tip's, the meshes at 0.76, 0.77, 0.79. It over-rates the narrow tip against the wide one by 9 % on level 8 (13 % on level 6), in the direction of a fin with less hold than scored. Nothing in `bladehydro.knee` is changed by this: it goes on the list for the criterion's rework with the measured blades' anchor (above), and that list is a decision.

#### Sweep varied alone: 5°, 26° and 40° let go at one share (2026-11-27)

The gen-3 side fin with its outline sweep set to 5° and to 40° and nothing else changed (`fin-gen3-sweep05.json`, `fin-gen3-sweep40.json`; laptop, level 8, 8.5 m/s; `results-exact-L8y-gen3-sweep05.json`: 2 096 542 cells, y⁺ 21; `results-exact-L8y-gen3-sweep40.json`: 2 194 120 cells, y⁺ 23; no flagged faces, snap residual 0.65 and 0.55 µm; 8 to 11 faces on every loaded nose radius). Forecast `nose7-prediction.txt`, item 57: reading A has no sweep term, reading B the cosine of the local leading-edge sweep on the section's limit. I expected a sweep effect (two in three).

| outline sweep | 5° | 26° (the gen-3 side) | 40° |
|---|---|---|---|
| most loaded strip, z/depth | 0.52 | 0.65 | 0.65 |
| leading-edge sweep at that strip | 0.5° | 23° | 42° |
| lift over the lattice's, scaled at 4° | 0.995, 0.991, **0.910** at 12°, 13°, 14° | 0.990, 0.984, 0.984, **0.937** at 12°, 13°, 13.5°, 14° | 0.987, 0.979, 0.976, 0.972, 0.966, **0.904** at 9°, 11°, 13°, 14°, 15°, 16° |
| the fin lets go between | 13° and 14° | 13.5° and 14° | 15° and 16° |
| reading A, no sweep term | 12.9–13.4° | (its bracket is the reference) | 15.4–16.0° |
| reading B, cosine of the local sweep | 15.3° | | 11.2° |
| most loaded strip: held / short, share of its limit | 0.873 / 0.911 | 0.869 / 0.887 | 0.855 / 0.888 |
| the same in strip lift | 1.37 / 1.43 | 1.37 / 1.40 | 1.37 / 1.42 |
| simulation over lattice at 4° | 0.956 | 1.013 | 1.049 |

(Rows: 5° fin 0.5620, 1.0554, 1.1088, 1.0690 at 4°, 12°, 13°, 14°; the first settled, 12° and 13° at the cap and steady to four digits, 14° swinging between 0.96 and 1.11. 40° fin 0.5699, 0.8773, 0.9918, 1.1069, 1.1592, 1.2082, 1.1812 at 4°, 9°, 11°, 13°, 14°, 15°, 16°; all settled but the last, which sinks at the cap, 1.194, 1.190, 1.182.)

- **No sweep term.** Each fin lets go where the lattice has its most loaded strip at 0.87–0.89 of its limit, whatever the sweep: one share, 0.873 to 0.887, lies inside all three brackets, and in strip lift all three hold 1.37. The cosine of the local sweep would have set the three shares at 1.00 : 0.92 : 0.75, and the 40° fin's break four degrees earlier than it is. Reading B is out, and so is my expectation.
- **So the twins' gap is not sweep.** The wide tip's most loaded strip lets go at 0.869–0.887, the narrow tip's at 0.788–0.838 ("The narrow tip on level 8" above). Their leading edges differ by 8° at those strips; 42° against 0.5° moves nothing here. What is left of that section's two readings is resolution (6.2 faces on the narrow tip's nose radius against 9 to 10 here) and the strip's place on the span.
- **On the 40° fin the outer tenth of the span sheds load while the fin is still on its line.** At 13°, 14°, 15° (settled rows) the strip at z/depth 0.92 carries 1.05, 0.94, 0.84 of the lattice's share and the two beyond it less, and the strips at 0.76 and 0.85 carry 2–4 % more; the lift stays within 3.4 % of the lattice's. `share_brackets.py` calls this fin short at 14° for that strip (at 0.68 of its limit); its lift and its most loaded strip follow at 16°. A criterion that reads the first strip to fall would mark this fin two degrees early; one that reads the most loaded strip marks all three alike.
- **The lattice's lift slope has a sweep trend against this simulation**: at 4° the lattice is 4.4 % high on the 5° fin, 1.3 % low at 26° and 4.9 % low at 40°. Nine percent over the range, one row per fin; the searches' fins stand near 26°, where it is smallest.

#### What a blade does to a strip's nose

On a finite blade a strip carries more of its lift at the nose than the same section in two dimensions, more so toward the tip of a swept blade ([Pol96]; at the root of rectangular wings 1.08 to 1.36 times at aspect ratios 2.5 to 1.0, computed and borne out by measured nose pressures at 1.4 and 1.0), and separation at the nose follows that loading, not the strip's lift. `nose_loading.py` reads it off the lattice (first chordwise panel's share of the strip's circulation over a two-dimensional plate's): on the gen-2 planform 1.03 at z/depth 0.76, 1.08 at 0.85, 1.14 at 0.92, 1.24 at 0.97; on the tunnel fin 1.11, 1.17, 1.23, 1.33. The strip criterion compares strip lift with the section's limit and has neither this nor the sweep factor of the measured swept-wing record ([Maki51], [HM64]; `../../section-gate/measured/README.md`). Both are known, parameter-free terms; the one fitted number (0.606 on the tunnel fin) presently stands in for them and for the table's sections ending later than measured ones.

#### Flex: every simulation here is of the rigid blade (2026-11-23)

All 2-D and 3-D runs use the unloaded shape; the knee is computed for the rigid blade. The flex model (`fingen.flex`: bending, and an incidence change per station from rake coupling and torsion) is used for the structural gates and a small lift change, and is not fed back into either. At 250 N and 8.5 m/s in PPA-CF it gives the gen-2 side a tip deflection of 5.5 mm and +0.2° at the tip, the gen-3 side 8.5 mm and −1.1°, the commercial-shaped tunnel fin 2.5 mm and +0.2°.

`flex_knee_whatif.py` turns each lattice strip by that incidence change at the blade's own load and reads the knee again. **A what-if, not a result** (the twist has only a sign check against [Zar14], and no flexed blade has been simulated):

| | rigid knee | with the flex model's twist |
|---|---|---|
| gen-2 side, PPA-CF | 7.06°, 224 N | 6.93°, 223 N |
| gen-3 side, PPA-CF | 7.89°, 250 N | 7.96°, 252 N |
| gen-3 side, PET-CF | 7.89°, 250 N | 7.99°, 253 N |
| tunnel fin's shape, PPA-CF | 12.30°, 292 N | 12.08°, 291 N |

Under 1.5 % in force and 0.25° in angle: the gen-3 side's tip twists off by a degree, but the strip that reaches its limit first sits at z/depth 0.65, where the change is −0.2°, and the inboard strips twist the other way. **Pinned, to run once the rigid blade is settled on the exact surface:** one polar of the gen-3 side on its flexed shape (deflection and incidence change per station from the flex model at the knee's force) beside the rigid one. A layup two to three times softer than these prints (commercial fins flex to about 10 % of their depth in the water, [Krz24]) would not be covered by this estimate.

#### Flex as a lever: what a load-driven twist could buy (what-ifs, 2026-11-23)

Tobias's idea: printing lets the flex be tuned finely, so a fin might be low in drag going straight and change shape for the turn. `twist_ceiling.py` asks the lattice what a twist that grows with the load could add to the force at the knee. **None of this is a result**: it is the strip criterion applied to a twisted lattice, with no structure behind the twist and no simulation of the twisted blade.

| | gen-2 side | gen-3 side |
|---|---|---|
| rigid knee | 224 N | 250 N |
| tip twisting off 2° at that force (zero at the root, growing as the square of the span) | +3.2 % | +1.4 % |
| 4° | +6.7 % | +2.8 % |
| 8° | +14.9 % | +5.7 % |
| every strip at the share together (the ceiling) | +49 %, with 10–20° of twist | +24 %, with 6–14° |

- **The direction is the right one.** A raked blade bending under load turns its outer part to less incidence (`fingen.flex`, rake coupling), which unloads the strips that reach their limit first, and it costs nothing going straight because there is no load to twist it.
- **The gain per degree is small**, about 1.6 % of the knee's force per degree at the tip on the gen-2 side and 0.7 % on the gen-3 side, whose planform the search has already shaped so that its strips reach the share nearly together. The printed fins twist by 0.2° to 1° today.
- The ceiling needs a twist no flex will give. What stays open is the other half of the idea (a section that gains camber under load, which a solid section does not do by itself: a soft trailing edge gives way, which takes camber off) and what flex does past the knee, where there is no model.

