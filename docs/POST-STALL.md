# After a fin starts to let go: what the open literature gives (survey, 2026-11-30)

The fast model is good while the flow is attached and marks where it begins to leave
(`bladehydro.knee`). Nothing we have models what follows, and the 3-D simulation is wrong
there (`bench/js37-wing/`). Question put to the literature: are there general rules or
closed forms for the forces after the onset, and how much do they depend on the shape?

**Status of this page.** A survey, not a set of full readings. Four searches ran in
parallel and read the pages they cite; formulas are as printed in the source named. Checked
against the originals by the main session: the Lindenburg/Hoerner form (p. 13-15), one table
of Lewandowski (7a), Jones's Fig. 2(c), Breslin & Skalak's conclusions, Zimmerman's Table IX.
Anything built on later gets its full reading and an entry in `SOURCES.md` first. "Reported"
below means: read by a search, not checked again.

**Decided (Tobias, 2026-11-30):** nothing here is acted on. Generation 3 ignores what a
fin does after it starts to let go: no lever, no score, no reported quantity. The route to
it, much later, is to put printed fins in a tunnel.

## The picture: two simple states and a switch that is not simple

1. **Attached.** The line the lattice gives, to the onset.
2. **Separated.** The force is near normal to the chord and its size is set by the angle,
   the area and the aspect ratio. Section, Reynolds number and roughness hardly matter.
3. **The switch between them** is where every difficulty sits: at which angle, how
   abruptly, and whether the fin comes back along the same curve. It depends on the section's
   nose, the Reynolds number, the stream's turbulence and the surface, and for the same wing
   differs between two tunnels.

A third state exists if air reaches the fin: **ventilated** (below).

## The separated state

Measured lift coefficient after the break, on the fin's own area:

| source | what | level |
|---|---|---|
| Lewandowski 1994 (towing tank, fins under a ground board, Re 150 000) | NACA 0015 and a 5-7 % plate, aspect ratio with the image 2, 3, 4, with and without trips: 12 configurations | 0.52-0.65 at 30-35°, where their maximum lift spans 0.64-0.80 |
| Jones 1952 (NACA RM L52G18) | NACA 0012 rectangular wing, aspect ratio 3, Re 0.4-3.0·10⁶ | smooth: the maximum rises from 0.82 to 1.25 with the Reynolds number, and every curve then falls to 0.60-0.68 and stays there to 26°; with nose roughness a flat top at 0.75-0.78 and no fall, at every Reynolds number |
| Ostowari & Naik 1985 (reported) | NACA 4409/4412/4415/4418 wings, aspect ratio 6, Re 0.5·10⁶ | 0.75-0.82 from the drop to 50° for all four thicknesses; thickness only moves the angle of the drop (20-25° at 9 %, 30-35° at 18 %) |
| thin plates, aspect ratio 2-5 (Ananda et al. 2015, reported) | ten 4.3 % plates, Re 60 000-160 000 | no drop at all: 0.55-0.7, flat to 30° |

- **The same level for very different maxima.** What a section, a Reynolds number or a
  finish buys is the part above that level. The fall on letting go is the maximum minus the
  level: nothing for a plate or a rough nose, a quarter to a half for a clean round nose at a
  high Reynolds number.
- **Drag follows the lift:** drag over lift is near the tangent of the angle (Ortiz et al.
  2015 for plates of aspect ratio 0.4-9; Tangler & Ostowari 1991 above 30°; both reported).
  On Lewandowski's NACA 0015 fin it is 20 % above that.
- **A closed form** (Hoerner's, as printed by Lindenburg 2003): normal force
  = Cd90 · sin α / (0.56 + 0.44 sin α), with Cd90 the drag of the surface held square to the
  stream (1.17-1.2 for plates up to aspect ratio 5, 1.3-1.45 measured on the NACA 44xx wings
  of aspect ratio 6). `bench/post-stall/separated_branch.py` puts it beside the measured
  fins: with the plate value it gives their **drag within 6 % at 30-35°** and their **lift
  1-26 % high** there; at 15-25° it is well under the measured level (0.46 at 16° where
  Jones's wing sits at 0.60-0.68). In lift a constant is the better description for a fin:
  about 0.6 for a symmetric section at aspect ratio 2-4, about 0.8 for the cambered wings of
  aspect ratio 6.
- Wind-turbine extrapolations (Viterna & Corrigan; AERODAS, Spera 2008; Montgomerie 2004;
  all reported) are built for 30-90° and for aspect ratios of 6 and more. Started at maximum
  lift, Viterna's has no drop (1.03 against a measured 0.80 at 25° on the NACA 4409 wing).

## The switch

- **Three kinds of stall** (McCullough & Gault 1951, reported; clean stream, Re 5.8·10⁶):
  about 15 % thick and more, a rounded top from the trailing edge; 9-15 %, an abrupt fall from
  the nose; 9 % and under or a sharp nose, a flat top with little loss. A change in Reynolds
  number, turbulence or roughness moves a section from one kind to another.
- **Turbulence in the stream softens it and removes the loop.** NACA 0021 at Re 3.5·10⁵:
  a sudden stall just above 10° at 0.6 % turbulence, lift held to 17.5° and a slow fall at
  4 % (Swalwell et al. 2001, reported). A thick section at Re 1.25-2.75·10⁵ has a hysteresis
  loop in a clean stream and none at 2.5-4 % (reported). In a clean stream the loop of a NACA
  0018 widens from 2° to 11° between Re 0.15 and 1.0·10⁶ (Timmer 2008, reported).
- **One wing, two tunnels.** The NACA 4409 wing of aspect ratio 6: 1.21 at 16.5° and still
  1.04 at 24° in the turbulent variable-density tunnel ([JS37]); 1.12 at 20.5° and 0.80 at
  25° in Ostowari & Naik's (reported).
- **Near the break the flow can have two states** and stay in one far longer than a turn
  lasts (reported); the mean curve of a tunnel is then not what a rider meets.
- **Sweep.** Up to about 30° the stall is the section's; between 30° and 40° a vortex flow
  takes over and the stall becomes gentle ([Pol96], reported). The bench's fins have 23-28°
  of leading-edge sweep at mid depth, the sweep-40 variant 38°.
- **Strip methods with measured section data** follow unswept wings of aspect ratio 6-12
  through the stall within 5 %, lose accuracy below 6, overpredict on a 30° swept wing and
  have more than one solution once a section's slope is negative (reported). The lattice's
  own viscous mode is of this kind: not for a fin past its knee.

## Timing

One description carries most of the unsteady literature (Kirchhoff's relation as used by
Beddoes and Leishman; Hansen, Gaunaa & Madsen 2004, reported): lift = attached lift ×
((1 + √f)/2)², with f the point where the flow separates (1 attached, 0 at the nose), read
off the static curve and lagged by a first-order filter of 3-6 half-chords of travel.
For a fin of 0.1 m chord at 5-8 m/s loaded over 0.2-0.5 s (10-40 chords of travel) the
searches' arithmetic gives a delay of the break of 0.5-5° on most formulas (3.5-9° on two),
and a return of grip within 4-10 chords, 0.07-0.17 s, with scatter from one event to the
next. A plain stall is close to quasi-static on the scale of a turn.

## Ventilation: a second way of letting go

Air drawn from the surface onto the suction side (Breslin & Skalak 1959; Harwood 2016,
Kiceniuk 1954, Wetzel 1957, Rothblum 1977, reported).

- Needs pressure below atmospheric (always met on a loaded fin at these speeds), a
  separated region, and a path for the air.
- **A root covered by a plate just under the surface did not ventilate at all** and
  stalled normally to 20° (Kiceniuk). A fin under a wetted board is that case; a tail that
  lifts, or aerated water, is not.
- Where it happens, onset is set by disturbances: 18-25° in calm water, 10° when
  triggered, 2-6° on rough or full-scale struts.
- Ventilated lift is a straight line in the angle with one slope (about 0.015 per degree)
  for aspect ratios 0.5 to 2. What is kept depends on the wetted face: 35-75 % with a flat
  face, 15-25 % with a convex one (Breslin & Skalak: a symmetric strut "should be as thin as
  possible").
- **It does not come back by itself.** Above a Froude number of 3 on the depth (a fin is at
  4-9) no washout was seen; the angle had to return to 5-10° or less, and some foils did
  not re-wet in the range tested.
- Evidence for fins: none for surfboards; one sailboard study infers it for spin-out, by
  elimination (Caldwell, US 5 022 337). No test used a swept foil.

## Beside our fins (a reading, not a result)

`separated_branch.py <fin.json> <speed>` prints the knee rule's point and the closed form
at the same angle. Shipped gen-2 side: onset at a lift coefficient of 0.62; gen-3 side 0.78;
the tunnel fin's replica 0.81. A measured level of 0.6 to 0.8 after the break (higher with
camber) puts the gen-2 side's onset at that level, and the gen-3 side's at or above it.

- More hold is more to lose. After letting go fully, fins of one area carry about one force;
  what differs is how far above it they were. Whether a fin falls to it at once or rounds
  over is the switch, which nothing here predicts.
- What pushes toward a gentle switch, by these sources: a thin section or sharp nose, a
  rough surface, a turbulent stream, sweep beyond 30°. A wave is a turbulent stream and the
  prints are sanded and coated; both are on the gentle side.
- Not usable as a lever as it stands: no source has a swept, tapered fin of aspect ratio 3-5
  past its stall except the tunnel fin of [BW04], whose lift goes on rising to 1.10 at 24°,
  above every level in the table.

## Gaps

- Swept (20-40°), tapered, round-nosed fins past stall: one data set ([BW04]).
- The level for cambered and flat-inside sections at aspect ratio 3-5 (the cambered data
  are at 6 and more).
- Stream turbulence under a board, and whether a fin's root ever sees air.
- Paywalled and worth fetching: Torres & Mueller 2004 (10.2514/1.439), Hoffmann 1991
  (10.2514/3.10745), Young et al. 2017 on ventilation (10.1115/1.4035360), Molland & Turnock's
  rudder book (stall angle and maximum lift against planform), Leishman & Beddoes 1989
  (10.4050/JAHS.34.3.3), Goman & Khrabrov 1994 (10.2514/3.46618), the 2025 Physics of Fluids
  paper on ventilation of a swept strut (10.1063/5.0285242).

## Sources used here (open)

- Lewandowski 1994, Davidson Laboratory R-2598 / USCG CG-D-13-94: https://archive.org/details/DTIC_ADA282650
- Jones 1952, NACA RM L52G18: https://ntrs.nasa.gov/citations/19930087204
- Ostowari & Naik 1985, SERI/STR-217-2559: https://www.osti.gov/biblio/5791328
- Tangler & Ostowari 1991: https://www.osti.gov/biblio/5639513
- Lindenburg 2003, ECN-C--03-025: https://publications.tno.nl/publication/34628279/4XkI02/c03025.pdf
- Spera 2008, NASA/CR-2008-215434: https://ntrs.nasa.gov/citations/20090001311
- Viterna & Corrigan 1982: https://ntrs.nasa.gov/citations/19830010962
- Montgomerie 2004, FOI-R--1305--SE: https://www.foi.se/rest-api/report/FOI-R--1305--SE
- Critzos et al. 1955, NACA TN 3361: https://ntrs.nasa.gov/citations/19930084501
- Ananda, Sukumar & Selig 2015: https://m-selig.ae.illinois.edu/pubs/AnandaSukumarSelig-2015-AeroSciTech-LowReWings.pdf
- Ortiz, Rival & Wood 2015: https://doi.org/10.3390/en8042438
- Whicker & Fehlner 1958, DTMB 933 (lift and drag to the stall only): https://archive.org/details/DTIC_ADA014272
- Polhamus 1966, NASA TN D-3767; Lamar 1974, NASA TR R-428 (vortex lift, before separation only): https://ntrs.nasa.gov/citations/19670003842 , https://ntrs.nasa.gov/citations/19740026346
- McCullough & Gault 1951, NACA TN 2502 (NTRS)
- Hansen, Gaunaa & Madsen 2004, Risø-R-1354: https://backend.orbit.dtu.dk/ws/files/7711084/ris_r_1354.pdf
- Sheng, Galbraith & Coton 2006: https://eprints.gla.ac.uk/3381/
- Ayancik & Mulleners 2022: https://arxiv.org/abs/2110.08516
- Timmer 2008 and 2010 (TU Delft repository); Swalwell, Sheridan & Melbourne 2001 (14th Australasian Fluid Mechanics Conference)
- Traub 2016: https://doi.org/10.3390/aerospace3020009
- Hosangadi & Gopalarathnam 2020: https://arxiv.org/abs/2006.00107
- Breslin & Skalak 1959, NASA Memo 2-23-59W: https://ntrs.nasa.gov/citations/19980228299
- Harwood 2016, PhD thesis, University of Michigan: https://deepblue.lib.umich.edu/handle/2027.42/135891
- Kiceniuk 1954, Caltech E-55.2: https://authors.library.caltech.edu/records/paew4-zs356
- Wetzel 1957, St. Anthony Falls Project Report 57: https://hdl.handle.net/11299/108803
- Rothblum 1977, PhD thesis, Leeds: https://etheses.whiterose.ac.uk/id/eprint/11335/
- Caldwell 1991, US patent 5 022 337 (NASA): https://ntrs.nasa.gov/citations/20080004402
