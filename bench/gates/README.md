# The optimizer's walls, looked at again (docs/GEN3-PLAN.md item 3.4)

2026-12-18, before generation 3 is locked. The question of the plan: which gates and
bounds the generated fins run into, what each fin would be without each one (one lifted
at a time), and whether a wall is a fact about the board, the print or the rider, or a
leftover.

Two kinds of wall. A **limit** is the end of the box a slider of the search runs in: a
design on it gets no penalty and no margin, the box simply ends. A **gate** is something
the evaluation refuses. Tools: `gates_read.py` (which walls a stored set sits on),
`lift.py` and `lift_job.py` (the recipe with one wall moved), results in `lifts/`,
forecasts and what was found in `bench/configs/forecast.txt`. Everything here is the
model's reading of its own walls; no wall was measured.

## 1. Which walls the sets on file sit on

`walls.md`: 24 thruster sets (the range of 12-08, the six jobs of 12-17, three feel
positions), read on the policy a quiz job gets. "On" means a slider within 1 % of its
range from an end, or a gate's slack under 2 %.

| wall | where it stands | side fins on it (of 24) | centre fins on it (of 24) |
|---|---|---|---|
| depth range, upper end | 140 mm for a thruster | 15 | 24 |
| base, shortest the tab system takes | 104 mm on FCS II | 6 | 11 |
| tip width, upper end of the slider | 0.6 of the base | 6 | 5 |
| base, longest that fits the board | 123.5 mm on FCS II | 6 | 4 |
| section table, thick end | t/c 0.16 for cambered sections | 7 | 0 |
| trailing-edge shape, upper end | +1 | 4 | 1 |
| tip-thickness factor, upper end | 1.2 | 1 | 3 |
| camber, policy floor | 2 % | 4 | – |
| aspect ratio, lower end | 1.05 | 4 | 0 |
| aspect ratio, upper end | 2.6 | 4 | 0 |
| washout | 3 % | 0 | 4 |
| leading-edge fullness, upper end | 1 | 2 | 1 |
| camber, upper end | 5 % | 3 | – |
| forward hook (injury limit) | 1 mm | 2 | 1 |
| tab in the rider's own turn | 1.5 (the rider's choice, 1.0 to 3.0) | 1 | 2 |
| capacity (one blade's) | – | 1 | 1 |
| tip deflection | 15 % of the span | 0 | 1 |

On no set: area (either end), the depth range's lower end, wet frequency, divergence,
blade in the rider's own turn, tab fit, tip radius, the hold floor, the thin end of the
section table, sweep, the lower ends of the shape sliders.

Every centre fin on file is 140 mm deep. Every rider from 75 kg has a fin on the
board-fit limit of the base as well (four of the five have both fins at 140 mm), and ends
1 to 7 felt steps over the aim in drag at the turn's force. The low side fins ("loose and quick") sit
on the camber floor, the lower aspect ratio and the widest tip together.

## 2. What each wall is

| wall | what it stands for | kind |
|---|---|---|
| depth range (90 to 140 mm, thruster) | "board clearance and swing weight bound the span per setup; commercial fins live in a narrow band" (`optimize._DEPTH_CORRIDOR_MM`). Set when the search shipped pancakes and longboard-deep side fins | a convention |
| aspect ratio (1.05 to 2.6) | the band commercial fins live in (a tunnel replica 1.51, a template 1.78) | a convention |
| base, shortest | the tabs have to sit under the base | a fact about the board (its tab system) |
| base, longest | more than 30 mm of base behind the rear tab stands out past the box; seen on a board | a fact about the board |
| tip width, edge shapes, tip-thickness factor | the ranges the outline family and the parameter check were written with | limits of the search's box |
| camber floor, 2 % | a fin to be built: under 2 % the outside fin's reading rests on a line drawn between measured sections (decided 2026-12-03) | the model's range, as a policy |
| camber, 5 % | the section table ends there, and the loft's section construction folds beyond it | the model's range and a fact about the build |
| section table (t/c 0.16 cambered) | nothing is simulated past it; a section beyond would be read as the edge section | the model's range |
| washout, 3 % | how much lift a blade may shed by bending and twisting ("handling") | a convention on a modelled quantity |
| tip deflection, 15 % | where a linear beam stops describing the blade | the model's range |
| tab and blade in the rider's own turn | decided D13: 1.5 times the rider's own hardest turn, the rider may ask 1.0 to 3.0 | the rider's |
| tab fit | a base thinner than its tab cannot be built | a fact about the print |
| forward hook, tip radius | what a fin may do to a person it hits | a fact about people |
| hold floor | D11, a working value | the rider's, as a working value |
| capacity | one blade's own force at its break against an assumed share of the turn, from before the set was scored | a leftover (the set model computes the shares; this gate bound 2 of 48 fins) |
| wet frequency, divergence | flutter and divergence of the beam | physics, far from binding |

## 3. One wall lifted at a time

The whole recipe each time (3 000 evaluations a search), the result read on its own
walls. "Felt step" is the score's unit, the least difference a rider would notice.

| lift | rider | what the set becomes | score | against today's walls |
|---|---|---|---|---|
| depth to 170 mm | test rider (60 kg, 7.5 m/s, 48°), balanced | centre 166 on 114 (107 cm², was 140 on 104, 86 cm²); side fin stays 140 mm and shrinks to 75 cm² (was 91), now on the aspect ratio's upper end; 10.1 / 13.3 / 49.6 N (was 11.4 / 15.7 / 50.3); roll damping +23 % | −0.114 | **0.29 better** |
| depth to 170 mm | 90 kg, 7.5 m/s, 50° | side 147 on 123 (168 cm²), centre 170 on 122 (168 cm²), both tabs on their floor (1.51); 84.6 N at the turn's force (was 110) for 4.5 N more going straight | +1.37 | **3.0 better** than the best set on file (+4.39) |
| base 30 mm longer (60 mm behind the rear tab) | the same rider | side 140 on 151 (181 cm²), centre 140 on 153; side tab on its floor; 83.0 N at the turn's force | +1.19 | **3.2 better** |
| tip width to 0.8 | test rider, balanced | centre's tip 0.65 on a longer base; side fin's tip unmoved at 0.40 | +0.071 | 0.10 better, inside the recipe's own spread over seeds (0.09) |
| camber from 0 | test rider, loose and quick | 1.6 % of camber | +0.028 | nothing (the low set has +0.026) |
| aspect ratio from 0.8 | the same request | 98 on 104 | +0.027 | nothing |
| tip width to 0.8 | the same request | the side fin's tip goes to the new end, 0.80 | +0.008 | 0.02 better: the limit draws the low fin's tip and buys nothing |
| tip-thickness factor to 1.5 | test rider, balanced | no fin goes over 1.2 (side 0.50, centre 0.85): not taken up | +0.352 returned, +0.140 the job's best | nothing (see below for what was returned) |
| aspect ratio to 3.2 | 60 kg, 9.5 m/s, 55° | the side fin stays at 2.6 | +1.151 returned, +1.063 best (today +1.136) | nothing |

Not lifted: the tab system's shortest base, the section table's ends and camber's 5 %
(nothing can be read past them), the injury limits.

**The two flex gates** were not lifted but put right (`bench/flex-coupled/README.md`,
2026-12-18): under the set model they read the beam on the factors anchored on
finite-element runs. Tip deflection reads a quarter lower, a centre fin's washout a third
to 60 % lower; the four centres that sat on the washout gate no longer do.

## 4. What the lifts say

- **The depth limit is the wall that shapes generation 3.** It holds every centre fin and
  most side fins. Without it the test rider's set moves load from the cambered side fins,
  which cost drag going straight, to a deeper centre fin, for a quarter of a felt step;
  the heavy rider gains three steps. It is a convention, and the two things it stands
  for (clearance and swing weight) are not in the model.
- **Heavy riders are held by size, not by the search's taste.** From 75 kg both fins sit
  on depth and base, and the drag in the hardest turn ends far over its aim. More depth
  or more base brings the 90 kg rider from 110 N to 83 to 85 N; the base is a fact about
  the board, the depth is not. With either, the tab's floor (1.5) becomes the wall.
- **The camber floor and the lower aspect ratio cost nothing** where they bind (the low
  set). The tip-width limit costs nothing that stands out of the recipe's spread.
- **The recipe itself loses the heavy rider 0.7 of a step.** On today's policy it returned
  +5.10 for the 90 kg rider where a set of +4.39 is on file and inside every gate: its
  starts carry thin sections and end in a thin-section basin (t/c 0.073) when no gate
  forces thickness. Both lifted runs found the thick one (t/c 0.145).
  *Corrected 2026-12-21:* thickness was not it (thick starts: +5.202). The cause is
  which start a job refines; see decision 3 below.

- **The two-kinds rule can return a start as it was found.** In the tip-factor run the
  job's best set has +0.140; the job returned +0.352, a start that is 16 % calmer and 9 %
  more direct, whose own refinement had left that kind. It is within the quarter step the
  rule calls level, and its grip is 0.67 where the rider asked 0.74 and the best set has
  it. The rule was written for the low kind against the tall one; among tall sets it
  spends up to a quarter of a step on a difference in roll damping.

## 5. For decisions (all six decided as proposed, 2026-12-19: `docs/GEN3-PLAN.md` D15)

1. **The depth limit.** Keep 140 mm, raise it, or let it grow with what a rider's turn
   needs. It is a convention; it costs the test rider a quarter of a step and a 90 kg
   rider three. What it stands for (clearance, swing weight, how a deep centre fin
   handles) is not in the model, and with more depth a heavy rider's tabs sit on their
   floor of 1.5 times the turn, on a tab strength that has not been measured.
2. **The capacity gate.** A leftover of the one-blade model; it bound 2 of 48 fins. Remove
   it under the set model.
3. **A thick start for the recipe**, so that a heavy rider's search finds the set it
   found when a gate forced thickness (0.7 of a step).
   *As carried out (2026-12-19 to 12-21; `bench/configs/README.md`, "Which starts a job
   refines"):* a thick start did not do it. The recipe now has a sixth start, the largest
   side fin the board takes, and refines its two best starts in place of the best alone:
   +4.367 for the 90 kg rider (0.84 better), no rider of five worse, a third more
   time a job.
4. **The two-kinds rule:** the more direct set is taken only where it holds the rider's
   grip as well as the best set does.
5. **What a feel request returns** when the feel moved less than a rider can tell
   (`bench/configs/README.md`, the second rider): the balanced set, and why.
6. **What the result says** when a set sits on the size limits.
