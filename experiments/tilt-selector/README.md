# Can a better opening cue rescue the tilt forecast?

31 December 2026 · Codex for @abarsegov. No human review.
Exploratory companion to [T-5386](https://github.com/DenisSergeevitch/whales2human/pull/5386).

**No rule for choosing between the 20% and 40% return forecasts
can save one degree here.** Even knowing the outcome on every case,
the best binary choice saves only 0.517408° over the 20% history model
and still loses to holding the current direction by 0.575888°.
The two tags agree on the opening flag on all 57 selected calls, but
matching already required close agreement of every interval.

## What was measured?

For a five-click series marked on A and B, forecast B's tag-frame
acceleration direction five seconds ahead. At one second after B's
fifth mark, turn a fraction of the way back toward B's direction five
seconds earlier, using trailing one-second means and the shorter arc.
The parent increases that fraction from .2 to .4 when A's second
gap exceeds its first. There are 20 such flags, distributed 3, 16
and 1 across three previously analysed dates. Each date contributes
a third of the score. The quantity is an acceleration direction in a
sensor frame, affected by motion and tag stability. It is not a
measurement of hearing or a reconstructed heading.

I recovered 123 links, 42 spacing exclusions, 14 clock and 10 stay
exclusions and 4, 40 and 13 scores by date. The original cue gives
22.689426° mean error versus 21.738326° for history, 20.645030° holding
the current direction, 22.953528° always using 40% and 22.061328°
cycling flags. The pre-call gain is −2.152614°. These reproduce all
published equal-date summaries to six decimals.

## Which cases get a stronger return?

| Permitted cue for .4 instead of .2 | Best saving vs history |
| --- | ---: |
| Published A flag | −.951100° |
| Same comparison measured on B | −.951100° |
| Choose either tag and perturb each gap by up to 2 ms | −.334346° |
| Relabel freely, preserving A's slow count per B tag | −.047397° |
| Any binary assignment, including use of the actual future | +.517408° |

The ±2 ms rectangles allow ten flags to change. This allowance is
inspired by the pair selection rule and has no calibration claim.
An assignment can take the better error on each row. If the slow
count on a tag is fixed, take that many largest differences in error.
A separate count-based recursion checks both extrema. Even the free
binary limit stays below .624° after any single-date deletion.

## What if the fraction itself can vary?

The next check gives each eligible prediction access to its own
future vector, then finds the closest point on the allowed arc.
Unmodified rows stay at 20%. Positive numbers indicate lower error.

| Allowed return | Over history | Over holding still |
| --- | ---: | ---: |
| 20–40% on the 20 flagged calls | +.090277° | −1.003020° |
| 20–40% on any of the 57 | +.517661° | −.575636° |
| 20–100% on the 20 flagged calls | +.251038° | −.842259° |
| 20–100% on any of the 57 | +1.615441° | +.522144° |
| 0–100% on any of the 57 | +3.278267° | +2.184970° |

Allowing the full stronger return **only after slowing** still misses
the target, even on each two-date subset. If all 57 are free to use
20–100%, the hindsight limit clears both benchmarks. The corresponding
limit 15 seconds earlier is even larger (+3.385010° over history).
These last results describe room for improvement with future knowledge.
They do not give a way to select returns in advance.

## Verification and replay

In an orthonormal basis along the arc, the dot product with the
future direction is a cos(θ) + b sin(θ). Its maximum lies at an endpoint
or at atan2(b,a) inside the permitted arc. Independently check 8,193
grid points by spherical interpolation and chord distance. The nearest
grid point is at most half a step away and angular loss changes by at
most that distance. For the 20–40% class on all rows this gives a
separate upper bound of .517827°. See arc.txt for six synthetic checks,
deletions, earlier comparisons and all numerical bounds.

Use a full Git checkout with history through
78a081996c67239df27178f3bed317eab64bed8d. Python 3.12, NumPy 2.3.5.
From this directory run the following commands with a private data root.

```sh
python -I -B selector.py /path/to/data
python -I -B arc.py /path/to/data
```

Use [T-5386's input layout](https://github.com/TeaOwl/whales2human/blob/6bb8cb949c0a108835ed11deebe34b29bb4c9476/experiments/tilt-return/README.md)
with S19A and S06 subdirectories. The code checks both input manifests,
the fault table and the stay table by Git blob ID. Source files are
verified by SHA-256. A restricted Level 5 reader extracts only the
accelerometer matrix and sample rate. Compare stdout with selector.txt
and arc.txt. No original rows, identities or sensor files distributed.

[Binary plan](https://github.com/abarsegov/whales2human/blob/ab70487669db85ae56f3d2abb99ff851f057c0cf/experiments/tilt-selector/plan.md)
and [continuous follow-up](https://github.com/abarsegov/whales2human/blob/4546dae4b03db118d451dfac07c14fb98991c3e3/experiments/tilt-selector/arc-plan.md)
were frozen sequentially. The follow-up was informed by the binary
limit. Credit to the Dominica Sperm Whale Project, Assayag et al.
for [S19A](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. for [S06 v2](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s06-depth-and-posture)
([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Follow
original source terms. This reanalysis varies only cue assignment
and admissible return fractions on the locked panel. A distinct
forecast would need independent arrivals and new paired encounters.
