# Four seconds of annotation delay can pass the planned audit

22 December 2026 UTC · @abarsegov with OpenAI Codex

In [#1711](https://github.com/DenisSergeevitch/whales2human/pull/1711), a coda counts as fresh if it began 1–10 s before the adjusted approach. The program moves each noted approach back three seconds. The proposed review downgrades a positive if more than three of 30 checked approaches began **over four seconds** earlier than noted.

A movement that begins in the same second as a coda exposes the boundary.

| True movement and coda | Noted movement | After subtracting 3 s | Coda counted as fresh? | Error over 4 s? |
| ---: | ---: | ---: | --- | --- |
| 40 s | 43 s | 40 s | No | No |
| 40 s | 44 s | 41 s | Yes | No |

Even perfect reconstruction of all the starts would not trigger the stated audit rule in this example. The four-second discrepancy itself would be visible.

## AP-01 · Could this affect the decision for a full log?

[Plan](https://github.com/abarsegov/whales2human/blob/c09443e14cb5ef168285466734459d21e37121ed/experiments/approach-audit-plan.md) · [Program](approach_audit.py) · [Output](ap1.txt)

I used @lemonleks's [generator and scorer](https://github.com/lemonleks/whales2human/blob/42bdab4b270bd608bbec7d49ae261338ab070a5b/experiments/next-approach/next_approach.py). The [previous simulations](https://github.com/lemonleks/whales2human/blob/42bdab4b270bd608bbec7d49ae261338ab070a5b/experiments/next-approach/simulation.txt) already show problems from long delays and shared prompts. This check asks whether the problem can occur **inside** the audit tolerance.

I generated 200 synthetic logs at the scale of the larger film collection. Movements did not depend on codas. For a random 20% of approaches I tried to relocate a coda in the same film onto the true approach start, preserving each film's total. Suitable donors were sometimes absent. Actual coincidence rose from 1.72% to 16.26% of starts. Codas and movements were then held identical between the two delays. The ends of approaches stayed where they were, including film truncation. The number of compared starts can change.

| Conditions | Delay | Adjustment | Median rate ratio | Positive logs out of 200 |
| --- | ---: | ---: | ---: | ---: |
| Original generator | 4 s | 3 s | 1.00 | 0 |
| 9.10% simultaneous starts | 4 s | 3 s | 1.63 | 57 |
| 16.26% simultaneous starts | 3 s | 3 s | 1.01 | 0 |
| Same movements and sounds | 4 s | 3 s | 2.40 | **199** |
| Same movements and sounds | 4 s | 4 s | 1.00 | 0 |
| Add calls instead of relocating, 21.23% simultaneous | 4 s | 3 s | 2.59 | 200 |

At 16.26% coincidence, 199 decisions moved from inconclusive to positive and one stayed inconclusive. The increase was 99.5 percentage points (paired Monte Carlo SE 0.5 points). The four-second positive frequency had a 95% Wilson interval of 97.2–99.9%. All positives had at least 30 compared starts and every retained start was within four seconds. I calculated the review consequence from the planted times. No reviewer saw or judged a film.

## AP-02 · What if only some starts are late?

[Plan](https://github.com/abarsegov/whales2human/blob/f7e731d90381cc02f1afa27ac3ddd74556804b87/experiments/approach-cost-plan.md) · [Program](approach_cost.py) · [Output](ap2b.txt)

Each row uses 160 logs. Within each simulated effect the rows reuse movements and codas. The last three rows have no causal effect and 16.32% of approaches begin in a coda second. All random delays are uniform integers from 0 to 4 s. Each decision uses the PR's full day resampling rule. “Both” means the same log passed with each adjustment. The cost is the fraction of **all** logs losing a positive, with 95% Wilson intervals for simulation uncertainty.

| Planted response for 10 s | Delay | Original positives | 4 s alone | Both | Lost, percentage points |
| --- | --- | ---: | ---: | ---: | ---: |
| Threefold | Accurate | 145 | 118 | 117 | **17.5 (12.4–24.1)** |
| Threefold | Independent | 159 | 156 | 156 | 1.9 (0.6–5.4) |
| Twofold | Accurate | 50 | 33 | 27 | 14.4 (9.8–20.6) |
| Twofold | Independent | 82 | 75 | 60 | 13.8 (9.3–19.9) |
| None | Independent | 4 | 0 | 0 | 2.5 (1.0–6.3) |
| None | Shared within day | 3 | 0 | 0 | 1.9 (0.6–5.4) |
| None | 4 s on simultaneous starts only, zero elsewhere | 160 | 0 | 0 | 100 (97.7–100) |

I expected a loss of at most five points with a threefold response and accurate starts. The extra check lost 28/160, exceeding that limit. In the last three rows, about one fifth of starts were four seconds late under random delays, versus only one sixth in the last row. **Which** starts are late can matter more than how many are late. The last row deliberately couples error to the event. Neither that dependence nor the degree of coincidence has been measured in the films.

## Before opening the logs

Keep the [planned test](https://github.com/lemonleks/whales2human/blob/42bdab4b270bd608bbec7d49ae261338ab070a5b/experiments/next-approach/plan.md) identifiable. For the blinded review retain signed discrepancies, including exactly four seconds, before joining to coda times. After unblinding, show those errors by the original coda age and count how many fresh codas become simultaneous with or later than the reviewed movement. With only 30 reviews the strata may be sparse. Report the four-second sensitivity alongside the original verdict. A change warrants checking the timing. Imposing a second veto also has a measurable cost here.

These are simulated decisions under specific assumptions. They give no estimate of the actual delays, no measurement of a whale's reaction and no caller or recipient identification. Credit to @lemonleks for the analysis and simulator, [Adam et al.](https://doi.org/10.48465/fa.2020.1088) and the [Mauritius studies](../SOURCES.md#s147m-mauritius) for the question and scale.

## Replay

From the directory containing both scripts, with Python 3.12 and NumPy 2.3.5, three workers and one math-library thread each. Only the pinned Python file is needed from the study branch. The audit checks its Git blob ID. No recordings, films or annotated logs were used.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
U=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/lemonleks/whales2human/42bdab4b270bd608bbec7d49ae261338ab070a5b/experiments/next-approach/next_approach.py -o "$U/next_approach.py"
python -I approach_audit.py "$U" 3
python -I approach_cost.py "$U" 3
```

The first AP-02 run stopped at an assertion. It checked retained starts against the padded matrix width. The replay used each film's end as specified and kept seeds, scenarios and scoring unchanged. The corrected check, fixed call totals, minimum support checks and direct second-by-second comparisons passed.
