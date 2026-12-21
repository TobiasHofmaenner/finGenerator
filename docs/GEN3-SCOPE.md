# Generation 3: what was done, what it is, what it is not

**Generation 3 was locked on 2026-12-21** (`v0.14.0`). Written 2026-12-18 to decide what
generation 3 is before it is locked. Part 1 is an
inventory of the work since generation 2, taken from the commit record of the three
repositories (390 commits here, 50 in the simulation and worker repository, 26 in the web
application, all since 2026-11-19), from `fingen.generation.GENERATIONS[3]` and from
`docs/GEN3-PLAN.md`. Every line names the place where its record is, so it can be checked
there and not against anyone's memory. Part 2 says what generation 3 is as it runs today.
Part 3 sorts the features: in, built and not used, out. Part 4 is what should still go in
before the lock. Part 5 is what moves to a later generation.

*Brought up to date on 2026-12-21:* part 4 has the state of its seven items, part 2 and
the feature table say what changed since the 18th (marked with the date), and the known
limits at the end of part 4 are the list for the lock.

One constraint shapes parts 4 and 5: **no bench test and no riding is possible for now**
(no bend test, no break test, no session on a printed set). Generation 3 is therefore a
generation of the model: everything it says is computed or simulated, checked against
published measurements where they exist, and nothing in it has been measured on one of
its own printed fins.

## 1. Inventory of the work since generation 2

Status words: **live** (in the chain the site runs), **library** (built and tested, not
used by the live chain), **verdict** (a study with a recorded answer), **withdrawn**,
**open**.

### 1.1 The model

| what | when | what came of it | status | record |
|---|---|---|---|---|
| Three defects of generation 2 (pivot arm, side-fin drag read as mounted, camber converted into maximum lift at any thickness) | 11-19 | fixed on the spider scoring; found by an audit of what the model can and cannot see | library (the live chain does not score spider axes) | `docs/MODEL-REACH.md`, `GENERATIONS[3]` (i)–(iii) |
| Groove calibration of the flex model | 11-19 | grooved blades read softer and nearer the allowable | library (the set search runs without grooves) | `bench/groove-fem/`, `GENERATIONS[3]` (iv) |
| Mounting against blade geometry | 11-13 | the whole mounting envelope moves the set's side force by 7 % at most, another side blade by 18 to 22 %; the toe that trims a set is the section's zero-lift angle | verdict | `bench/mount/`, `docs/BOARD-METROLOGY.md` |
| Vortex lattice | 11-19 on | reproduces the simulated lift slopes (1.00 to 1.13), set interference and trim toe in milliseconds | live | `src/fingen/lattice.py`, `docs/MODEL-EXTENSION.md` |
| Section table (2-D simulations of 42 sections on a held stream) | 11-19 to 11-22 | the lattice's strips follow their section's own polar. Against two measured sections: lift inside the attached range within 3 to 6 %, the end of the range late and high (maximum lift +18 to +19 %); a first verdict of "passed" was withdrawn | live, with that limit | `bench/section-gate/`, `bench/section-tables/` |
| Section table against sections measured in tunnels | 11-23, 11-25 | the table's maximum lift is 12 to 25 % high on thin cambered sections and its thickness trend is inverted (a thin section is free in the table) | verdict, a known limit | `bench/section-gate/measured/` |
| The knee: where a blade starts to let go (a loaded strip at 0.606 of its section's limit) | 11-20 to 11-30 | about fifteen numbered checks (items 49 to 64 of the knee record) on mesh levels 5 to 8 and against measured blades and wings from five sources; the rule marks the onset; closed and frozen 11-30 | live (it is what "grip" is read from) | `bench/knee/`, `bench/zarruk/`, `bench/smith2021/`, `bench/js37-wing/` |
| Cambered side sections in place of a flat inside face | 11-19 to 11-22 | 13.1 N per side fin going straight with a flat inside, 5.0 N with 3 % camber on the same outline (simulated, level 6) | live (camber 2 to 5 %, searched) | `bench/foil-family/`, `bench/cambered-candidate/` |
| The fin on the outside of the turn | 11-22 to 12-03 | it lets go at a mark of its own and then holds; two ways to read it (as measured sections, as a whole blade) differ by 12 to 17 N in a hard turn; a fin to be built is searched on the worse of the two | live; which reading is right is open and needs a hydrodynamic measurement | `bench/configs/README.md`, `bench/js37-wing/` |
| What leading-edge sweep costs | 12-02 to 12-03 | a term fitted to measured swept wings and checked on two more series; ended the swept-fin exploit | live | `bench/configs/swept-fin/`, `bench/tunnel-camber-series/` |
| A tunnel campaign found in a patent (camber and sweep series of fin-sized foils) | 12-03 | measured drag at lift is 7 to 24 % over the lattice; the camber gain going straight is measured (30 %) | verdict, a known limit | `bench/tunnel-camber-series/` |
| The placed set as what is scored | 11-30 to 12-07 | every fin in the water at its placement; four goods (drag going straight, at the working force, at the turn's force; grip), each against an aim, in steps a rider would notice | live | `src/fingen/sethydro.py`, `docs/PHYSICS.md` §9c |
| Drag at the turn's force was priced at the knee | 12-07 | found and fixed; every hard-turn drag filed before is 13 to 40 N low | live | `bench/configs/README.md`, `GENERATIONS[3]` (vii) |
| Stall behaviour after the break | 11-30 | survey of the literature; decided: generation 3 leaves it out, so "release" is not offered | verdict | `docs/POST-STALL.md` |
| Flex: lattice and beam solved together | 11-23, 11-30 | built for one blade and anchored on finite-element runs of 13 blades (deflection within 16 %, tip twist within 0.25°); the effect on a generation-3 side fin is half to 0.8° of knee and 1 to 2 % of force | library, opt-in; not measured on a print | `bench/flex-coupled/`, `src/fingen/aeroelastic.py` |
| The two flex gates (washout, tip deflection) | – | still computed with the older factors, which read tip deflection about a third too large | live as they are; flagged for the gates review | `bench/flex-coupled/README.md` |

### 1.2 The search

| what | when | what came of it | status | record |
|---|---|---|---|---|
| Exploits found and diagnosed, none capped | 11-19 to 12-17 | the oversized fin, the thin cambered candidate, edges shaped to the criterion, the 60° swept fin, the turn priced at the knee, a feel request met by two readings disagreeing: each traced to a model shortcoming and fixed there | live | `bench/freerun-*/`, `bench/cambered-candidate/`, `bench/configs/README.md` |
| Edge offsets (the outline's fine shape) | 11-22 to 11-23 | they shaped fins to the knee criterion without a real gain in simulation; switched off under the set scoring | live (off) | `bench/design-points/`, `bench/knee/` |
| Both fins of a set searched at once | 12-04 | good for refining near a set, not for finding one | live (the last step of the recipe) | `bench/configs/README.md` |
| The recipe: a set from the rider alone | 12-04 to 12-05 | five starting sets from the library's template, each searched side fin then centre fin, the best refined until it stops moving; a design inside every gate goes before a better score outside one | live | `optimize.design_set`, `bench/configs/README.md` |
| Which starts a job refines | 12-19 to 12-21 | a sixth start (the largest side fin the board takes) and the two best starts refined in place of the best alone: 0.84 of a felt step for a 90 kg rider, no rider of five worse, a third more time a job; sets a job could have returned still lie up to a tenth of a step apart and can look different | library (goes live with the lock) | `bench/configs/README.md`, "Which starts a job refines" |
| The recipe across the quiz's range | 12-05 to 12-08 | thirteen riders from 30 to 110 kg and a 95 kg rider; spread over seeds for one rider 0.09 of a step | verdict; heavy riders end far from their aims (below) | `bench/configs/design-jobs/` |
| Two kinds of set are level for one rider (a tall side fin and a low one) | 12-07 to 12-17 | decided: a balanced answer is the more direct kind (the tall one); the low kind is what "loose and quick" returns, from a start of its own | live | `docs/PHYSICS.md` §9c, `bench/configs/design-jobs/kind/` |

### 1.3 Set simulations (every row on one recipe and mesh level)

| what | when | what came of it | record |
|---|---|---|---|
| The rounds up to 11: the lattice set against simulation; both early kinds of thruster; print candidates | 12-01 to 12-04 | the set model's force per degree within 2 to 11 % of the simulation's; one early search claim cut down | `bench/configs/set-sim/` |
| Round 9: generation 2 as a set, the reference | 12-04 | 31.0 / 44.9 / 55.5 N at 155 / 250 / 300 N of side force | `results-round9.json` |
| Rounds 12 to 14: the chain's sets | 12-05 to 12-08 | tall set 17.8 / 33.7 / 44.5 N, low set 16.7 / 32.2 / 46.8 N: both 11 to 14 N under generation 2 at 155 and 250 N; the score's hard-turn drag is lower than the simulation's | `results-round12…14.json` |
| Rounds 15 and 16: the "calmer" set and today's balanced set | 12-18 | both start to let go where the model has their knee (the balanced set's loaded fin at about 300 N, the calm set's not by 435 N); the calm set drags 2 to 3.5 N less up to 290 N; past the outside fin's let-go the simulation's drag runs far over the score's | `results-round15.json`, `results-round16.json` |

### 1.4 The rider's inputs and the quiz

| what | when | what came of it | status | record |
|---|---|---|---|---|
| Lean angle and speed given directly; no skill, no wave size, no presets | 11-19 to 11-20 | decided (D6) | live | `docs/GEN3-PLAN.md` |
| Grip in reserve as the one performance choice; its scale anchored on two ridden side fins | 11-20, 12-02 | floor and aim are working values per generation (D11) | live | `docs/GEN3-PLAN.md` D11 |
| The gates a quiz rider gets (D13) | 12-05, 12-17 | no gate at the peak-event load; tab and blade each hold 1.5 times the rider's own hardest turn; the rider can ask for 1.0 to 3.0; the result shows both factors and the tab's breaking load | live; the tab's strength is a model, never measured | `docs/GEN3-PLAN.md` D13, `bench/configs/tab_load.py` |
| The feel | 12-04 to 12-18 | one choice of four positions on the set's roll damping (loose and quick, balanced, calmer, calmest); the tail follows and is reported | live; audited for one rider | `bench/configs/README.md`, `bench/configs/design-jobs/feel/` |
| Lever audit on one blade | 11-20 | superseded by the audit on the placed set (12-17) | withdrawn | `bench/levers/` |
| The quiz as pages, its result page, saved files, PDF | 11-20 to 12-18 | live as a preview from 11-20, calculating from 2026-12-18 | live | web repository `docs/ARCHITECTURE.md` |
| Worker for set jobs, release 0.6.0; queue cap; a search survives a closed page | 12-04 to 12-18 | a balanced search takes 16 minutes on the production worker | live | worker repository `deploy/epyc/README.md` |

### 1.5 The other four setups

| what | when | what came of it | status | record |
|---|---|---|---|---|
| Twin as a set, simulated | 11-21 to 11-22 | the two fins do not interact; the loaded fin's share is 0.77 at 4° and 0.66 from 8° | verdict | `bench/phase2b/twin-set/` |
| Four-fin set against a published per-fin measurement; a quad's rear pair as a blade of its own | 11-20 to 12-04 | the lattice reads the set; searched in two rounds | library | `bench/falk/`, `bench/configs/README.md` |
| Single, searched with the sweep term; the US box as a tab system | 12-03 to 12-04 | one fin on every seed; the box tab's pin heights are not measured on a fin that fits | library | `docs/TAB-SYSTEMS.md` |
| 2 + 1 | 12-04 | groundwork only (box tab, joint search) | open | `docs/GEN3-PLAN.md` 2b.5 |
| In the quiz | 12-18 | shown greyed; only the thruster on FCS II or FCS tabs can be picked | live | web repository |

### 1.6 Geometry and print

| what | when | status | record |
|---|---|---|---|
| The two section splines meet without a corner at the leading edge | 11-21 | live | `src/fingen/loft.py` |
| STL exports sealed (collapsed triangles dropped, pinholes closed) | 12-07 | live | `src/fingen/export.py` |
| A fin thinner at the base than its tab cannot be built: the search knows | 12-03 | live | `optimize.evaluate` (tab fit) |
| FCS II tab: rounded bottom and leading end, a 0.5 mm pocket in the side | 12-17 | live; reviewed in CAD, not yet fitted in a box | `docs/TAB-SYSTEMS.md`, `bench/tabs/` |
| A cambered side fin split into two flat-faced pieces for printing | 12-17 | live; not yet printed | `src/fingen/export.py` |

### 1.7 Simulation tooling (worker repository)

Mesh levels 5 to 8, the exact fin surface for the mesher, volume refinement near the fin,
a held stream, the 2-D section driver, the set kit, polars at arbitrary angles, and the
record of what the simulation recipe can and cannot referee (`docs/CFD-BENCH.md`). All in
use; none of it is part of what a rider's result is computed from.

### 1.8 Ideas recorded and not built

The energy panel and the drag yardstick (11-23), a break-even wave slope as a way to show
drag (11-23), flex as something the search designs (11-23), a release measure from the
lattice (11-23), a check of the wet natural frequency against shedding (11-23), the snap
as a load case of its own for the centre fin (11-19), a speed floor (11-19), a continuous
target for the calm side of the feel and asking tail and roll apart (12-18).

## 2. What generation 3 is, as it runs today

A rider gives weight, mounting (FCS II or FCS), material, the lean angle and speed of the
hardest turn, grip in reserve, the reserve the tabs keep over that turn, and a feel. For a
**thruster** the worker then designs the side fin and the centre fin together:

- **Model.** The three fins as placed on the board, on a vortex lattice whose strips follow
  simulated section data; the knee from the most loaded strip; sweep paying in lost
  leading-edge suction; the fin on the outside of the turn read two ways and counted at
  the worse.
- **Score.** Four goods at the rider's own turn (drag going straight, at the working
  force, at the turn's force; grip), each against an aim, in steps a rider would notice;
  grip is paid up to its aim and no further.
- **Gates.** Tab and blade hold 1.5 times (or what the rider asked) the load of the
  rider's own hardest turn; washout at most 3 %; tip deflection at most 15 % of the span
  at the peak-event load; the section table's range; the tab system's shortest base and
  the board-fit limit on its longest; a depth range (90 to 140 mm) and an aspect-ratio
  range; two injury limits on the outline; grip not under its floor.
- **Recipe.** Five starts, each searched, the best refined; of two level kinds of set the
  more direct; a feel is a second search held to a roll damping relative to the first.
  *(12-21, in the library, live with the lock: six starts, the two best refined; the more
  direct kind only where it holds the asked grip; a feel that moved the set less than a
  rider can tell returns the balanced set.)*
- **Result.** The two fins, the four goods, grip on the rider's scale, tab and blade
  safety factors and the tab's breaking load, and how far roll and tail moved.

It does **not** contain: any measurement on one of its own printed fins; how a fin
behaves after it lets go; flex in the forces (flex only gates); the board's own forces;
any setup but the thruster.

## 3. Features

| feature | in generation 3 as live | note |
|---|---|---|
| Thruster designed as a set from a quiz | yes | the only setup |
| Cambered side fins, camber searched (2 to 5 %) | yes | |
| Grip read from the knee of the placed set | yes | break angles from the simulation recipe are lower or upper readings by section kind |
| Drag in the hardest turn as a good | yes | the score reads it lower than the simulations do |
| Sweep term | yes | |
| Outside fin at the worse of two readings | yes | which reading is right is not known |
| Tab and blade held to the rider's own turn; tab reserve as a rider's choice | yes | the tab's strength is a model |
| Feel as one choice of four | yes | positions run for two riders (12-18); for the quiz's default rider the two calm positions are not reachable, and from the lock such a request returns the balanced set and says so |
| Two kinds of set, the more direct returned | yes | from the lock: only where it holds the asked grip as well, and two kinds are a whole felt step apart in tail or roll (half a step sat inside one kind's scatter) |
| A result names the size limits a set sits on | from the lock | depth (a convention) and base (the board) |
| FCS II tab with pocket and rounded ends; cambered split | yes | not fitted or printed yet |
| Twin, quad, single, 2 + 1 | no (greyed) | scored by the set model in the library; each lacks its own checks |
| US box, Futures | no | box tab built, pin heights unmeasured; Futures not in the quiz |
| Flex in the forces | no | built and anchored on FEM, opt-in |
| Flex gates on the anchored factors | from the lock | in the library since 12-18; the live worker of 12-18 reads the older factors |
| Grooves | no | calibrated, not searched under the set scoring |
| Edge offsets | no | switched off: no real gain |
| Release, stall behaviour | no | decided 11-30 |
| The snap as a load case; a speed floor | no | planned (2.1, 2.3), never started |
| Energy panel | no | idea |
| The board's own forces (planing model) | no | none exists |
| Re-scoring of riders' earlier designs | no | decision D5 never taken |

## 4. What should still go in before the lock

All of it is computing and writing; none needs a bench.

1. **The gates review** (plan item 3.4). First reading done (`bench/gates/walls.md`, 24
   sets): every centre fin and 15 of 24 side fins sit on the upper end of the depth range
   (140 mm); the riders from 75 kg up also sit on the board-fit limit of the base, and
   their drag at the turn's force ends 1 to 7 steps over its aim (70 to 130 N); the low
   side fins sit on the camber floor (2 %), the lower aspect-ratio limit and the widest
   tip the sliders allow; the thickest side fins on the end of the section table. Still
   to do: each wall lifted alone to see what the fin becomes, and each wall named as a
   fact about the board, the print or the rider, a limit of the model, a convention, or
   a leftover.
2. **The two flex gates on the anchored factors**, as part of 1: the only place flex
   shapes a generation-3 fin today, and it reads a third too soft.
3. **Rounds 15 and 16** read and filed: whether the calm sets' gain in a hard turn stands
   on the simulation recipe, and with it the wording of "calmer" and "calmest".
4. **The feel positions for a second rider** (a heavier one): four searches. The quiz's
   numbers for the feel are one rider's.
5. **What a heavy rider is told.** From 75 kg the result is a set held in by depth and
   base whose hard-turn drag is far over the aim. The result page shows the numbers; it
   does not say that the set is on its limits.
6. **The record brought up to date:** `GENERATIONS[3]` ends at 12-07 and lacks the changes
   of 12-17 and 12-18 (blade in the rider's own turn, the two-kinds rule, the response on
   one reading, feel bands on both readings, the low kind's start, the pocketed tab
   section); the plan's checkboxes; `docs/PHYSICS.md` §9c.
7. **The lock itself:** development branches merged and tagged, the site and the worker
   pinned to the tag, the list of known limits below written into the generation's entry.

### State of the seven items (2026-12-21)

1. **Gates review: done** (12-18 to 12-19). Every wall named and classed, ten runs with
   one wall lifted, six decisions taken on 12-19 (`bench/gates/README.md`,
   `docs/GEN3-PLAN.md` D15). One wall shapes the generation: the depth limit of 140 mm, a
   convention, kept for now.
2. **Flex gates on the anchored factors: done** (12-18; `bench/flex-coupled/README.md`).
   Five riders searched again on them (`bench/configs/design-jobs/flexed/`).
3. **Rounds 15 and 16: read and filed** (`bench/configs/README.md`). Both sets start to
   let go where the model has their knee; the calm set drags 2 to 3.5 N less up to 290 N.
4. **Feel for a second rider: done** (`design-jobs/feel2/`): loose is reached at a cost,
   calmer and calmest are not reachable for the quiz's default rider. Decision 5 of D15
   follows from it.
5. **What a heavy rider is told: built** (`optimize.size_limits`, the worker's `limits`,
   a sentence on the result page; web development branch, not deployed).
6. **Records: done** (`GENERATIONS[3]` (viii) to (xi), `docs/PHYSICS.md` §9c, the plan's
   boxes and its table of where each item ended).
7. **The lock: done on 2026-12-21,** on Tobias's word for each step: `gen3` merged into
   `main` and tagged here (`v0.14.0`) and in the worker repository (`v0.7.0`), the
   production worker and the site moved to those tags, `GENERATIONS[3]` closed with the
   known limits below.

Found on the way and changed (each in `bench/configs/forecast.txt` with its forecast):
the two-kinds rule returned starts as found over a job's refined best (two kinds are now
a whole felt step apart); the recipe lost a heavy rider 0.8 of a felt step by which start
it refined (six starts, two refined).

### Known limits, for the generation's entry at the lock

- **Nothing measured on a generation-3 print:** the tab's strength (a model), the
  print's stiffness (the beam is anchored on finite-element runs, not on a bend test),
  the fit of the new tab in a box, the split cambered fin.
- **Nothing ridden.** The steps a rider notices (30 % for a feel, the drag steps), the
  grip floor and its aim are working values.
- **The score's drag in the hardest turn is low against simulation,** and far low past
  the point where the outside fin lets go. Heavy riders' results are the ones that live
  there.
- **The section table is generous to thin sections** (maximum lift 12 to 25 % high
  against tunnel data, the thickness trend inverted); measured drag at lift is 7 to
  24 % over the lattice.
- **Which reading of the outside fin is right is not known;** a fin is searched on the
  worse of the two.
- **The depth limit (140 mm) is a convention.** It costs a 60 kg rider 0.29 of a felt
  step and a 90 kg rider three. From about 75 kg in a hard turn a set sits on depth and
  base and its drag in that turn ends far over the aim; the result says so.
- **The feel:** one choice of four, tail and roll move together; for some riders the
  calm side cannot be had and the balanced set is returned.
- **The search:** a result is the set the search found. Sets it could have returned lie
  up to a tenth of a felt step apart and can look different (an upright side fin and
  one swept 37° for the quiz's default rider; one swept 50° for a 110 kg rider where
  an upright set scores 0.05 better).
- **Not in the model:** how a fin behaves after it lets go, flex in the forces, the
  board's own forces, any setup but the thruster.

## 5. Out of generation 3

- **Needs a bench or the water, so it cannot be closed now:** the tab break test and its
  calibration; stiffness of a print (bend and twist) and with it flex in the forces; the
  field loop (a printed set ridden, the centre-fin A/B); what a rider can feel (the lever
  study); which reading of the outside fin is right; the fit of the new tab in a box.
- **Other setups:** twin, quad, single, 2 + 1; the US box's pin heights; Futures.
- **Model work not started:** the snap as a load case, a speed floor, the board's own
  forces, stall behaviour and release, flex as something the search designs.
- **Display:** the energy panel; a continuous calm side of the feel; tail and roll asked
  apart.
- **Housekeeping decisions:** whether riders' earlier designs are re-scored (D5).
