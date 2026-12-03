# Sources

Annotated bibliography for the math and physics implemented in fingen. Every entry below was
located online and verified on 2026-07-24 (metadata checked against the publisher page, DOI
record, or an official repository copy). Where a publisher blocks automated access
(ScienceDirect, MDPI, AIAA, SAGE), verification used the DOI record plus a secondary
repository, noted per entry. Citation keys (e.g. `[BW04]`) are used throughout
[PHYSICS.md](PHYSICS.md) and in code comments.

---

## 1. Surf-fin hydrodynamics (experiments & CFD)

### [KP01] Katz & Plotkin (2001) — Low-Speed Aerodynamics, 2nd ed.
*Cambridge University Press, ISBN 978-0-521-66552-0.* Chapters 12–13: lifting-surface
discretisation by horseshoe and ring vortices, the quarter-chord / three-quarter-chord rule,
Kutta–Joukowski force evaluation, far-wake (Trefftz-plane) induced drag, mirror images for
walls. Standard text; cited from memory of the method, not fetched.
**Cited for:** the vortex-lattice formulation of `fingen/lattice.py`.

### [BW04] Brandner & Walker (2004) — Hydrodynamic Performance of a Surfboard Fin
*Proc. 15th Australasian Fluid Mechanics Conference, Sydney, paper AFMC00105.*
[Wayback copy](https://web.archive.org/web/2020/https://www.aeromech.usyd.edu.au/15afmc/proceedings/papers/AFMC00105.pdf) —
original USyd PDF is 404; existence verified via the published proceedings TOC (ISBN 978-1-62748-434-3).
The canonical water-tunnel experiment on a surfboard side fin: elliptical planform, 25° sweep,
flat pressure side, half-NACA-0009 section (span 120 mm, base 100 mm, AR 3, t/c 9%), tested at
−6°…26° incidence, Re 2×10⁵–10⁶.
**Cited for:** baseline fin geometry defaults; near-Re-invariance of the polars over the fin's
operating range; lift-curve break (stall onset) at α ≈ 12–14°; force nondimensionalisation.

### [Dov05] Dovell (2005) — Surfboard fin (patent application)
*WO 2005/066018 A1, Surfing Hardware International Holdings; priority 9 January 2004.*
[Google Patents](https://patents.google.com/patent/WO2005066018A1/en) (text read in full and every
figure looked at, 2026-12-03; a scan, read by OCR). The rest of the tunnel campaign of [BW04],
published as the applicant's figures: the fin of [BW04] (SHI 006) and fins of the same planform
with 2, 4, 6 and 8 % of constant camber and with the Selig-Donovan 7043 and S3025 sections, each
dimensioned at six stations (leading-edge offset, chord, thickness), plus a more and a less swept
planform. Tested "in a specially designed dynamometer in a cavitation tunnel" at 8 to 20 knots and
−10° (most fins −4°) to 26°: lift against angle at Reynolds numbers of 0.4 to 1.0 million (Figures
9, 17 to 22) and drag against lift (Figures 10, 23, 24). Plots only; no tares, corrections or
uncertainty stated; not reviewed.
- The text's own findings: 2 → 4 → 6 → 8 % of camber each add about 10 % of maximum lift and 40,
  50 and 60 % of drag at no incidence ("cambers of 6% or more generally have unacceptably high
  drag"); high sweep costs drag at moderate incidence and saves some at none, and stalls later.
- Read here (`bench/tunnel-camber-series/`): least drag 0.014, 0.016, 0.033, 0.052 for 2 to 8 % and
  0.024 flat inside; all polars one from a lift of 0.45 up; zero-lift angle −1.8°, −3.2°, −4.1°,
  −5.3°; the 6 and 8 % fins keep their lift line to −10° while their drag doubles and more.
**Cited for:** a measured camber series on a fin planform at fin Reynolds numbers: the lattice's
lift slope (right with the board mirror) and its drag at lift (the tunnel 7 to 24 % over it on
three sections alike); the measured size of what camber saves going straight against a flat
inside (30 % at 3.5° of incidence, the lattice 32 %). Not a referee for a 2 % fin driven the other way round: that
fin was run to −4° only. Its sweep series is a check of `lattice.sweep_suction_lost` on a fin
planform with flat-inside sections: the more swept fin (leading edge 42° to 56° against 27° to
48°) costs 0.002 to 0.005 more drag to a lift of 0.8 (the term 0.002 to 0.007) and three times
the term's from 0.9 up, past the knee. Its maximum lifts (0.99, 1.11, 1.19, 1.24 for 2 to 8 %,
1.14 flat inside) are the first measured ones for cambered fins of this kind: the knee criterion's
lift is 0.62 to 0.66 of them on four fins alike.

### [Smi21] Smith, Brandner, Pearce, Venning, Moreau & Clarke (2021) — Steady and unsteady loading on a hydrofoil immersed in a turbulent boundary layer
*J. Fluids and Structures 102:103225.* [DOI 10.1016/j.jfluidstructs.2021.103225](https://doi.org/10.1016/j.jfluidstructs.2021.103225)
(read in full 2026-11-24; an open four-page forerunner is Smith, Pearce, Brandner, Clarke & Xue,
[20th AFMC 2016, paper 588](https://people.eng.unimelb.edu.au/imarusic/proceedings/20/588%20Paper.pdf)).
The tunnel of [BW04] and [Zar14]. Two NACA 0012 blades, unswept trapezoids with a 120 mm root and
an 80 mm tip, machined aluminium to 0.8 µm: span 240 mm and span 120 mm, a fin's size. Hung from
the ceiling on a six-component balance; normal force, axial force and pitching moment (body axes,
on mean chord × span) in half-degree steps from −1° to past stall, up and down, at Re 0.2–1.2·10⁶
on the mean chord (0.1 m). The ceiling's boundary layer is measured (natural: 19.1 mm at 0.7 m into
the test section, 32.3 mm at 1.9 m, both with Table 3's integral values) and thickened by jets up
to 107 mm, so the blade stands in it by 8 % to 90 % of its span. Plots only.
- *Long blade in the thin natural layer (8 % of span):* normal-force slope 0.066 per degree, rising
  to 0.08 between 5° and 9° (earlier at lower Re) and falling again; a sudden stall at 16° (Re
  0.4·10⁶) to 17° (1.2·10⁶) from a normal force of 1.0–1.1 to 0.7; back on the line only 3° (Re
  0.4·10⁶) to 5.5° (1.0·10⁶) lower on the way down. The authors read the slope's bump and the sudden
  stall as a laminar separation bubble that shortens and then bursts.
- *Short blade, Re 1.0·10⁶:* slope 0.045 per degree; sudden stall at 21.0° with 16 % of the span in
  the layer, at 23.0° with 47 %; from 59 % on the stall is gradual (23.5° and later) and the bump in
  the slope is gone. Fully immersed (81 %) the stall is gradual at every Reynolds number and moves
  from 21.5° at Re 0.4·10⁶ to about 26°.
- *Long blade against immersion, Re 1.0·10⁶:* the loop narrows from 5° (8 %) to 2° (45 %), by the
  stall coming earlier while the reattachment stays.
- *Unsteady:* past stall the normal force gains three to four orders of magnitude of power at
  reduced frequencies below 0.2; the ceiling layer itself adds a broad peak at 0.2.
**Cited for:** context for the knee record's one tunnel fin (`bench/knee/one-degree/`): on smooth
blades of a fin's size in this tunnel the break is a laminar bubble's, it moves by 2–3° with the
wall layer the blade stands in and by 1° (thin layer) to 5° (thick layer) with Reynolds number, and
a blade that has let go comes back 3–5° lower. None of that is in a fully turbulent steady
simulation or in the strip rule. Two further measured breaks with a defined geometry (16–17° and
21°), not yet simulated. Not used in any model.

### [Falk19] Falk et al. (2019) — Computational hydrodynamics of a typical 3-fin surfboard setup
*Journal of Fluids and Structures 90:297–314.* [DOI 10.1016/j.jfluidstructs.2019.07.006](https://doi.org/10.1016/j.jfluidstructs.2019.07.006)
First URANS (SST k-ω) simulation of a full thruster set, AoA 0–45°; quantifies inter-fin
interference and the optimal pre-stall AoA band for peak lift.
**Cited for:** SST k-ω RANS/URANS as the CFD methodology; treating the fin set as an
interacting system; URANS above stall; existence of a finite design-C_L band.
Full text read 2026-11-23 (`bench/falk/falk-reference.md`): per-fin lift of the thruster, the
method's limits (1.18 M cells for three fins, wall functions, steps of 2.5–5°, no experiment),
and that it grades a set by coefficients and lift-to-drag against yaw with no rider or turn.

### [ElAtm08] El-Atm, Kelson & Gudimetla (2008) — A Finite Element Analysis of the Hydrodynamic Performance of 3- and 4-Fin Surfboard Configurations
*Proc. 9th Global Congress on Manufacturing & Management, paper 112.* [QUT eprints](https://eprints.qut.edu.au/214424/)
CFX, k-ε (Reynolds-stress model as a check), generic fins "similar to FCS k2.1" (chord and
height 112 mm, t/c 6 %), 0.74–0.81 M elements from 2 mm up, slip walls, 3–25 m/s, yaw 0–45°:
thruster 0.93 at 26°, quad 0.95 at 37°, coefficients independent of speed. Quotes an FCS
document (2007) with measured single fins M5 and G5: both peak at 22°, 1.15 and 1.02.
**Cited for:** the measured maximum lift of two commercial fins (second-hand); an example of
grading fin sets by lift-to-drag (`bench/falk/falk-reference.md`).

### [Falk20] Falk et al. (2020) — Hydrodynamics of Changing Fin Positions within a 4-Fin Surfboard Configuration
*Applied Sciences 10(3):816, open access.* [DOI 10.3390/app10030816](https://doi.org/10.3390/app10030816)
STAR-CCM+ RANS/URANS quad-fin position study, AoA 0–45° at four inflow speeds; studied
configuration used toe-in ≈ 3.5°, cant ≈ 8.5°.
**Cited for:** default toe/cant values; fin placement as an optimization variable; the AoA sweep
matrix for polar generation; quad-vs-thruster lift/drag trends.

### [Sak17] Sakellariou, Rana & Jenkins (2017) — Optimisation of the surfboard fin shape using CFD and genetic algorithms
*Proc. IMechE Part P: J. Sports Engineering and Technology 231(4):344–354.* [DOI 10.1177/1754337117704538](https://doi.org/10.1177/1754337117704538)
GA + Latin-hypercube DOE over 42 fin designs parameterized by chord, depth, sweep, camber,
camber position and thickness (NACA 4-digit), evaluated with steady SST k-ω at 10 m/s / 10°.
**Cited for:** the fin parameterization strategy; the DOE + optimizer architecture; the
10 m/s / 10° reference operating point; ~62% L/D improvement as achievable headroom.

### [Knies25] Kniesburges et al. (2025) — Measurements of the hydrodynamic pressure on a surfboard fin during surfing
*Scientific Reports 15:10331.* [DOI 10.1038/s41598-025-94834-0](https://doi.org/10.1038/s41598-025-94834-0)
First in-situ pressure measurements on a fin during surfing (sensor-instrumented 3D-printed
side fin, toe-in 4°, 90 kg rider, ~4 m/s river wave): suction side to −7 kPa, pressure side to
+17 kPa, differentials 14–20 kPa, estimated peak per-fin lift ~300 N on 0.015 m² area.
**Cited for:** structural design loads (ΔP ≈ 20 kPa, ~300 N per fin); validation of the
F = C_L·½ρv²A magnitude used in sizing; 3D-printed fins as viable instruments.

### [Shorm20] Shormann & in het Panhuis (2020) — Performance evaluation of humpback whale-inspired shortboard surfing fins
*PLOS ONE 15(4):e0232035, open access.* [DOI 10.1371/journal.pone.0232035](https://doi.org/10.1371/journal.pone.0232035)
Field study (~2,000 waves, motion sensors): tubercled/serrated CF-composite 3D-printed fins vs
commercial fins; 89% of metrics improved, cutback yaw power +16.4%.
**Cited for:** optional tubercle features; CF-reinforced printing as a manufacturing route;
rotational-power field metrics for later validation.

### [ShormISEA20] Shormann, Oggiano & in het Panhuis (2020) — Numerical CFD Investigation of Shortboard Surfing: Fin Design vs. Cutback Turn Performance
*Proceedings (MDPI) 49(1):132 (ISEA 2020), open access.* [DOI 10.3390/proceedings2020049132](https://doi.org/10.3390/proceedings2020049132)
Dynamic URANS/DES of a thruster set through cutbacks driven by measured roll/pitch/yaw
histories; turn durations 0.55/0.45/0.35 s (intermediate/expert/WCT) at 7 m/s.
**Cited for:** turning as a rider-imparted force balance against fin lift; mapping "surf
style/skill" to turn-rate demand; ~7 m/s design speed for turning loads.

### [Els22] Elshahomi et al. (2022) — Computational fluid dynamics performance evaluation of grooved fins for surfboards
MRS Advances 7, 2022. [doi:10.1557/s43580-022-00311-5](https://doi.org/10.1557/s43580-022-00311-5).
CFX RANS (SST k-ω, 5.6 m/s, angles to 45°) on a thruster template with 6 spanwise
grooves (60 mm long, 6 mm apart) on the outer face: at the 30° stall angle drag
drops 13 ± 1 % and lift 3.8 ± 0.5 % → L/D +11 ± 1 %. Groove depth/width/profile
are not specified in the paper.
**Cited for:** the thinning-groove option (`GrooveParams`); its expected effect
lives at high incidence, not in the linear range.

### [For24] Forsyth et al. (2024) — Grooved fins field study (Sci Rep / PMC11021506)
Scientific Reports 14, 2024. [PMC11021506](https://pmc.ncbi.nlm.nih.gov/articles/PMC11021506/).
Field validation of [Els22]: G1 (outer-face grooves) and G2 (both faces) against a
3D-printed control; 4 of 6 surfers ≥10 % faster on G1, larger turn magnitudes, and
bench force–stroke curves showing the grooved blade is measurably more flexible —
the grooves double as flex hinges. Groove band visible in Fig. 1: upper half-span,
channels parallel to the base, running from the leading edge aft (scalloped LE).
**Cited for:** groove placement defaults (band location, count, pitch) and the
flex side-effect noted in `GrooveParams`.

### [Rom21] Romanin et al. (2021) — Surfing equipment and design: a scoping review
*Sports Engineering 24:21.* [DOI 10.1007/s12283-021-00358-x](https://doi.org/10.1007/s12283-021-00358-x)
PRISMA review of 17 studies; fin design is the joint-largest theme, dominated by computational
lift/drag analysis; calls out lack of standardization.
**Cited for:** background; CFD as the field's standard methodology; the standardization gap a
reproducible generator addresses.

---

## 2. Field measurements & operating envelope

### [Forsyth24] Forsyth et al. (2024) — Understanding the relationship between surfing performance and fin design
*Scientific Reports 14:8734, open access.* [DOI 10.1038/s41598-024-58387-y](https://doi.org/10.1038/s41598-024-58387-y) · [PMC copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC11021506/)
Six surfers, GPS/IMU, four fin variants (commercial, printed replica, two grooved prints) over
35 sessions: mean riding speed 6.4 ± 0.1 m/s, top speed 9.7 ± 0.1 m/s; grooved G1 fins improved
turn metrics; printed fins comparable to commercial.
**Cited for:** design speeds (mean 6.4, top ~10 m/s); printed≈commercial equivalence; grooves
as a credible generator feature.

### [Far12] Farley, Harris & Kilding (2012) — Physiological Demands of Competitive Surfing
*J. Strength and Conditioning Research 26(7):1887–1896.* [DOI 10.1519/JSC.0b013e3182392c4b](https://doi.org/10.1519/JSC.0b013e3182392c4b)
GPS study of 12 ranked surfers in competition: average max speed 33.4 ± 6.5 km/h (~9.3 m/s);
wave riding only ~8% of heat time.
**Cited for:** upper bound of the speed envelope; low-speed dominance motivating low-Re checks.

### [Sca03] Scarfe, Elwany, Mead & Black (2003) — The Science of Surfing Waves and Surfing Breaks
*Scripps Institution of Oceanography Technical Report.* [eScholarship](https://escholarship.org/uc/item/6h72j1fz)
Review defining surfing-wave parameters (breaking height H_b, peel angle, intensity, section
length) and the surfer-speed ≥ peel-rate requirement.
**Cited for:** wave-side operating envelope; peel-rate lower bound on design speed.

### [Dro26] Dronkers — Breaker index
*Coastal Wiki (Flanders Marine Institute), accessed 2026-07-24.* [coastalwiki.org/wiki/Breaker_index](https://www.coastalwiki.org/wiki/Breaker_index)
Depth-limited breaking criterion γ_b = H_b/h_b (Miche, Goda) and shallow-water celerity
c = √(gh).
**Cited for:** the wave-height → wave-speed mapping c ≈ √(gH_b/γ_b).

---

## 3. Classical wing theory (lift & drag models)

### [Pra21] Prandtl (1921) — Applications of Modern Hydrodynamics to Aeronautics
*NACA Report 116.* [NTRS 19930091180](https://ntrs.nasa.gov/citations/19930091180)
Lifting-line theory from the source: induced AoA, elliptic loading, C_Di = C_L²/(πAR).
**Cited for:** lifting-line foundations and the induced-drag equation.

### [Jon46] Jones (1946) — Properties of Low-Aspect-Ratio Pointed Wings…
*NACA Report 835.* [NTRS 19930091913](https://ntrs.nasa.gov/citations/19930091913)
Slender-wing theory: C_Lα = (π/2)AR in the AR→0 limit.
**Cited for:** the low-AR limit our lift-slope formula must asymptote to.

### [Pol66] Polhamus (1966) — A Concept of the Vortex Lift of Sharp-Edge Delta Wings…
*NASA TN D-3767.* [NTRS 19670003842](https://ntrs.nasa.gov/citations/19670003842)
Leading-edge-suction analogy: C_L = K_p sinα cos²α + K_v cosα sin²α.
**Cited for:** the nonlinear vortex-lift extension at high AoA / high rake.

### [Pol49] Polhamus (1949) — A Simple Method of Estimating the Subsonic Lift and Damping in Roll of Sweptback Wings
*NACA TN 1862.* [NTRS 19930082534](https://ntrs.nasa.gov/citations/19930082534)
Origin of the closed-form swept-wing lift-curve slope later canonized in DATCOM; reduces to
Helmbold at Λ=0 and to πAR/2 as AR→0. Also the paper's other half: a strip estimate of the
**damping in roll** of a wing.
**Cited for:** the sweep-corrected C_Lα implemented for raked fins; the lift-based roll-damping
derivative L_p in the tier-0 roll model (`fingen.roll`).

### [GF49] Goodman & Fisher (1949) — Investigation at Low Speeds of the Effect of Aspect Ratio and Sweep on Rolling Stability Derivatives of Untapered Wings
*NACA TN 1835 (1949); republished as NACA Report 968 (1950).* [NTRS 19930092033](https://ntrs.nasa.gov/citations/19930092033)
Rolling-flow (Langley stability tunnel) MEASUREMENTS of C_lp, C_np, C_Yp for 9 untapered NACA 0012
wings: AR 1.34/2.61/5.16, sweep 0/45/60°, M 0.13–0.17, Re 1–2×10⁶. C_lp(C_L=0), unswept:
AR1.34≈−0.13, AR2.61≈−0.22, AR5.16≈−0.38 /rad (Figs 5–6, digitizable). Its rig — a rotated airstream
about a fixed wing — is *close* to the twisted-inflow bench (uy = ω·z), but the board symmetry plane
solves the symmetric-mirror problem, ~20 % off true antisymmetric rolling (see AUDIT-ADDENDUM).
**Cited for:** the external measured damping-in-roll class the tier-0 roll knockdown is anchored to
(`fingen.roll`, docs/PHYSICS.md §5c) — the viscous / lifting-surface level LL → measured; the
reflection map AR_full = 2·AR_geom (reported as provenance); the bench-replication target for
twisted-inflow RANS. (An early "~2× strip deficit" reading was a rectangular-vs-tapered mix-up,
corrected in `out/roll-clp-anchors.md` §4 and `bench/roll-validation/AUDIT-ADDENDUM.md`.)

### [TQ48] Toll & Queijo (1948) — Approximate Relations and Charts for Low-Speed Stability Derivatives of Swept Wings
*NACA TN 1581.* [NTRS 19930082233](https://ntrs.nasa.gov/citations/19930082233)
Single-panel induced-angle + effective-edge-velocity method; eq. (27) C_lp,Λ=0 = −(a₀/8)·A/(A+4),
sweep factor (A+4)cosΛ/(A+4cosΛ) — the strip reference −a₀/8 cut by the antisymmetric-loading
induced relief A/(A+2a₀/π).
**Cited for:** the lifting-line theory family for the finite-span roll knockdown, used to *decompose*
the tier-0 over-prediction (the rolling-relief term is only ~7 % for the tapered fin — the applied
factor is the audit-calibrated constant `roll.KAPPA_FS`, NOT A/(A+4), which fit an artifact-laden
CFD ratio); the sweep-scaling of C_lp for raked fins.

### [Die51] Diederich (1951) — A Plan-Form Parameter for Correlating Certain Aerodynamic Characteristics of Swept Wings
*NACA TN 2335.* [NTRS 19930082969](https://ntrs.nasa.gov/citations/19930082969)
Collapse parameter F = A/(κ cosΛ); basis of the Helmbold–Diederich equation.
**Cited for:** the sweep-scaling structure of the lift slope; half-chord sweep absorbing taper.

### [Kuc52] Küchemann (1952/1956) — Span and Chordwise Loading on Straight and Swept Wings of any Given Aspect Ratio
*ARC R&M 2935.* [Cranfield AERADE](https://reports.aerade.cranfield.ac.uk/handle/1826.2/3498)
Source of the swept Helmbold form (a₀ → a₀cosΛ) reproduced in Anderson.
**Cited for:** the minimal sweep correction to Helmbold.

### [Maki51] Maki (1951) — The Use of Two-Dimensional Section Data to Estimate the Low-Speed Wing Lift Coefficient at Which Section Stall First Appears on a Swept Wing
*NACA RM A51E15.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19930086754/downloads/19930086754.pdf)
Span loading from lifting-surface theory against the section's maximum lift taken normal to the
quarter-chord line and referred to the free stream (×cos²Λ; 0.92 becomes 0.46 at 45°), at the
Reynolds number of the normal flow. Tested on a 45° wing of aspect ratio 6 (NACA 65-009 normal
sections, Re 9×10⁶) with nose and flap changes: predicted wing lift at first stall 0.1–0.2 low,
the increments from nose changes "usually quite accurate".
**Cited for:** the strip knee criterion is this method without the sweep factor
(`bench/section-gate/measured/README.md`, `docs/GEN3-PLAN.md` 2b.1).

### [HM64] Harper & Maki (1964) — A Review of the Stall Characteristics of Swept Wings
*NASA TN D-2373.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19640014908/downloads/19640014908.pdf)
Reviews [Maki51]'s method over wings of varying sweep, aspect ratio, taper, camber and devices:
for symmetric profiles first stall (sudden drag rise) is predicted "on the average about 20
percent lower than the experimental value", always on that side, with design changes predicted
correctly. Section pressures on 45° and 60° wings against the same section in two dimensions:
the two-dimensional maximum is exceeded at every station but the outermost, more so inboard and
with more sweep (spanwise boundary-layer flow as boundary-layer control); trailing-edge
separation is suppressed, so the thin-section nose separation with its vortex appears "on
sections of much greater thickness than on unswept wings", first at the tip. Effective section
Reynolds number is lower by cos²Λ, so swept wings are "excessively sensitive" to it.
**Cited for:** what measured swept wings say about reading a blade's knee from its sections.

### [Pol96] Polhamus (1996) — A Survey of Reynolds Number and Wing Geometry Effects on Lift Characteristics in the Low Speed Stall Region
*NASA CR-4745.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19970001869/downloads/19970001869.pdf)
Sections first (stall types against leading-edge radius and Reynolds number, after Gault 1957;
NACA 6-series, Re 7×10⁵–3×10⁷), then rectangular, swept and delta wings. On a finite wing the
chordwise loading differs from the section's at the same lift ("induced camber"): measured on
rectangular wings of RAE 101 section (Brebner et al. 1965, Re 1.6×10⁶) the root carries the nose
pressures of the two-dimensional section at 1.03, 1.08, 1.23, 1.36 times its lift for aspect
ratios 4, 2.5, 1.4, 1.0, and separation at the nose follows that nose loading. On swept wings the
same effect relieves the nose near the root and loads it near the tip ("only in the mid-semispan
region" does simple sweep theory apply), so nose separation starts outboard. Read in part
(sections 1.4, 2.3.1, 3.2, concluding remarks); section 3, sweptback wings, read in full on
2026-12-02 (text; its figures 3.1 to 3.10 not yet read off).
Section 3 as read: on a swept wing the leading-edge separation starts where a strip's lift
reaches the two-dimensional maximum of the section square to the leading edge, at the streamwise
Reynolds number, times cos² of the leading-edge sweep (Betz 1935), divided by the strip's nose
loading over its lift (above one outboard, well under one near the root). Checked there on the
ONERA variable-sweep wings (ONERA "D" section, 10.5 % thick, nose radius 1.4 %; Reynolds numbers
0.9 to 3 × 10⁶): 1.02 predicted at 30° of sweep, where the wing stalls as its section does; 0.54 at
50°, where the measured lift does NOT fall but steepens (a leading-edge vortex), the onset rising
with Reynolds number. Up to about 30° a swept wing stalls suddenly at that lift; between 30° and
40° the vortex takes over and the maximum lift comes well after, gently, set by vortex breakdown,
for which there is "no adequate method". On a tapered wing of 49° (Kolbe & Boltz 1951, NACA
64A010, aspect ratio 3) the rule is good at the tip, where the separation starts, and at the
root, and not between.
**Cited for:** a strip's nose loading as the quantity that ends its attached range on a blade;
the lattice gives 1.03–1.24 times the two-dimensional value on the outer strips of the gen-2
planform (`bench/knee/one-degree/README.md`). And, since 2026-12-02, for what sweep does that the
lattice has no term for: past 30–40° the lift goes on (which is why the knee, read on the lift,
showed no sweep term to 40°, item 57) while the suction at the leading edge is lost from a lift
that falls with cos² of the sweep, a quarter of the section's at 60° (`bench/configs/swept-fin`:
the simulated fin swept 60° leaves the lattice's drag between a lift of 0.30 and 0.39, where that
rule puts it). Its section 4.3.1 (round-edged delta wings, read 2026-12-03) has the other half:
the suction a round leading edge loses comes back as a vortex's normal force ("conservation of
suction"), and on a round edge the vortex "expands inboard rather slowly", unlike a sharp one.
The onset rule is the onset of `lattice.sweep_suction_lost`; what follows it there is fitted to
[LG46], and the vortex's lift is not in the model.

### [DAT78] Hoak & Finck (1978) — USAF Stability and Control DATCOM, §4.1.3.2 & §7.1.2.2
*AFFDL, Wright-Patterson AFB.* [Full scan (Datcom+ mirror)](https://www.holycows.net/datcom/Downloads/USAF%20Stability%20and%20Control%20DATCOM.pdf)
The production wing lift-curve-slope equation with sweep, section-slope ratio κ and
compressibility; valid across the fin regime AR 1–3.5, Λ 25–37°. §7.1.2.2 (wing rolling derivative
C_lp): the Weissinger lifting-surface roll-damping parameter chart 7.1.2.2-20 + Table 7.1.2.2-A
test comparison (unswept AR4 C_lp −0.322 calc / −0.345 test) — the independent lifting-surface
corroboration of the [GF49]/[TQ48] viscous/lifting-surface roll knockdown (the ~0.78 term in the
audit decomposition).
**Cited for:** the exact C_Lα formula implemented in the fast hydro model; the lifting-surface
cross-check backing the finite-span roll-damping correction (`fingen.roll`, docs/PHYSICS.md §5c).

### [Osw33] Oswald (1933) — General Formulas and Charts for the Calculation of Airplane Performance
*NACA Report 408.* [NTRS 19930091482](https://ntrs.nasa.gov/citations/19930091482)
Introduces the span-efficiency factor e.
**Cited for:** C_Di = C_L²/(π e AR) with non-elliptic planforms.

### [Hem28] Hemke (1928) — Drag of Wings with End Plates
*NACA Report 267.* [NTRS 19930091335](https://ntrs.nasa.gov/citations/19930091335)
Image-system theory of end plates: effective-AR increase vs plate-height/span.
**Cited for:** modeling the board as an end plate / reflection plane at the fin base.

### [And17] Anderson (2017) — Fundamentals of Aerodynamics, 6th ed.
*McGraw-Hill, ISBN 978-1-259-12991-9.*
Ch. 5: lifting line, induced drag, and Helmbold's equation recommended for AR < 4.
**Cited for:** textbook form of Helmbold and the swept (Küchemann) variant.

### [Hoe75] Hoerner & Borst (1975) — Fluid-Dynamic Lift, 2nd ed.
*Hoerner Fluid Dynamics.* [Internet Archive scan](https://archive.org/details/FluidDynamicLiftHoerner1985)
Empirical compendium: low-AR nonlinear (sin²α cross-flow) lift, end-plate factor
(1 + 1.9 h/b), reflection-plane doubling for a fin on a wall, and bluff-plate normal-force
(drag) coefficients.
**Cited for:** effective-AR treatment and the empirical nonlinear lift term; the flat-plate
normal-force coefficient C_d ≈ 1.1 in the zero-speed roll-drag form (`fingen.roll`).

### [Tra23] Traub (2023) — Lift Components of Low Aspect Ratio Rectangular Flat Plate Wings
*Aerospace 10(7):597, open access.* [DOI 10.3390/aerospace10070597](https://doi.org/10.3390/aerospace10070597)
AR 0.5–3 flat-plate data decomposition: potential + side-edge vortical lift; cautions against
crediting leading-edge vortex lift on unswept planforms; low Re-sensitivity.
**Cited for:** modern calibration/validation of the low-AR lift model in exactly the fin's AR range.

---

## 4. Foil sections at low Reynolds number

### [Jac33] Jacobs, Ward & Pinkerton (1933) — The Characteristics of 78 Related Airfoil Sections…
*NACA Report 460.* [NTRS 19930091108](https://ntrs.nasa.gov/citations/19930091108)
The original NACA 4-digit definition: thickness polynomial and two-parabola camber line.
**Cited for:** the exact section equations implemented in `foil.py`.
(2026-11-27: read for its Fig. 38, the NACA 4409 wing of aspect ratio 6 at a test Reynolds number of
3.17·10⁶.)

### [JS37] Jacobs & Sherman (1937) — Airfoil Section Characteristics as Affected by Variations of the Reynolds Number
*NACA Report 586.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19930091662/downloads/19930091662.pdf)
(added 2026-11-25; text, Table I and Figs. 9, 28, 32–36 read; the drag figures and the appendix on
the tunnel's calibration skimmed)
(2026-11-27: Fig. 9, the NACA 4409 wing, read point by point at test Reynolds numbers 646 000 and
329 000 into `bench/js37-wing/js37-4409-wing.csv`; the figure's angle is the test angle less 3.18
times the lift, the lift is the wing's own. That wing is on the knee record's simulation recipe in
`bench/js37-wing/`.)
(2026-12-02: the profile-drag panels of Figs. 6, 7 and 9 read at the lowest test angle, −8°, where the
section's lower side carries the lift: the NACA 2412, 4412 and 4409 at each test Reynolds number, into
`bench/js37-wing/js37-negative-drag.csv`. At 646 000 the 4409's profile drag there is 0.059 against 0.011
at zero lift, with its lift on its line; the two 12 % sections stay at 0.015–0.016. From 2.3·10⁶ up all
three stay low. The measurement the outside fin of a set is read against, `bench/configs/README.md`.)
Sections of the NACA families, among them the 0009, 0012, 0015, 0018, 2412, 4409, 4412, 4415 and 6412, in
the variable-density tunnel at tank pressures from a quarter to 20 atmospheres: test Reynolds numbers
4×10⁴ to 3.1×10⁶ on polished 5 × 30 in rectangular wings. The tunnel's stream is turbulent; the
report applies each result to free air at an "effective" Reynolds number of 2.64 times the test
value. Section values are derived from the wing's: the maximum lift is raised by 7 % (rounded-tip
tests and 4 % for the centre section's load). Table I gives the section maximum lift, lift slope,
zero-lift angle and minimum drag at each Reynolds number, with the type of lift-curve peak. Below a
critical Reynolds number, higher for a smaller nose radius (about 10⁶ effective for the NACA 0012 by
the text; the 0009's values begin to rise at 3×10⁶), "separation of the laminar boundary layer will always be present at a point
near the nose" and the symmetric sections' maximum is "of the order of 0.8", changing "little with
either R or the section thickness"; camber adds its lift at zero incidence on top of that. The lift
slope "begins to display abnormal variations" below about 8×10⁵, and the authors rate their drag and
moment results below that as "relatively inaccurate".
**Cited for:** the section table's limits against sections of its own families measured in a
turbulent stream at a fin's Reynolds numbers (`bench/section-gate/measured/README.md`,
`js37-clmax.csv`): 12–25 % high on the NACA 4409, 2–30 % on the 0009, within about 10 % at 12 %
thickness; the measured maximum of a thin section does not grow with the Reynolds number there.

### [Zim33] Zimmerman (1933) — Characteristics of Clark Y Airfoils of Small Aspect Ratios
*NACA Report 431.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19930091504/downloads/19930091504.pdf)
(added 2026-11-30; read in full; Table IX read from the scan and checked against its own
CLmax/CDmin column; the lift curves of Figs. 2–4 not digitized, the scan is too coarse)
Force tests of Clark Y wings of aspect ratio 0.5 to 3 in the NACA 7 by 10 ft tunnel at a Reynolds
number of 860 000 (chord 14.14 in, 80 mph), beside a rectangular wing of aspect ratio 6 at 609 000.
Three tips: cut square (aspect ratios 3, 2, 1.5, 1.25, 1, 0.75, 0.5), "faired" (a half-round edge on
the same rectangle; 3.15 to 0.65) and "semicircular" (a half disc in plan, the profile kept down to
a 5 in chord; 3.23 to 1.27, the last a circular planform), and two ellipses. Maximum lift falls
from 1.240 at aspect ratio 6 to 1.120 at 1.5 on square tips, to 0.984 at 1.40 on faired tips and to
1.176 at 1.74 on semicircular ones, then rises steeply below (1.85 at 45° on the circular planform):
"a marked delay in the breakdown of the longitudinal flow". The author's conclusion 3: "the tip
shape is of paramount importance among the factors affecting the force and moment characteristics
within this range".
**Cited for:** a measured aspect-ratio and tip series at a fin's Reynolds number, against the knee
rule's planform trend (`bench/knee/one-degree/zim33_series.py` and the knee record's section on
it): the count follows the square-tipped series within 1.5 % from aspect ratio 6 to 2 and is 4–16 %
above both rounded-tip series. Maximum lift only: the report tabulates no angle at which a wing
leaves its line.

### [Lew94] Lewandowski (1994) — Hydrodynamic Forces and Moments on Model Control Surfaces
*Davidson Laboratory Report R-2598 / USCG CG-D-13-94.* [archive.org, DTIC AD-A282650](https://archive.org/details/DTIC_ADA282650)
(added 2026-11-30 in the post-stall survey, `docs/POST-STALL.md`; tables read by a search, Table 7a
checked against the scan; the text not yet read in full)
Trapezoid fins (taper 0.454, square tips) under a ground board in a towing tank: geometric aspect
ratio 1, 1.5 and 2, a NACA 0015 and a 5-7 % bevelled plate, with and without trips, Re 42 000 to
150 000, 0-35°, lift and drag tabulated (Tables 2a-7b).
**Cited for:** the lift a fin on a board keeps after its stall: 0.52-0.65 at 30-35° for all twelve
configurations at Re 150 000, where their maximum lift spans 0.64-0.80
(`bench/post-stall/separated_branch.py`).

### [Jon52] Jones (1952) — An Investigation at Low Speed of the Effects of Reynolds Number on Rectangular Wings of Low Aspect Ratio
*NACA RM L52G18.* [NTRS](https://ntrs.nasa.gov/citations/19930087204)
(added 2026-11-30 in the post-stall survey; Fig. 2(c) read, the text by a search only)
NACA 0012 rectangular wings of aspect ratio 1, 2 and 3 with square tips, Re 0.4 to 3.0·10⁶, to
26°, smooth and with leading-edge roughness; lift and moment in figures.
**Cited for:** at aspect ratio 3 the maximum lift rises from 0.82 to 1.25 with the Reynolds number
while every smooth curve falls to 0.60-0.68 after its break; with roughness a flat top at 0.75-0.78
and no fall.

### [Lin03] Lindenburg (2003) — Investigation into Rotor Blade Aerodynamics
*ECN-C--03-025.* [TNO repository](https://publications.tno.nl/publication/34628279/4XkI02/c03025.pdf)
(added 2026-11-30 in the post-stall survey; p. 13-15 read, the rest by a search only)
Deep-stall coefficients for rotor blades at standstill. Prints Hoerner's normal force of a plate
with the rear-side pressure, Cn = Cd(90) sin α / (0.56 + 0.44 sin α), fits of the drag square to
the stream against aspect ratio (1.17-1.2 up to aspect ratio 5, 2.0 for a long plate), and
corrections for nose radius.
**Cited for:** the closed form of the separated branch; against [Lew94]'s fins it gives drag within
6 % at 30-35° and lift 1-26 % high.

### [BS59] Breslin & Skalak (1959) — Exploratory Study of Ventilated Flows about Yawed Surface-Piercing Struts
*NASA Memo 2-23-59W.* [NTRS](https://ntrs.nasa.gov/citations/19980228299)
(added 2026-11-30 in the post-stall survey; the conclusions read, the body by a search only)
Towing-tank tests of struts of 64-76 mm chord at up to 9 m/s, a fin's size and speed. Ventilation
needs a separated flow that becomes connected to the atmosphere; above a critical side force a
cavity, once made, is kept; the upper bound for its start is the stall; fully ventilated side-force
rates are nearly the same for aspect ratios 0.5 to 2; a symmetric strut "should be as thin as
possible" for force when ventilated; less loading at the surface postpones it.
**Cited for:** ventilation as a second way for a fin to let go, and its hysteresis.

### [AvD59] Abbott & von Doenhoff (1959) — Theory of Wing Sections
*Dover, 704 pp.* [Google Books record](https://books.google.com/books/about/Theory_of_Wing_Sections.html?id=lWe8AQAAQBAJ)
Complete NACA construction: thickness ⊥ camber line, r_LE = 1.1019 (t/c)²·c, plus tabulated
section data.
**Cited for:** section-construction conventions and baseline section characteristics.

### [Dre89] Drela (1989) — XFOIL: An Analysis and Design System for Low Reynolds Number Airfoils
*Low Reynolds Number Aerodynamics, LNE 54, Springer.* [DOI 10.1007/978-3-642-84010-4_1](https://doi.org/10.1007/978-3-642-84010-4_1)
Panel method + integral boundary layer + e^N transition; built for transitional separation
bubbles — exactly the fin's Re regime.
**Cited for:** the section-polar engine and its validity envelope.

### [SK81] Sheldahl & Klimas (1981) — Aerodynamic Characteristics of Seven Symmetrical Airfoil Sections…
*Sandia SAND80-2114.* [OSTI 6548367](https://www.osti.gov/biblio/6548367)
NACA 0009–0025 tabulated C_l/C_d/C_m, Re 10⁴–10⁷, α −180°…+180°.
**Cited for:** symmetric-section polar lookup tables including post-stall.

### [Hof96] Hoffmann, Reuss Ramsay & Gregorek (1996) — Effects of Grit Roughness and Pitch Oscillations on the NACA 4415 Airfoil
*NREL/TP-442-7815 (Ohio State University).* [OSTI 266691](https://www.osti.gov/biblio/266691)
NACA 4415 in two dimensions at Re 0.75–1.5×10⁶, clean and with leading-edge grit (k/c 0.0019):
tabulated C_l, pressure and wake drag, −20°…+40°. Maximum lift at Re 0.75×10⁶: 1.38 at 15.3° clean,
1.11 at 11.2° with grit.
**Cited for:** the measured cambered section the 2-D referee is gated on beside [SK81]
(`bench/ref-osu-naca4415-re0.75M.dat`).

### [Gau57] Gault (1957) — A Correlation of Low-Speed, Airfoil-Section Stalling Characteristics with Reynolds Number and Airfoil Geometry
*NACA TN 3963.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19930084707/downloads/19930084707.pdf)
(added 2026-11-25; read in full)
About 700 stalls of some 260 section shapes from the NACA low-turbulence two-dimensional tunnels
(Re 0.7–25×10⁶, smooth surfaces, no devices), each classed by the look of its lift curve as
trailing-edge stall (well-rounded peak), leading-edge stall (no change of slope before the peak, then
an abrupt drop), thin-airfoil stall (rounded peak, usually after a discontinuity when the long bubble
forms) or a combination of the first two, and plotted against Reynolds number and ONE ordinate: the
suction side's height above the chord line at 1.25 % chord (Fig. 1, Table I). Below Re about 10⁶ the
leading-edge and combined types do not occur, and thin-airfoil stall reaches thicker and more cambered
sections as the Reynolds number falls: read off Fig. 1, at 10⁶ every section up to an ordinate of
1.7 % stalls that way and the one at 1.89 % (the NACA 0012's value) from the leading edge; at 0.7×10⁶
the sections at 1.41 %, 1.65 %, 1.89 % and 2.24 % do, with trailing-edge stalls between them from
1.8 %. Above about 2.4 % the stall is from the trailing edge at every Reynolds number shown (the NACA
230 series excepted).
The author's own limits: "appropriate only to airfoils … in flows of very low turbulence and with
aerodynamically smooth surfaces", the ordinate "has no apparent physical significance", the classing
was "admittedly arbitrary" in some cases, and the NACA 230 series does not fit.
**Cited for:** what kind of stall each blade of the knee record has, and so what a fully turbulent
simulation can be expected to share with its tunnel (`bench/knee/one-degree/README.md`, "The blades by
Gault's ordinate"): the NACA 0009 of [Zar14] (1.42 %, Re 0.6×10⁶) and the NACA 0012 of [Smi21]
(1.89 %, Re 0.4–1.2×10⁶) both sit where a laminar bubble sets the stall; the flat-inside fins (2.8–2.9 %
on the curved side) sit with the trailing-edge stalls, the cambered gen-3 section (1.77 %) on the border.

### [MG51] McCullough & Gault (1951) — Examples of Three Representative Types of Airfoil-Section Stall at Low Speed
*NACA TN 2502.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19930083422/downloads/19930083422.pdf)
(added 2026-11-30; text read in full, Figures 1, 3 and 4 read; the pressure tables and the
boundary-layer figures not used)
Five symmetric sections of 5 ft chord in the Ames 7- by 10-foot tunnels at Re 5.8×10⁶ and Mach
0.17: NACA 63₃-018, 63₁-012, 63-009, 64A006 and a double wedge of 4.23 % thickness. Lift, pressure
drag and moment from integrated pressures, profile drag from wake surveys; plotted without the
tunnel-wall correction, which Appendix A gives per section (lift × 0.916 to 0.941).
Three kinds of stall. From the trailing edge (the 18 % section: rounded top, 1.43 at 14°). From the
leading edge (12 % and 9 %: a short bubble behind the nose from about 4°, then an abrupt loss, 1.44 at
12.8° and 1.09 at 8.9°). Thin-airfoil stall (the double wedge, and the 64A006 above 4.5–5°): the flow
separates at the nose and reattaches at a point that moves aft with angle; maximum lift comes when
that point reaches the trailing edge.
The 6 % section, read off Fig. 3(a) and Fig. 4: on its line to 4.5–5° (lift 0.53 as plotted), where
the short bubble gives way to the long one and the profile drag steps from 0.006 to 0.024 within
half a degree; the lift then goes on at a lower slope to 0.89 at 9° (0.83 with the wall correction)
and falls gently to 0.8 at 11°. The double wedge is linear almost to its top, 0.86 at 9° (0.81
corrected), with "little loss of lift after the stall" and a second rise from 14°. Raising the
Reynolds number to 8.1×10⁶ moved the 6 % section's change of flow from 4.5–5° to 5–5.5°.
Limits the authors state: one Reynolds number, symmetric sections, and "every airfoil section cannot
be classified uniquely": Reynolds number, turbulence and roughness can move a section from one kind
to another.
**Cited for:** what a thin symmetric section carries behind the end of its attached range. Table v1
ends its thin symmetric sections at the same kink (t/c 0.046–0.05: 4.6–5.3°, lift 0.47–0.55, at Re
2–4×10⁵), and the knee criterion's share of that kink read thin centre fins and singles 3.5–5° before
their 3-D polars. With a section's limit counted as no less than the measured top of 0.83
(`sethydro.THIN_SECTION_LIMIT`), the criterion's mark on such a section is the kink itself
(`bench/configs/`). Not shown by this report: the same top at a fin's Reynolds number, fifteen to
thirty times lower.

### [McC87] McCroskey (1987) — A Critical Assessment of Wind Tunnel Results for the NACA 0012 Airfoil
*NASA TM 100019 / USAAVSCOM TR 87-A-5.* [NTRS 19880002254](https://ntrs.nasa.gov/citations/19880002254)
(added 2026-11-21)
Results of more than 40 wind tunnels sorted by quality; fits for lift-curve slope and for drag at zero lift
against Reynolds number, with the boundary layer tripped (0.0017 + 0.91 / (log₁₀ Re)^2.58) and untripped
(0.0044 + 0.018 Re^−0.15). At Re 7×10⁵: 0.0113 tripped, 0.0068 untripped; the tripped points lie at
Re 3–12×10⁶, so that value is an extrapolation. Maximum lift against Reynolds number from seven sources
(Fig. 13, no trip): about 1.0–1.15 at Re 7×10⁵, 1.5–1.6 at 6×10⁶.
**Cited for:** the drag a fully turbulent 2-D run should have on the NACA 0012: the tripped fit, not
[SK81]'s untripped measurement (`bench/section-gate/`).

### [SR07] Spalart & Rumsey (2007) — Effective Inflow Conditions for Turbulence Models in Aerodynamic Calculations
*AIAA Journal 45(10):2544–2553.* [DOI 10.2514/1.29373](https://doi.org/10.2514/1.29373)
(added 2026-11-21; AIAA page blocks bots, verified via the DOI record)
Free-stream turbulence values decay between the inlet and the body, by an amount set by the grid's extent;
weak source terms in the model's two equations hold chosen ambient values instead. Recommended ambient
values for the SST model.
**Cited for:** the held stream of the 2-D referee (OpenFOAM's `decayControl`).

### [RS09] Rumsey & Spalart (2009) — Turbulence Model Behavior in Low Reynolds Number Regions of Aerodynamic Flowfields
*AIAA Journal 47(4):982–993.* [DOI 10.2514/1.39947](https://doi.org/10.2514/1.39947);
conference version [NTRS 20080023453](https://ntrs.nasa.gov/api/citations/20080023453/downloads/20080023453.pdf)
(added 2026-11-21)
With a quiet stream the SST model leaves a boundary layer laminar up to a length Reynolds number of
about 4×10⁴ and is not properly turbulent before 1–3×10⁵; on a NACA 0012 at Re 10⁵ and 5° the eddy
viscosity first reaches the molecular one at 15 % of chord on the upper side and 48 % on the lower. The run shortens as the held
stream's turbulence rises (their Fig. 9: intensity 0.08 %, 0.8 %, 2.6 % at ωL/U = 5); above about 1 % the
stream starts to change the turbulent layer itself.
**Cited for:** why the 2-D referee does not use a quiet stream at the table's Reynolds numbers, and
the stream it uses (`bench/section-gate/`).

### [EPV18] Eça, Pereira & Vaz (2018) — Viscous flow simulations at high Reynolds numbers without wall functions: Is y⁺ ≃ 1 enough for the near-wall cells?
*Computers & Fluids 170:157–175.* [DOI 10.1016/j.compfluid.2018.04.035](https://doi.org/10.1016/j.compfluid.2018.04.035)
(added 2026-11-22; abstract read on the publisher's page, the paper itself not)
Steady incompressible RANS with the no-slip condition applied at the wall: how the numerical error
depends on the turbulence model and on the height of the first cell.
**Cited for:** the question the 2-D referee's wall series answers for this recipe
(`bench/section-gate/README.md`, section 4). The figure often attached to it, a first cell at
y⁺ ≈ 0.1 for ω-based models, is a citing review's reading and was not checked against the paper.

### [Sel95] Selig et al. (1995) — Summary of Low-Speed Airfoil Data, Vol. 1
*SoarTech (UIUC LSATs).* [UIUC PDF](https://m-selig.ae.illinois.edu/uiuc_lsat/Low-Speed-Airfoil-Data-V1.pdf)
Wind-tunnel polars for 34 airfoils at Re 3×10⁴–5×10⁵; large low-Re performance degradation.
**Cited for:** low-Re validation data; Re-dependence motivating speed-dependent section choice.

### [SDF89] Selig, Donovan & Fraser (1989) — Airfoils at Low Speeds
*SoarTech 8.* [UIUC PDF](https://m-selig.ae.illinois.edu/uiuc_lsat/Airfoils-at-Low-Speeds.pdf)
Princeton low-turbulence tunnel, more than 60 smooth models at Re 6×10⁴–3×10⁵, tabulated
α, c_l, c_d (chapter 13) and lift plots through the stall. Three models are members of this
project's foil families: NACA 0009, NACA 2.5411, NACA 6409.
**Cited for:** `bench/section-gate/measured/`: the section table against measured sections of
its own families at its two lower Reynolds numbers (upper ends 5–27 % high, lift curve bending
from a lift of about 0.65 on the NACA 0009).

### [Win18] Winslow et al. (2018) — Basic Understanding of Airfoil Characteristics at Low Reynolds Numbers
*J. Aircraft 55(3):1050–1061.* [DOI 10.2514/1.C034415](https://doi.org/10.2514/1.C034415)
(AIAA page blocks bots; verified via DOI record + [ResearchGate copy](https://www.researchgate.net/publication/321835620).)
Laminar separation degrades thick conventional sections at Re 10⁴–10⁵; thin/cambered plates
can win at the lowest Re.
**Cited for:** thickness/camber decisions at the slow end of the envelope.

### [Ren26] Ren et al. (2026) — Laminar separation bubble dynamics and aerodynamic optimization of low-Re airfoils
*Frontiers in Mechanical Engineering, mini-review, open access.* [DOI 10.3389/fmech.2026.1850561](https://doi.org/10.3389/fmech.2026.1850561)
Organizes low-Re section design around LSB control; surveys transition-aware CFD and
surrogate optimization as current best practice.
**Cited for:** transition-aware CFD in the optimization loop; LSB as governing physics.

---

## 5. Free surface: ventilation & cavitation (spin-out)

### [You17] Young, Harwood, Miguel Montero, Ward & Ceccio (2017) — Ventilation of Lifting Bodies: Review
*Applied Mechanics Reviews 69(1):010801.* [DOI 10.1115/1.4035360](https://doi.org/10.1115/1.4035360)
The authoritative review: flow regimes, transition mechanisms, Froude/Weber/cavitation scaling.
**Cited for:** spin-out modeled as ventilation; depth-Froude number Fr_h = U/√(gh) as the
governing similarity parameter.

### [Har16] Harwood, Young & Ceccio (2016) — Ventilated cavities on a surface-piercing hydrofoil…
*J. Fluid Mechanics 800:5–56.* [DOI 10.1017/jfm.2016.373](https://doi.org/10.1017/jfm.2016.373)
Towing-tank experiments at immersed AR = 1.0 (fin-like): ventilation requires separated
sub-atmospheric flow **and** an air path; hysteresis between wetted/ventilated states.
**Cited for:** the two-condition inception criterion behind the spin-out heuristic; closest
validation dataset for fin CFD.

### [Swa74] Swales, Wright, McGregor & Rothblum (1974) — The Mechanism of Ventilation Inception on Surface Piercing Foils
*J. Mechanical Engineering Science 16(1):18–24.* [DOI 10.1243/JMES_JOUR_1974_016_005_02](https://doi.org/10.1243/JMES_JOUR_1974_016_005_02)
Separation or cavitation is necessary but not sufficient; the free-surface "seal" must also
rupture (three rupture modes).
**Cited for:** the necessary-condition logic: attached, above-vapor-pressure sections are
ventilation-resistant.

### [BS59] Breslin & Skalak (1959) — Exploratory Study of Ventilated Flows About Yawed Surface-Piercing Struts
*NASA Memo 2-23-59W.* [NTRS 19980228299](https://ntrs.nasa.gov/citations/19980228299)
Classic strut experiments: natural ventilation develops post-stall (α ≳ 20°); surface
disturbances trigger it earlier.
**Cited for:** spin-out risk growing with AoA; stall margin as the ventilation guard.

### [AF26] Aguiar Ferreira et al. (2026) — On the ventilation of surface-piercing hydrofoils under steady-state conditions
*J. Fluid Mechanics 1028:A25, open access.* [DOI 10.1017/jfm.2026.11126](https://doi.org/10.1017/jfm.2026.11126)
Delft towing tank, AR_h 1.0/1.5, Fr_h 0.5–2.5: nose ventilation at low Fr_h, tail ventilation
(inception angle decreasing with speed) at high Fr_h; bistable region larger than previously mapped.
**Cited for:** speed-dependent ventilation margins; avoiding ogive-like base sections.

### [Das00] Daskovsky (2000) — The hydrofoil in surface proximity, theory and experiment
*Ocean Engineering 27(10):1129–1159.* [DOI 10.1016/S0029-8018(99)00032-3](https://doi.org/10.1016/S0029-8018(99)00032-3)
Lift loss vs submergence: significant below h/c ≈ 2, severe below h/c ≈ 1.
**Cited for:** free-surface lift de-rating near the fin tip/base region.

### [Bre95] Brennen (1995) — Cavitation and Bubble Dynamics, Ch. 1
*Oxford UP; open-access Caltech edition.* [CaltechBOOK 1995.001](https://media.library.caltech.edu/CaltechBOOK:1995.001/chap1.htm)
σ = (p_∞ − p_v)/(½ρU²); ideal inception at σ_i = −C_p,min.
**Cited for:** the cavitation-inception diagnostic (marginal below ~10–15 m/s at fin depths).

### [Tag26] Taghinia & Esmaeili (2026) — CFD Analysis of Cavitating Hydrofoils Near the Sea Surface…
*J. Applied Fluid Mechanics 19(2):76–91, open access.* [DOI 10.47176/jafm.19.2.3703](https://doi.org/10.47176/jafm.19.2.3703)
VOF + Schnerr–Sauer study of near-surface foils: shallow submergence lowers C_L and C_D.
**Cited for:** two-phase methodology for eventual free-surface CFD; near-surface de-rating.

---

## 6. Turning dynamics & sizing methodology

### [LE14] Larsson & Eliasson (2014) — Principles of Yacht Design, 4th ed.
*McGraw-Hill/Adlard Coles, ISBN 9780071823739.* [Google Books record](https://books.google.com/books/about/Principles_of_Yacht_Design.html?id=kQhPAgAAQBAJ)
Ch. 6 (Keel and Rudder Design): sizing lifting appendages from required side force,
A = F/(½ρv²C_L) with AR/sweep-corrected lift slope.
**Cited for:** the sizing-module methodology — this is standard naval-architecture practice.

### [SH-turn] SurfHydrodynamics.com — Physics of the turn in surfing *(grey literature)*
[surfhydrodynamics.com/en/viragesurf.html](https://www.surfhydrodynamics.com/en/viragesurf.html), accessed 2026-07-24.
Coordinated-turn model: F = Mv²/R, L_h = Mg·tanφ, R = v²/(g·tanφ).
**Cited for:** explicit statement of the turning closure. Non-peer-reviewed — always pair with
[ShormISEA20] and [Falk19] for the peer-reviewed force-balance picture.

---

## 7. Curve & surface math (CAGD)

### [PT97] Piegl & Tiller (1997) — The NURBS Book, 2nd ed.
*Springer, ISBN 3-540-61545-8.* [DOI 10.1007/978-3-642-59223-2](https://doi.org/10.1007/978-3-642-59223-2)
Bernstein/Bézier, B-splines, de Casteljau/de Boor, and the Ch. 10 skinning (lofting) algorithm
that OCCT implements.
**Cited for:** the outline curve math and the loft's underlying NURBS representation.

### [Far02] Farin (2002) — Curves and Surfaces for CAGD, 5th ed.
*Morgan Kaufmann, ISBN 978-1-55860-737-8.* [ScienceDirect book record](https://www.sciencedirect.com/book/9781558607378/curves-and-surfaces-for-cagd)
Endpoint interpolation/tangency, convex-hull and variation-diminishing properties.
**Cited for:** why Bézier control points are well-behaved user-facing design parameters.

### [Jai17] Jaiswal (2017) — Shape Parameterization of Airfoil Shapes Using Bezier Curves
*I-DAD 2016, LNME, Springer, pp. 79–85.* [DOI 10.1007/978-981-10-1771-1_13](https://doi.org/10.1007/978-981-10-1771-1_13)
Degree-6 Bézier reproduces airfoils accurately; degree 4 insufficient, degree 8 no gain.
**Cited for:** the choice of low-order (≈6) Bézier curves for sections/outlines.

### [Kul08] Kulfan (2008) — Universal Parametric Geometry Representation Method
*J. Aircraft 45(1):142–158.* [DOI 10.2514/1.29958](https://doi.org/10.2514/1.29958)
CST: class function × Bernstein shape function; <10 coefficients per surface to wind-tunnel
tolerance.
**Cited for:** Bernstein-basis parameters as the aerodynamic-community-standard design variables.

### [PT02] Piegl & Tiller (2002) — Surface skinning revisited
*The Visual Computer 18:273–283.* [DOI 10.1007/s003710100156](https://doi.org/10.1007/s003710100156)
Failure modes of B-spline skinning with incompatible section knot vectors.
**Cited for:** building all spanwise sections with identical degree/knot structure before lofting.

---

## 8. Structures & 3D printing

### [GT97] Gere & Timoshenko (1997) — Mechanics of Materials, 4th ed.
*PWS, ISBN 0534934293.* [Internet Archive](https://archive.org/details/mechanicsofmater00gere)
Euler–Bernoulli bending: σ = My/I, tapered cantilever deflection by integrating M/(EI).
**Cited for:** the structural model of the fin as a tapered cantilever.

### [Roa01] Young & Budynas (2001) — Roark's Formulas for Stress and Strain, 7th ed.
*McGraw-Hill, ISBN 9780071501811.* [Google Books record](https://books.google.com/books/about/Roark_s_Formulas_for_Stress_and_Strain.html?id=pummClLoFXEC)
Tabulated cantilever and tapered-beam formulas; also the standard
stress-concentration-factor (K_t) charts for filleted shoulders and steps
(the Peterson family).
**Cited for:** closed-form cross-checks of the numerical structural model, and
the tab-neck fillet stress-concentration factor `KT_TAB = 2.5` in the tier-0
tab-mounting gate (fingen.sizing) — a representative mid filleted-shoulder value.

### [BAH96] Bisplinghoff, Ashley & Halfman (1955/1996) — Aeroelasticity
*Addison-Wesley 1955; corrected Dover republication 1996, 880 pp., ISBN 978-0-486-69189-3.*
[AbeBooks ISBN record](https://www.abebooks.com/9780486691893/Aeroelasticity-Dover-Books-Aeronautical-Engineering-0486691896/plp)
The classical aeroelasticity text: static aeroelastic phenomena (torsional divergence of a
uniform cantilever wing, q_D = (π/2s)²·GJ/(c²e′a), and its strip-theory generalizations),
swept-wing bending–incidence coupling (washout ∝ −θ·sinΛ), thin-section torsion, and the 2D
incompressible apparent (added) mass πρb² of a plate of semichord b.
**Cited for:** the tier-0 flex module — the strip divergence estimate, the rake bend-twist
coupling, the solid-thin-section torsion constant, and the flat-plate added mass in the
wet-frequency Rayleigh quotient.

### [Zar14] Zarruk, Brandner, Pearce & Phillips (2014) — Steady fluid-structure interaction of flexible hydrofoils
*J. Fluids and Structures 51:326–343.* [DOI 10.1016/j.jfluidstructs.2014.09.009](https://doi.org/10.1016/j.jfluidstructs.2014.09.009)
Tapered NACA0009 cantilever hydrofoils (metal + CFRP): tip deflection/twist vs load; layup
orientation causes bend-twist coupling.
**Cited for:** validating the cantilever model for foil-sectioned fins; anisotropic stiffness
as a directional knockdown. Its force polars (tabulated in half-degree steps, sudden stall at
10.5–11° at Re 0.4–0.6·10⁶; `bench/zarruk/measured/`) are the second measured break of a 3-D blade
the project has: the lattice and the strip criterion are read against them in `bench/zarruk/`, and
the simulation recipe in `bench/zarruk/knee/` (2026-11-25: as meshed it stalls one to two and a half degrees early).

### [Ahn02] Ahn, Montero, Odell, Roundy & Wright (2002) — Anisotropic material properties of FDM ABS
*Rapid Prototyping Journal 8(4):248–257.* [DOI 10.1108/13552540210441166](https://doi.org/10.1108/13552540210441166)
Foundational FDM anisotropy study: strength strongly dependent on raster/layer orientation.
**Cited for:** print-orientation constraints (layer planes aligned with spanwise bending stress).

### [Fis23] Fisher, Almeida, Falzon & Kazanci (2023) — Tension and Compression Properties of 3D-Printed Composites
*Polymers 15(7):1708, open access.* [DOI 10.3390/polym15071708](https://doi.org/10.3390/polym15071708) · [PMC copy](https://pmc.ncbi.nlm.nih.gov/articles/PMC10096896/)
Short-CF nylon: roughly factor-2 modulus difference across print orientations.
**Cited for:** orientation-appropriate modulus (not datasheet-longitudinal) in E·I calculations.

### [FibPET26] Polymaker — Fiberon PET-CF17 Technical Data Sheet V1.0
[TDS PDF](https://3d.nice-cdn.com/upload/file/TDS_FIBERON-PET-CF17_V1.0_EN.pdf), accessed 2026-07-26
(text-extracted from the official PDF). The user's actual print filament (17 wt% carbon-fiber
PET). Full ISO-method table, all values for specimens **annealed 120 °C / 10 h** (stated on the
TDS): ISO 178 bending modulus XY 4744.4 ± 136.3 MPa / Z 2768.2 ± 422.6 MPa; bending strength XY
109.3 ± 2.0 / Z 43.4 ± 8.8 MPa; ISO 527 tensile (Young's) modulus XY 5481.0 ± 223.7 / Z 3558.8 ±
260.4 MPa; tensile strength XY 65.9 ± 1.0 / Z 27.9 ± 1.3 MPa; ISO 1183 density 1.34 g/cm³ at
23 °C; Tg 79.3 °C; HDT 105 °C @1.8 MPa / 147.5 °C @0.45 MPa; equilibrium water absorption ≈0.53%
at 70% RH (low uptake → near-indifferent to humid/seawater service).
**Cited for:** the PRIMARY `pet-cf` material card in `fingen.materials` (e_mpa = XY bending
modulus 4744 MPa) and the derived sizing allowable in `fingen.sizing`
(`_MATERIAL_ALLOW_MPA["pet-cf"]` = 109.3 · 0.5 / 2 = 27.325 MPa). Datasheet numbers are the
annealed ceiling; the load-cell rig measures the real as-printed/annealed state.

### [PETCF] Bambu Lab (2023) — Technical Data Sheet V3.0 — PET-CF
[TDS PDF](https://wiki.bambulab.com/filament-acc/petcf-ppacf/07689de83afd4cc480f136c7697e6de3.pdf)
(official server requires a browser user agent; re-pulled and text-extracted 2026-07-26).
ISO 178 bending modulus XY 5320 ± 270 MPa / Z 2210 ± 180 MPa; bending strength XY 131 ± 6 /
Z 49 ± 5 MPa; ISO 527 tensile modulus XY 4730 ± 260 / Z 2160 ± 170 MPa; tensile strength XY
74 ± 6 / Z 35 ± 5 MPa; density 1.29 g/cm³. Specimens annealed/dried 80 °C / 12 h.
**Cited for:** the secondary `bambu-pet-cf` comparison card in `fingen.materials` and the ~2.4×
XY/Z anisotropy; no longer the `pet-cf` default (superseded by [FibPET26], the user's filament).

### [PAHTCF] Bambu Lab (2023) — Technical Data Sheet V3.0 — PAHT-CF
[TDS PDF](https://wiki.bambulab.com/filament-acc/asacf-pahtcf/65f1b18a6d6142d794a1a6a00f1496ef.pdf)
(official server requires a browser user agent; re-pulled and text-extracted 2026-07-26).
ISO 178 bending modulus XY 4230 ± 210 MPa / Z 1820 ± 170 MPa; bending strength XY 125 ± 7 /
Z 61 ± 5 MPa; ISO 527 tensile modulus XY 3860 ± 230 / Z 2180 ± 130 MPa; tensile strength XY
92 ± 7 / Z 47 ± 5 MPa; Charpy XY 57.5 kJ/m² (unnotched); density 1.06 g/cm³ (PA12+CF); retains
properties when wet.
**Cited for:** the `bambu-paht-cf` comparison card in `fingen.materials` AND the structural
analog behind the approximated Elegoo `paht-cf` card (same PA12+CF class) — its X-Y/Z modulus
and strength ratios fill Elegoo's Z-direction gaps. Also anchors the retained paht-cf sizing
allowable (125 · 0.5 / 2 = 31.25 MPa).

### [ELPAHT26] Elegoo — PAHT-CF (PA12 Carbon Fiber) filament, published specifications
[Product page](https://us.elegoo.com/products/paht-cf-filament-1-75mm-colored-1kg) and the
[filamentdb aggregation](https://www.filamentdb.app/filament/elegoo/paht-cf-carbon-fiber),
accessed 2026-07-26. The user's actual PAHT-CF filament; no thorough TDS is published. Only a
few X-Y, dry values are given: flexural modulus 5089 MPa, flexural strength 138 MPa, tensile
strength 87 MPa, elongation at break 14.2%, unnotched Charpy 70.4 kJ/m²; base polymer PA12-CF.
No Z-direction data, no density, no test standard stated.
**Cited for:** the PRIMARY `paht-cf` material card in `fingen.materials`, built as an
`"approximated"` card — Elegoo's own X-Y numbers plus Bambu-analog [PAHTCF] fill and a PA12
wet-conditioning derate [3DXPA]; see that card's `derivation` field for the exact split and
uncertainty. Test G (docs/BENCH-PROTOCOL.md) is decision-grade for this card.

### [SirPPA26] Siraya Tech — Fibreheart PPA-CF Technical Data Sheet
[Product TDS page](https://sirayatech.myshopify.com/pages/siraya-tech-fibreheart-paht-cf-ppa-based-tds),
accessed 2026-08-07. PPA-based filament with 15% carbon fibre, sold under the "PAHT-CF" trade
name but NOT the PA12-CF that name denotes elsewhere. Values are given in two columns,
unannealed and annealed; the sheet publishes no anneal schedule (neither temperature nor time).
Unannealed / annealed: bending strength 145 / 145 MPa (ISO 178), bending modulus 6800 / 7350 MPa
(ISO 178), Charpy impact 11 / 6.3 kJ/m² (ISO 179), HDT 82.5 / 119 °C at 1.80 MPa (Method A) and
84.5 / 192 °C at 0.45 MPa (Method B). State-independent: tensile stress at break 95 MPa
(ISO 527), Young's modulus 7800 MPa (ASTM D638), elongation at break 2% (ASTM D638), density
1.2 g/cm³ (ISO 1183), water absorption 1.37% (ISO 62), Tg 80 °C and Tm 232 °C (ASTM D3418),
Vicat 230 °C (ISO 306). Process: nozzle 280-320 °C, bed 70-90 °C, 30-120 mm/s, dry 100 °C/4-6 h.
**No Z-direction, interlayer or layer-adhesion property is reported at all.**
**Cited for:** the `siraya-ppa-cf` material card in `fingen.materials`, an `"approximated"`
card built on the UNANNEALED column (the annealed one is not reproducible without a schedule,
and trades 43% of the impact toughness for 8% modulus and no strength). Both through-layer
fields are derived — modulus by the [PAHTCF] Z/XY analogy, strength by the measured process
ratio [ELPAHT-COUPON] — and the wet conditioning is estimated at 0.80; see the card's
`derivation` field. Note the thermal numbers (Tm 232 °C, Tg 80 °C) are NOT those of a
classic polyphthalamide (Tm ~310-325 °C, Tg 90-125 °C), which is why the card reads its
moisture behaviour as PA-like rather than trusting the "PPA" label. Tests E and G
(docs/BENCH-PROTOCOL.md) are decision-grade for this card. This is the PLAIN 15% grade, kept
for comparison; the filament actually in use is the Core below, which holds the `ppa-cf` slot.

### [SirPPACore26] Siraya Tech — Fibreheart PPA-CF **Core** Technical Data Sheet
[Product TDS page](https://sirayatech.myshopify.com/pages/siraya-tech-fibreheart-ppa-cf-core-tds),
accessed 2026-08-17. A DIFFERENT material from the 15% grade in [SirPPA26] above, not a revision
of it: 25% carbon fibre and a **core-shell** filament — fibre-loaded core inside a pure-resin
skin, which the vendor presents as a layer-bonding measure. Also sold under the "PAHT-CF" family
name despite being PPA-based. Values are given in two columns, unannealed and annealed; as with
the 15% sheet, **no anneal schedule is published** (neither temperature nor time).
Unannealed / annealed: tensile stress at break 112 / 121 MPa (ASTM D638), Young's modulus
9300 / 10220 MPa (ASTM D638), elongation at break 2.25 / 1.6% (ASTM D638), Charpy impact
13.1 / 7.3 kJ/m² (ISO 179), bending strength 178 / 185 MPa (ISO 178), bending modulus
8700 / 9510 MPa (ISO 178), HDT 84 / 126 °C at 1.80 MPa (Method A) and 97 / 199 °C at 0.45 MPa
(Method B). State-independent: density 1.23 g/cm³ (ISO 1183), water absorption 1.09% (ISO 62),
Tg 80 °C and Tm 239 °C (ASTM D3418), Vicat 238 °C (ISO 306). Process: nozzle 280-320 °C,
bed 80 °C, 25% carbon fibre.
**No Z-direction, interlayer or layer-adhesion property is reported at all** — the core-shell
bonding claim is qualitative, unquantified by any number on the sheet.
**Cited for:** the PRIMARY `ppa-cf` / `siraya-ppa-cf-core` material card in `fingen.materials`,
an `"approximated"` card built on the UNANNEALED column (annealing buys +9.5% bending modulus
and +4% strength for 44% of the Charpy toughness, the wrong trade for a fin that meets reef and
sand). Both through-layer fields are derived exactly as on the 15% card — modulus by the
[PAHTCF] Z/XY analogy, strength by the measured process ratio [ELPAHT-COUPON] — with the Z
strength left deliberately pessimistic despite the core-shell construction arguing the other
way, since raising an allowable on an unquantified vendor claim is the unsafe direction. Wet
conditioning is estimated at 0.82, slightly above the 15% grade's 0.80: composite uptake is
lower (1.09% vs 1.37%) but mostly through fibre dilution, so matrix-normalised the two are close
(1.45% vs 1.61%) and the gain is really that more of the stiffness rides on water-indifferent
fibre. Tests E and G (docs/BENCH-PROTOCOL.md) are decision-grade for this card.

### [3DXPA] 3DXTech — PA6-CF vs. PA12-CF Carbon Fiber Nylon comparison *(grey literature)*
[3dxtech.com/blogs/featured/pa6-cf-vs-pa12-cf-carbon-fiber-nylon-comparison](https://www.3dxtech.com/blogs/featured/pa6-cf-vs-pa12-cf-carbon-fiber-nylon-comparison),
accessed 2026-07-26. Compares moisture behaviour: PA6 absorbs 3-9% water and its stiffness drops
in humid environments (a companion figure gives PA6-CF flexural modulus ~7453 MPa dry vs
~5666 MPa conditioned, ≈24% loss), whereas PA12-CF absorbs <1% and "maintains its stiffness
regardless of ambient humidity."
**Cited for:** the PA12-CF conditioned/wet modulus retention (~0.85, band ~10-20%) applied to
the Elegoo `paht-cf` card and its sizing allowable — the honest, material-appropriate knockdown
(NOT the PA6/66 30-50% figure). Non-peer-reviewed vendor material; the load-cell rig's Test G
supersedes it.

### [PLA] Bambu Lab — Technical Data Sheet V3.0 — PLA Basic
[TDS PDF](https://store.bblcdn.com/s1/default/58b85d0f3db94878854a28fdb8a0006e/Bambu_PLA_Basic_Technical_Data_Sheet.pdf),
accessed 2026-07-26 (text-extracted from the official PDF). ISO 178 bending modulus XY 2750 ± 160
MPa / Z 2370 ± 150 MPa; bending strength XY 76 ± 5 / Z 59 ± 6 MPa; ISO 527 tensile modulus XY
2580 ± 220 / Z 2060 ± 170 MPa; tensile strength XY 35 ± 4 / Z 31 ± 3 MPa; density 1.24 g/cm³.
**Cited for:** the generic `pla` low-stiffness reference card in `fingen.materials` — NOT a
seawater candidate, kept only for card wiring and filament comparison.

### [Gat17] Gately et al. (2017) — Additive Manufacturing, Modeling and Performance Evaluation of 3D Printed Fins
*MRS Advances 2(16):913–920.* [DOI 10.1557/adv.2017.107](https://doi.org/10.1557/adv.2017.107)
Printed ABS/CF/GF/PEI fins: mechanically comparable to commercial fins; similar on-water
performance.
**Cited for:** the project premise (printed ≈ commercial) and CFD+print coupling precedent.

### [Nov21] Novak (2021) — A Parametric Method to Customize Surfboard and SUP Fins for Additive Manufacturing
*Computer-Aided Design & Applications 18(2):297–308, open access.* [PDF](https://cad-journal.net/files/vol_18/CAD_18(2)_2021_297-308.pdf) · DOI 10.14733/cadaps.2021.297-308
Grasshopper parametric fin system with ~10 user-facing parameters; two fins printed and
water-trialled.
**Cited for:** direct precedent for the parametric-interface design; FFF viability.

### [NN21] Novak & Novak (2021) — Is additive manufacturing improving performance in Sports? A systematic review
*Proc. IMechE Part P 235(3):163–175.* [DOI 10.1177/1754337120971521](https://doi.org/10.1177/1754337120971521) · [UTS OPUS copy](https://opus.lib.uts.edu.au/bitstream/10453/144564/2/AMSportsSystematicReview-Final.pdf)
26 studies: AM products improved (38%) or matched (31%) conventional equipment.
**Cited for:** background on AM sporting-goods evidence, surfing included.

### [Krz22] Krzyzanowski & in het Panhuis (2022) — A 3D-printed instrumented surfboard fin for measuring fin flex
*MRS Advances 7:175–179.* [DOI 10.1557/s43580-021-00191-1](https://doi.org/10.1557/s43580-021-00191-1)
Strain-gauge-instrumented printed fins; linear response to 7.7% fin flex.
**Cited for:** fin-flex percentage as the deflection metric; bench load method.

### [Krz24] Krzyzanowski & in het Panhuis (2024) — Measuring the flex in surfboard fins during surfing
*MRS Advances 9:499–504.* [DOI 10.1557/s43580-024-00795-3](https://doi.org/10.1557/s43580-024-00795-3)
First in-ocean fin-flex measurements: up to ~10% flex at ~6 m/s, 8–9% in turns vs 2–3%
paddling; associated lab stiffness 3.6 N/mm, ~310 N per fin in turns.
**Cited for:** in-service deflection targets and the stiffness envelope for printed fins.

---

## 9. Industry references (grey literature)

### [FCS26] FCS Fin Data — official specification tables
[surffcs.com/pages/fcs-fin-data](https://www.surffcs.com/pages/fcs-fin-data), accessed 2026-07-24.
Base, depth, area, sweep and foil type for the full FCS range. Example — Reactor Medium side
fin: base 110 mm, depth 115 mm, area 9824 mm², sweep 32.0°, flat foil.
**Cited for:** the industry parameter set and validation targets for generated geometry.

### [Fut26] Futures Fins — R3 Legacy Series specifications
[futuresfins.com/products/r3-legacy-series](https://futuresfins.com/products/r3-legacy-series), accessed 2026-07-24.
Per-fin area/height/base/foil specs; flat side foils + 50/50 center convention; Ride Number
system (speed-generating ↔ speed-control).
**Cited for:** thruster template conventions; rake/style family framing.

### [Gre26] Greenlight Surf Co. — Surfboard Fin Position and Design guide
[greenlightsurfsupply.com](https://greenlightsurfsupply.com/pages/surfboard-fin-design-greenlight-surfboard-design-guide), accessed 2026-07-24.
Production installation conventions: thruster fronts 1/4" toe, 7–9° cant (≈5° big-wave);
quad rears 1/8–3/16" toe, 3–5° cant; keels 0°.
**Cited for:** default toe/cant placement values and their drive/pivot trade-offs.

### [ST26] SurferToday — How to do a frontside snap in surfing
[surfertoday.com/surfing/how-to-do-a-frontside-snap-in-surfing](https://www.surfertoday.com/surfing/how-to-do-a-frontside-snap-in-surfing), accessed 2026-11-19.
Technique description of the snap: come off the bottom turn, "keep your speed up and get
perpendicular to the wave face", at the lip "extend your back leg and bend your front leg",
"stay low while the board pivots and completes the arc", then weight to the front foot for the
landing. "The thruster's back fin will tighten your turn to keep the board working like a clock
hand"; quads are "harder to release the fins when attacking the lip". Read together with
footage reviewed with a pro (2026-11-19): the tail is fully engaged at low bank on the way up,
the snap is an impulsive yaw about the tail, the fins release at very high sideslip and re-grip.
**Cited for:** the manoeuvre model behind the centre-fin load cases (docs/GEN3-PLAN.md §2.1,
2.2′): centre = pivot pin (tail lateral stiffness), release/re-grip as the snap's fin physics.

---

## 10. Manoeuvres, judging and ride telemetry (gen-3 research, 2026-11-19)

Read for [MANOEUVRES.md](MANOEUVRES.md). Web pages were read as data; where a page blocked
automated access the entry says what was actually seen.

### [WSL26] World Surf League — Rule Book 2026, §13.05 judging criteria; Surf 101 judging page
[worldsurfleague.com/pages/rules-and-regulations](https://www.worldsurfleague.com/pages/rules-and-regulations);
[Surf 101: Judging Criteria](https://www.worldsurfleague.com/the-ultimate-surfer/surf-101/485502), accessed 2026-11-19.
Five criteria: commitment and degree of difficulty; innovative and progressive manoeuvres;
combination of major manoeuvres; variety of manoeuvres; speed, power and flow. Five judges,
high and low dropped, 0–10 per wave, two waves count.
**Cited for:** the sport's own grading vocabulary mapped onto fin quantities.

### [JM26] Judgemate — "How surfing is scored" (explainer)
[judgemate.com/en/guides/how-surfing-is-scored](https://www.judgemate.com/en/guides/how-surfing-is-scored), accessed 2026-11-19.
Per-criterion explanations and score bands (2.0–4.9 fair … 8.0–10 excellent); "weighted toward
commitment and difficulty"; a 10 needs all five "in the critical section of the wave".
Third-party, not WSL; used only for the plain-language reading of the criteria.

### [For17] Forsyth, de la Harpe, Riddiford-Harland, Whitting & Steele (2017) — Analysis of scoring of maneuvers performed in elite men's professional surfing competitions
*Int J Sports Physiol Perform 12(9):1243–1248.* [DOI 10.1123/ijspp.2016-0561](https://doi.org/10.1123/ijspp.2016-0561)
(metadata via Europe PMC, PMID 28253028). Video of all 11 events of the 2015 WSL men's tour;
manoeuvres classed as turns, tube rides, aerials. Aerials scored significantly higher than tubes
and turns; aerial completion 45.4 % (55.4 % in finals).
**Cited for:** which manoeuvres the sport values; landing/re-grip as the limiting skill.

### [Whi24] Whitting, Brinsmead, Forsyth, Hollier & Crowley-McHattan (2024) — A qualitative analysis to determine the critical features of a frontside bottom turn in professional surfing
*Scand J Med Sci Sports 34(11):e14755.* [DOI 10.1111/sms.14755](https://doi.org/10.1111/sms.14755)
(abstract via Europe PMC; full text paywalled). 199 frontside bottom turns from the 2017 J-Bay
finals, split into those leading to a cutback (106) and to a top turn (93); a 47-item checklist
of critical features; exit-phase features predict which follows.
**Cited for:** the bottom turn as the set-up for two different load cases (carve vs snap).

### [Pat17] US Patent 9,697,743 B2 — Monitoring surfing (2017)
[patents.google.com/patent/US9697743B2](https://patents.google.com/patent/US9697743B2/en), accessed 2026-11-19.
One worked example ride with IMU/GPS: pump to 9.13 m/s then a snap turn at "over 200
degrees/second" and "1.77 g"; a cutback at "over 300 degrees/second"; ride 17.8 s, 116 m.
No detection thresholds disclosed. Single example, not a dataset.
**Cited for:** the only published in-ride yaw rate and g for a snap and a cutback.

### [Far12] Farley, Harris & Kilding (2012) — Physiological demands of competitive surfing
*J Strength Cond Res 26(7):1887–1896.* [DOI 10.1519/JSC.0b013e3182392c4b](https://doi.org/10.1519/JSC.0b013e3182392c4b)
(numbers via search abstracts and the ScienceDaily release). 12 nationally ranked surfers, GPS +
HR in two competitions: mean of per-surfer maximum speed 33.4 ± 6.5 km/h, highest 45 km/h;
paddling 54 % of time. Later GNSS summaries quote 16.7 km/h average per wave and 25.2 km/h
typical peak; Secomb et al. report 35.3 ± 4.9 km/h mean maximum in training.
**Cited for:** the rider speed band (per-wave average ≈ 4.6 m/s, typical peak ≈ 7, competitive
mean maximum ≈ 9–10, fastest ≈ 12.5 m/s).

### [HS26] Honest Surf — Surf tricks & manoeuvres, the ultimate guide
[honestsurf.com/surf-tricks-manoeuvres](https://honestsurf.com/surf-tricks-manoeuvres/), accessed 2026-11-19.
25 manoeuvres with technique notes; explicit on fins for snap ("fins exit the back of the wave",
"high and dry"), tail slide ("enough power to lose your fins", slide ends "when the fins
re-engage"), reverse ("finish by re-engaging the fins").
**Cited for:** the catalogue and the release/re-grip language.

### [Surfd21] Surfd — Surf moves explained: bottom turn to aerials
[surfd.com/guides/a-guide-to-the-most-important-surf-moves-and-tricks](https://surfd.com/guides/a-guide-to-the-most-important-surf-moves-and-tricks), accessed 2026-11-19.
Levels 1–3; carve = "bury that rail", pivot "using the rails and fins"; cutback "buries the
outside rail and engages the fins"; snap approach "30 to 50 degrees", "push the board away on
your back leg"; floater "flat, not on rail"; alley-oop "kick the tail out".
**Cited for:** technique essentials per manoeuvre.

### [BFT] Barefoot Surf Travel — How to turn on a surfboard: trimming vs carving
[tutorials.barefootsurftravel.com](https://tutorials.barefootsurftravel.com/articles/turn-surfboard-trimming-vs-carving/), accessed 2026-11-19 (search excerpt).
Trim turns use the rails with weight forward; a carve lifts the nose, "creating a pivot point
at the tail where the fins are".
**Cited for:** the rail-turn definition.

### [BC] Boardcave — Surf 101: How to tail slide
[boardcave.com/surf-school/how-to-tail-slide](https://www.boardcave.com/surf-school/how-to-tail-slide), accessed 2026-11-19 (search excerpt).
Tail slide as an extension of a top turn until "the fins free themselves", slide "up to 180
degrees", recovery by pressing the back foot to re-engage the fins.
**Cited for:** release held on purpose, re-grip under the back foot.

### [Sla11] Surfer Magazine (2011) — Kelly Slater tip on carves vs slides
[surfer.com/wp-content/uploads/2011/01/kelly3.html](https://www.surfer.com/wp-content/uploads/2011/01/kelly3.html) — page blocks
automated access; quoted from the search-engine excerpt only: "any successful carving turn is
done in the fins and on the rail. Slides … are done with the rotation pivoting around the front
of the board, ahead of the fins … when you release your fins, you lose speed."
**Cited for:** the two-family split of turns. Verify against the page before quoting further.

### [SPL58] Savitsky, Prowse & Lueders (1958) — High-Speed Hydrodynamic Characteristics of a Flat Plate and 20° Dead-Rise Surface in Unsymmetrical Planing Conditions
*NACA TN 4187.* [NTRS PDF](https://ntrs.nasa.gov/api/citations/19930085133/downloads/19930085133.pdf)
(added 2026-12-02; text read in full, Figures 10(d) and 11(d) read; the data tables, the dead-rise
figures and the moment figures not used)
Brass prismatic planing models of 2 in beam (a flat plate with knife-sharp chines, flat plates with
chine edges 0.091 and 0.182 beam thick, a 20° dead-rise wedge) towed at fixed trim, roll and yaw, free
in heave, at speed coefficients of 7 to 18: trim 6° to 30°, roll ±15°, yaw 0° to 20°, mean wetted
length up to 7.7 beams. Six components of force and moment in wind and body axes, wetted areas from
underwater photographs. No scale effect against the NACA 4 in models; no gravity effect above a speed
coefficient of 10. The authors call their discussion of roll and yaw "qualitative rather than
quantitative".
What it found for the flat plate. The force stays normal to the bottom: "the side-force coefficient
in the body axis is nearly zero for all test combinations of planing parameters", and the side force
across the track is the lift times (tan φ cos ψ / cos τ − tan τ sin ψ), their equation (1), "with
resulting good agreement". The drag at a given lift and trim changes little with roll and yaw; with
the plate rolled and yawed toward the rolled-down side the pressure part rises (the effective trim
rises) and the friction part falls (the wetted area shrinks), "a slight increase" in sum. Read off
Figs. 10(d) and 11(d) at 15° of roll and a lift coefficient of 0.5, yaw 0° → 10°: drag coefficient
0.130 → 0.134 at 12° of trim, 0.160 → 0.178 at 18°, 0.213 → 0.233 at 24°, 0.268 → 0.284 at 30°
(the normal force turned by the yaw gives +0.023); with the roll the other way 0.160 → 0.136,
0.213 → 0.190, 0.268 → 0.246 (−0.023). At 6° of trim, where friction is the larger part, the drag
per lift FALLS with that yaw, 0.22 → 0.19 (reading error 0.005 on the coefficients).
A chine edge of finite thickness, rolled down: the cross flow clings to it at small yaw and large
roll, with suction on the edge and "a large increase in side force", abruptly, and separates again
as the yaw is increased; on the edge facing the stream the pressure is positive, a normal-force
coefficient of 1.0 to 1.3 on the wetted edge at 10° to 20° of yaw. The boundaries do not depend on
the edge's thickness or on speed, and shrink with trim.
Its limits for a surfboard: roll to 15° where the design turn banks 48°, trim from 6° where a board
runs at less, a prismatic plate without rocker, outline or rail shape, and no fins.
**Cited for:** what a board pays when its fins need more slip to make their force
(`bench/configs/README.md`): not a rail's in-plane force, which a planing bottom does not make, but
the banked planing force turning with the heading, about the weight × tan(bank) × sin(yaw), against
the friction it saves by planing on less area. Which wins depends on where the board runs against
its best planing incidence, so the cost of slip has no sign until there is a planing model of the
board.

### [KB51] Kolbe & Boltz (1951) — The Forces and Pressure Distribution at Subsonic Speeds on a Plane Wing Having 45° of Sweepback, an Aspect Ratio of 3, and a Taper Ratio of 0.5
*NACA Research Memorandum A51G31.*
[NTRS 19930086688](https://ntrs.nasa.gov/citations/19930086688)
(text read in full on 2026-12-02 from a poor scan; Figure 5(c) read off; the pressure tables and
the other figures not used)
A semispan wing on the floor of the Ames 12-foot pressure tunnel: leading edge swept 48.5°,
aspect ratio 3, taper ratio 0.5, no twist, NACA 64A010 sections square to the quarter-chord line;
lift, drag and moment by the balance and pressures at seven stations, at Reynolds numbers of 4 to
18 × 10⁶ at a Mach number of 0.25 and up to a Mach number of 0.96 at 4 × 10⁶.
The authors' findings at low speed: no leading-edge separation below a lift coefficient of 0.3
at any Reynolds number; above it, separation and reattachment near the leading edge of the outer
sections, "accompanied by an increase in the lift-curve slope, a rearward movement of the
aerodynamic center, and an increase in the rate of drag rise"; at 4 × 10⁶ the slope increases
beyond 0.4 and decreases beyond 0.73, when the outer sections no longer reattach; a higher
Reynolds number delays all of it. (The rest is compressibility and a study of floor seals.)
Read off Figure 5(c) at 4 × 10⁶ (`bench/configs/swept-fin/kb51-drag-polar.csv`): against a
constant plus CL²/(π × 3 × 0.95) the drag is on the line to a lift of 0.31, and of the way from
there to the resultant square to the chord it has gone 6 % at 0.42, 13 % at 0.52, 31 % at 0.64,
50 % at 0.75 and 59 % at 0.85 (my arithmetic, with the lift-curve slope taken as 0.049 per degree).
Corrected on 2026-12-03: Figure 5(c) is at a Mach number of 0.25, and the report's own text has
the lift-curve slope rising from a lift of 0.4 at 0.25 and from 0.6 at 0.08. Figure 14(c) read
off for 0.08 (`bench/configs/swept-fin/kb51-drag-polar-m008.csv`): the wing keeps all but 4-5 %
of its suction to a lift of 0.62, 7 % is gone at 0.72 and 13 % at 0.75, where it breaks. The
early, gradual loss of Figure 5(c) is compressibility at the nose and does not belong in a
water model; at 8 million it is half as large.
**Cited for:** a measured swept wing's drag at low Mach number, the check of the sweep term
that was NOT fitted to it (`lattice.sweep_suction_lost`, `bench/configs/swept-fin`): the term
is within 0.012 of its drag coefficient, on the high side. Its Reynolds number is eight times
a fin's, and a higher one delays the loss.

### [LG46] Letko & Goodman (1946) — Preliminary Wind-Tunnel Investigation at Low Speed of Stability and Control Characteristics of Swept-Back Wings
*NACA Technical Note 1046.*
[NTRS 19930081666](https://ntrs.nasa.gov/citations/19930081666)
(text read in full on 2026-12-03 from an OCR of the scan; Figures 3, 10, 20 and 27, parts (a)
and (b), read off; the control-surface and yaw figures not used)
Plain untapered wings cut from one pair of panels to 60°, 45°, 30° and 0° of sweepback (aspect
ratios 2.52, 3.56 and 4.13, 4.36, 5.03 and 4.13), NACA 23012 section square to the leading edge
(10 in), tips of revolution, in the Langley stability tunnel at a Mach number of 0.165 and
Reynolds numbers of 1.0 to 2.0 million on the streamwise chord; six components against angle of
attack at 0° and ±5° of yaw. No tares were taken, so the drag carries a constant that differs
from wing to wing.
The authors' findings used here: the maximum lift is about the same at every sweep while its
angle grows as 1/cos; the 60° wing's lift-curve slope increases from a lift of about 0.4 and the
45° wing's from about 0.75, with a nose-down change of moment ("an increase in load at the
tips"), the lift at which this happens a straight line in the sweep (their Figure 43); the 30°
and 0° wings show none of it before the stall.
Read off (`bench/configs/swept-fin/lg46-wings.csv`, `suction_measured.py`): of the way from the
drag with all its suction to the resultant square to the chord the 60° wing has gone 3 % at a
lift of 0.32, 7 % at 0.41, 14 % at 0.53, 28 % at 0.64, 45 % at 0.77; the 45° wing 4 % to 0.70,
7 % at 0.84, 14 % at 1.0; the 30° wing no more than the unswept one (4 % at 0.87-1.06, the
section's own). The other way round the 60° wing leaves its polar by a lift of -0.19. With 5°
of yaw the unswept wing reads 0.04 more lift than without from a lift of 0.3 on, which I
cannot explain; its unyawed rows are used.
**Cited for:** the measured basis of `lattice.sweep_suction_lost`: the one fitted number of the
sweep term (how the loss grows past the onset) is fitted to the drag of the three swept wings.
The same data show the lattice's lift slope 7 % low at 45° and 60°.

### [PS47] Purser & Spearman (1947) — Wind-Tunnel Tests at Low Speed of Swept and Yawed Wings Having Various Plan Forms
*NACA Research Memorandum L7D23* (reissued 1951 as NACA Technical Note 2445).
[NTRS 20030064944](https://ntrs.nasa.gov/citations/20030064944)
(text read in full on 2026-12-03 from an OCR of the scan; Figures 9, 12 and 13 read off; the
other models' figures, the yawed wings and the tuft sketches not used)
Thirty small mahogany wings in the Langley 7- by 10-foot tunnel at 60 and 80 miles per hour,
Reynolds numbers 0.62 to 1.25 million (turbulence factor 1.6): untapered ones of NACA 0012 and
0015 square to the leading edge swept ±30°, ±45°, ±60° at aspect ratios 1.5 to 6, and tapered ones
of NACA 23012 "in planes parallel to the original planes of symmetry", among them model 7
(quarter-chord line swept 56°, aspect ratio 2.1, root over tip chord 2.5) and model 8 (37.5°, 3,
2.04). No tares for the support strut.
The authors' findings used here: on the wings swept 60° the one of higher aspect ratio has the
higher drag at high lift (they put it to the spanwise flow thickening the boundary layer at the
tips); more taper lowers a swept wing's drag; tufts show "a region of disturbed flow on the
leading edge" at moderate lift, then the tip stalling and the stall moving in.
Read off (`bench/configs/swept-fin/ps47-wings.csv`): model 7's drag leaves the polar with all
its suction by 0.007 at a lift of 0.47, 0.014 at 0.57, 0.022 at 0.67, and the other way round
by 0.009 at -0.23 and 0.018 at -0.33; model 8 keeps its suction to 0.73.
**Cited for:** a check of `lattice.sweep_suction_lost` it was not fitted to, on measured wings
shaped and sectioned as fins are, both ways round (`sweep_term_check.py`: within 0.007 of the
drag coefficient everywhere, 0.003 up to a lift of 0.57). Its untapered wings of NACA 0015 swept
60° (Figure 9) are the check on a symmetric section: the term is a sixth low at an aspect
ratio of 1.5 and a third low at 3.

### [LS49] Loftin & Smith (1949) — Aerodynamic Characteristics of 15 NACA Airfoil Sections at Seven Reynolds Numbers from 0.7 × 10⁶ to 9.0 × 10⁶
*NACA Technical Note 1945.*
[NTRS 19930082618](https://ntrs.nasa.gov/citations/19930082618)
(text read in full on 2026-12-02; Figures 2, 5, 6, 11, 12 and 14, parts (a) and (c), read with a
grid laid over a 300 dpi render; the other nine sections' figures and the split-flap parts not used)
Two-dimensional tests of ten NACA 6-series sections (a thickness series 64-409 to 64₃-418, a
camber series 64₁-012, 64₁A212, 64₁-412, 64₁-612, and four thickness forms at 15 %) and of the
NACA 0012, 4412, 4415, 23012 and 23015: 24-inch-chord mahogany models, lacquered and sanded, in the
Langley two-dimensional low-turbulence tunnel at Reynolds numbers of 0.7, 1.0, 1.5 and 2.0 × 10⁶,
with the earlier pressure-tunnel data at 3, 6 and 9 × 10⁶. Lift and moment by the balance (the
dynamic pressure being too low for the floor and ceiling orifices), drag by wake survey; smooth,
and with the standard roughness (0.011-inch grains over the first 8 % of both surfaces).
The authors' findings: minimum drag rises and maximum lift falls as the Reynolds number is
lowered, the fall varying "rather inconsistently" with the section, so that sections have to be
chosen from data at the Reynolds number of the application; the saving of the 6-series over the
4- and 5-digit sections disappears at the low end; the roughness was probably too small to give a
fully turbulent layer at 0.7 × 10⁶; some scatter in the low-speed lift data.
What is used here is each lift curve's negative end and each polar's lower end
(`bench/js37-wing/ls49-negative-side.csv`), the lower side carrying the lift. At 1.5 × 10⁶,
smooth, the most lift that way: NACA 0012 −0.95 (rounded, at −16°), 23012 −0.68 (−9.5°), 4412
−0.37 (−8.8°); 64₁-012 −1.0, 64₁A212 −0.56, 64₁-412 −0.58. At 0.7 and 1.0 × 10⁶ most curves stop
at −8° still on their lines (4412 −0.35, 23012 −0.60); the 64₁-412 has levelled at −0.47 (−0.31
rough). Drag at the polars' lower ends: 23012 0.012–0.014 at a lift of −0.60 to −0.64 (1 to
2 × 10⁶), 4412 0.010–0.014 at −0.30, 64₁A212 0.012–0.015 at −0.55 to −0.63 and 0.0235 at −0.55 at
0.7 × 10⁶; rough, the 23012 has 0.0235 at −0.55 and the 4412 0.021–0.024 at −0.30.
Its own symmetric NACA 0012 reads −0.95 that way and +1.22 the other at 1.5 × 10⁶ (the 64₁-012:
−1.0 and +1.12), so the negative side of the balance data may be up to a fifth low.
**Cited for:** the camber dependence of what a section carries when driven from its curved side
at 0.7 to 2 × 10⁶, and the one measured section with about 2 % of camber on the 4-digit thickness
form (the 23012) that is driven past a lift of −0.45: suction kept to within a few percent of its
most lift that way. Basis of `lattice.lower_suction_share` beside [JS37], [ON85] and [Hof96]
(`bench/js37-wing/README.md`).

### [ON85] Ostowari & Naik (1985) — Post-Stall Wind Tunnel Data for NACA 44XX Series Airfoil Sections
*SERI/STR-217-2559 (Texas A&M University, for Rockwell International's Wind Energy Research Center).*
[OSTI 5791328](https://www.osti.gov/biblio/5791328)
(survey-level in `docs/POST-STALL.md` since 2026-11-30; text read in full on 2026-12-02, Figures
B.1 to B.4, A.5(a), A.9(a) and A.13(a) read; the other 59 force figures not used)
Constant-chord blades (305 mm chord, laminated Douglas fir) of NACA 4409, 4412, 4415 and 4418
section on a reflection-plane mount at the floor of the Texas A&M 2.13 × 3.05 m low-speed tunnel,
spanning it ("aspect ratio infinity") or cut to effective aspect ratios 12, 9 and 6, at Reynolds
numbers of 0.25, 0.5, 0.75 and 1.0 × 10⁶ and −10° to 110°: lift, drag and moment by the tunnel
balance, and for the spanning blades the section drag by a wake rake one chord behind the trailing
edge from −10° to 12°. One blade (4415) with trip strips.
The authors' findings are about the stalled range (survey notes in `docs/POST-STALL.md`). Their
own caveats: the blades bend and twist at the higher speeds, "a somewhat finite wing" (lift slope
0.09 per degree against 0.1; maximum lift falling with Reynolds number, "in apparent contradiction"
to the standard data), the thin blades were not run at every combination, and the wake survey is
"not amenable" to separated flow.
What is used here is its negative end (`bench/js37-wing/on85-negative-side.csv`), the section's lower
side carrying the lift. The angle scale is not the section's own (zero lift at −2.0° to −2.6° where
the 44xx sections have −4°), so it is read at equal lift. 4409: section drag 0.010–0.011 at a lift
of −0.25, 0.052 at −0.33 (the 10⁶ blade at the same set angle), 0.10 at −0.53, 0.13 one step on;
its lift is on its line to −0.43…−0.46 and levels at −0.5. 4412: 0.011–0.013 at −0.15, no survey
at −0.30, 0.064–0.081 at −0.36…−0.44, 0.114–0.119 one step on with the lift level or back
(−0.35…−0.47). 4415: 0.014–0.022 at the −8° step and 0.114–0.119 at −10°, its balance lift already
level from −6° (−0.31…−0.43), which a section with low drag does not do: the pairing of balance lift
and mid-span wake fails there. 4418: 0.014–0.025 at −8°, 0.06 at −10° (0.023 at 0.5 × 10⁶).
**Cited for:** where a cambered section driven from its curved side loses its nose suction at a
fin's Reynolds number, beside [JS37]'s wings and [Hof96]'s 4415 (`bench/js37-wing/README.md`): the
4409 between a lift of −0.25 and −0.29, the 4412 between −0.30 and −0.36…−0.44, where
`lattice.hold_at_mark` has −0.24 and −0.35; and for what follows the loss, drag near the
suction-lost figure with the lift it then carries, the lift going on for a degree or two.
