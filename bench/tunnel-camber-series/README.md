# A measured camber series on a fin planform (2026-12-03)

Looking for a measured blade driven the other way round (the fin on the outside of a turn; `../configs/README.md`), the rest of the tunnel campaign behind [BW04] turned up in a patent, [Dov05]: the same planform (span 120 mm, base 102 mm, 9 552 mm², aspect ratio 3.0 by 2 s²/A, leading edge swept 27° at the base to 48° at 100 mm) with six sections, in the same cavitation tunnel on the same dynamometer, at 8 to 20 knots and from −10° (some fins only −4°) to 26°. Plots only, in a patent: the applicant's own figures, not a reviewed paper. The geometry is dimensioned station by station, which a paper rarely gives.

| fin | section | thickness | lift measured from |
|---|---|---|---|
| SHI 006 | flat inside (the fin of [BW04]) | 9.0 % | −6° |
| SHI 007 | 2 % camber | 9.0 % | −4° |
| SHI 008 | 4 % camber | 9.8 % | −4° |
| SHI 012 | 6 % camber | 8.2 % | −10° |
| SHI 013 | 8 % camber | 8.2 % | −10° |
| SHI 010, 011 | Selig-Donovan 7043, S3025 | 9.4 %, 8.2 % | −4° (not read here) |

Also in it: a sweep series (SHI 006 beside a more and a less swept planform of the same chords, Figures 6 to 10), read below as a check of the sweep term on a fin planform.

Files: `knee_check.py`; `sweep-series.csv`, `sweep_check.py`, `sweep-check-output.md` (the sweep series); `planform.csv` (the dimensioned stations and the traced tip), `polars-re06.csv` (Figure 23 at a Reynolds number of 0.6 million, read by eye on ticked enlargements of a de-skewed 300 dpi scan: 0.001 in drag for a symbol that stands alone, 0.002–0.003 where symbols lie on one another), `check.py`, `check-output.md`.

## What the tunnel has

- **Drag at low lift rises steeply with camber, and the sections meet at a turn's lift.** Least drag 0.014 (2 %), 0.016 (4 %), 0.033 (6 %), 0.052 (8 %), 0.024 (flat inside). The polars of the flat-inside, 2, 4 and 6 % fins lie within 0.004 of one another at a lift coefficient of 0.47, 0.008 at 0.66 and 0.013 at 0.85; the 8 % one is with them from 0.6.
- **At a toed-in side fin's incidence going straight the 2 % fin costs 30 % less than the flat-inside one.** At 3.5°: flat inside 0.037 at a lift of 0.35, 2 % camber 0.026 at 0.255. At equal lift the gap is 0.010 at 0.07 and gone by 0.28.
- **The zero-lift angle grows less than the camber**: −1.8°, −3.2°, −4.1°, −5.3° for 2, 4, 6, 8 % (thin-section theory for a camber line peaking at 40 % of the chord: −2.1° per 2 %).
- **Driven the other way round, the fins of 6 and 8 % keep their lift on its line to −10°** (5.9° and 4.7° past zero lift; lift −0.29 and −0.21), while their drag there is 0.115 and 0.117: three and a half times and twice their least.

## The lattice beside it

`check.py`: the lattice on that planform with the section table, drag read at the measured lift. The tunnel's wall has a boundary layer a sixth of the span thick ([BW04]); a board has one of that order where the fins stand. The comparison is made with the mirror the library gives a board (0.85) and with a perfect one.

| | flat inside | 2 % | 4 % |
|---|---|---|---|
| lift slope, tunnel / lattice at 0.85 / perfect mirror, per degree | 0.050 / 0.049 / 0.053 | 0.049 / 0.049 / 0.053 | 0.050 / 0.049 / 0.053 |
| lift at the angle, lattice at 0.85 less tunnel | +0.01 to +0.03 | +0.02 | +0.04 (1° of zero-lift angle) |
| least drag, tunnel / lattice | 0.024 / 0.028 | 0.0139 / 0.0126 | 0.0162 / 0.0139 |
| drag at a lift of 0.07–0.18, tunnel over lattice at 0.85 | −25 % to −9 % | +8 % to +24 % | +17 % |
| at 0.28–0.47 | −3 % to +23 % | +20 % to +24 % | +17 % to +31 % |
| at 0.57–0.76 | +12 % to +21 % | +7 % to +18 % | +10 % to +15 % |
| at 0.84–0.95 | +12 % | +8 % | +3 % |

- **The board mirror puts the lift slope on the tunnel's** (a perfect mirror is 8–10 % high, as the simulations of this fin are: `docs/CFD-BENCH.md`).
- **The tunnel's drag at a turn's lift (0.3 to 0.75) is 7 to 24 % over the lattice's, on all three sections alike** (22 to 35 % with a perfect mirror). The simulated low-98 set is over the lattice by as much (10 % at the working force, 24 % at a hard turn's 250 N). So the model reads the level of a turn's drag low by a tenth to a fifth; the ranking of sections there is not touched, since the tunnel's polars are one from 0.45 up.
- **What camber saves going straight is measured, and the lattice has its size**: at 3.5° of incidence the 2 % fin is 30 % under the flat-inside one in the tunnel (0.026 against 0.037) and 32 % under it on the lattice (0.022 against 0.033). At equal low lift the lattice does flatter camber (at 0.07 it has the flat-inside fin 25 % over the tunnel and the 2 % fin 8 % under), but a side fin going straight is not at that lift.
- **A fin driven the other way round** (6 % and 8 %, the lattice at the table's edge of 5 %, so a reading of the rules and not a check of the model): every reading keeps the lift on its line to −10°, as measured. The drag at the measured lift of −0.20 and −0.29 on the 6 % fin: tunnel 0.083 and 0.115, "sections" (the suction lost, nothing else) 0.060 and 0.070, the table's own stalled branch 0.073 and 0.103. On a thin, strongly cambered section the lower side costs more than its suction once it has gone.

## The sweep series: what sweep costs on a fin, measured

Three flat-inside fins of one chord distribution, sheared: leading edge 13° to 39° (SHI 022), 27° to 48° (SHI 006), 42° to 56° (SHI 021), at a Reynolds number of 0.4 million (Figure 10, lift from 0.5 up). `sweep_check.py`, drag at equal lift:

| lift | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 1.05 |
|---|---|---|---|---|---|---|
| SHI 021 less SHI 006, tunnel | +0.005 | +0.002 | +0.004 | +0.031 | +0.056 | +0.067 |
| the lattice with the sweep term | +0.002 | +0.004 | +0.007 | +0.011 | +0.017 | +0.020 |
| the lattice without it | 0 | 0 | 0 | 0 | 0 | 0 |
| SHI 022 less SHI 006, tunnel | −0.001 | −0.008 | −0.003 | +0.003 | +0.008 | +0.009 |
| the lattice with the sweep term | −0.001 | −0.001 | −0.002 | −0.004 | −0.006 | −0.008 |

- **Up to the lift a set is worked at, the term has what the tunnel has**: the more swept fin costs 0.002 to 0.005 more to a lift of 0.8 (reading error 0.003), the term 0.002 to 0.007. The knee criterion puts these fins' knees at a lift of 0.70 to 0.76. This is the term's first check on flat-inside sections, where its ideal lift is a stand-in, and on a tapered fin planform swept under 60°.
- **Past that the swept fin pays three times what the term has** (+0.031 to +0.067 from 0.9 to 1.05 against +0.011 to +0.020): the measured rise starts at a lift of about 0.82, just past the criterion's knee for that fin, while its lift goes on rising to 1.2 at 26° where the other two have stalled by 22°. The term has no separated-vortex regime (said where it was written); the set model does not use a fin there.
- The less swept fin is not measurably cheaper than SHI 006 (within 0.009 either way); the term gives it 0.001 to 0.008.
- The text of the patent says the same of its own tests: sweep costs drag at moderate incidence and stalls later.

## The knee criterion beside the measured maximum lift

The record had no measured blade of the gen-3 kind of section (thin, cambered, round nose; `../js37-wing/README.md`). These are four on one planform. `knee_check.py`, the lattice with the board mirror at a Reynolds number of 0.6 million; measured maxima read by eye off the lift figures (0.02):

| fin | knee by the criterion: angle, lift | most loaded strip at its limit: angle, lift | measured maximum lift (at) | criterion's lift / measured |
|---|---|---|---|---|
| SHI 006, flat inside | 11.4°, 0.74 | 21.3°, 1.23 | 1.14 (22°) | 0.65 |
| SHI 007, 2 % | 10.4°, 0.61 | 18.5°, 1.01 | 0.99 (24°) | 0.62 |
| SHI 008, 4 % | 10.7°, 0.73 | 20.4°, 1.20 | 1.11 (22°) | 0.66 |
| SHI 012, 6 % (the model at the table's 5 %) | 10.6°, 0.77 | 20.9°, 1.27 | 1.19 (23°) | 0.65 |

- **The criterion's lift is one share of the measured maximum on all four, 0.62 to 0.66**: what it credits a fin with moves with camber as the tunnel's maximum does (2 % against flat inside: 0.82 in the criterion, 0.87 measured; 4 % against flat inside: 0.99 and 0.97).
- **Less camber is less hold, measured**: on one planform and thickness the 2 % fin's maximum is 13 % under the flat-inside fin's and 11 % under the 4 % fin's; 8 % of camber reaches 1.24.
- With the most loaded strip at the whole of its section's limit the lattice is 2 to 8 % over the measured maximum.
- The measured lift leaves its own line gradually on every fin (2 to 3 % under it at 16°, 5 % under at 17° to 21°): none of the five lets go suddenly at these Reynolds numbers.

## What it does not say

- **Strips or whole blade is not settled by it.** The 2 % fin was run to −4° only. The fins run to −10° keep their line as far as they go, which is also as far as the simulation of a flat-inside fin keeps it (it levels off from −9°, `../phase2b/outside-fin`); a 2 % fin on the outside of a hard turn stands at −11° to −14° of its own incidence.
- The tunnel's wall layer and the gap of the mount are in the measured drag; how much of the fifth they are is not known (the simulation of a tunnel wall closed a third of the lift-slope gap). A board has a layer of that order too, so the tunnel is not the less like water for it.
- The sections' ordinates are not given for the 2 to 8 % fins (the drawings show a rounded nose and the camber line; the model's are the table's four-digit kind).
