# Gen 3 work package — "optimize first, then consult the spider"

Started 2026-11-19. Owner: Tobias. Status legend: `[ ]` open, `[~]` in progress,
`[x]` done, `[?]` needs a decision (listed in §D), `[-]` not done in generation 3
(dropped, superseded, or moved to a later generation: the table below says which).

## State of every item at the lock (2026-12-21)

The boxes below were not kept while the work ran; they were set on 2026-12-20 from
the record, item by item. `docs/GEN3-SCOPE.md` part 1 is the inventory with the
place of every record; this table only says where each item of THIS plan ended. An
item's own text is left as it was written.

| item | state | what became of it |
|---|---|---|
| A, B0, B1 | done | 2026-11-19 |
| B2 lattice layer | done | the lattice, table v1 of 42 simulated sections (generous to thin sections: a known limit), camber searched, the knee rule (share 0.606, frozen 11-30); set jobs score the placed set (`lattice-set`), the one-blade path keeps `tier0` as its default |
| B2, knee test on a resolved wall | superseded | those runs diverge; the knee was checked on the wall-function levels 5 to 8 and against measured blades (`bench/knee/`, closed 11-30) |
| B2, discrepancy layer | not built | later generation |
| C scoring rework; 1.1, 1.2, 1.2a, 1.3 | done | four goods of the placed set in newtons and felt steps, each against an aim, grip paid up to its aim (`docs/PHYSICS.md` §9c); the spider's axes are not what a set job scores |
| D centre fin; 2.4 | done, differently | the centre fin has no targets of its own: it is searched in the placed set |
| E validation and release; 3.2 | done | locked 2026-12-21, `v0.14.0` (`docs/GEN3-SCOPE.md` part 4); nothing ridden or measured on a print |
| 0.1, 0.2 | done | frontiers and the lever audit on one blade (`bench/levers/`, 11-20), redone on the placed set on 12-17: one feel choice |
| 0.1b high-angle polars | dropped | closed without a run (11-30: stall behaviour is left out, `docs/POST-STALL.md`) |
| 0.1c section data, foil family | done | `bench/foil-family/`, `bench/section-tables/`, `bench/section-gate/` |
| 0.3 field anchor set | not built | grip's scale is anchored on the two ridden side fins (D11); no regression set of three fins |
| 0.4, 0.5 | done | 2026-11-19 |
| 1.0 input model | done | live in the quiz (weight, mounting, material, lean angle and speed, grip in reserve, tab reserve, feel); `docs/INPUTS.md` was not written, the quiz's pages carry the definitions |
| 1.4 peak margin folded into forgiveness | superseded | a set job has no skill and no peak-margin gate; grip has a floor and an aim |
| 1.5 `docs/LEVERS.md` | not written | the quiz's pages say what each choice does and costs (web repository) |
| 1.6 before/after on riders' files | not run | whether earlier designs are scored again (D5) was never decided |
| 1.7 | done | |
| 2.1 snap load case, 2.3 speed floor | not started | later generation |
| 2.2 immersion gate | dropped | premise withdrawn |
| 2.5 stiffness as a felt quantity | blocked | waits for a ridden A/B that does not exist |
| 2b.1 symmetric sections | done | in table v1; the knee record under this item closed on 11-30 (break angles of thin symmetric blades from the simulation recipe are lower readings) |
| 2b.2 twin, 2b.3 quad, 2b.4 single, 2b.5 2 + 1 | moved | each as far as its text says (scored by the set model in the library); greyed in the quiz; later generation |
| 2b.6 lever audit per setup | moved | done for the thruster (12-17); the others with their setups |
| 3.1 spot checks | done, differently | set simulations of the chain's own sets (rounds 12 to 16, `bench/configs/set-sim/`), not isolated polars of Omar's two specs |
| 3.3 field loop | not possible now | no riding and no bench test for the time being (2026-12-18) |
| 3.3b drag yardstick | idea | recorded, not built (the energy panel) |
| 3.4 gates review | done | `bench/gates/README.md`, D15 |
| parallel: A/B centres for Omar | no result on file | |
| parallel: mount study committed | done | `bench/mount/`, `docs/BOARD-METROLOGY.md`, the two scripts in the worker repository |
| parallel: tier-0 sheet | not written | `docs/MODEL-REACH.md` is the audit of tier 0; set jobs no longer score it |
| parallel: backlog | open | unchanged |

## Why a bigger step

Two defects found in gen 1/2 that small patches cannot fix:

1. **The centre fin.** Gen 1 drove it to the thinnest blade the flex gates
   allow (t/c 0.046, SF and deflection exactly on the limits); gen 2 drove it to
   a t/c 0.17 slab. Same cause, opposite ends: `speed` is a two-sided point
   target, thickness is the only drag knob at fixed planform, and the fleet
   rank turns 0.3 N into 20 points. The centre's design load (Falk steady
   share 0.45) is also unverified against the manoeuvre the rider actually
   feels it in (the snap, back foot over the centre), and nothing checks that
   the centre is in the water when the board is banked.
2. **The objective punishes free improvements.** Four of seven axes are
   monotone goods (speed, drive, hold, forgiveness); the two-sided distance
   taxes overshooting them. Documented instances: the slab; the first gen-2 pro
   search parking peak margin at +0.05° ("spent every other degree on speed");
   the shipped gen-2 side landing at forgiveness 69.8 vs target 70. The
   peak-margin gate was a one-axis patch for this.

Evidence: `bench/mount/` (set CFD: mounting ≤ 7 %, geometry 20–30 %, side env
1.0 and centre env 0.716 confirmed, no t/c lift effect on the centre),
`out/landscape-probe.json` (feasible shell 2–5 % of the cube, non-convex,
condition ~19 000, thickness nearly flat), `out/multistart-*.json` (optima sit
on gates: depth 140.0 ceiling, area-max).

## Principles for gen 3

- **Monotone goods are maximised, not targeted.** Speed, drive, hold,
  forgiveness get floors from the rider and are otherwise pushed to the
  Pareto frontier. Reference-point (achievement) scalarisation, not a
  two-sided distance.
- **Tastes are chosen on the frontier.** Pivot, stability, release (whatever
  survives the audit) are consulted only where improving one costs another.
  Bands, not points.
- **Physical units, rider-scaled.** No six-fin rank. Newtons, L/D, degrees,
  ratios to the rider's own peak force and drag budget.
- **A lever must be felt.** Each offered lever must move its quantity across
  its range by more than a perceptibility threshold (§D2). If the frontier does
  not give that range, the lever is not offered.
- **Thickness is stiffness.** Below t/c ≈ 0.10 it is not a drag knob
  (0.3 N per fin). Flex gates and, if the A/B says so, a felt stiffness
  quantity decide it.
- **The manoeuvre model is the pro's, not our sketch of it (2026-11-19, a second
  pro rider + footage).** There is almost never a steep banked "top turn" where
  the fins approach stall or partly leave the water. The board runs nearly
  straight up the face with the whole tail engaged at low bank; at the apex a
  SNAP yaws the board rapidly, the fins leave the water deliberately for a
  fraction of a second (no control issue), re-enter, and the ride continues in
  a lower cruise turn. Consequences: the steady banked turn (bank angle,
  F_peak = m·g·tan φ, stall margin) describes the bottom turn and rail carves;
  the snap is an impulsive YAW at low bank with the back foot over the centre,
  where the tail's lateral stiffness (force per degree of sideslip, i.e. the
  inverse of our `pivot` quantity) is what the rider feels; the RE-ENTRY after
  the snap is a high-sideslip impact under load where capacity and post-stall
  behaviour decide whether the tail slides. "Not much feedback" from the
  centre reads as low tail lateral stiffness, not as stall or emersion.
  Corroboration (stock images + surfertoday "frontside snap", 2026-11-19):
  the approach is "perpendicular to the wave face" with the tail buried in the
  lip; at the lip "extend your back leg", "stay low while the board pivots and
  completes the arc"; "the thruster's back fin will tighten your turn to keep
  the board working like a clock hand" — the centre is the pivot pin; quads are
  "harder to release the fins when attacking the lip"; the post-snap spray fan
  is the tail skidding at very high sideslip, a controlled release, not a
  failure; a 360 is possible from it. So the snap has three fin phases:
  **drive** (small sideslip, lateral stiffness, centre as fulcrum), **release**
  (sideslip far past the break, the lift must fall off predictably), **re-grip**
  (lift recovers as sideslip comes back, arrests the rotation; a snatchy re-grip
  throws the rider). `release` is therefore not a lore axis to drop — it is the
  physics of the snap we have not measured yet (post-break lift gradient and
  recovery; our polars stop at 16°, the set run has one 20° point).
- **Two load cases, a speed band.** Steady carve (sides dominant, Falk share)
  and snap (centre dominant, foot-station lever-arm split); evaluated at the
  rider's speed floor as well as the design speed (needed CL ∝ 1/V²).

## Order of work (revised 2026-11-19)

Tobias reordered the package: errors first, then the model, then everything
else. The phases below keep their content; this is the sequence.

1. `[x]` **A. Fix the obvious model errors.** Done 2026-11-19, generation
   stamp bumped to 3 (in development), regression tests added:
   pivot arm (signed, board-level — `spider.YAW_ARM_REF_MM`); side-fin trim
   drag read as mounted (`spider.trim_drag_n`); camber no longer converted
   into max lift beyond the validated thickness (`hydro.break_alpha_deg`).
   Known residual of the second: profile drag at negative incidence, ≈ 8 N per
   side fin, waits for section data.
2. `[x]` **B0. Fast-method check, parameter by parameter.** Done:
   `docs/MODEL-EXTENSION.md`, `scripts/vlm_probe.py`. A numpy vortex lattice
   reproduces our CFD lift slopes (1.00–1.13), the set's interference and its
   trends, and the trim toe (3.68° vs 3.65°) at 3–7 ms.
3. `[x]` **B1. Talk about the rest** — done 2026-11-19, all defaults agreed
   (D8–D10 below): foil family tested in CFD; 2-D tables after the recipe
   passes [SK81]; release not offered in gen 3, stall order reported; grooves
   kept as a flex device (A/B flow cost, FEM check of the grooved section);
   edge offsets revisited once the lattice is in; board edge by a lattice
   experiment first, CFD only above 10 %; architecture = lattice + section
   tables + fitted separation model, a thin discrepancy layer with
   uncertainty, the verify queue as the learning loop, every run mined.
4. `[x]` **B2. Build the lattice layer** (D7, approved).
   - `[x]` `src/fingen/lattice.py` + `tests/test_lattice.py` (16 tests: textbook
     wings, the three CFD lift slopes, set interference and its side-offset
     trend, zero-net-force toe, mirror symmetry, convergence, cost). The probe
     scripts now run on the library kernel.
   - `[x]` Section tables: driver `finGenerator-cfd/scripts/section_polar.py`.
     [SK81] gate PASSED with the resolved wall (`bench/section-gate/`: CL_max
     +3 %, slope −7 %; wall functions were the defect) — *withdrawn
     2026-11-21: that mesh had the leading-edge corner, which cancelled the
     model's late break; see "The referee's stream" below.* Table plan: 10
     sections × Re 5.7e5 and 2.8e5, −10…+16° (`~/bench-results/gen3run/tables`).
     First two sections in (`bench/section-tables/`,
     `scripts/section_table_check.py`): on t/c 0.092 table v0 stands where
     the fins trim (drag within 0–12 % from −6° to 0° for the flat section,
     to +4° for the cambered one, lift within 0.03); it is 16–27 % low in
     drag under load (+2…+12°), 3–13 % high in maximum lift, and 2.3–4× low
     in drag past the stall.
     Thin cambered sections in (`bench/section-tables/thin-cambered/`,
     `scripts/section_edges.py`): at t/c 0.070 the attached range is
     −3.5…+8°, two degrees shorter at each end than at t/c 0.092, and the
     table has it a degree or more too wide at both. **The ends of the
     attached range are v1's first job**: carried as quantities of their own
     and polars blended aligned on them, not through them. Third batch
     queued (`~/bench-results/gen3edge`): quarter-degree edge pass, and
     sections at 1–2 % camber, t/c 0.05 and 0.12, and Re 2.8e5 on a thin one.
     Open: no measured polar behind the referee's lower end yet.
     2026-11-20: thin-cambered batch complete — 4.5 % camber on t/c 0.092 is
     attached from −6° to +12°, 2 % on t/c 0.070 from −4.5° to +6°. **Table v1
     is in** (`scripts/build_section_table_v1.py`, `hydro_model="lattice-v1"`):
     v0 warped onto the referee's sections, exact at its five cambered nodes,
     held at the edge of their box outside it (t/c 0.070–0.092, camber
     2–4.5 %, Re 5.7e5). Running: the edge pass and the third batch. Queued
     behind them (`~/bench-results/gen3ctl`): the referee one surface level
     finer around three lower ends, and mesh level 5's cells with wall
     functions in 2-D on the 4.5 % / t/c 0.092 section.
     2026-11-20, later: edge pass and third batch in — **twelve cambered
     sections** (t/c 0.05–0.12, camber 1–4.5 %, one of them at Re 2.8e5).
     Both ends move a degree per 0.01 of t/c, hardly with Reynolds number.
     The v1 of the day before passed a blind check on the seven new sections
     (10 of 14 ends inside the referee's bracket). Rebuilding showed that the
     shipped file did not reproduce its own sections once a second Reynolds
     number was in, and that above Re 5.7e5 it followed v0's trend (root
     strips read 0.5–1° too wide). **Builder reworked**: ends fitted as the
     referee has them, Reynolds number apart, the cliff below the lower end
     as a mark of its own, half-octave Reynolds numbers and quarter-degree
     angles, and a report that reads the shipped file through the library
     with a leave-one-out column (ends known to 0.4° rms between sections).
     The candidate's drag at −4.5° went from 6.3 to 8.7 N (level 5: 9.4).
     **Controls in (`bench/section-tables/controls/`):** (1) the level-5 3-D
     polars' excess at −4.5° is their wall functions: the same cells in 2-D
     separate between −3.5° and −4.5° on a section the resolved wall holds to
     −7° (cd 0.0276 against 0.0145 at −4.5°). (2) **The referee's lower ends
     are not converged**: one surface level finer, thin sections stay attached
     0.25–1.5° further and 4.5 % / t/c 0.092 lets go 0.7–2.2° earlier — about
     ± 1° on every lower end in v1, and less dependence on thickness. (3) Re
     9.7e5: upper end unchanged, lower end 0.4° out.
     **Resolved 2026-11-21 (`bench/section-tables/nose/`): it was the
     outline, not the cell size.** The surface handed to the mesher had 100
     points and two splines meeting at the leading edge: a corner of 33° and
     32 µm off the section at the tip of a 0.65 mm nose, and the mesher's
     curvature rule refined only that tip. With the outline exact (400
     points, one spline through the leading edge) and cells of one size on
     the first 2 % of chord, three mesh levels agree (lift within 0.2 %,
     drag within 0.5 %, the same break), and the test section (3 % / t/c
     0.07) is attached from −6.0° to +10.0° where v1 has −4.3° to +8.1°:
     **two degrees wider at each end.** The same mesh on the old outline
     separates a degree early at each end. Finding (2) is superseded with
     it: 4.5 % / t/c 0.092 holds to −7.5° and beyond +13°. Recipe fixed
     (nose cells 0.023 mm, faces 0.375 mm; finer faces and finer
     trailing-edge corners move lift by 0.01 at most and no end). Eighteen
     sections are being rerun on it (the table's twelve cambered ones, the
     Re 9.7e5 control and five symmetric; the driver marches outward and
     finds each end itself); then v1 is rebuilt, the knee share refitted
     and the searches rerun. Everything that rests on v1's ends — the candidate's
     drag at −4.5°, "a thin cambered section stops being cheap", the hold
     numbers — is to be re-read on the rebuilt table.
   - `[x]` **The builder's own nose (2026-11-21).** `loft._section_sketch`
     drew every section with two splines whose meeting at the leading edge was
     left to the interpolator: the generated solid had the corner too
     (measured on its sketch: 33.4° and 32 µm at 100 points, 8.8° and 2 µm at
     400). Both splines now carry the section's own tangent at that vertex
     (`foil.le_tangent`): no corner at any point count; the shape error is the
     points' (39 µm at 100, 8 µm at 200, 2 µm at 400). The section face is put
     together from its edges, because a build123d sketch concatenates splines
     that meet tangentially and the concatenated curve is a refit (0.1 mm off
     at mid-chord): that, not planarity, is what stopped end tangents before.
     No print and no level-5 mesh sees the difference (cells of 0.3 mm and
     more); a 3-D run with a nose band wants `n_foil_points=400`.
   - `[x]` **The referee's stream (2026-11-21, `bench/section-gate/`).** The
     2-D referee's inlet (5 % turbulence over a tenth of the chord, the 3-D
     recipe's rule, decaying over 20 chords) had never been varied. On the
     NACA 0012 at Re 7e5 it reaches the section with an eddy viscosity 1100
     times the molecular one. Lift is the same in every stream tried; drag is
     12 % above tripped tunnels ([McC87]) and the break a quarter to half a
     degree later than in a quiet stream. A quiet stream is not the answer at
     the table's Reynolds numbers: the model then leaves the layer laminar
     over a fifth to two fifths of the chord at Re 1.4e5 ([RS09]; seen in
     the skin friction). The table moves to a held stream ([SR07]; k = 1e-3
     U², ω = 5 U/c, both kept up to the section): 4.5 % above tripped tunnels
     at Re 7e5, no laminar run at Re 1.4e5. All 35 sections were rerun
     on it, with four more where the upper end jumps (t/c 0.05 to 0.08)
     (`bench/section-tables/rerun-held/`; the old-inlet sections stay in
     `rerun/` as the comparison), and v1 was rebuilt from the 39 on
     2026-11-22 (docs/MODEL-EXTENSION.md, "Section table v1 on the converged
     referee"): the table is the referee at every section (lift within
     0.0013, drag within 1.4 %), the knee share is refitted from 0.715 to
     0.606 with the tunnel fin at 12.0° as before, a section's limit for the
     knee is the most lift it carries attached (`SectionPolar.cl_limit`), and
     D11's floor follows the gen-2 side from 0.72 to 0.70. Against a
     wall ten times finer the table's recipe reads drag 4–5 % low and its
     ends 0.5–1.5° early, on two sections alike (`bench/section-gate/`,
     section 4); proposed: keep the recipe and state the offsets (a decision
     for Tobias; the fin-level check moved side-fin knees by half a degree or
     less). The first
     gate's "passed" is withdrawn with it: on the exact outline the NACA 0012
     peaks 18 % high and 2° late and the NACA 4415 reads 11 % high at 10°, in
     every stream. That is the fully turbulent model, so the table's upper
     ends are upper bounds and the knee share stays fitted on a tunnel fin.
     The 3-D writers take the stream as an option (`held_stream`, off by
     default). The level-5 control (the twin keel alone,
     `bench/phase2b/twin-set/`): drag 5 % lower at 0–4° of incidence, 1–2 %
     at 12–16°, lift 1 % lower; every level-5 polar on record is on the old
     inlet.
   - `[x]` Lattice corrected 2026-11-20 (docs/MODEL-EXTENSION.md, "The
     lattice: control points and induced drag"): control points at the
     middle of each strip's clustering-angle step (lift of ten strips within
     0.3 % of the fine lattice; it was 2.8 % high), induced drag read in the
     far wake (`lattice.far_wake_drag`; the force sum on the bound legs was
     17 % low). The [BW04] drag polar at the tunnel's lift is matched within
     0.002 with the board mirror; level-5 polars at +4° within 3 %. Every
     fin holds 2.8 % less and pays about 0.5 N more at the working force
     than the `lattice` models said before.
   - `[!]` Knee test: resolved-wall 3-D runs DIVERGE within 40 iterations on
     the gen-2 side (59 % layer coverage) and on the [BW04] replica (78 %),
     gentle start included. Parked as its own task: continuation from a low
     angle, or mesh work on the level-4 recipe. Until then the tunnel data
     are the only referee past 12°.
   - `[x]` `fingen.sections` + shipped table v0 (NeuralFoil, tripped) and
     `lattice.solve_viscous` (strip decambering). Tunnel drag polar reproduced
     through the linear range; flat-inside drag at toe angles within 8–12 %
     of CFD; lift 20 % above the tunnel by a constant factor; no knee.
   - `[x]` Grooves: FEM check folded into `flex.py` (GROOVE_NOTCH_K = 0.60,
     GROOVE_STRESS_KT = 1.20; three anchors within 3 %).
   - `[x]` Swap it into `evaluate`: DONE behind `RiderSpec.hydro_model`
     (`"tier0"` default, `"lattice"` opt-in; `bladehydro.py`): lift slope,
     zero-lift angle, CP, trim drag as mounted, drag at the working load.
     Before/after on every archived winner: `scripts/hydro_model_compare.py`.
     Flat-inside sides cost ×3 going straight under the lattice model; a
     re-search with only flat-inside foils dodges that by thinning — so the
     default flips only after camber is searched and the goods are one-sided.
     Still to swap: interference in place of the Falk table, load shape for
     the flex model, roll damping by a rate boundary condition.
   - `[x]` Camber as a searched parameter (D8): IN, opt-in
     (`RiderSpec.side_foil = "cambered"`, one camber gene, 0–5 % at 40 %
     chord). First search: the shipped planform with 4.3 % camber on t/c 0.074.
     Its CFD polar (`bench/cambered-candidate/`) confirms the lift to 0.005 in
     C_L and disputes the drag: 9.9 N going straight against the model's
     5.4 N. Resolved (docs/MODEL-EXTENSION.md, "The cambered candidate was a
     second exploit"): two causes. (1) Table v0 draws the attached range of
     thin cambered sections too wide; with the referee's sections through
     the lattice (`scripts/rans_fed_lattice.py`) the candidate costs 8.0 N
     and is withdrawn. (2) Level-2 and level-3 polars read cambered fins high
     below about −3°: the nose is under-resolved. In 2-D on the same cells
     the sections show +26–43 % at −3.5° (`bench/section-tables/mesh-recipe/`);
     on mesh level 5 (one more surface refinement) the 3 % camber fin drops
     from 6.9 to 5.4 N at −3.5°, within 0.5 N of the lattice with referee
     sections (`bench/cambered-candidate/mesh-level-5/`). Level 5 is the
     recipe for a cambered fin's drag going straight (2026-11-20: the best
     3-D mesh there is, not a referee for the last 10 % — its friction is a
     third low and its pressure drag high, and at −4.5° it reads 1.2–2.4 N
     above the model on fins the 2-D referee has inside their range;
     `bench/cambered-candidate/mesh-level-5-v1-neutral/surface-split.md`).
     A search with
     referee sections goes to ~11 800 mm², depth 121, camber 2.3–2.6 %,
     6.1 N — outside the referee's nodes and pinned to its −3.5° sample, so
     it names the sections to run, not a fin. No cambered fin is exported
     before table v1.
     2026-11-20, on table v1 and the corrected lattice: six neutral searches
     end either on 10 700 mm², depth 140, 4 % camber with t/c 0.12 at the
     base thinning to 0.06 at the tip (6.3 N going straight), or on
     12 500–13 000 mm² with t/c 0.06–0.07 and 2–3 % camber. Both are outside
     the box of the referee's nodes; the sections at t/c 0.05 and 0.12 decide.
     Still no cambered fin to export.
     2026-11-22, on the table rebuilt from the converged referee (39
     sections, inside the box now): five of six seeds under D11 agree on
     8 200–8 900 mm², depth 138–140, 3.3–4.6 % camber on t/c 0.08–0.11,
     4.4–4.6 N going straight, hold 0.79–0.82: the same fin as on the table
     of 11-20 less its smallest versions. What stands between it and an
     export is one check: the drag going straight of a cambered fin rests on
     the 2-D referee (4.6–5.1 N), and mesh level 5 reads 6–9 N on a nose it
     does not resolve (docs/MODEL-EXTENSION.md, "Section table v1 on the
     converged referee", section 6). Either number is far below a flat inside
     face's 12.5 N; the choice of camber does not hang on it, the size of
     the claim does. Mesh level 6 on the first candidate (the same day,
     `bench/cambered-candidate/mesh-level-6-candidate/`): going straight 9.9,
     7.7 and 6.5 N on levels 2, 5 and 6 against the lattice's 5.1 N, on the
     lattice at −2.5°, 12 % above at −3.5°, 57 % at −4.5°. The series is
     still falling; a nose band along the leading edge would end it. On the
     gen-2 planform (`bench/cambered-candidate/mesh-level-6/`) level 6 has
     the flat inside face at 13.1 N going straight (level 5: 13.3, lattice
     12.5: converged) and 3 % camber on t/c 0.092 at 5.0 N (level 5: 5.9,
     lattice 4.6): the factor between the two is a 3-D CFD result now.
     Zero-lift angle tied to toe: still open.
   - `[x]` Fitted separation model for the knee: first cut IN, opt-in
     (2026-11-20, `hydro_model = "lattice-knee"`, `bladehydro.knee`,
     docs/MODEL-EXTENSION.md "The knee"). The blade leaves its line when its
     most loaded strip reaches 0.70 of its section's lift at the section's
     break; 0.70 is fitted on the [BW04] tunnel fin (12°) and then finds the
     knee of all seven side-blade polars within about a degree
     (`scripts/knee_survey.py`, `bench/knee/`). The aspect-ratio rule is 4–6°
     late on every blade slenderer than the tunnel fin: it credited the
     shipped gen-2 side with hold 1.04 where the strips give 0.74 (gen-1 side
     as ridden: 0.61). Misses the symmetric centre (7.2° against ~10°; no
     symmetric referee sections yet). Mesh level 5 in one-degree steps on
     four blades (2026-11-20, `bench/knee/one-degree/`): a side blade breaks
     inside one degree; the criterion ranks the three side blades as the CFD
     does (within 0.5°) and sits 1.1–1.6° early on all of them, lift at the
     knee 3–7 % low — the share is fitted on the board mirror; left as is,
     the hold floor moves with it. (2026-11-22: share 0.606 of the most lift
     the section carries attached, on the rebuilt table; side blades 0.5–1.5°
     early; the measured hydrofoil of [Zar14] is 0–2 % below its line at the
     criterion's angle and 2–5 % two degrees on, so the criterion marks the
     onset and "5 % below" comes two degrees later.) The centre lets go gradually and keeps
     most of its slope: its hold needs its own reading (Phase 2). Below the
     knee the lattice carries lift within 2 % and drag at turning load
     within 1–5 %. **Decided (D11):** what hold is measured against.
     Still open: nonlinear step for stall order. Original note:
     Now with a reason to go first: `hydro.stall_alpha_deg` (break held at 12°
     above AR_eff 2.5, +8° per unit of aspect ratio below) had no bench below
     AR_eff 2.5 and implies a maximum lift that dips 15 % at its kink. The
     kink is what makes an oversized fin a second optimum
     (`docs/MODEL-EXTENSION.md`, "The oversized fin"). `bench/paddle-probe/`
     is the first polar in that range and anchors the linear part there. The
     referee for the knee itself is the [BW04] tunnel fin (lift still rising
     at 24°) and the resolved-wall sections — NOT the steady 3-D polars, which
     flatten past the knee.
   - `[-]` Discrepancy layer with uncertainty over physical features; the
     verify queue feeds it (D10).
5. `[x]` **C. Scoring rework** (Phase 1 below) — on top of the extended model,
   so the levers are defined on physics that exists. First cut IN, opt-in
   (`RiderSpec.scoring = "frontier"`, items 1.1/1.2 for the side blade): three
   goods in physical units — drag going straight, drag at the working load,
   hold — one-sided, reference-point objective, tastes as optional bands.
   What its first test showed (`scripts/frontier_demo.py`, record in
   `docs/MODEL-EXTENSION.md`):
   - hold and the peak margin are ONE reserve; scoring both made an oversized
     fin a second optimum. Fixed: hold is scored, the margin reported and gated.
   - for the 60 kg pro the speed lever is empty: the lean fin sits on its gates
     (2° peak margin, 140 mm depth corridor, minimum base), so neutral and
     speed-first aspirations return the same fin. Only hold moves the design.
   - area is nearly free in the model (lean → oversized: +1.5 N per fin going
     straight, half a noticeable step, for two steps of hold), and nothing
     contradicts it: in CFD (`bench/paddle-probe/`) the large fin is still
     linear at 12° (409 N), makes the 318 N peak force at 8° for 35 N, and
     costs half a step to one step more going straight. (Its numbers past the
     knee, like every fin's in steady RANS, are lower bounds and settle
     nothing — the tunnel fin keeps lifting to 24°.) What opposes area in the
     water is not in the model; release is the leading hypothesis, untested.
   Open, in this order: **hold as a requirement** at the speed floor of the
   design point instead of an open-ended good (needs D4); **drag at the peak
   force as a good** (item 1.3 — the one place the fins differ by felt
   amounts); **release** — the price of reserve in a snap — as the missing
   counterweight (0.1b, Phase 2 snap case); the gates that bind every lean
   winner (depth corridor = convention; shape sliders on their box edges).
6. `[x]` **D. Centre fin** (Phase 2). 7. `[x]` **E. Validation and release** (Phase 3).

Already done from Phase 0: 0.1 frontiers (both riders), 0.4 manoeuvre
catalogue, 0.5 model reach. 0.2 lever audit waits for B2 (its draft ranges
were inflated by the old pivot arm).

**Lever audit, first cut on the present scoring (2026-11-20, `bench/levers/`,
one rider: 60 kg, 55° at 8.5 m/s).** The two drags are results, not levers
(they move by a third of a felt step at most over every sensible setting).
Hold is cheap in drag (0.72 → 1.10 for a quarter of a step). The two tastes
are real levers (yaw stiffness 0.6–1.5 × the baseline, roll damping
0.45–1.6 ×; the fin changes visibly), free within ± 20–25 %, and tied to
each other and to hold through the size of the fin. Consequence for the
rider inputs (1.0, 1.5): ask for hold and for the feel; show the drags as
what comes out. **Also in:** `RiderSpec.bank_deg`, the lean angle of the
design turn given directly (1.0), with `skill` kept for existing rider files.

## Phase 0 — evidence before design (no model change)

- `[x]` **0.1 Frontier characterisation.** Sample the feasible shell for Omar
  (60 kg PRO 8.5 m/s) and a 75 kg intermediate (6.4 m/s); keep the
  non-dominated set in the four monotone goods, in physical units. Report per
  rider: frontier extent per good; which sliders move along it; kinks (knee,
  gates); and the range each taste quantity (yaw stiffness, roll damping,
  release proxy) spans across the frontier. Script
  `scripts/frontier.py`, output `out/frontier-<rider>.json` + a sheet.
  Acceptance: a table "lever → range on the frontier in physical units" for
  both riders. Cost: evaluate is 10 ms, 200k samples ≈ 35 core-minutes.
- `[-]` **0.1b High-angle polars for release.** Isolated polars at 20/25/30/35°
  for the three field fins (gen-1 side, gen-2 side, ridden centre) on the EPYC,
  steady RANS first (past ~25° treat as indicative, URANS later if it matters).
  Question: does the post-break lift gradient separate the three, and does it
  order them the way the riders did? Decides whether `release` can be a
  measured lever (post-break slope) or stays unoffered.
  *Literature first (2026-11-30, `docs/POST-STALL.md`):* a survey of open
  measurements past the stall, asked for by Tobias in place of more
  simulation. After the break a fin of aspect ratio 2-4 carries a lift
  coefficient of about 0.6 whatever its section, Reynolds number or finish
  (0.8 for cambered wings of aspect ratio 6); what differs between fins is
  how far above that level they were and how abruptly they fall, which no
  source predicts for a swept fin. Steady polars at 20-35° from the
  simulation would add nothing to that. **Decided the same day:** stall
  behaviour is left out of generation 3 altogether; much later, printed fins
  in a tunnel. This item is closed without a run.
- `[x]` **0.2 Lever audit.** From 0.1 plus the perceptibility thresholds (§D2):
  keep / merge / drop for each of the seven axes, with the number that decided
  it. This is the gate for Phase 1. → decision **D1**.
- `[x]` **0.4 Manoeuvre catalogue (done 2026-11-19).** `docs/MANOEUVRES.md`: WSL
  judging criteria mapped onto fin quantities; the carve-vs-slide split; 16
  manoeuvres with fin phases and load cases; published speeds (per-wave
  average ≈ 4.6 m/s, typical peak ≈ 7, competitive mean max ≈ 9–10, fastest
  12.5) and the one published snap telemetry point (9.1 m/s, >200°/s, 1.77 g —
  which matches the 55° bank). Feeds 1.0 (speed band wording), 2.1, 2.2′ and
  the lever audit.
- `[x]` **0.5 Model reach audit (done 2026-11-19).** `docs/MODEL-REACH.md`,
  `scripts/model_reach.py`, `out/model-reach.md`. Hydro sees four numbers
  (area, AR, half-chord sweep, thickness-as-camber); tip width, LE fullness,
  TE shape, the 12 offsets, tip thickness and grooves are invisible to the
  goods. Three defects: the pivot arm is inverted for sweep < 45°; side-fin
  trim drag is read on the isolated fin at +1° while the set CFD says 13.3 N
  per fin at the toe angle vs the model's 8.7; thickness-as-camber is
  extrapolated 1:1 into CL_max far beyond its validation (t/c 0.09–0.10) and
  manufactures the frontier's high-hold corner. → **D7**.
- `[x]` **0.1c Section data and the foil-family test (updated 2026-11-19).**
  NeuralFoil probe done (`docs/MODEL-EXTENSION.md`): it reproduces zero-lift
  angle and the flat-inside drag at toe angles (11.2 / 15.2 / 19.2 N vs set CFD
  11.2 / 13.3 / 16.1), but over-reads maximum lift by 16–29 % through the
  lattice. Compute, in order: (i) one isolated 3-D polar of the gen-2 side
  planform with `FoilFamily.CAMBERED` 3 % at 40 %, angles −4.5, −3.5, −2.5, 0,
  4, 8, 12, 16°, plus the same negative angles for the flat-inside original —
  tests the claim that the flat inside face costs ≈ 9 N per fin going
  straight — **DONE 2026-11-19** (`bench/foil-family/`, driver
  `finGenerator-cfd/scripts/polar_angles.py`): confirmed, see D8; (ii) 2-D RANS section
  tables on the EPYC — new driver `finGenerator-cfd/scripts/section_polar.py`
  (±20 c graded domain, resolved wall, slab collapsed to a true 2-D mesh);
  [SK81] NACA 0012 gate launched 2026-11-19 (`~/bench-results/section`), the
  old recipe read slope −19 %, CL_max −32 %: flat-inside, cambered 2–3 %, symmetric; t/c 0.05–0.12; Re 3e5 and
  6e5; −10…+16° — referees the section lift limit (tool 1.25–1.40 vs 0.85–1.0
  implied by the fins).
- `[-]` **0.3 Field anchor set.** The three fins with rider verdicts (gen-1
  sides "sliding in the top turn", gen-2 sides "control way better, a bit of
  drag", gen-1 centre "not much feedback in the snap") become a regression set:
  any new scoring must order them consistently with the verdicts.

## Phase 1 — scoring rework

- `[x]` **1.0 Input model: facts, design point, preferences.** Decided
  2026-11-19: no presets, no skill or wave-size inputs, no target prior. Three
  kinds of input, kept visibly apart, each with a written definition, unit,
  physics path and "what you will notice" in `docs/INPUTS.md`:

  **Facts** (not choices): weight; mounting system (tabs); fin configuration;
  material. Finish (epoxy coat) logged as a modifier later.

  **Design point** (physics, chosen directly by the rider, explained):

  | input | range | what it sets | what we tell the rider |
  |---|---|---|---|
  | bank angle φ | 30–55° | peak turn force F_peak = m·g·tan φ × fin share; the load the structure is sized for and the stall margin is read at | "how far you lay the board over in your hardest turn": 30° ≈ 0.6 g sideways, cruising turns; 40° ≈ 0.85 g, committed carves; 48° ≈ 1.1 g; 55° ≈ 1.4 g, full-rail pro turn. For a 60 kg rider that is 128 → 318 N on the fin |
  | speed band | design speed and floor, m/s | q at which drag, L/D and capacity are read; the floor sets the needed CL (∝ 1/V²) and the immersion/snap cases | "your down-the-line speed in the waves this set is for": ~5–6 m/s small/soft, ~6.5–8 m/s head-high, ~8–10 m/s big/steep. (Assumption to confirm: both numbers are direct inputs, like φ.) |

  The old `Skill` table (bank 30/40/48/55°, speed 5.5/6.4/7.5/8.5 m/s) stays
  only as a migration map for existing `riders/*.json`; it is no longer an
  input. `default_spider_targets` (the skill/weight prior on the spider) is
  retired. Wave size does not exist as an input; a quiver is two design points.

  **Preferences** (the spider): the surviving taste levers (0.2) as bands, and
  the floors on the monotone goods, forgiveness first, each with a hard
  physical minimum, a suggested value for the chosen design point, and the
  exchange rates from the frontier ("pivot 40 → 70 costs 6 N at trim and 2°
  of margin here"). No prior from anything; the rider chooses.

  Gate tolerances (stress SF, washout, deflection) stop being per-rider fields
  and become global constants, or functions of the design point if the field
  data says so. `area_max_factor`, `practical_corridor` stay developer
  switches. Web quiz follows `docs/INPUTS.md` later (UX, not this package).
  **State 2026-11-20.** In the library: `RiderSpec.bank_deg` (lean angle
  direct; `speed_ms` was already direct), `hold_min` and the strip-knee floor
  and aspiration (D11). The web quiz now asks exactly these inputs
  (T-FINS-web, branch `quiz-wizard`, `fins/quiz.py`): facts → lean angle and
  speed → grip in reserve → tail and roll feel. **The quiz is kept in step
  with this list**: when an item here changes what a rider can choose, the
  quiz changes in the same piece of work. Not built yet, and what the quiz
  already sends: the two tastes as MULTIPLES of the balanced fin's own yaw
  stiffness and roll damping (`{"tastes": {"yaw_stiffness_nm_rad": 0.8,
  "roll_damping_nm_s": 1.0}}` beside the rider). Turning them into bands
  takes the balanced search first, then a second search with the band — item
  1.7. Open from the plan above: the speed floor as a second input (waits for
  D4), the finish as a logged modifier, `docs/INPUTS.md`.
- `[x]` **1.7 Tastes relative to the balanced fin.** `optimize` wrapper for a
  rider with taste multiples: search the balanced fin (no bands), read its
  yaw stiffness and roll damping, set `taste_bands` from the multiples
  (looser: an upper bound, stiffer: a lower bound, as in `bench/levers/`), and
  search again only if a multiple is off 1. The result reports both fins and,
  per good, the shortfalls in felt steps (`margins.shortfall_*`), which is
  what the quiz's result page draws. The reachable range is not the same for
  every rider (the quiz offers 0.6–1.5 × and 0.45–1.6 ×, from one rider):
  report when a band was not reached.
  *In, 2026-11-22:* `optimize.optimize_with_tastes(rider, tastes, …)` returns
  a `TastedResult`: the balanced fin, the tasted fin (none when every
  multiple is within 2 % of 1), the balanced fin's own two tastes, the bands
  the second search was held to, where its fin ended as multiples of the
  balanced one and whether that is inside the band (3 % tolerance);
  `tasted_result_to_dict` for a worker to write. It takes what the quiz
  sends as it is. Both searches start from the template and use the same
  seed; each gets the full budget. Not done here: the worker in T-FINS-web
  that calls it, and the result page.
- `[x]` **1.1 Physical-unit axes.** Replace `_normalize` (fleet rank) with
  per-axis physical scales: trim drag and turn-load drag in N relative to the
  rider's estimated board drag; L/D at work and at peak; hold as
  F_max/F_peak; forgiveness in degrees; pivot as yaw stiffness per rider
  moment; stability as roll damping per rider roll inertia. Document each
  scale in `docs/PHYSICS.md`.
- `[x]` **1.2 Reference-point objective.** Monotone goods: achievement
  scalarising function `max_i w_i (t_i − f_i) + ρ Σ (t_i − f_i)`, targets are
  floors/aspirations, overshoot free and rewarded by ρ. Tastes: band penalty,
  zero inside the band. Gates unchanged except 1.4.
- `[x]` **1.2a Remove what the model cannot see (option A of MODEL-REACH).**
  Pivot → signed board-level tail lateral stiffness q·A·CLα (no arm); release
  proxy dropped until 0.1b; side-fin trim drag evaluated at the toe angle from
  a curve fitted to the set CFD (toe default 3.5°); flat-inside t/c capped to
  the validated band until 0.1c; stage B (edge offsets) off; shape sliders left
  to structure, roll damping and safety only.
  *Edge offsets: in, 2026-11-22.* Under frontier scoring the search no longer
  opens the twelve edge offsets unless asked (`RiderSpec.edge_offsets`).
  Drawn for the first time (`bench/design-points/`), the fins they made were
  slender blades on a base flare, the chord spread until five or six strips
  reach the knee criterion together; searched on the sliders and camber
  alone the fin is an ordinary raked one and reads 0.00–0.06 worse in score,
  a tenth of a felt step at most. 3-D polars of both versions for one design
  point (`bench/design-points/cfd/`, 2026-11-23): the plain fin does what
  the model says (lift within 0.004, drag within 6 % from −3.5° to the knee,
  leaves its line at 9.1°); the offset-shaped one leaves its line at the
  same angle and carries 12 % less side force there, where the model had it
  1 % ahead: the offsets had moved the criterion, not the fin. A twin of the
  plain fin with a narrow tip leaves its line 1.5° earlier (criterion: 1.8°),
  the first test of that lever. Still parked on bounds: depth (corridor),
  base (tabs), tip width (0.60).
- `[x]` **1.3 Turn-load drag.** Add drag at the peak force to the drive/speed
  reading (this is where fins differ 3×; trim differs 1.3×).
  *In on the set, 2026-11-30:* the set's drag when it makes the turn's force
  (or at its knee, priced at the ratio it has there) is a fourth good under
  `hydro_model = "lattice-set"` (`DEFAULT_ASPIRATIONS_SET["turn_drag_frac"]`,
  0.40 of board drag). For 60 kg, 7.5 m/s and 48° the sets on file read 35 N
  (a single) to 85 N (the gen-2 thruster). One blade cannot be asked: its
  drag near its own break is not in the lattice.
- `[-]` **1.4 Fold the peak-margin gate into one-sided forgiveness.** Floor by
  skill (pro 2°, intermediate 5°, cruiser 8°; to confirm), gate removed.
- `[-]` **1.5 Rider-facing lever descriptions.** For each surviving lever: what
  it changes on the fin, what it costs, what the rider will feel, the range in
  plain words. Lives in `docs/LEVERS.md`, surfaced by the web app later.
- `[-]` **1.6 Before/after.** `scripts/before_after.py` on every `riders/*.json`
  and on the Phase 0.3 anchor set. Report what moved and why.

## Phase 2 — the centre fin

- `[-]` **2.1 Snap load case (reformulated 2026-11-19).** Not a banked peak
  turn with a load share. An impulsive yaw at low bank, tail fully immersed,
  back foot over the centre: the centre's job is tail lateral stiffness,
  dF/dβ = q·A·slope·env, and its force at the sideslip the snap builds before
  the fins exit. Quasi-steady first (unsteady lift build-up noted, not
  modelled). The foot-station lever arm still sets how much of the tail load
  the centre takes versus the sides (F_c = F·(x_f − x_s)/(x_c − x_s)); it needs
  board stations and pad kick (→ **D3**). Today's ridden centre has ≈ 0.57 of a
  side's lateral stiffness (area 0.79 × env 0.72), which already reads as the
  complaint.
- `[-]` **2.2 Immersion gate — premise withdrawn.** The bank-induced
  "centre out of the water in the top turn" picture is not what happens; the
  fins leave the water only in the snap itself, briefly and by intent. Dropped
  unless footage shows a partially emerged tail in the carve. Replaced by
  **2.2′ Re-entry case:** after the snap the fins re-enter at high sideslip
  under the rider's weight; capacity at high α and the shape of the post-stall
  plateau (gen-2 side: 0.80 → 0.83 from 12° to 16°; ridden centre 0.55 → 0.58)
  decide whether the tail slides on landing. Define the re-entry sideslip and
  load from footage (→ **D3**), score as a one-sided floor on capacity at that
  angle.
- `[-]` **2.3 Speed floor.** Evaluate capacity, forgiveness and the snap case at
  the rider's speed floor (big-wave: 6 m/s), not only the design speed.
- `[x]` **2.4 Centre role under the new scheme.** Replace
  `_CENTER_TARGET_OVERRIDES` with the centre's own floors and the subset of
  levers that apply to a symmetric blade; keep env 0.716 (confirmed).
- `[-]` **2.5 Stiffness as a felt quantity (conditional).** If the A/B
  (131/0.066 vs 131/0.090) says the stiffer centre feels better, add tip
  deflection at peak load as a monotone good or a band; otherwise the flex
  gates alone decide thickness. Blocked on field result.

## Phase 2b — the other four fin configurations (added 2026-11-20)

The quiz offers five setups. Generation 3 as it stands can design ONE blade
of one of them: the side fin of a thruster. Everything in B2 and Phase 1 (the
lattice checks, the 3-D polars, the strip knee, the hold anchor, the lever
audit) was done on thruster side fins; the thruster's own centre is Phase 2.

| setup | what the library does today | what is missing before it can be offered |
|---|---|---|
| thruster | side fin: the full generation-3 path. Centre: generation-2 logic (the speed-target defect) | Phase 2 |
| twin | the side fin by the same path, with an ASSUMED load share (0.75); no set run, no anchor for hold | 2b.2 |
| quad | the front fin as if it were a thruster side with an assumed share (0.45); the rear fin is not designed; interference is the thruster centre's, borrowed | 2b.3 |
| single | a symmetric blade on section table v0 (no referee section), and a strip knee that misses the one symmetric blade it was tried on (7.3° against about 10°) | 2b.1, 2b.4 |
| 2 + 1 | sized as if the small side fin were the dominant one; the centre, which carries the turn, is left at the template | 2b.5 |

- `[x]` **2b.1 Symmetric sections** (shared with Phase 2). 2-D referee
  sections of the symmetric family on the settled mesh recipe (t/c 0.05–0.12,
  two Reynolds numbers), folded into table v1; then the strip knee re-read on
  the gen-1 centre polar and refitted or split by family if it still misses.
  The one-degree polar of that centre (`bench/knee/one-degree/`) shows what
  the reading has to be: its section lets go gradually from 8° and the lift
  keeps climbing at about 80 % of the slope, so a symmetric blade has an
  onset and a slower line after it, not a break. Hold for it is to be
  defined on that, not on the side blade's knee.
  *In, 2026-11-20 (`bench/phase2b/centre-thick/`):* the same centre with
  t/c 0.09 on mesh level 5 stays on its line one degree longer and then
  breaks sharply (10 % below at 10°, highest lift 0.56 against 0.63) — on a
  mesh with three cells per nose radius, so the direction is not
  established. *Running:* five symmetric sections (t/c 0.046–0.12) in the
  2-D rerun on the converged recipe.
  *In, 2026-11-22 (table rebuilt on 39 sections, nine of them symmetric;
  docs/MODEL-EXTENSION.md, "Section table v1 on the converged referee",
  sections 2 and 5):* the strip knee now sits on the thick centre's polar
  (t/c 0.09: 10.0° against 9.4°) and 4–5° before the thin blades' (gen-1
  centre, t/c 0.046: 5.2° against 9.9°; longboard single: 6.3° against
  11.6°). The cause is found. A thin symmetric section's attached range ends
  at 5–7° in a step of drag, with a bubble growing from the nose, and its
  lift goes on rising behind that end at two thirds of the slope (control to
  12°: 0.52 at the end, 0.79 at 9°, 0.90 at 10°). Tunnels are quoted with
  the same kind of kink near 5° on a 6 % section (NACA 64A006, McCullough
  and Gault, NACA TN 2502) and a highest lift of about 0.9 near 9°: from two
  secondary sources found by search, the report itself is still to be read.
  The criterion takes
  its share of the lift at the END, so on these sections it takes a share of
  the kink. On both thin blades the polar starts to leave its line where the
  most loaded strip reaches the kink itself (share 1.0: 8.5° and 10.4°),
  which is the same as 0.6 of a highest lift of 0.85–0.9. Two cautions.
  Those two polars are mesh level 5, with cells of 0.3 mm on a nose of
  0.23 mm radius: no referee for where a thin blade lets go. And by the
  referee's own rows behind the end only t/c 0.046–0.05 is of the kink kind
  (lift held or rising, drag up by a tenth to a half); from t/c 0.06 on a
  section loses 0.1–0.5 of lift there, the symmetric t/c 0.066 and 0.08 of
  the longboard single included, and the one measured symmetric foil
  ([Zar14], t/c 0.09) is on the common share. *To decide (Phase 2):* what a
  thin section's limit is in the table, its lift at the kink with a share of
  one or its highest lift behind the end with the common share. Either
  needs a referee for a thin symmetric blade first: a 3-D run with the nose
  resolved, or a tunnel polar.
  *2026-11-23, two controls and a test.* (1) The gen-1 centre on mesh level
  6: its 5 % point stays at 9.8° (level 5: 9.9°), the onset a degree later
  (`bench/knee/one-degree/`). (2) The thin symmetric section in 2-D on the
  fin recipe (wall functions, the nose cells of levels 5 and 6): it stops
  settling at 5°, its drag steps and its lift goes on, as on the resolved
  referee (`bench/section-tables/mesh-recipe/`). So the fin recipe is not
  blind to that nose, and the centre's polar is what strips of such a
  section give: on the line until the most loaded strip reaches the end of
  its attached range (a share of one: 8.1° on that blade), falling away
  gradually after it. (3) The test of that reading, with the prediction
  written down before the run: the gen-2 side planform with a symmetric foil
  of t/c 0.05, for which a share of one gives 6.3° and the common share
  3.8° (`bench/knee/one-degree/thin-sym-prediction.txt`).
  *In, 2026-11-23: the prediction held.* On both meshes the test blade is on
  its line to 6° and 5 % below it at 8.0°. More than that: the lattice on
  table v1, run through its sections' ends with no criterion at all, has that
  blade's lift within 3 % at every row to 12° and leaves its own line where
  the simulation does, row by row; the same on the gen-1 centre to 10° and on
  the longboard single to 14°, whose most loaded strips turn out to be thin
  too (its thickness tapers to 0.068 at the tip). So for a blade of thin
  symmetric sections the lattice's own polar is the model, and hold can be
  read off it. The thick centre (t/c 0.09) and every side blade still leave
  their line at about 0.6 of what their sections carry, far inside the
  attached range. What separates the two groups was put to a thickness series
  on the gen-2 planform (symmetric t/c 0.050, 0.066, 0.080) with three
  readings and their predictions written first.
  *In, 2026-11-23: the series carries no verdict, because its break is partly
  the mesh's.* On level 5 the three blades are 5 % below their lines at 8.0°,
  8.55° and 8.5°, their outer strips letting go at the same lift whatever the
  thickness; one level finer and half the speed left that where it was. A
  nose split once more (level 7: 2.5–3.2 faces on the nose radius of the outer
  strips, levels 5 and 6 about one) moves the t/c 0.080 blade's 5 % point to
  9.4°, and the sequence 8.5°, 8.7°, 9.4° has not settled. So the level-5 and
  level-6 breaks of blades with thin noses are lower bounds, the three
  readings are open, and a control one level finer is no control when both
  levels are on the same side of what has to be resolved
  (`bench/knee/one-degree/README.md`; count the faces on the nose radius of
  the most loaded strips). What the same runs do establish: read strip by
  strip from the surface pressure, the simulation has the lattice's strip
  lift within 1–2 % on every strip until one lets go.
  *The measured side, same day* (`bench/section-gate/measured/`,
  `docs/SOURCES.md`): three sections measured at Re 1e5–3e5 are members of the
  foil families ([SDF89]), and the table's sections end 5–27 % higher than
  they do, like the gate's NACA 0012 and 4415; the strip criterion is the
  classical method for swept wings ([Maki51], [HM64]: first stall from
  section data, about 20 % early on measured wings and always on that side)
  without its sweep factor; and toward the tip a strip carries more of its
  lift at the nose than its section does in two dimensions ([Pol96]; 1.03 to
  1.24 times on the outer strips of the gen-2 planform, from the lattice).
  The one fitted share stands in for all three. It is fitted on the tunnel
  fin, not on a simulation, and stays as it is until a measured case says
  otherwise.
  *And the surface, found after level 7:* the STL handed to the mesher was
  faceted through the export's default relative tolerance (a corner of 51–55° at the
  leading edge of the outer blade, facets 0.066 mm off a nose of 0.25 mm
  radius). Levels 5 and 6 are coarser than that; level 7 is not, so its later
  break is not yet a result either. Fixed in `finGenerator-cfd`
  (`exact_surface`).
  *Pinned, 2026-11-23 (Tobias: "rather relevant"):* every simulation and the
  knee itself are of the rigid blade. The flex model's incidence change fed
  into the lattice moves the knee by under 1.5 % in force on these prints (a
  what-if; `bench/knee/one-degree/flex_knee_whatif.py`). To do once the rigid
  blade is settled on the exact surface: one polar of the gen-3 side on its
  flexed shape beside the rigid one.
  *Flex as a lever (Tobias, same day):* printing lets flex be tuned, so a fin
  could be low in drag going straight and change shape for the turn. First
  estimates (`bench/knee/one-degree/twist_ceiling.py`, what-ifs): a tip that
  twists off under load is the right direction and free going straight, but
  buys about 1.6 % of the knee's force per degree on the gen-2 side and 0.7 %
  on the gen-3 side; today's prints twist 0.2–1°. Open and worth a look when
  unpinned: how much twist a print can be given without failing the bending
  gates (bead direction per layer couples bending and twist), a bench
  measurement of twist under a tip load, camber under load for the centre
  fin, and what flex does past the knee.
  Where the optimizer stands: flex reaches the hydrodynamic scores as one
  number, the flex model's total lift change, multiplying drive and hold and
  clipped so it can only cost (`optimize.evaluate`; the clip was put in when
  two sets converged on wash-in from the unvalidated torsion term). The
  lattice sees the rigid blade. So no search can find a fin that uses flex.
  In order: (1) measure twist under load on a printed fin; (2) feed the
  incidence change per station into the lattice inside the evaluation;
  (3) lift the clip if (1) supports it; (4) a design variable for flex (bead
  direction or a stiffness distribution; the parameters have none today, and
  the beam model has no bending-twist coupling term).
  Cost and dynamics (asked 2026-11-23): the coupled loop is cheap as built
  (flex solve 14 ms, a coupled knee about 0.16 s against 0.1 s rigid; two or
  three passes, since the fins are far below their divergence speed), and it
  gives the static shape only. For oscillation the flex model has two of the
  three numbers: divergence at 35–51 m/s (gen-3 side, gen-2 side), first wet
  natural frequency 66 and 89 Hz. Flutter is not computed. Shedding from a
  separated blade is an estimated 40–100 Hz at riding speeds, which straddles
  those frequencies: a frequency-margin check past the knee is free to add,
  and Omar can say whether a fin hums or chatters. The energy such a
  vibration takes is estimated at the order of 10 W against a drag power above
  a kilowatt; fatigue, feel and an earlier spin-out are the costs to look at.
  A second measure the same lattice could give, raised by the same question:
  how a fin lets go, as the spread of angles at which its strips reach their
  limits. (No example stands for it: the gen-3 side's lift falling by 6 %
  from 9° to 10° on level 5 was the faceted surface, and the fall at 12° to
  13° on the exact surface is a row past the break, where the same recipe
  has the tunnel fin falling and the tunnel has it rising. A release measure
  needs unsteady simulation or a tester's word.)
  *In, 14:06Z: on the exact surface levels 6 and 7 agree* (lift within 0.8 %
  at every row; the t/c 0.080 blade is 5 % below its line at 9.0–9.1°). The
  drift 8.5°, 8.7°, 9.4° over three levels was the surface, not the mesh. That
  break is now this recipe's answer for this blade: two degrees after the
  criterion's onset, four before its sections' ends; its outer strips let go
  at 0.61–0.72 of what their sections carry. The thinner blades of the series
  are not rerun yet, so the three readings stay open.
  *In, 2026-11-24, level 6 on the exact surface:* the gen-2 side is 5 % below
  its line at 8.8° (9.2° on the facets) and its lift goes on rising through
  the break. The gen-3 side fin is attached and steady to 12° (4 % below its
  line, lift 1.07) and breaks between 12° and 13°: the break its level-5 polar
  on the facets showed at 9° to 10° was the surface, by three degrees. In the
  simulation its lift falls there by 9 % (345 N to 314 N) while the gen-2
  side's rises on; that is not evidence of how either lets go (the tunnel
  fin, next). The tunnel fin, at 7 m/s, is steady and 1.6 %
  below its line at 13° and swings about 5 % below it at 14° (two runs of
  that row, window means 1.5 to 8 % below), where the tunnel has it on its
  line at 12° and 6 % below at 14° (±3.5 % of reading error): on level 6 and
  the exact surface the recipe puts the onset of the one measured break within
  about half a degree of the measurement. Past it the simulation's lift
  falls (17 % and 25 % below its line at 15° and 16°) where the tunnel's
  goes on rising (9 % below at 16°): the recipe says where a fin begins to
  let go, not what it carries afterwards nor how abruptly it goes.
  The strip criterion has the two side fins at 6.6° and 7.4°, 10 % apart in
  force; the simulation has them at 8.8° and 12.1°, 28 % apart, the gen-3 fin
  on 11 % less area. The strips say why (`strip_loads.py`): the most loaded
  strip is at about 0.70 of its section's limit when the tunnel fin, the
  gen-2 side and the thick symmetric blade let go, three planforms and two
  section families at one share, and at 0.81 on the cambered gen-3 fin. So
  the rule's planform reading holds, and one share for every section reads a
  cambered fin early. (In the simulation the gen-3 fin lets go along its whole
  span within one degree and the gen-2 side from the outside in over more
  than two; rows past the break, not to be built on.) A flat-inside section as
  the generator draws it has a right-angle corner at the nose of its flat
  face; the table's flat-inside sections were run with that corner rounded
  to 0.5 mm, so there the simulation and the table do not have the same
  nose (not tested in three dimensions).
  *In, 11:25Z: level 7 does not confirm level 6 on the gen-3 side.* Lift to
  12° is 0.4–1.4 % higher, and at 13°, where level 6 has broken, level 7 is
  attached and steady (1.136, 4 % below the line). Its break is past 13° and
  not bracketed; the 12.1° above is a lower reading, as level 5's 9.1° was.
  Level 6 was enough for the thick symmetric blade and is not for this fin,
  so no level is the recipe for every fin, and the tunnel fin's agreement on
  level 6 has to be shown on level 7 before it counts (queued). The gen-2
  side reads the same on level 7 as on level 6 (8.8°). The swap of
  the gen-3 section onto the gen-2 planform (8.7°, 8 % more lift than the
  flat-inside section at the same angle) is on level 6 too.
  *In, 13:45Z: the level-7 meshes were not sound, and I had not read their
  logs.* The recipe's smallest accepted cell volume was an absolute number.
  On level 7 the untouched cells of a fin under 108 mm of base (the gen-3
  planform, the tunnel fin) are below it: the mesher then counts every one
  as an error from the start and lets collapsed cells through (715 693
  flagged faces on the gen-3 fin's mesh, which ran; the tunnel fin's and the
  level-8 probe diverged). On the gen-2 planform the cells are just above it,
  and the mesher refuses part of the snap instead: the mesh ends "without
  errors" with points up to a cell width (0.09 mm) off the surface. So
  neither "level 7 does not confirm level 6 on the gen-3 side" (its rows at
  14° and 15° are in: break at 13.0–13.1° on that mesh) nor "level 7 confirms
  level 6" on the gen-2 side and the thick symmetric blade stands until the
  four are rerun, and the corner-against-round-nose reading I drew from the
  pair is withdrawn. Fixed in finGenerator-cfd (the threshold follows the
  finest cell; every mesh up to level 6 is written as before; the polar
  driver prints the mesher's summary). Level 6 is untouched by this.
  *In, 13:36Z: the planform swap.* The gen-3 planform with the gen-2 side's
  flat-inside section is 5 % below its line at 11.1°, at a lift of 0.98
  (gen-2 side: 8.8°, 0.75). On level 6 the lift at the 5 % point comes apart
  into a planform factor of 1.31–1.32 and a section factor of 1.08–1.09; the
  criterion has 1.21–1.24 and 1.00–1.02. The share at which the first strip
  lets go is 0.70 (flat inside) and 0.75 (cambered) on the gen-2 planform,
  0.77 and 0.81 on the gen-3 planform: it does not go with the section
  family alone, so "a share per section family" is not the change either.
  Candidates, untested: the mesh (the gen-2 planform's outer chords have
  200 cells where the gen-3 planform's have 290) and the thickness of the
  outer sections (t/c 0.077 against 0.101). The tunnel fin at 20° carries
  0.76 on level 6 (tunnel 1.02).
  *In, 14:40Z: the volume mesh moves the tunnel fin's break by two degrees.*
  With the cells around the fin refined (the one thing this record had never
  varied) the rows before the break move by 0.5 %, and at 16° the fin
  carries 1.08, about 5 % below its line, where the mesh as it was has it
  broken at 0.86 and the tunnel has 0.89 (9 % below its line). So the 5 %
  point of the one measured fin is about 14° as meshed, about 16° with the
  volume refined, 13–14° in the tunnel: the agreement "within half a
  degree" above owed something to a coarse volume, and the better-resolved
  simulation holds on about two degrees longer than the measurement. Every
  5 % point above is on the volume mesh as it was. Whether the side fins
  move with it, and by the same amount, is running (items 40, 41); until
  then the angles and the ratios between fins are both open.
  Nothing in the library is changed on this yet. Before `KNEE_FRACTION`
  becomes a share per section family (and `HOLD_FLOOR_KNEE`, the hold anchor
  and the quiz's hold scale are read again in the same change): the level
  check of both side fins, and the swaps that take section and planform
  apart.
  *In, 16:08Z: the tunnel fin's rows at 14°, 15° and 18° on the refined volume.*
  1.003, 1.04–1.05 and a swinging 1.05: no break before 16°, 5 % point at
  16.1° against about 13.6° in the tunnel. The refined simulation is two to
  three degrees late on the one measured fin. The gen-2 side with the same
  shells is running on the EPYC (item 40).
  *In, 16:20Z and 16:58Z: the gen-3 side with its tip at 0.35 of the base.*
  On its line to 7° and 5 % below it at 7.9–8.0°, four degrees before its
  twin with the tip at 0.60, where the criterion has 1.8°. Its outer strips
  go at 0.68–0.69 of their limit, the share of the other narrow tips; they
  are also the coarsest strips of the record. A lower reading until the
  shells and level 7 have been run on it (items 46, 47, EPYC).
  *In, 17:17Z: the gen-2 side with the volume refined does not move*
  (8.7° against 8.8°). The volume is the tunnel fin's matter, not every
  fin's. *And a second and third measured break are being set up:* the
  hydrofoil of [Zar14] on this recipe (items 42–44), and the NACA 0012
  blades of [Smi21], whose stall is a laminar bubble's and moves with the
  wall layer: context for how far any quiet-tunnel break binds a fin.
  *In, 17:55Z: level 7 on a sound mesh has the gen-2 side at 8.8° too.* With
  the volume check that makes 8.8° the first break angle of the record that
  neither a finer surface nor a finer volume moves. *And two more measured
  blades* ([Smi21], `bench/smith2021/`): the lattice run to its sections'
  ends has their breaks within 0.8°, the strip criterion is 6–7° early on
  them; they stall at 0.81–0.97 of their sections' limit. The share is the
  nose's: about 0.7 on the thin swept tunnel fin, 0.76–0.84 on [Zar14].
  *In overnight, read 2026-11-25:* the volume moves no fin but the tunnel
  fin (gen-3 side 12.0° against 12.1°, tip 0.35 unchanged); level 7 on sound
  meshes moves the two cambered fins by 0.6–0.7° (gen-3 side 12.7°, tip 0.35
  8.6°) and neither flat-inside one. **The tip lever is four degrees on
  every mesh, where the criterion has 1.8°.** And the recipe is *early* on the
  second measured blade: the hydrofoil of [Zar14] stalls between 8° and 10°
  as meshed against 10.5–11° in the tunnel (`bench/zarruk/knee/`); its
  refined-volume polar is running.
  *Two NACA reports read, 2026-11-25 10:25Z* ([Gau57], [JS37]): the two
  measured symmetric blades stall by a laminar bubble the simulation does
  not have, so their break angles do not judge the recipe on the fins
  (`bench/knee/one-degree/README.md`, "The blades by Gault's ordinate"); and
  sections of our own families measured in a turbulent stream at a fin's
  Reynolds numbers put the table 12–25 % high on the 9 % cambered section
  nearest the gen-3 side's and about right at 12 %, with the thickness
  trend of the limit the other way round
  (`bench/section-gate/measured/README.md`). The unswept measured blades
  stall where a strip reaches its section's *measured* maximum: the
  "share" on them is the table's excess. For the criterion's rework: a
  section limit anchored to measurement, times what sweep takes.
  *The first swap on level 7 (2026-11-25, 11:49Z):* the gen-3 section on
  the gen-2 planform breaks at 9.5° at a lift of 0.86, not at level 6's 8.7°
  at 0.81: the largest move with level 7 of any fin (0.8°), on the fin with
  the fewest faces on its outer noses. On level 7 the cambered section is
  worth +0.7° and ×1.14 in lift on the gen-2 planform (the criterion: ×1.00
  to ×1.02). Level 8 started on the laptop on this fin (item 50) and on the
  gen-3 side (item 33, taken off the EPYC's queue): whether the recipe has
  a mesh on which a round nose's break stops moving.
  *Level 8 on the gen-3 side (2026-11-25, 14:40Z):* rows before the
  break rise another 1 % (12° 1.094, 13° 1.147); the strips let go between
  13° and 14° as on level 7 (level 6: between 12° and 13°). The 5 % point
  reads 12.1°, 12.7°, 13.3° on the three levels, a measure that half a
  percent at 4° moves by half a degree on this fin. The level also thins
  the wall cell (y⁺ 40, 34, 22), so the series runs toward the resolved
  wall, which is late against tunnels on a round nose: finer is not nearer
  a fin in water here *(withdrawn 2026-11-26, next note)*. Rows at 13.5° on
  levels 7 and 8 running (item 51).
  For the rework this means the simulation cannot give the cambered fin's
  absolute hold; the flat-inside fins' it gives the same on every mesh.
  *Two measured round-nosed blades on the recipe (2026-11-26, 09:46Z):* it
  is EARLY on both. The NACA 0009 foil of [Zar14]: 5 % point 9.0° on level 6
  against the tunnel's 10.5°; the refined volume changes nothing; level 7
  is a quarter of a degree later and nearer the tunnel in every row
  (`bench/zarruk/knee/`). The short NACA 0012 blade of [Smi21], a fin's
  size: within 2 % of the measured lift at 12°, stalled at 16° (0.51 against
  0.81) where the tunnel holds it to 21°; every strip has lost its nose
  suction, and the solver passes through the attached state at the measured
  lift before leaving it (`bench/smith2021/knee/`). That is the bench
  record's wall-function gate on a fin-sized blade. On the flat-inside
  tunnel fin the recipe is on or late. So: flat-inside break angles stand
  (gen-2 side 8.8° on every mesh); the symmetric blades' (9.4–9.8° on
  level 7) are lower readings. *Corrected the same day, 11:50Z:* not so for
  the cambered section. The [Smi21] blade lets go between 12° and 13° in
  the recipe (item 52; 8–9° early), from mid-span. By strips, the recipe's
  symmetric strips let go at 0.63–0.77 whatever the thickness (measured
  section maxima: 0.86–0.88 at 9 %, 0.91–1.18 at 12 %), but the cambered
  gen-3 section's at 0.8–1.1 of the NACA 4409's measured maximum, the gen-3
  side on levels 7 and 8 at 1.0–1.09, where the measured blades stall in
  their tunnel by the same count. So the gen-3 side's 12.7–13.3° is not
  shown to be early and may be at the upper edge; the direction of the
  recipe's error on the cambered fin is unknown, and its hold over the
  gen-2 side has two readings within two degrees of each other, neither
  with a sweep discount.
  "Finer is not nearer a fin in water" is withdrawn: on the one measured
  blade run at two levels, finer is nearer. For the rework: the criterion's
  anchor for round noses is measured blades and measured sections, not
  this simulation. The thin symmetric blades on level 7 (t/c 0.050 and
  0.066: 9.45° and 9.8°, level 5 8.0° and 8.55°) bend rather than drop, and
  their rows past the 5 % point cannot referee the rebuilt table against
  the shipped one (shipped 2–3 % under them, rebuilt 5–7 % over): the
  rebuilt table stays unshipped. Running: the [Smi21] blade at 13–15°
  (item 52) and at 16° on level 7 (item 53), the [Zar14] foil at 4° on
  level 7 (item 54), the gen-3 side at 13.5° (item 51).
  *The swap fin on level 8 (2026-11-26, 10:46Z):* 10.25° at a lift of 0.90
  (levels 6, 7: 8.7°, 9.5°), 0.75° later again and no end in sight; the
  cambered section is then worth +1.45° and ×1.20 on the gen-2 planform.
  Over all runs of the cambered section the share of the limit at which a
  strip lets go follows the faces on its nose radius (under three: 0.69–0.76;
  from three up: 0.79–0.83 on all three planforms), not the planform: the
  criterion's form, one share of the section's own limit, holds across
  planforms once the nose is resolved, and "the share is not a constant of
  the family" was partly the narrow tips' small noses. The narrow-tipped
  fin on level 8 is queued as the test (item 55); it also says whether the
  tip lever stays at four degrees.
  *The gen-3 side at 13.5° (item 51, 2026-11-26, 12:18Z):* level 8 attached
  and steady (1.175, 3.9 % below its line), level 7 let go and unsettled
  (0.99–1.13). Level 7 breaks between 13° and 13.5°, level 8 between 13.5°
  and 14°: half a degree apart, so the level has not stopped on this fin
  either (5 % point 12.1°, 12.7°, 13.6°).
  *The narrow tip on level 8 (item 55, 2026-11-26, 14:04Z):* 9.6° (levels 6,
  7: 8.0°, 8.6°; forecast 8.9–9.3° missed). It moved a degree, as its twin
  did, so the tip lever is 4.1°, 4.1°, 4.0° on three levels and neither
  angle is settled. Where the criterion's 1.8° comes from is now taken
  apart (`lever_by_share.py`, `share_brackets.py`): the lattice read at one
  share of the most loaded strip gives 1.9° at the onset share (0.606) and
  2.6–2.8° at the share the meshes' strips let go at (0.80–0.85), so two
  thirds of the difference in angle is where on the curve the criterion
  marks. The last third is a difference in share: on level 8 the wide tip
  holds with its most loaded strip at 0.87 of its limit, the narrow tip and
  the swap fin have let go by 0.84–0.85 (level 7: 0.85 against 0.79). In
  force, which is what hold is counted in, that is the whole difference:
  the criterion rates the narrow tip at 0.86 of the wide one, the meshes at
  0.76, 0.77, 0.79. Read at one strip position (z/depth 0.76) the three
  fins agree (0.82–0.84), so the correction made here earlier today ("one
  share of the section's own limit holds across planforms") holds for that
  strip and NOT for the most loaded one, which is what `bladehydro.knee`
  reads. Open between resolution (the gap narrowed with the level) and a
  sweep term (the break starting in the outer quarter wherever the most
  loaded strip is); all three fins have 26–28° of sweep. Goes on the list
  for the criterion's rework; nothing is changed.
  *The gen-2 side on level 8 (item 56, 2026-11-26, 14:15Z):* 9.3°, not 8.8°
  (forecast "no move" missed). On one line the three levels read 8.8°,
  9.0°, 9.3°: level 7's "no move" was its own 4° row sitting 0.65 % high.
  So no fin of the record has a break angle the level leaves alone; the
  flat-inside one moves a quarter of a degree a level with 16–24 faces on
  its outer nose radii, so faces on the nose are not all of it (each level
  also thins the wall cell: y⁺ 49, 39, 30). The differences hold better:
  gen-3 side over gen-2 side 3.3°, 3.9°, 4.3° (this note said 4.8° above),
  in lift ×1.43, ×1.49, ×1.50; wide tip over narrow 4.1°, 4.1°, 4.0°; the
  cambered section on the gen-2 planform +0.95° and ×1.16 on level 8 (not
  +1.45° and ×1.20). Running: the gen-3 side at 5° and 40° of sweep
  (item 57), which tests a sweep term for the twins' gap in share.
  *Faces or wall cell (item 58, 2026-11-27, 08:00Z):* the narrow tip on
  level 7 at 5.4 m/s (level 8's y⁺) and on level 8 at 13.3 m/s (level 7's
  y⁺). Each mesh keeps its own break at either speed (8.6° and 8.6°; 9.6°
  and 9.7°; settled rows equal to 0.1 %). So the level's degree is not y⁺
  alone, and on a fixed mesh the recipe's break carries no Reynolds trend
  over ×1.57 either way, where the section table has 5 % in the limit.
  Left open, and not separable by speed: the mesh's spacing alone, or a
  y⁺ effect cancelling the Reynolds trend.
  *The tunnel fin on level 8 (item 59, 2026-11-27, 09:49Z):* 0.9499 at 13°
  (levels 6 and 7: 0.9496, 0.9508), steady at 14° and 1.8 % below its
  line (level 6 swung there, level 7 fell), gone at 15°. Its 5 % point is
  between 14° and 15° (14.3–14.5°); the tunnel has about 13.6°, and
  13.0–14.7° over the reading error of the paper's figure. So the level
  moves this fin by a few tenths of a degree too, and on no mesh is the
  recipe early on it (about on it as meshed, 2.5° late with the volume
  refined on level 6; the two refinements have not been run together).
  By rows its most loaded strip holds at 0.698 of the table's limit (strip
  lift 1.07) and is gone by 0.733 (1.12); the gen-2 side's at 0.738 (1.05)
  and 0.792 (1.12).
  *Half-degree rows on both flat-inside fins (item 60, 10:49Z):* the tunnel
  fin at 14.5° swings about 8 % below its line (its 5 % point is between
  14° and 14.5°), the gen-2 side at 9.5° is 6.1 % below (9.2–9.3°). Most
  loaded strip, z/depth 0.76 on both: tunnel fin held at 0.698 of the
  table's limit and short by 0.716, gen-2 side 0.738 and 0.765; in strip
  lift 1.07–1.09 and 1.05–1.09. So on level 8 the two let go at one strip
  lift and not at one share: the 8 % the table puts between their limits
  (thicker section, larger chord) is not in the recipe's rows, as its
  Reynolds trend was not (item 58).
  *Sweep varied alone (item 57, closed 2026-11-27 12:35Z):* the gen-3 side
  at 5° and 40° of outline sweep on level 8. The fins let go between 13°
  and 14°, and between 15° and 16° (the 26° fin: 13.5–14°), each where the
  lattice has its most loaded strip at 0.87–0.89 of its limit: brackets
  0.873–0.911, 0.869–0.887, 0.855–0.888 at local leading-edge sweeps of
  0.5°, 23°, 42°. No sweep term; the cosine reading is out, and the twins'
  gap in share is not sweep. On the 40° fin the outer tenth of the span
  sheds load from 13° while the fin stays on its line. The lattice's lift
  at 4° is 4.4 % high at 5° of sweep and 4.9 % low at 40° against the
  simulation (1.3 % low at 26°).
  *A measured cambered blade (item 61, started 2026-11-27):* the NACA 4409
  wing of [JS37] (aspect ratio 6, turbulent tunnel, Re 646 000), the
  nearest measurement to the gen-3 side's section, on levels 5 to 7 of the
  recipe (`bench/js37-wing/`). It is to say which way the recipe errs on
  that kind of section, which the record could not.
  *In (2026-11-30):* to 11.9° the recipe is the measured wing within 4 %,
  bend included, and its 5 % point (10.9° on levels 6 and 7) lies in the
  tunnel's bracket (8.3–12.4°). Then the recipe falls, between 11.9° and
  12.4°, and the wing does not: it carries 1.134 at 12.4° and 1.21 at
  16.5°. The recipe's highest held lift is 8 % under the wing's maximum,
  its most loaded strip (1.22) 5 % under the measured section maximum
  (1.29); the table's limit for the section (1.61) is 25 % over it. Levels
  6 and 7 agree within 0.4 %; level 5 falls 1–2° earlier. So the recipe is
  late on no measured round-nosed blade. The criterion's mark (0.606 of
  the table's limit) falls near 7.8° on this wing, where the measured
  lift begins to leave its line. Beside the fins: the gen-3 side's most
  loaded strip, nearly this section, holds a strip lift of 1.37 in the
  same recipe, the wing's root 1.22, so "one strip lift" (item 60) does
  not carry from a fin to a wing either. Nothing in `bladehydro.knee`
  changes with this.
  *The wing at 329 000 (item 62, 2026-11-30):* on level 6's mesh the
  recipe does not move with the Reynolds number (rows 1.2–1.4 % lower, the
  same break, 5 % point 10.8°); the measured wing bends about a degree
  earlier. At a fin's Reynolds number the recipe is thus 3.5–5 % above the
  wing before its break and about half a degree late on the fitted 5 %
  point, inside the tunnel's bracket. *Level-7 control, same day:* rows
  0.2–0.7 % under level 6's from 4.2° to 11.9°, the fall in the same half
  degree: the reading stands on two meshes.
  *A measured planform series (2026-11-30, no simulation):* [Zim33]'s
  Clark Y wings from aspect ratio 6 to 0.5 with three tips, against the
  count's own planform trend (`bench/knee/one-degree/zim33_series.py`).
  On square tips the count follows the measured maximum lift within 1.5 %
  from 6 down to 2; the fins are at 3 to 4.9 with their image. On both
  rounded tips the measured wings carry 4–5 % less than the count at
  aspect ratio 3.2, 9–10 % at 2.2 and 16 % at 1.7: the sign of the
  narrow-tip over-rating the meshes showed, now on a measured series. The
  series gives no ground for a strip to hold more at a fin's aspect ratio
  than on a wing of 6.
  *The recipe on the same wing at aspect ratio 3 (item 64, 2026-11-30,
  `bench/js37-wing/`):* on its line to 12.4° and broken by 14.4°, the root
  strip's highest held lift between 1.09 and 1.20 against 1.22 on the long
  wing. The recipe does not give a short wing more per strip either, so the
  1.37 of the gen-3 side's strip is that fin's taper, sweep or strip
  position. Two of my three forecasts were wrong (the fall angle and the
  slope: the square tip's edge lift, which the lattice has none of).
  *Running or queued (2026-11-24, 14:45Z):* the tunnel fin at 14°, 15° and
  18° with the volume refined, then the gen-2 side and the gen-3 side with
  the same refinement; level 7 again, with the threshold fixed, on the
  tunnel fin, the gen-2 side, the gen-3 side and the thick symmetric blade;
  level 8 on the gen-3 side (its probe meshes cleanly now); the thin
  symmetric blades on level 7; on the laptop the gen-3 fin with a narrow tip
  and the first swap on level 7
  (`bench/knee/one-degree/nose7-prediction.txt`, items 22–41).
  *In, built into a table that is not shipped:* rows behind the upper end on
  eighteen sections (`bench/section-tables/rerun-held`), run because past 10°
  the lattice falls short on the thin centre where the table levels a thin
  section's lift off and the referee has it rising on. With them the table
  is unchanged inside every attached range, and the lattice then carries
  8–11 % MORE lift than the level-5 and level-6 polars of the thin symmetric
  blades at 11–12°, where the shipped table is within 4 %. Those polars are
  on the faceted surface; the thin symmetric blades on the exact surface
  (queued, items 27 and 28) decide which table is right there.
  *2026-11-30: the open decision on a thin section's limit is taken, on a
  measurement.* [MG51] (NACA TN 2502, read in full): the 6 % NACA 64A006
  leaves its line at 4.5-5° with a lift of 0.50 and goes on to a flat top of
  0.83 at 9°. The table's kink is the measured one; a thin section's top is
  not its kink. `bladehydro.THIN_SECTION_LIMIT = 0.83` counts a section's
  limit as no less than that top, so the criterion's mark on a thin symmetric
  section is the kink itself. The three thin symmetric blades with stored
  polars come from 3.5-5.0° to 2.0-2.7° before their 5 % points (side fins:
  1.0-2.6°); the deep raked single stays 4.8° before its; no side fin moves
  (`bench/configs/symmetric_limit.py`). One tunnel report at fifteen to
  thirty times a fin's Reynolds number, and our own polars: no simulation was
  run for it.
- `[-]` **2b.2 Twin.** (a) Set CFD of a twin (two keel-type side fins at
  production toe and cant) over leeway at two speeds, per-fin forces: the load
  share, the toe at which the pair makes no net side force going straight,
  what the two fins do to each other across the board. (b) Isolated 3-D polar
  of that fin on mesh level 5 in one-degree steps through its knee: the strip
  criterion has one low-aspect check so far (the paddle probe). (c) Hold
  anchor: commercial twin templates on the measure over their size-chart
  band. (d) `lattice.set_blades` for the twin against (a).
  *(b) in, 2026-11-20 (`bench/phase2b/twin-keel/`, a stand-in keel 95 mm
  deep on a 180 mm base, flat inside t/c 0.10, 0–26°):* no knee of the
  side-fin kind. Lift rises above its own line from 8° (vortex lift at the
  tip), drag steps up by 40 % between 16° and 18°, lift keeps climbing to
  1.02 at 26°. Neither the aspect-ratio rule nor the strip criterion
  describes it; the lattice's lift stays within 7 % and its drag is 19–36 %
  low beyond 16°. What ends a keel's useful range is the drag step.
  *(a) and (d) in, 2026-11-22 (`bench/phase2b/twin-set/`, two of that keel
  at toe 2°, cant 4°, 7 m/s, mesh level 5, leeway 0–12°):* the two fins do
  not feel each other (the loaded fin within 1–1.5 % of the same fin alone),
  so a twin is two isolated fins at leeway − toe and −leeway − toe. The
  loaded fin's share is not a number: 0.77 at 4° of leeway, 0.68 at 6°, 0.66
  at 8–12°, set by the toe against the foil's zero-lift angle (4.1° here)
  until the unloaded fin, its flat face on the suction side, leaves its line
  near −8…−10° of own incidence. The lattice set has the share within 0.02
  to 6° and then too low (0.59 at 12°): it keeps the unloaded fin on its
  line, 38 % more lift at 12° than the CFD — a strip driven past its
  section's lower end has no knee in the model. Going straight this foil's
  drag is lowest with no toe (9.5 N a fin, 10.8 N at 2°, 13.2 N at the 4.1°
  where it carries nothing). One mesh level finer (1.1 M cells) and at
  4 m/s the shares are the same within 0.02.
  *Open:* (c); a share from the lattice set in place of `sizing`'s 0.75; the
  unloaded fin behind its lower end. The table had no referee rows more
  than 1.5° past a flat inside face's lower end; the seven sections were run
  on to −14° and the table rebuilt on them the same day. Their lift leaves
  its line two degrees past the end and grows on at a third of the slope,
  and with it the lattice reads the four-fin set's front outside fin 51 %
  and 83 % above set CFD at 10° and 15° (before: 69 % and 94 %), the keel's
  unloaded fin 35 % at 12°. The larger part needed a rule for a strip driven
  past its lower end and a referee to fit it on: in, 2026-11-23
  (`bench/phase2b/outside-fin/`, `lattice.held_below`). The gen-2 side alone
  at −6° to −16° levels off from −9° (two meshes agree); a flat-inside
  strip's lift held 1.5° past its lower end follows it within 4 % and puts
  the four-fin set's outside fins within 6 % (front) and 13 % (rear) of
  their set CFD and the keel twin's share at 0.64 against 0.66 at 12°. Not
  closed: the outside fin's drag (19–43 % high in the lattice), and a share
  from the lattice set in place of the fixed numbers.
- `[-]` **2b.3 Quad.** (a) Validation first: our set CFD on the commercial
  4-fin configuration of [Falk20] against its per-fin forces
  (`bench/falk/falk20_perfin_forces.csv`). (b) Our own quad over leeway at two
  speeds and two rear positions, per-fin forces: what the rear fin sees behind
  the front fin on the same rail, and the split between them. (c) The lattice
  quad against (a) and (b). (d) The rear fin as a designed member: its own
  load share, its incidence in the front fin's wash, its own toe and cant.
  (e) Hold for a rail pair, defined on the pair.
  *(a) and (c) in, 2026-11-21 (`bench/falk/quad-level2/`, `quad-level5/`,
  `quad-level5-foils/`):* with a foil as thin as theirs (t/c 0.065) the front
  inside fin is within 7–9 % of [Falk20]. The linear lattice agrees with our
  set CFD fin by fin on every fin whose flow is attached (27 values within
  0.02 at 5° and 10°, 0.04 at 15°), including what a rear fin loses behind
  the front one. Their rear SPLIT differs from ours while the rear pair's
  total does not: in the lattice 1.5–2° of toe on the rear pair (we had put
  the paper's one value, 3.5°, on all four) gives their rear fins within the
  digitizing error, and the set run with 2° confirms it (rear inside fin
  0.215 / 0.407 / 0.616 against their 0.240 / 0.410 / 0.610; the toe moves
  the same lift between the rear fins in the CFD as in the lattice; the
  rear outside fin stays 0.05–0.08 above theirs at 5° and 10°). The outside front fin lets
  go between 5° and 10° in ours with three foils, at 15° in theirs; neither
  wall-function simulation is a referee for that, and the 2-D referee has
  our cambered foil two degrees past its range there. For (d): rear toe is
  a first-order lever on which rear fin carries the load (1.5° moves
  0.08–0.09 of lift coefficient from the outside rear fin to the inside one,
  lattice and set CFD alike), so the lattice can set it.
- `[-]` **2b.4 Single.** (a) Isolated 3-D polars of a deep single (the
  reference fleet's 240 mm longboard fin) and of a shortboard-size single,
  4–7 m/s, one-degree steps through the knee. (b) The load case: lean and
  speed of a single-fin turn, with the fin carrying everything; the
  structural case of a deep fin in a US box. (c) Hold anchor: commercial
  singles on the measure.
  *(a) in for the deep single, 2026-11-20 (`bench/phase2b/single-longboard/`,
  a stand-in 240 mm deep raked 45°, symmetric t/c 0.08, 5 m/s):* lift within
  2 % of the lattice from 4° to 12° and 5 % below its line at 11.6°; drag
  20–38 % above the lattice from 6°, because the tip stalls progressively
  with a vortex lying inboard of it (the strip model has neither). The
  angle at which that starts is not established on this mesh. The
  shortboard-size single was not run.
- `[-]` **2b.5 2 + 1.** (a) The member roles put right: the centre is the
  dominant fin, the sides the small ones (`family_for_config`,
  `sizing.anchor`). (b) Set CFD of a 2 + 1 over leeway, per-fin forces: the
  split. (c) The centre itself comes from 2b.4.
  *2026-12-04, groundwork:* the centre box exists as a tab system now
  (`TabSystem.BOX_TAB`, docs/TAB-SYSTEMS.md), and `optimize.optimize_joint`
  searches two blades of a set at once, which is the shape of this problem
  (centre and side bite). Still to do under the set model: a tab system and
  a depth corridor per member (the rider's tabs for the sides, the box tab
  for the centre), the sizing shares swapped (`sizing.anchor` treats the
  side as the dominant fin), and a placement for a longboard tail in place
  of the thruster's. What is sold, for the corridors: side bites 64–116 mm
  deep (a common one 91 mm on a 99 mm base, 6 950 mm²), centres of 152–203
  mm beside them and to 229 mm on performance longboards (retail spec
  sheets and two fitting guides, read 2026-12-04; not yet in SOURCES.md).
  Placement on the board is not in what I found and is Tobias's to give.
- `[-]` **2b.6 Lever audit per configuration.** `bench/levers/` repeated for
  one rider of each setup before the quiz offers it: the trades, and the
  ranges of the two tastes, are not the thruster's.

*2026-11-30: the common base for all five is the set reading (D14,
`bench/configs/`, `fingen.sethydro`).* With hold and drag read on the placed
set, the assumed shares of the table above go: a twin is fully described by
one blade and its placement; a single is the set of one; a thruster's centre,
a quad's rear fin and the main fin of a 2 + 1 become blades searched in the
set the other fins make. What each still lacks under it: the quad needs a
second side blade in `FinSetParams` (front and rear are one blade today); the
2 + 1 needs its roles put right (2b.5 a); the single its structural case in a
US box (2b.4 b); every setup one set simulation at its searched fins below the
knee before it is offered, and its lever audit (2b.6).

Order: twin (the side-fin path applies; it lacks only its set run and its
anchor), quad (published per-fin data to validate against), single, 2 + 1.
The 2-D sections are running on the converged recipe
(`bench/section-tables/nose/`); the set runs use the wall-function recipe of
the mount study, which is good for load shares at working leeway and not for
the ends of a section's range or past the knee: it separates early
(docs/MODEL-EXTENSION.md, the controls and the nose).

## Phase 3 — validation and release

- `[x]` **3.1 CFD spot checks** on the new winners for Omar's two specs
  (isolated polars; one set run if the centre changed planform).
- `[x]` **3.2 Generation 3 stamp**, `docs/PHYSICS.md` §scoring rewrite,
  rider-spec migration (targets → floors/bands), CLI/web surface of levers.
- `[-]` **3.3 Field loop.** Omar's A/B result, then first gen-3 set; session
  log `riders/omar/sessions.md`.
- `[-]` **3.3b The drag yardstick** (raised by Tobias, 2026-11-23). Fin drag
  is scored as a share of the rider's total drag, taken as weight over a
  glide ratio of 5 (`optimize.BOARD_LIFT_TO_DRAG`, "a scale, not a model").
  The system's glide ratio is weight over board drag plus fin drag; on the
  lattice a whole set going straight takes it from 5 to 4.06 with gen-2 sides
  and 4.54 with gen-3 sides at 8.5 m/s (60 kg rider; 4.46 and 4.75 at 6 m/s),
  which is 1.6° of the wave face a rider needs to hold speed. What a rider
  feels is the pull of the face less the drag, so on a marginal face that
  step changes the sign of it; the scoring is linear and knows no wave. To
  do: (a) a measured value for a surfboard's glide ratio (towing tests: Paine
  1974; board simulations: Oggiano), the wave estimate here was 3.4;
  (b) whether results are shown as break-even slope: Tobias sees a quiz
  use, as it is palpable; as the quiz stands drag is not a choice, so it
  fits the result and the performance step's text, not a question, and only
  once (a) has a measured basis. His fuller idea, same day: wave
  characteristics as a quiz input for display only, an always-visible
  energy-budget panel (pull of the face, total drag with the fins' slice,
  what is spare, break-even slope against the wave's, speed from the drop),
  never a search input. Cautions on record: the grip setting barely moves
  it, the design turn, foil and fin count do; catching a wave is not a fin
  matter; bands, not digits, until (a); a precomputed map from the answers to
  fin drag is needed before a search has run, and it exists in outline: over
  the nine design turns of `bench/design-points/` a winning side fin costs
  3.0–4.6 N going straight and 5.9–7.2 N at the working load, so the fins'
  slice hardly depends on the answers. The panel then shows the wave's
  budget, our fins against a flat-inside shop fin (about 13 N against 4.6 N
  going straight at 8.5 m/s), and fin count, not the cost of a choice.
  Check first: the same
  arithmetic against measured riding speed by wave height; (c) the share at the
  rider's speeds, since fin drag grows with the square of speed and the
  yardstick does not.
- `[x]` **3.4 The optimizer and its gates, looked at again** (Tobias,
  2026-11-23; last on the list, after the gen-3 model is settled).
  *Done 2026-12-18 and 12-19* (`bench/gates/README.md`): 24 sets read wall by wall, ten
  runs with one wall lifted, six decisions (D15 below). One wall costs a rider something
  he would notice, the depth corridor's upper end (0.29 of a felt step for the test
  rider, three for a 90 kg rider); the base's board-fit limit costs heavy riders as
  much and is a fact about the board; the camber floor, both ends of the aspect ratio,
  the tip width and the tip-thickness factor cost nothing where they bind; the two flex
  gates read the beam too soft and are put right; the capacity gate is a leftover.
  The item as written then: Which
  gates and bounds the generated fins run into, per rider and design point:
  for each winner the active ones and how far each is from the next, what the
  fin would be without each (one gate lifted at a time), and whether the gate
  is a fact about the board, the print or the rider, or a leftover from an
  earlier model. Starts from what is already known: every dimension of a
  gen-3 winner is set by a gate or a bound (`bench/design-points/`), and D13
  (which gates a quiz rider gets) is open.
  Added 2026-11-25: the section table charges nothing in hold for a thinner
  section at these Reynolds numbers, where a turbulent-stream tunnel has
  about 0.1 of section lift per 3 % of thickness ([JS37],
  `bench/section-gate/measured/README.md`); check which winners sit at a
  thickness bound for that reason.

## Parallel track (in flight, independent of gen 3)

- `[-]` A/B centres for Omar: ridden template at depth 131, t/c 0.066 and
  0.090, exported through today's gates under the gen-1 spec, isolated polars
  on the EPYC, same epoxy finish as the sides; coat the current centre too.
- `[x]` Commit: `finGenerator-cfd/scripts/mount_sensitivity{,_report}.py`;
  `finGenerator` `bench/mount/`, `docs/BOARD-METROLOGY.md`, this file.
- `[-]` Tier-0 parameter and governing-equations sheet (owed since before the
  mount study).
- `[ ]` Backlog, unchanged: slope calibration; speed-axis sensitivity after a
  big-wave session; quads (rear spacing, Falk20).

## D — decisions needed from Tobias

- **D12** *(decided 2026-11-20)* What the quiz shows for the four setups
  generation 3 cannot design yet (Phase 2b). **Decided: leave it as it is.**
  The quiz keeps offering all five and its "Fins" page keeps describing what
  each setup gets: the site is a preview, nobody can start a search from it,
  and when generation 3 is complete the page is close to what it should say.
  The condition that goes with it: **before Calculate is switched on**
  (`TFINS_QUIZ_CALCULATE` in T-FINS-web), every setup the quiz offers must be
  one the optimizer can design, or be taken out of the quiz at that moment.

- **D14** *(decided 2026-11-30)* The set is scored, not one blade against an
  assumed share. Found while going through the other four setups
  (`bench/configs/`): read as mounted, a set's shares are not the assumed
  numbers and move with leeway; the fin on the outside of the turn is two
  thirds of the set's drag in the one thruster set simulation on file, and the
  one-blade score counts the loaded fin only; in a set with a centre fin the
  centre reaches its mark first. **Decided (Tobias): go with the set**
  (`fingen.sethydro`, `RiderSpec.hydro_model = "lattice-set"`): hold is the
  set's side force when its first fin reaches the knee criterion's mark, over
  what the turn asks of the fins together; the two drags are the set's; the
  centre is scored by what it does for the set. **And: every fin is taken as
  in the water.** His reading of a large number of photographs: a fin out of
  the water in a very steep turn happens but is rare, and it depends on the
  board. Opt-in beside the one-blade model until a before/after is accepted.
  Carried over and still to be confirmed with it: the floor on hold on this
  measure (D11's anchor read on the set, every fin counted up to its own
  mark: the gen-2 set reads 0.64 for its rider, the gen-1 set that slid
  0.51, a commercial medium set 0.63–0.84 over its size-chart band;
  `HOLD_FLOOR_SET = 0.64`, `HOLD_ASPIRATION_SET = 0.74`), and that the set's
  knee is its FIRST fin's, the centre's included.
  *Same day, four rounds of searches on the set* (`bench/configs/README.md`,
  `forecast.txt`): the search makes a side fin of 2.2–2.7 % camber on a
  section of t/c 0.11–0.12, whose twin on the outside of the turn stays
  attached; the set's drag at the working force falls from 24 to 13 N and
  at the turn's force from 67 to 38 N, hold 0.76 against 0.62. Three things
  the score did not ask were found and put right on the way (an outside fin
  credited past its stall; the drag at the turn's force, item 1.3; sections
  outside the section table). *The set simulation (2026-12-01,
  `bench/configs/set-sim/`):* the lattice set is confirmed fin by fin where
  fins are attached or stalled from the start; the searched set costs 0.54
  of the one-blade set's drag at 4° of leeway, 0.75 at 8° and 0.80 at 11°,
  because its outside fin lets go between 4° and 8°, before its section's
  2-D end. Hold was already read that way; the drag at the turn's force was
  not. *The outside fin alone (same day, asked for by Tobias;
  `bench/configs/outside-fin/`, mesh levels 6 and 7 agree):* it lets go half
  a degree past the knee criterion's mark the other way round and then holds
  its lift; its drag after that is a section's that has lost its nose
  suction. In the lattice with no new fitted number (`lattice.hold_at_mark`,
  `let_go_below`); sections of the bubble kind (flat inside, 5 % camber on a
  thin section) keep the table. *Eight seeds on that model:* two kinds of
  fin per setup (thruster: an upright side of 4.3 % camber or a low one of
  1.2–2.1 %, both on t/c 0.10 and more; twin: large fins or upright ones of
  5 % camber), half a step to two steps of turn drag apart, which the model
  cannot tell. What all eight seeds agree on: a thicker section than the
  one-blade fin's, worth about ten newtons at the working force. *Both
  thruster kinds simulated as sets (2026-12-01,
  `bench/configs/set-sim/results-round5.json`):* the low kind stands. It is
  the cheapest of the four simulated sets at every side force up to 250 N
  (16 N at the working force against 27 N for the one-blade set, 29 against
  42 N at 250 N; by 300 N all four are within 5 %), and the lattice has its
  fins within 11 % in force through 8° of leeway. Its price is leeway: the
  same force comes about a degree further round. The upright kind's set drag
  is read a third low (31 against 45 N at 8°), nearly all of it its outside
  fin, which neither holds its lift from its mark nor follows the section
  table: the outside-fin rule fits a 2.2 % camber section and not a 4.3 %
  one, and five of eight seeds ended there on that. That fin's own polar the
  other way round is running (`bench/configs/outside-fin/plan-upright-L6.json`);
  no further searches on the set until it is read. Open for Tobias: the floor and aim
  on this measure; whether the score pays for hold beyond its aim (the large
  twin is paid for hold of 1.5); whether it should ask how far the board
  slips before the fins give their force; and that the search goes to sweep
  past 40° and to blades as deep as their base is long, where nothing has
  been checked.
  *2026-12-02, the outside fin as measured (`bench/configs/README.md`,
  `bench/js37-wing/README.md`):* "the low kind stands" is withdrawn. Its
  hard-turn lead rested on one row (settled since, 15.3 N) and on a simulation
  recipe that, run on three measured wings the other way round ([JS37]), loses
  the nose's suction on all three where the tunnel loses it on the thin one
  only, with 14–48 % less lift. The outside fin is now read as measured
  sections are ([JS37], [ON85], [Hof96], [LS49]): strip by strip, suction lost
  at 0.70 of the table's limit that way (from 2 % of camber; 1 at none), drag
  from there the suction-lost one, the lift going on to about −8.5° of
  incidence (`lattice.suction_lost_below`). The reading fitted to the
  simulated fins stays callable (`FINGEN_OUTSIDE_FIN_RULE=blade`) and both are
  quoted for a hard turn, since no measurement says whether a tapered blade
  lets go by strips or as a whole. What stands under every reading and in the
  simulation: the three set-searched thruster fins are cheaper than the
  one-blade fin, by 9–11 N at the working force and 9–13 N at 250 N; no order
  among the three is established; the model reads 13–37 % under the level-5
  set simulations, which are upper readings. Tobias's answers of the same day
  (floor and aim are working values per generation, quantified by a set
  simulation; hold is paid up to its aim and no further; slip is reported, and
  force per degree of slip is a candidate quiz slider after a lever study) are
  under D11 and in `bench/configs/README.md`. Next: the set searches on this
  rule (thruster first), each winner read under both readings and with its
  slip.
  *2026-12-03, what sweep costs (`bench/configs/README.md`):* the searches
  ended at the slider's 60° of sweep because the lattice had no cost for
  it. It has one now, on the measured wings of [LG46] (the suction at the
  leading edge goes from the lift at which the section square to the edge
  is at its limit, gradually), checked on three simulated fins it was not
  fitted to, and in `fingen.sethydro` by default (`FINGEN_SWEEP_TERM=off`
  is the model before). Nothing up to about 30° of sweep, 4 to 8 N at the
  turn's force at 40°, 14 to 15 N at 60°: the swept fin is no longer the
  search's favourite among the fins on file. Searches with the term are
  next.

  *2026-12-03, later (`bench/configs/README.md`, `bench/tunnel-camber-series/`):*
  searched with the term the thruster ends at a low, nearly unswept side
  fin of 2 to 2.5 % camber. Simulated as a set, one of that kind (105 deep,
  swept 8°) is no cheaper than the upright set at a hard turn's 250 N: its
  outside fin lets go at about 8° of leeway in the simulation, where the
  model's "blade" reading has it at 8.5° and the "sections" reading not at
  all. A swept one of the kind (98 deep, 28°) holds to between 8° and 11°
  and reads the same on both. So until a measured blade says which reading
  holds, **a fin to be built is searched on the worse of the two**
  (`FINGEN_OUTSIDE_FIN_RULE=worse`); the library default is unchanged. The
  search for that measured blade found the rest of [BW04]'s tunnel campaign
  in a patent ([Dov05]): a camber and a sweep series on the fin planform.
  It does not settle the outside fin (the 2 % fin was run to −4° only). It
  does say: the lattice's lift slope is the tunnel's with the board mirror;
  the tunnel's drag at a turn's lift is 7 to 24 % over the lattice's on
  every section alike; 2 % of camber saves 30 % against a flat inside at a
  side fin's toe angle (the lattice: 32 %); and the sweep term has the
  measured cost of sweep up to the knee.

  *2026-12-04, the thruster to print (`bench/configs/README.md`):* three
  design turns for the 60 kg rider (6.5 m/s at 40°, 7.5 m/s at 48°, 8.5 m/s
  at 55°; the outer two stand in for a small-wave and a big-wave set),
  searched on the worse reading. One kind comes out at all three: a side
  fin about as deep as its base is long (98 to 108 mm on 104), tip width at
  its bound, 2.0 to 2.8 % of camber, with a 140 mm centre fin; 30, 41.5 and
  49 N at the turn's force, the same on both readings. Those three sets are
  put forward to print. The big turn's gives hold away (0.67 of the aim's
  0.74) and its tabs read 0.71 to 0.73 with the tab gate off, which D13
  decides. At the mid turn the search from the library's start found no
  low fin at all (the side fin is searched in a template centre first, and
  there the low fin loses): found only when started at a set on file. The
  search tool had three defects on the way (a start was never scored and
  lost its camber, the centre search discarded the set's centre, a quad
  file lost its rear fin), all fixed, and `optimize.optimize_joint` now
  searches both designed fins of a set at once; whether that finds the low
  fin from a cold start is being measured.

  *2026-12-04, later:* two corrections to the paragraph above. The three
  design turns were one turn (414, 412 and 413 N at one speed: my stand-ins
  scaled speed with the square root of the lean's tangent), so the three
  sets are one design at three strength levels and not a quiver. And the
  small turn's set, simulated as a set, costs 33 N at a hard turn's 250 N
  with its outside fin gone by 7° of leeway (low-98: 27.5 N): over five
  simulated low sets the outside fin holds where the leading edge is swept
  23° and more over the outer half of the depth and lets go early where it
  is nearly upright, which neither reading of the model has. That is a
  pattern of the recipe, which lets go at the same lift on the measured
  NACA 2412 wing where the tunnel is attached (`bench/js37-wing`): an upper
  reading of an upright fin's drag, not a verdict on it. **One thruster
  set is put forward, low-98** (swept; its bracket between model and
  recipe is the narrow one, 22 to 27.5 N at 250 N against 22 to 33 N). The joint search's pilot seed ended upright like the others:
  searching both fins at once does not leave that basin from a cold start.
  Owed: the rider's real hardest turns; the gen-2 set on the same mesh
  (running); a let-go rule for the outside fin that knows sweep.

- **D1** Lever survivors (after 0.2). `release`: keep the *concept* (it is the
  snap's release/re-grip physics) but offer it only once 0.1b gives a measured
  post-break quantity; until then the sweep/elliptic proxy is not shown.
  `stability` (roll model uncalibrated): drop unless 0.1 shows a large,
  explainable range. `speed` as a *taste* lever: gone, it becomes a maximised
  good. `pivot` (yaw stiffness): keep, it is the snap's drive phase and the
  "clock hand" the article describes.
- **D2** Perceptibility thresholds. Proposal to confirm or change: a lever
  must move its quantity by at least 5 % of total board drag (≈ 8 N for Omar
  at 8.5 m/s) for drag levers; 2° of margin or 20 % of peak force for
  hold/forgiveness; 30 % of yaw stiffness for pivot; stability TBD after 0.1.
- **D3** Snap- and re-entry-case inputs (footage reviewed with a second pro rider is the source): Omar's board photo with tape (side box offset and
  stations, pad kick position), his back-foot position in the carve and in the
  snap, and a bank-angle assumption (30° default?).
- **D4** Speed band per rider (published anchors in MANOEUVRES.md §4: per-wave average 4.6, typical peak 7, competitive mean max 9–10, fastest 12.5 m/s): design speed and floor (Omar big-wave 8.5 / 6.0?).
- **D11** *(decided 2026-11-20, see the end of this item)* What hold is measured against, once the break is
  read off the blade's own strips ("lattice-knee"). The shipped gen-2 side
  then reads 0.74 of the peak turn force, the gen-1 side that slid 0.61, a
  tunnel-shaped fin of the same area 0.92. Options: (a) keep the peak force
  as it is and set the aspiration relative to a fin known to work (gen-2
  side = 0.74; "a little more" = 0.82); (b) revisit the peak force itself
  with D4; (c) score the force available past the knee as well, once there
  is a model for it. The searches under (a) and under the old number are in
  docs/MODEL-EXTENSION.md, "The knee".
  2026-11-20, later — a second anchor (`scripts/hold_anchor.py`,
  `bench/knee/hold-anchor.md`; rebuilt table, gen-2 side 0.73, gen-1 0.60): a
  commercial medium thruster fin (the [BW04] shape, 14.8 sq in) reads 0.82–0.86
  for a 65 kg rider and 0.67–0.70 for an 80 kg rider, the two ends of the
  weight band size charts sell a medium for, and hardly depends on level
  (lean and speed rise together). Gen 2 for its 60 kg rider sits where that
  fin sits for a 75–80 kg rider; gen 1 where it sits for a 90 kg rider, a
  size too small by the charts. Three facts, one picture: the floor is near
  0.7 on this measure. The number itself is a convention (assumed lean and
  speed; lift continues past the knee); the order of fins and these anchors
  are not.
  **Decided: (a), anchored on the gen-2 side.** Where the knee is read off the
  strips, the floor on hold is the gen-2 side's level and a search aims a
  little above it: `optimize.HOLD_FLOOR_KNEE = 0.72` (the gen-2 side reads
  0.729; agreed as "0.73, gen 2's level" and set a hair under it so that fin
  itself passes) and `HOLD_ASPIRATION_KNEE = 0.80`. `RiderSpec.hold_min`
  overrides the floor. Under those models the gate in degrees
  (`peak_margin_min_deg`, set against the 12° rule) does not apply. There is
  no reason to go lower: at hold 0.85–0.90 the searches still reach 4.6–4.8 N
  going straight against the gen-2 side's 15 N. For the field test: a ladder
  of three fins that differ only in hold (about 0.65 / 0.75 / 0.85) would
  calibrate the floor directly. (b) stays open with D4.
  2026-11-22 — the measure moved with the section table (rebuilt on the
  converged referee, knee share refitted): the gen-2 side reads 0.704, the
  gen-1 side 0.57, the commercial medium fin 0.80–0.85 for a 65 kg rider and
  0.65–0.70 for an 80 kg rider. The floor is the gen-2 side's level by this
  decision and follows it: `HOLD_FLOOR_KNEE = 0.70`. The aspiration is left
  at 0.80 as decided; it was 0.07 above the gen-2 side and is now 0.10 above
  (0.78 would keep the distance). For Tobias to confirm or move.
  2026-12-02 — Tobias, asked to confirm the floor and aim on the set measure
  (0.64 / 0.74): the floor may be whatever a generation needs, "its ok to
  change it as long as we can quantify", the quantity being a simulated
  reference change from generation to generation. Read as: the number is a
  working value per generation, not a constant to be confirmed; what carries
  over is the comparison. Each generation's set and the one before it are
  simulated as sets on one mesh level and read at equal side force (the
  record so far: `bench/configs/set-sim/`). What a simulation cannot give is
  whether a rider feels the difference: below the gen-2 level only the water
  has evidence (gen 1 slid, gen 2 holds), so a step below it goes out as a
  pair or as the ladder above.
- **D13** *(the tab: decided 2026-12-05; the blade's bending: decided
  2026-12-17; washout stands at the worker's 3 %)* Which gates a rider from
  the quiz gets. The
  quiz's job carries the facts, the design turn, the hold target and the two
  tastes, and no gate, so `RiderSpec`'s defaults apply: tab gate at a safety
  factor of 1.0, bending at 1.0, no washout limit. The test rider's files,
  which made the fins ridden in Bali, have the tab gate off, bending at
  1.3–1.7 and washout at 1.5–5 %. The difference designs the fin
  (`bench/design-points/`, nine design turns for a 60 kg rider): on the
  defaults the fin is the same one only at 40° of lean; at 48° it is
  109–115 mm deep instead of 140 mm, with roll damping down to under a half
  and up to most of a step more drag at the working force; at 55° there is
  no feasible fin at any speed, because the hold floor and the tab gate
  cannot both be met. Without the tab gate the same fins read a tab safety
  factor of 0.50–0.98, the shipped gen-2 side 0.53. Options: (a) the test
  rider's practice for everyone (no tab gate, bending 1.5, washout 1.5 %);
  (b) the library defaults as they are; (c) the tab gate on a threshold the
  field supports (his fins hold at 0.53: a gate at about 0.5 would pass them
  and still stop a fin twice as loaded), with (a)'s other two. Item 1.0
  already says gate tolerances become global constants; this is which.
  Until decided, every search result states its gates, and no worker is
  built on the quiz's job as it is.
  *2026-12-05, on the set model through the quiz's own chain
  (`bench/configs/README.md`, "The recipe across the quiz's range"):* the
  worker's development branch adds a policy to a quiz job (bending 1.3,
  washout 3 %, the tab gate at 1.0), so this decision is now that policy's.
  Thirteen thruster riders through it: the tab gate bounds the FORCE of the
  design turn. To 412 N it does not bind (60 kg at 7.5 m/s and 48°: 41 to
  45 N in the hard turn with it, 40.3 N without); at 510 to 530 N both tabs
  sit at 1.00, the hold at its floor and the turn costs 63 to 81 N (51.4 N
  and hold at its aim without the gate, tabs 0.65 / 0.74); from 547 N there
  is no design (without the gate: 65 to 100 N, tabs 0.42 to 0.52). A second
  bound shows without the gate: the largest fin the corridor and the box
  allow leaves the 110 kg rider and the 75 kg rider at 6 m/s on the hold
  floor. The tab reading scales with the dry break torque of a tab over the
  model's 29.7 N m, which is what Tobias's break test measures; option (c)'s
  threshold of 0.5 would pass every rider of the range but the 90 and 110 kg
  ones (0.42, 0.46). A second item for this decision, found the same day:
  the structural gates take the one-blade load shares on the set model too
  (0.60 of the turn's force on a side fin, 0.45 on the centre, plus a roll
  transient), where the set's own solve has a gen-3 set's fins at 0.29 to
  0.37 each. The tab is checked at 2.4 times the steady turn's load by the
  same model, about what the fin can carry at all at the design speed: a
  snap's load, not the turn's. Which load a tab is checked at is part of
  this decision.
  *Decided 2026-12-05 (Tobias), the tab:* FCS has its moulded fins "designed
  to break at the tabs" in a hard impact, to save the plugs and the board.
  His words: "this would be an argument to drop the gate altogether and just
  inform the user under what circumstances the tabs can break ... what we do
  have to make sure tho is that under normal conditions they will survive";
  and to the three points put to him: "agreed, we might even want to make the
  gate a slider XD and in the end we can show the tab safety factor". So:
  (1) the tab gate at the peak-event load is out of the search policy
  (`tab_sf_min` None in the worker's `_SET_POLICY`; the library's default is
  untouched); (2) a floor on the tab in the rider's own hardest turn
  (`RiderSpec.tab_turn_sf_min`, 1.5 in the worker's policy: the whole of the
  turn's force at the designed fin's share in the set's own solve, the print's
  wet as-printed strength with no factor inside it; the model's strength
  until a tab has been broken on his bench, his measured one after); (3) the
  result carries the factor per fin and the side load at which a tab is
  expected to let go, and the quiz shows both. A job may ask for a reserve
  of 1.0 to 3.0; the quiz step for a slider is not built (asked). On the
  gate-off sets of the range every tab holds its rider's hardest turn: 2.9
  times at 60 kg down to 1.4 at 90 to 95 kg (wet, stress concentration 2.5).
  *Decided 2026-12-17 (Tobias), the blade's bending:* "same treatment as the
  tabs". The bending gate at the peak-event load is out of a quiz job's
  policy (`stress_sf_min` None); the blade's wet as-printed strength must be
  1.5 times its worst bending stress under the load the tab is read at
  (`RiderSpec.blade_turn_sf_min`; a reserve the rider asks of the tabs is the
  blade's too), and the result shows the blade's factor beside the tab's. On
  the fifteen sets of the corrected range the blades hold 4.4 to 31 times
  their rider's hardest turn, the tabs 1.5 to 4.2: the floor binds nowhere
  and the tab is the weaker part of every fin. The old gate bound one rider
  (60 kg at 9.5 m/s and 55°: 1.32 and 1.36 on its 1.3). Washout (3 %) stands;
  the bound on tip deflection (15 % of span at the peak-event load, where the
  linear beam model ends) is the one check still read at that load, for the
  gates review (3.4).
  *Decided the same day, from the three points put to him on 2026-12-08:*
  where two kinds of set are level in the score, a job with both feel
  settings in the middle returns the more direct one (for the test rider the
  tall side fin, which answers as directly as the fins he rides today), and
  the low kind is what a looser tail and a quicker roll ask for; and no size
  rule for light riders: a 30 kg rider's 128 mm side fins stand as the score
  has them. As built by the evening: two sets are of two kinds where a rider
  would tell them apart by feel (one ahead by more than 15 % in the response
  or in the roll damping as placed, not behind by as much in the other), read
  on the refined design; checked on six jobs (`bench/configs/design-jobs/kind/`:
  the test rider tall at three seeds, PET-CF tall with the low set kept
  beside it, dual tabs low because no tall set is level with it there).
  *Decided 2026-12-18 (Tobias left it to my judgment), the feel:* one choice
  of four positions instead of the tail and the roll as two sliders. Each
  position asks for a roll damping of the set as placed, as a multiple of the
  balanced set's own: loose and quick (at most 0.70), balanced, calmer (at
  least 1.20), calmest (at least 1.30); the tail follows and the result reports
  it. The audit of 12-17 found that the tail has no reach of its own on a set:
  toward loose it comes with the roll (one other set, nothing between), and
  alone it stops at +8 to +10 %, a third of a felt step. All four positions
  have been run for the test rider (`bench/configs/design-jobs/feel/`,
  `calm.png`). The calm sets are a third shape of side fin (tall, full,
  upright, a third more area) that no set simulation has seen yet.
  *Live 2026-12-18, on Tobias's word:* the quiz on the site designs thrusters
  (FCS II and FCS tabs) through the whole chain; the other setups and the US
  box are shown greyed until each is designable (D12). The first job through
  the live chain returned the bench set of `design-jobs/kind/r01.json` to the
  last digit in 16 minutes.
- **D15** *(decided 2026-12-19, Tobias, on the six points of the gates review)*
  (1) The depth limit stays at 140 mm for generation 3. It is a convention and it
  costs (above); what it stands for (clearance, swing weight, how a deep centre fin
  handles) is not in the model, nothing can be ridden or broken on a bench for now, and
  with more depth a heavy rider's tabs sit on their floor of 1.5 times the turn on a
  strength that has not been measured. It is the first candidate for the generation
  after, with the tab's break test. (2) The capacity gate is not applied under the set
  models. (3) The recipe gets a thick start, so that a heavy rider's search finds the
  set a thickness gate used to send it to. *(Carried out otherwise, 2026-12-21: thick
  starts were not the cure. The recipe has a sixth start, the largest side fin the
  board takes, and refines its two best starts; `bench/configs/README.md`, "Which
  starts a job refines".)* (4) Of two level kinds of set the more
  direct is taken only where it holds the rider's grip as well, within the quarter of a
  felt step that makes two sets level. (5) A feel that moved under 15 % toward what was
  asked returns the balanced set, and the result says why. (6) A result says when a set
  sits on its size limits. The rider's weight stays on the page a set is sent to print
  from.
  *An idea of Tobias's for the generation after, the same day:* a carbon laminate
  between the two printed halves, down into the tabs. First reading, rough and not from
  the model: in a symmetric centre fin the cut is the neutral plane and a 1 mm inlay
  adds a few percent; a cambered side fin is cut at its chord plane, a third of the way
  from the neutral plane to the inner face, which is the tension side of the loaded
  fin, and its tabs sit with one face on the cut, so the inlay is a skin on the tab's
  tension face: 10 to 30 % on the blade's stiffness by camber, more on the tab. It
  would end the tab's part as the fuse and is what deeper fins for heavy riders would
  need. To be settled by a break test with and without.
- **D6** *(decided 2026-11-19)* No wave-size input, no skill input, no presets:
  the rider sets bank angle (30–55°) and speed band directly and we explain the
  meaning. Presets are a later UX layer. Open sub-point: speed band as two
  direct numbers (design speed + floor) — assumed yes.
- **D7** *(decided 2026-11-19)* Both: fix what is wrong now, then extend the
  model with a vortex-lattice layer and section polars so outline shape, tip
  stall and release become physical. Open sub-decisions: the section-data
  source (NeuralFoil / XFOIL / 2-D RANS tables) and what to do with the
  parameters no fast method covers (docs/MODEL-EXTENSION.md, last section).
- **D8** *(confirmed by CFD 2026-11-19, `bench/foil-family/`)* Foil family as a
  design parameter and a rider lever: inside-face camber from ≈ 2 % (fast in
  trim: 6.4 vs 13.4 N per side fin going straight) to the flat inside face
  (≈ 4.6 % equivalent: less drag above ≈ 150 N per fin, 14 % more maximum
  lift). To build: camber as a searched parameter with section data per
  camber; zero-lift angle tied to the board's toe.
- **D9** *(decided 2026-11-19, all defaults agreed)* "The rest": (1) foil-family CFD test: yes,
  running. (2) 2-D RANS tables: yes, after the recipe passes [SK81]. (3)
  Release: no field referee before ≈ April 2027; post-knee
  is transition physics, so no CFD referee either — not offered in gen 3,
  stall order reported. (4) Grooves and edge offsets: "kind of" — grooves stay
  as a flex device (flow side settled by the A/B: no benefit, knee penalty),
  their structural model needs an FEM anchor; offsets revisited once the
  lattice is in. (5) Board / free surface: lattice experiment DONE
  (`scripts/board_edge_probe.py`): centre −5…7 %, sides −7…12 % of lift slope
  against the infinite wall, driven by distance to the rail and to the tail
  edge; tier-0's 1.7 factor (−9 %) stands; no CFD by the 10 % rule.
- **D10** *(decided 2026-11-19)* Model-fusion architecture
  (docs/MODEL-EXTENSION.md, "How CFD data can extend the fast model"): lattice
  + section tables + a fitted separation model as physics, a thin
  multi-fidelity discrepancy layer with uncertainty, the verify queue as the
  active-learning loop, every run mined for sectional data.
- **D5** Migration policy: do existing riders' shipped designs get re-scored
  and re-offered, or frozen at their generation?
