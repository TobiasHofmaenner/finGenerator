# Fin mounting systems: geometry & legal status

Research verified 2026-07-24 (find + adversarial verify passes; every load-bearing number
re-fetched or re-measured). **No official dimensional drawing exists for any system** — all
three are proprietary; geometry below comes from convergent community measurement, patents,
and official installation manuals. Confidence is stated per item. Names: we use the generic
terms **dual-tab** (FCS-compatible), **click-tab** (FCS II-compatible), **single-tab**
(Futures-compatible), **box-tab** (US-box-compatible) — descriptive compatibility
statements only, no brand styling
(nominative use; "FCS" is a registered trademark of Fin Control Systems Pty Ltd / SHI).

## Dual-tab (original FCS) — HIGH confidence, off-patent

Two rectangular tabs, secured by grub screws in round plugs. Sources: Swaylocks caliper
measurements of production fins, the open-source `hrobeers/finbases` OpenSCAD generator,
and patent US5464359A (qualitative: plain rectangular tabs, no draft).

| Feature | Value | Agreement |
|---|---|---|
| Tab length (each) | 20.0–20.5 mm | 2 sources ±0.5 |
| Tab depth below base | **12.0 mm as built** (spec sources say 13.5–14) | FIT-TESTED 2026-10-26: Bali coaches reported ~2 mm too long on the first printed sets; a real mount beats the secondary sources. Non-structural (see `_CLICK_DEPTH`). |
| Tab thickness | 6.0–6.35 mm (nominal slot 1/4″; print ~6.2–6.3) | 4 sources |
| **Center-to-center spacing** | **53–53.5 mm** | 2 precise sources; plug slots have ~1.25 mm fore-aft play |
| Gap between tabs | 33 mm | exact agreement |
| Overall span | 73–74 mm | ±1 mm |
| Corner round | 2 mm on lower corners | 1 source + patent (rectangular) |
| Grub screw | 10-24 UNC × 5/16″, 3/32″ hex; bears on tab side face | corroborated |
| Plug hole depth | 15.9 mm (5/8″) — tabs leave clearance | 1 source |

Variants use *more* identical tabs (3-tab longboard/keel), never different ones.

## Click-tab (FCS II) — HIGH footprint / MEDIUM fine features, plug patents active to ~2033

Tool-less: long front tab with a leading-edge hook notch + shorter rear tab with side
retention indents that an acetal barrel on a titanium rod snaps into (~12 kg). Two
independent reverse-engineered CAD models (a STEP and a FreeCAD source) were downloaded
and re-measured with this project's own OCCT during research; footprints agree ≤0.5 mm.
Key datum: FCS II plugs accept original dual-tab fins under grub screws, so slot width
(~6.35), depth (~14) and the legacy tab stations are preserved inside the FCS II slots —
one base-datum module can serve both systems.

| Feature | Value | Agreement |
|---|---|---|
| Overall insert span | 98.0 mm | exact (both models) |
| Front tab length | 44.5–45.0 mm | ±0.5 |
| Rear tab length | 33.0 mm | exact |
| Gap | 20.0–20.5 mm | ±0.5 |
| Thickness | 6.2 mm (variants 6.2/6.4 for box fit) | both |
| Depth | 13.5–14.0 mm | ±0.5 |
| Front hook notch | ~4 mm tall (4–8 mm below surface), 4–5 mm deep, R2 root | both, ±1 |
| Rear side indents (both faces) | ~15 long × 5–8 tall × 0.8–1.0 deep, top ~3 mm below surface | length agrees; height/depth differ (reverse-engineered) |
| Side pockets, as built since 2026-12-17 | the tab's outline seen from the side, 2 mm in, 0.5 deep, corners R1 in the face, R0.3 where wall meets floor; on either face of a symmetric fin's tabs, on the cambered side only of a flat-inside or cambered fin's | from the boards the fins go into and the solid in CAD (Tobias); replaces the rear indents, whose place is inside the rear pocket |
| Bottom edges, as built since 2026-12-17 | every bottom edge R2.5 (the tab is 6.15 thick as printed, so a flat strip 1.15 wide remains) | from the boards the fins go into (Tobias) |
| Leading end of the front tab, as built since 2026-12-17 | the upright edges of the lip above the notch and of the nose below it R2.5, the bottom's radius (the nose's lower corners are parts of a sphere) | marked on the solid in CAD (Tobias) |
| TE rake of tabs | ~20°; 1.5 mm × 45° chamfers | single source (STEP) |
| Plug envelope (official) | 110 × 37.5 mm | official |

3D-print practice: printed indents work but deform after several insert/remove cycles
(PETG); the plug's two grub screws are the standard fallback. Expose indent depth as a
parameter.

**The pockets and the tab's strength.** A pocket thins the tab by its depth from 2 mm
under the base plane down, inside a rim of full thickness. `sizing.tab_neck_stress_mpa`
reads that section beside the base plane's: rim and web bending about one axis, the whole
root moment on it, a stress concentration of 2.0 at the pocket's base fillet (an estimate
from the stepped-bar charts, to be calibrated on the bench like the base plane's 2.5). By
that reading the pockets as built (0.5 mm) cost a symmetric fin's tabs 2.5 % and a side
fin's nothing; 1 mm on both faces would cost a quarter, on one face nothing. The pocket is
taller than the indents were (2 to 10 mm below the surface against 3 to 9): a spring barrel
has more room in it and holds the fin less exactly. `TabParams.click_indent_depth` is the
pocket's depth (0: plain faces); `bench/tabs/click_tab_picture.py` draws the tab.

## Single-tab (Futures) — MEDIUM-HIGH box envelope, two knowns missing

One blade-length tab, angled front, one vertical grub screw at the box front. Best hard
numbers come from patent US20150239532A1's measured box channel, the official Futures
installation manual (PDF), and Swaylocks caliper threads.

| Feature | Value | Agreement |
|---|---|---|
| Box channel length | 4.40″ (patent) vs 4.5″ slot (caliper) = 111.8–114.3 mm — parametrize | 2 sources, definition差 |
| Channel width (max tab thickness) | 7.19 mm (0.283″); print ~7.0 | patent; consistent w/ 6.3 mm community fins |
| Channel depth, 3/4″ side boxes | 17.7 mm; tab 17.3–17.8 | patent + official manual |
| Channel depth, 1/2″ center/quad-rear boxes | tab 12.7–15.2 mm | patent + manual |
| Front tab angle | 6° — **single community source, LOW confidence**; do NOT confuse with the 6° side-fin CANT (official manual) | 1 source |
| Grub screw | newer boxes 10-24 UNC, older M5, ~12 mm; **exact fore-aft offset unpublished** — parameter + trial fit | caliper, 2 confirmations |
| Longboard boxes | 8″ and 10.75″ variants exist | community templates |

Print practice (community consensus): start tabs ~0.2 mm undersize, trial-fit per
printer/filament; CF-reinforced filament over PLA.

## Box tab (US box, the longboard centre box) — HIGH thickness and length / LOW pin track, added 2026-12-04

One tab as long as the fin's base in a 9 mm slot, a 3/16″ cross pin near the rear end
that rides a track in the slot's walls, and a screw through an ear ahead of the leading
edge into a plate that rides the same track. It mounts pin first: the pin drops in
through the channel's opening, the fin slides back and rotates down, the screw draws the
plate up. Used by single fins and by the centre fin of a 2 + 1.

There are **two standards with nearly the same name**, and a fin of one does not seat in
a box of the other: the surfboard channel (Bahne, Fins Unlimited; this section) and the
windsurf "US" base, which is deeper with its pin further from the surface (Black
Project's base guide tells them apart: 9.0 mm against 9.2 mm thick). Australian-made
surf boxes carry their pin track 1.5 mm higher than US-made ones (Soar Fin).

Sources: the manufacturer's channel page (Fins Unlimited: 10.5″ × 1.0″ × 1.0″, bases up
to 9.75″); two fin makers' base guides (Black Project, Soar Fin); patent US5176553
(25 mm deep, 9 mm slot as the channel standard); Swaylocks caliper measurements of two
fins; the `hrobeers/finbases` OpenSCAD generator (`us.scad`, `aus.scad`: its 9.2 mm
"US" base is the windsurf one); retailers' parts (pins, screw and plate).

| Feature | Value built | What the sources have | Confidence |
|---|---|---|---|
| Tab thickness | 9.0 mm (printed 8.8 with the default fit) | slot 9 mm (two retailers, patent), "9.1 mm nominal, do not rely on it" (Soar Fin), 3/8″ nominal (Swaylocks), a measured slot 8.6 mm; fins 9.0 (surf, Black Project), 9.2 (windsurf), measured 9.2 and 9.45 | HIGH (print undersize, trial-fit) |
| Tab length | the fin's base, end to end | every source | HIGH |
| Longest base | 228 mm blade base (9.75″ less the ear) in a 10.5″ channel | Fins Unlimited: "accepts … up to 9.75″ base length" | HIGH for that box; 8.5″ boxes exist |
| Tab depth | 23.0 mm | measured surf bases 22.5 and 23.5 mm, 23 and 24 mm in two printable models; windsurf 25 mm; channel 1.0″ outside | MEDIUM |
| Pin | 3/16″ (4.8 mm) × 5/8″, printed as a 4.8 mm hole to ream | retailer's replacement pins; two measurements | HIGH |
| **Pin centre** | **12.5 mm below the base plane** (10.5 mm above the tab's bottom) | Soar Fin: pin 10.5 mm on US-made boxes, 12 mm on Australian-made (their fins carry feet under the base for the latter); finbases: 16.4 mm below the top of a 25 mm base (windsurf), 14.7 of 22 ("aus") | **LOW**: one source for the surf channel, and it is given from the tab's bottom |
| Pin from the rear end | 9.0 mm | finbases only | LOW |
| **Screw ear** | 19.2 mm long ahead of the leading edge, **its underside 10.0 mm below the base plane** | finbases: 19.2 long, 13.0 tall (windsurf) and 10.25 ("aus"); a second model: 20 mm | LOW for the height (it follows the pin track) |
| Plate screw | 4.5 mm clearance hole, 9.6 mm from the ear's front end | finbases, a second model; 10-32 × 3/4″ screw, 14 × 14 × 4 mm plate (retail kit) | MEDIUM |

`TabParams.tab_depth`, `box_pin_depth` and `box_ear_height` override the three numbers
that describe the box's track. **Before a fin is printed for a board: five caliper
readings from a fin that fits it** (tab thickness and depth, pin centre from the tab's
bottom and from its rear end, the ear's height), or the coupon (`fingen coupon --tabs
box`), which carries the pin hole and the ear.

What the tab carries: cut at the base plane, the whole root moment crosses the tab's own
section, as for every system (`sizing.tab_neck_stress_mpa`), here base × 9.0² / 6. On a
115 mm base that is 1.75 times the single (Futures-compatible) tab's section and three
times the click tabs'; a deep single fin in print still wants a long base for it.

Legal status: not researched to the depth of the three systems above. The channel is
decades old and fins for it are sold by many makers under "US box"; a patent search
is owed before box-tab fins are sold.

## Legal status (facts with sources — NOT legal advice)

- **Original FCS: expired.** US5464359A (priority 1992) expired 2013 ("Expired -
  Lifetime" on Google Patents). Stronger still: *Surfco Hawaii v. Fin Control Systems*,
  264 F.3d 1062 (Fed. Cir. 2001) held that third-party replacement fins for the FCS
  system were permissible repair **even while the plug patents were in force** (full text:
  law.resource.org). A large compatible-fin market exists (DORSAL sells "FCS Compatible"
  by name; Captain Fin uses neutral "Twin Tab").
- **FCS II: plug-side patents active.** US9688365B2 (expires ~2033-07) and US9957021B2
  (~2033-12) — claim 1 covers the **plug's** biasing-rod retention mechanism, not the fin
  tab shape (tabs appear only in dependent claims/description). Third parties ship
  "FCS 2 compatible" fins; the AU application was initially rejected for lack of
  inventive step (Swellnet, 2016). Practical read: fins are the safer side of the
  interface; do not generate FCS II *plugs/boxes*; review claim 1 before *selling*
  click-tab fins with the retention indent.
- **Futures: no interface patent found.** Todos Santos Surf's verified IP covers
  manufacturing methods (US9566729B2), not the tab/box interface; multiple sources state
  Futures deliberately kept the system open. (Unprovable negative — treat as strong
  consensus.)
- **Trademarks:** use "compatible with X" phrasing, generic feature names, no logos.

## Implementation plan

1. `single-tab` (Futures) and `dual-tab` (FCS classic) first: simple prisms, unencumbered,
   HIGH-confidence dims. Unknowns (Futures screw offset + front angle) become parameters.
2. `click-tab` (FCS II) second: shared base datum with dual-tab; indent depth
   parameterized; grub-screw fallback documented.
3. `box-tab` (US box) fourth, 2026-12-04: the tab is the base; the pin track's height is
   the unknown, so its two heights and the depth are parameters.
4. Every system ships with a **test-fit coupon** (tab-only, minutes to print) with a
   `fit_offset` parameter — the user's boxes are the ground truth, not internet numbers.


## Tab positioning (v0.4.0)

`TabParams.x_offset` slides the whole tab set along the base chord;
`y_offset` shifts it across the section thickness. The set may overhang
the base ends, and for click tabs it must: FCS II mounts nose-first (tip the
fin forward, slide the front tab's hook notch under the plug's bar, rotate the
rear down), so the notch has to sit AHEAD of the blade or the base strikes the
board first. Click tabs are therefore front-anchored, not centred: the notch's
inner end is flush with the blade leading edge at the base and the notch
protrudes 4.5 mm ahead of it (provisional, 2026-09-17, pending a caliper
measurement of a commercial FCS II fin; `x_offset` adjusts from there). The
earlier centred placement left the notch 3-12 mm under the blade on every base
longer than the 98 mm span. Dual and single tabs stay centred. On small fins
(base shorter than the set span) overhang is the only way the set fits. The build-time guard checks *engagement*
instead of containment: each tab keeps at least half its length (min
8 mm) under the base, or a per-tab ValueError names the shortfall. The thickness
anchor is family-aware: **flat-inside fins carry the tab's inner face flush
with the y = 0 flat plane**, so blade and tabs print flat on the bed with no
supports — commercial flat-foiled fins sit in their boxes exactly this way,
and slot clearance absorbs the ~1–2 mm lateral shift. Symmetric/cambered
fins keep the tab centered on the base section's mid-thickness. The fit
coupon ignores both offsets (it tests the box interface, not placement).
The y range is asymmetric on flat fins: only y_offset ≥ 0 is accepted
(negative would push the tab through the flat plane — rejected at
parameter construction). On any family, a tab whose thickness + offset
leaves the base section's envelope is rejected at build time with a
ValueError naming y_offset, before any loft work.
