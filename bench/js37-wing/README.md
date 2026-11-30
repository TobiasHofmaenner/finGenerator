# The NACA 4409 wing of [JS37] on the knee record's simulation recipe (started 2026-11-27)

The knee record (`../knee/one-degree/`) has three measured blades beside the recipe: the tunnel fin of [BW04] (flat inside), and two with a round symmetric nose, the hydrofoil of [Zar14] and the short blade of [Smi21]. On the flat-inside fin the recipe is on or late; on both symmetric blades it is early. For the gen-3 side's kind of section (thin, cambered, round nose) the record had no measured blade, and so no direction for the recipe's error.

Jacobs & Sherman's NACA 4409 wing is one. The generator's cambered family is the NACA four-digit construction, so this section is a member of it (4 % camber at 40 % of chord, t/c 0.09; the gen-3 side has 4.5 % and 0.083). The wing was measured in a turbulent stream (the variable-density tunnel, turbulence factor 2.64) at a fin's Reynolds numbers.

## The measured wing (`js37-4409-wing.csv`)

Rectangular, 5 × 30 in, aspect ratio 6, square tips, polished duralumin; test V.D.T. 1162. The report's Fig. 9 gives its lift against the angle "for infinite aspect ratio" at eight test Reynolds numbers. The lift in the figure is the wing's own; the 7 % by which the report raises a wing's maximum to a section's is applied in its Table I only. The points were read by eye off a 500 dpi render (±0.01 in lift and ±0.1° where a symbol stands free, ±0.02 and ±0.15° in the cluster at 12°).

The figure's angle is the test angle less 3.18 times the lift (in degrees): 0.38 is added for the closed round tunnel's walls, 3.56 taken off for the downwash of a rectangular wing of aspect ratio 6. Every point read lands within 0.15° of a whole test angle on that rule. The wing's angle in free air is the test angle plus 0.38 times the lift:

| free-air angle | −4.0° | 0.1° | 4.2° | 8.3° | 12.4° | 16.5° | 18.4° | 20.4° | 24.4° |
|---|---|---|---|---|---|---|---|---|---|
| lift, test Re 646 000 | 0.000 | 0.299 | 0.605 | 0.894 | 1.134 | 1.210 | 1.170 | 1.144 | 1.036 |
| against the line through 0.1° and 4.2° (0.0743 per degree) | | | | −1.8 % | −6.6 % | −20 % | | | |
| lift, test Re 329 000 | 0.000 | 0.299 | 0.605 | 0.894 | 1.076 | 1.172 | 1.144 | 1.108 | 1.014 |
| against the same line | | | | −1.8 % | −11.3 % | −23 % | | | |

- **The wing bends from 8° and rounds over a maximum four degrees after it has left its line by 5 %** (the report's peak of type D: gradual, with little loss beyond it). Where it is 5 % below its line is not in the data to better than "between 8.3° and 12.4°": the test has no angle between.
- The maximum is 1.21 at 16.5° (646 000) and 1.17 (329 000); Table I's section values are these times 1.07 (1.29 and 1.26).
- To 8° the points of both Reynolds numbers lie on one another.

## The case

`naca4409-c80-s240.stl` (not in the repository, 3.8 MB; md5 `cef00ac3ecffe661aa33036d23deca68`): the half wing at chord 80 mm and semi-span 240 mm on the symmetry plane, written by `finGenerator-cfd/scripts/rect_wing_surface.py OUT.stl 80 240 0.09 0.04 0.4` with this checkout's `fingen` on the path. Sections from the formula at 400 points with the nose tangent pinned, ruled between stations 2 mm apart, faceted to 1 µm: 76 856 triangles, within 0.8 µm of the NACA form in the mean (the largest offsets, 11–76 µm, are the straight face that closes the trailing edge).

`polar_angles.py` takes the surface by its `"surface"` key (finGenerator-cfd `cc93c7a`). `wing-sizer.json` is a fin of base 80 mm and depth 240 mm that only sizes the case as a fin's is sized: background cell base/10, domain from 4 bases ahead to 8 behind, 3.5 to each side, 3 depths high, the stream held on the far boundary. The rows are filed on that outline's area, 16 568 mm²; **every lift below is put on the blade's own 19 200 mm²** (× 0.8629).

At 8.48 m/s the chord Reynolds number is 646 000 (ν 1.05·10⁻⁶). Levels 5, 6, 7 put 2.9, 5.7 and 11.4 faces on the nose radius (0.71 mm), about what the gen-3 side's most loaded strips have on levels 6, 7, 8.

Plans `plan-L5.json`, `plan-L6.json`, `plan-L7.json`; strips by `wing_strips.py`. Forecast written before any row: `../knee/one-degree/nose7-prediction.txt`, item 61.

## Rows (2026-11-28 and 2026-11-30)

Run on the EPYC: eight rows a level on 2026-11-27/28, then 10.9°, 11.4° and 11.9° on the same meshes, because the first pass left the recipe's break in a gap of two degrees. Level 5's three rows between are the laptop's, on a mesh of the same cell count whose five common rows agree with the EPYC's within 0.0005 (marked `"host": "laptop"` in the file; all three are past level 5's break). `results-L5.json`, `results-L6.json`, `results-L7.json`.

| level | cells | faces on the nose radius | snap residual | mean y⁺ | flagged faces |
|---|---|---|---|---|---|
| 5 | 1 710 269 | 2.9 | 0.44 µm | 57 | 0 |
| 6 | 3 973 966 | 5.7 | 0.18 µm | 31 | 0 |
| 7 | 4 648 069 | 11.4 | 0.16 µm | 26 | 0 |

Lift on the blade's own area, beside the measured wing at 646 000. Between the test angles the measured column is a range: the straight line between the two test points, and a deficit growing as the square of the angle fitted through them.

| free-air angle | measured | level 5 | level 6 | level 7 | level 7 against its own line |
|---|---|---|---|---|---|
| 0.1° | 0.299 | 0.324 | 0.313 | 0.307 | |
| 4.2° | 0.605 | 0.613 | 0.624 | 0.619 | |
| 8.3° | 0.894 | 0.897 | 0.930 | 0.925 | −0.5 % |
| 10.4° | 1.015–1.023 | 1.011 | 1.054 | 1.050 | −3.7 % |
| 10.9° | 1.044–1.052 | *0.908, swinging* | 1.076 | 1.072 | −5.0 % |
| 11.4° | 1.074–1.080 | *0.889, swinging* | 1.095 | 1.092 | −6.3 % |
| 11.9° | 1.103–1.107 | *0.869, swinging* | 1.114 | 1.110 | −7.8 % |
| 12.4° | 1.134 | *0.862* | *0.912* | *0.928* | *all three swinging, 25–28 % below* |
| 14.4° | | *0.835* | *0.849* | *0.835* | |
| 16.5° | 1.210 | *0.826* | *0.892* | *0.847* | |
| 18.4° | 1.170 | *0.837* | *0.835* | *0.830* | |

Rows in italics are past the recipe's break: at the iteration cap, the lift swinging in the last window (at 12.4° by 6 %, 17 % and 17 % of its mean on the three levels, at 16.5° on level 6 by a third), filed as the mean of their last fifth. They bound where the break is and say nothing else. Every row to 11.9° on levels 6 and 7 is settled; those at 4.2° and from 10.4° to 11.9° stopped on their residuals after 180–320 iterations (on level 6 the rows that fall, 12.4° and 14.4°, have done so by their 100th).

Lines through each level's 0.1° and 4.2° rows: 0.0704, 0.0761 and 0.0760 per degree against the measured 0.0743; zero lift at −4.5°, −4.0°, −3.9° against the measured −4.0°.

- **To 11.9° the recipe is the measured wing within 4 %.** Levels 6 and 7 are 2–4 % above it from 4.2° to 10.4° (0.008–0.014 in lift at 0.1°) and within 1 % at 11.9°: the recipe's lift bends from 8° as the wing's does, a little more (7.8 % below its line at 11.9°, where the wing is about 5.8 % below its own).
- **The 5 % point agrees with the tunnel as far as the tunnel has one.** Recipe: 10.9° on levels 6 and 7. Measured: between 8.3° and 12.4°, 11.3° on the fitted curve.
- **Then the recipe falls and the wing does not.** Between 11.9° and 12.4° levels 6 and 7 drop to a swinging 0.91–0.93. The measured wing carries 1.134 at 12.4°, rounds over 1.21 at 16.5° and still has 1.04 at 24°. The highest lift the recipe holds, 1.11, is 2 % under the wing's 12.4° point and 8 % under its maximum.
- **Levels 6 and 7 agree to 0.4 % in every settled row and fall in the same half degree.** Level 5 holds 10.4° and has fallen by 10.9°, a degree to a degree and a half earlier, with a slope 7 % lower. On this wing 5.7 faces on the nose radius are enough; 2.9 are not.

### The second test Reynolds number, 329 000 (item 62, 2026-11-30)

The fins' most loaded strips work near 380 000, and the measured wing bends about a degree
earlier at 329 000 than at 646 000. Level 6's mesh at 4.32 m/s (`plan-L6-329k.json`,
`results-L6-329k.json`; mean y⁺ 15.8). On the blade's area:

| free-air angle | measured at 329 000 | recipe at 329 000 | against its rows at 646 000 |
|---|---|---|---|
| 0.1° | 0.299 | 0.306 | −2.1 % |
| 4.2° | 0.605 | 0.616 | −1.4 % |
| 8.3° | 0.894 | 0.918 | −1.3 % |
| 10.4° | 0.986–1.004 | 1.040 | −1.3 % |
| 10.9° | 1.009–1.026 | 1.061 | −1.3 % |
| 11.4° | 1.031–1.045 | 1.083 | −1.2 % |
| 11.9° | 1.053–1.062 | 1.100 | −1.2 % |
| 12.4° | 1.076 | *fallen (cap, swinging)* | |

- **The recipe has no Reynolds trend on this wing:** its rows are 1.2–1.4 % lower, it falls
  in the same half degree, and its 5 % point is 10.8° against 10.9°.
- **The measured wing has one:** 1.076 against 1.134 at 12.4°, a fitted 5 % point of 10.2°
  against 11.3° (both only bracketed by the test angles at 8.3° and 12.4°).
- **So at a fin's Reynolds number the recipe is 3.5–5 % above the measured wing from 10.4°
  to 11.9° and its 5 % point about half a degree later than the fitted one**, inside what
  the tunnel's test angles allow. Its highest held lift, 1.10, is 6 % under the measured
  maximum of 1.172. "Late on no measured round-nosed blade" holds at 646 000 and is not
  shown at 329 000.
- **The level-7 control agrees** (`plan-L7-329k.json`, `results-L7-329k.json`, 2026-11-30): its rows are 0.2–0.7 % under level 6's from 4.2° to 11.9° (1.5 % under at 0.1°), and it falls in the same half degree, between 11.9° and 12.4°. Mean y⁺ 13.7; peak memory 9.7 GiB on the EPYC.

### The same wing at half the span, aspect ratio 3 (item 64, 2026-11-30)

Question: does the recipe let a strip hold more on a short wing than on the long one? Item 61 left it holding a strip lift of 1.22 at this wing's root and 1.37 on the gen-3 side's most loaded strip, nearly the same section. No measured NACA 4409 wing of this aspect ratio exists: this is the recipe against itself. One change from item 61: semi-span 120 mm (`plan-ar3-L6.json`, surface `naca4409-c80-s120.stl`, sizing outline 8 591 mm², rows × 0.8949 for the blade's 9 600 mm²). Level 6, 2 036 626 cells, no flagged faces, snap residual 0.20 µm; laptop, peak memory 5.2 GiB. `results-ar3-L6.json`.

| angle ° | 0.1 | 4.2 | 8.3 | 12.4 | 14.4 | 15.4 | 16.4 | 17.4 | 18.4 | 19.4 |
|---|---|---|---|---|---|---|---|---|---|---|
| lift on the blade's area | 0.251 | 0.497 | 0.751 | 0.978 | 0.887 | 0.922 | 0.779 | 0.799 | 0.772 | 0.785 |
| row | settled | settled | flat at the cap | settled | cap, swinging 0.74–0.98 | cap, swinging 0.79–1.06 | cap | cap | cap | cap |
| root strip, pressure only | 0.292 | 0.575 | 0.857 | 1.090 | | | | | | |
| root strip over the wing | 1.17 | 1.16 | 1.15 | 1.12 | | | | | | |

- **The wing is on its line to 12.4° and has broken by 14.4°.** Line through 0.1° and 4.2°: 0.0600 per degree from −4.08°; 1.0 % above it at 8.3°, 1.2 % below at 12.4°. The next row is two degrees on and already swinging 10–25 % below the line, so the break is a bracket, 12.4° to 14.4°, and no row is added to narrow it.
- **The root strip does not hold more than on the long wing.** It carries 1.09 at 12.4°, the last row before the break; its trend would reach 1.20 at 14.4°, where the wing has let go. So its highest held lift lies between 1.09 and 1.20, against 1.22 on the long wing. The 1.37 of the gen-3 side's strip is therefore not something the recipe gives a short wing: it belongs to that fin's taper, sweep, or where the strip sits.
- **The short wing has more slope and a flatter loading than the lattice gives it.** Slope 0.790 of the long wing's, where the lattice has 0.745; root strip over wing 1.12–1.17, where the lattice has 1.24. The outermost strip carries more than its neighbour from 8.3° (0.568 against 0.563, then 0.824 against 0.766): lift from the square tip's edge, which a lattice has none of. It is why the break came two to four degrees before my arithmetic, which used the lattice's numbers.
- Forecast (`../knee/one-degree/nose7-prediction.txt`): the root's held lift not above 1.26 came; both fall angles I gave (16–17.5°, or 18° and later) were wrong; the rows are 5–8 % above the slope I gave, outside its 3 %.

### By strips

`wing_strips.py`, twelve strips, lift from the surface pressure alone. The most loaded strip is the root's.

| level 7 | 4.2° | 8.3° | 10.4° | 10.9° | 11.4° | 11.9° |
|---|---|---|---|---|---|---|
| root strip (z/semi-span 0.04) | 0.705 | 1.045 | 1.165 | 1.181 | 1.198 | 1.216 |
| over the wing's lift | 1.146 | 1.135 | 1.115 | 1.107 | 1.102 | 1.098 |
| lowest pressure coefficient on it | −0.95 | −2.36 | −3.34 | −3.57 | −3.81 | −4.06 |

Level 6 is within 0.005 of these.

- **The recipe's most loaded strip holds 1.22 and is gone half a degree on**, where its trend has 1.23. The section's measured maximum is 1.29 by the report's count (the wing's 1.21 × 1.07): the recipe lets go at 0.94–0.95 of it. The measured wing's own root strip, by the recipe's loading, holds 1.245 at 12.4°.
- **The section table has this section's limit at 1.61** (`sections.polar`, table v1, Reynolds number 646 000): 25 % above the measured maximum. The recipe's strip lets go at 0.76 of the table's limit, the measured wing reaches its maximum at 0.80 of it.
- **The knee criterion's mark falls on the measured onset.** `bladehydro.knee` puts the knee where the most loaded strip reaches 0.606 of the table's limit: a strip lift of 0.98, which this wing's root reaches at a wing lift of 0.86, near 7.8°. The measured wing is on its line at 4.2° and 1.8 % below it at 8.3°. (The strip's share of the wing's lift is the recipe's, at rows where it is attached.)

### What this says, and does not, about the gen-3 side

- **On the one measured cambered wing the recipe is not late anywhere.** Its 5 % point is the tunnel's; its fall is a thing the wing does not have. With the two symmetric blades (`../zarruk/knee/`, `../smith2021/knee/`), the recipe lets go at or before the tunnel on every measured round-nosed blade of the record.
- **It does not give the gen-3 side's fins a measured limit.** At the gen-3 side's most loaded strip (z/depth 0.65) the section is this wing's but for half a percent of camber (t/c 0.092, camber 4.5 %; chord 47 mm, Reynolds number 380 000). On level 8, with the same faces on its nose as this wing has on level 7, that strip holds a strip lift of 1.37 and is short by 1.40 (`../knee/one-degree/`, item 57); this wing's root holds 1.22. So the same recipe lets nearly the same section go at strip lifts 12 % apart on two planforms, and at different pressures at the nose (lowest pressure coefficient on the most loaded strips at the last row held, a single face's value that moves with the mesh: −4.1 on the wing, −5.8 to −7.1 on the three wide-tipped gen-3 planforms, −3.6 to −3.9 on the narrow-tipped one). The fin's rows also stay on their line to the row before they fall, where this wing's bend from 8°. A strip's lift alone does not say where this recipe lets it go.
- **Not run:** the NACA 4409 on the gen-3 planform, the gen-3 section on this wing, and any mesh with wall layers.
