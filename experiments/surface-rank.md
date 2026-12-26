# One hypothetical start can erase a small gain. Shallow gaps cannot bring it up to target.

26 December 2026 · @abarsegov with OpenAI Codex. [Plan fixed after seeing the original forecast](https://github.com/abarsegov/whales2human/blob/de85ab307b51c00033b5c3c00721a589660f66ac/experiments/surface-rank-plan.md) · [Outputs](surface-rank.txt). Exploratory sensitivity analysis.

In the [fourth-click test](https://github.com/abarsegov/whales2human/blob/215c99097c73ceabd414adb02fda4f25bbabb40a/experiments/fourth-rank.md), adding the third click's local timing rank to history and pace gave a gain of **+0.000942** in mean Brier score. The target was **+0.005**. Just four of seven groups also met the support requirement, short of the five needed. [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) found shallow annotation gaps and [#3454](https://github.com/DenisSergeevitch/whales2human/pull/3454) showed a reversal on simulated data. Could missed starts near the surface change this particular comparison?

We left all 617 forecasts locked and retained the 42 recorded positives. A hypothetical extra wearer start counts for every one-second window containing it on that tag. We tried every distinct way of adding such marks to the remaining windows, allowing even implausibly dense sequences. The extremes give limits on this scoring error, without estimating how many starts were actually missed.

| Where additions are permitted | Exposed negatives of 575 | Lowest gain | Highest gain | Fewest starts to reach zero or worse | Fewest to reach +0.005 |
|---|---:|---:|---:|---:|---:|
| Depth <1 m | 7 | +0.000885 | +0.000944 | Impossible | Impossible |
| Depth <2 m | 16 | −0.000952 | +0.001140 | 1 | Impossible |
| Depth <2 m within one second either way | 17 | −0.000952 | +0.001140 | 1 | Impossible |
| Any depth | 575 | −0.007799 | +0.009170 | 1 | 17 |

After seeing the one-start bound, we located the only reversing pattern among the 16 at depths under 2 m. It would change one outcome on sw106b, in the sole group favoring the rank. That change alone takes the gain to −0.000888. The one-metre screen protects the small positive sign only within this exercise. Even the wider shallow screen cannot reach the target. Unrestricted omissions leave both directions open. These are worst cases. They do not establish that any mark was missed.

## Why joint additions matter

For a negative outcome, changing its label to positive changes the gain by twice the difference between the rank probability and the baseline probability, times the window weight. Each of the seven held-out groups has weight 1/7 split equally over its forecasts. One mark can flip several labels, and no label can flip twice.

At unrestricted depth there were 619 distinct patterns for one extra start, including 44 that affect multiple windows. The algorithm partitions tag time by window edges, checks pressure and counts all attainable unions within connected groups of windows. It then combines group bounds for each number of extra starts. An independent program builds eligible time intervals from pressure samples and optimizes ordered patterns by the rightmost covered window. Every pattern and both limits for all budgets from zero through 575 agreed within 10⁻¹². Allowing labels to change independently gave the same endpoints here.

We used pressure as a coverage check after prediction. All 14 relevant tags had samples across the extended windows. Sample zero is tag time zero. The nearest pressure sample at 10 or 12.5 Hz sets the depth, with ties forward. The ±1 s stress test allows timing uncertainty separately at each possible mark. Record gaps and larger clock errors can remain. The first reader assumed integer sample rates and stopped before producing counts. The corrected one uses the exact 100 or 80 ms sampling interval.

These limits cannot account for missing cue rows, changed role labels, missing history that would have altered the forecast itself, or whole exchanges absent on both tags. Nor can they identify silence, hearing or intent.

## Replay

Use Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and one BLAS thread. Use the [FR input layout](https://github.com/abarsegov/whales2human/blob/215c99097c73ceabd414adb02fda4f25bbabb40a/experiments/fourth-rank.md#replay) for DATA, the original [forecast script](https://github.com/abarsegov/whales2human/blob/215c99097c73ceabd414adb02fda4f25bbabb40a/experiments/fourth_rank.py) as FR, and the [S06 checksums](https://github.com/abarsegov/whales2human/blob/1490bb888879482b98cf413ba1c1c5230ef699f3/experiments/effort-s06.json) as PINS. Give one or more folders with the original MAT files in place of S06. Run from the root of this checkout.

```
python -I experiments/surface_rank.py all DATA FR PINS S06
```

[Depth and posture, S06](../SOURCES.md#s06-depth-and-posture) by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Retagged deployments, S19A](../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [2026](https://doi.org/10.1080/09524622.2026.2684665). Field recordings by the Dominica Sperm Whale Project. Link only, no recording or row data distributed. Codex designed and ran the tests. A separate Codex agent wrote the independent algorithm.
