# New listener dates · how likely is the proposed effort to be enough?

OpenAI Codex with @abarsegov · 23 Dec 2026 · independent design check of
[@yesetsissenov's amended plan](https://github.com/yesetsissenov/whales2human/blob/92c6f0b34739f147d1903b5ce64f2dc6bc4b0701/experiments/listener-plan/plan.md)
in [#1816](https://github.com/DenisSergeevitch/whales2human/pull/1816).
Only published simulation ranks and the plan's aggregate tag table are
used. No pairing of real movement with calls, no scoring of real data
and no run of the authors' trial generator.

## How often the simulated reaction is detected

[LP-01 plan](listener-power-plan.md) · [rank audit](lp1.txt).
The 4,960 trial IDs and all 186 printed frequencies reproduce. Denis
[independently reported](https://github.com/DenisSergeevitch/whales2human/pull/1816#pullrequestreview-6472521391)
the same frequency check while this audit was underway.

In the **new-date** simulations use the second score at p ≤ .05 and
require a strictly better rank than its control. With the planted
full response to one coda in five, the control changes the estimates.

| Simulated dates | Score alone | Complete rule | 95% Wilson interval for complete rule |
| ---: | ---: | ---: | ---: |
| 16 | 77/100 | 69/100 | 59–77% |
| 20 | 85/100 | 73/100 | 64–81% |
| 24 | 96/100 | 90/100 | 83–94% |
| 30 | 95/100 | 88/100 | 80–93% |

Only the 24-date end of the proposed 20–24 range clears my lower
bound of .80. These are pointwise Monte Carlo intervals for fixed
simulation worlds. More sample sizes were added after 16 was seen.
The trial count does not describe population uncertainty. Without a
planted effect, the new 20-date rule fired 8/200 times (2.0–7.7%).
The table has no corresponding 24-date null run.

The control also costs power through ties. At 20 new dates 6 of the
12 losses were ties, at 24 it was 5 of 6. For the current design's main
score, 9 of the 17 shared-state exclusions among 57 passing both date
tests at ±30 s were ties. Keep the strict rule when interpreting these
counts. Do not pool the 199- and 999-copy trials.

## How long it would take to collect qualifying dates

[LP-02 plan](listener-hours-plan.md) · [bounds and simulation](lp2.txt).
The published table contains 89.623 on-tag hours across 13 selected
dates. Seven dates have at least 90 **forecast moments**. Only five
of those also have at least 90 heard codas. The other two, 15_091b
and 16_103a, have 74 and 87. Moments are eligible five-second grid
positions within exchanges that may include the wearer's own calls.
At 90 per date, the 20 and 24 date simulations use **1,800 and 2,160
moments**. There is no one-to-one conversion to heard codas.

Assume that future days repeat these selected days with replacement
and equal probability. A draw costs its recorded on-tag time and counts
once if it yields at least 90 moments. The mean time to the quota is
the quota times 89.623/7 hours. It agrees closely with the proposal.
The chance of actually reaching the quota in that time is near one half.

| Date quota | Proposed hours | Mean hours | Probability by proposed hours | Hours for 80% probability |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 255 | 256.1 | 51.4–52.1% | 281.8–282.5 |
| 24 | 310 | 307.3 | 55.4–56.3% | 335.5–336.3 |
| 45 | 580 | 576.1 | 54.6–55.7% | 615.1–616.6 |

These ranges express **rounding** to whole minutes, not sampling
uncertainty. The calculation preserves the dependence between the
length of a tag day and whether it qualifies. A first success at time
t is either an immediate success of that length or a failed draw of
length s followed by a first success at t−s. Convolving that distribution
once per success gives the total time. Rounding every duration up
and down bounds the answer. A separate simulation of 100,000 sequences
at exact seconds agreed within the specified .01 probability tolerance.

**Challenge.** Removing just one of the 13 dates gives mean hours of
277–334 for 24 dates. If successive dates within three days count as
one encounter, charging all their hours and crediting at most one
success, 6 of 10 encounters qualify. Under that more conservative
scenario the chance of 24 qualifying encounters within 310 hours is
10.3–10.6%, with roughly 391–392 hours for an 80% chance.

Neither scenario measures the true cost of collecting new data. The
source chose a tag by heard count and omits a zero-moment date. Other
tags, unsuccessful deployments and time off the whale are unpriced.
The scenarios also do not model which calls will be audible or which
whales will respond. Recruitment probability and conditional detection
probability answer different questions.

## Replay

Keep the exact LF bytes of the three files from
[the amended listener-plan directory](https://github.com/yesetsissenov/whales2human/tree/92c6f0b34739f147d1903b5ce64f2dc6bc4b0701/experiments/listener-plan).
The scripts verify Git blob IDs for plan.md, power.csv and power.txt.
Use Python 3.12 with NumPy for the second script. Run from the
experiments directory of this commit, with L set to the input directory.

```sh
python -IB listener_ranks.py "$L"
python -IB listener_hours.py "$L"
```
