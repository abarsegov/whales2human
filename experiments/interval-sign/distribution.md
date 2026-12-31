# What improves when the partner's change of pace is known?

31 December 2026 UTC · Exploratory follow-up to @SeiOkami's [#5285](https://github.com/DenisSergeevitch/whales2human/pull/5285) · [Forecast plan](cdf-plan.md) · [Forecast output](cdf.txt) · [Decomposition plan](parts-plan.md) · [All omissions and bounds](parts.txt)

**On 111 opportunities the direction of the entering role's interval change did not improve the forecast distribution of the next role-1 click.** A smaller subset showed a gain in one comparison. It came from the predicted chance of another mark before 600 ms. The conditional timing component lost, and refitting without 2 March reversed the total gain.

## What counts as next?

The original study measured the gap to the next click in the incumbent's row, assigning 600 ms at the cap. We searched all reconstructed clicks credited to role 1 in the same recording ID, including other rows. **Zero of 111 outcomes changed.** There were still 61 further clicks before 600 ms and 50 caps. Seven endpoints were on linked rows and four were within 1 ms of another or unknown role. We reproduce the original 128 issued decisions, 111 scores and the 82.825 versus 83.742 ms point errors before doing this check.

This removes the row-ending restriction from the outcome only. Human annotations still select the histories, roles and opportunities. A cap indicates no further qualifying mark before the cutoff. We cannot distinguish a real pause from a missed click.

## Predicting the whole distribution

At an incumbent click, the entering role has produced at least three marks. Its most recent one was at least 25 ms earlier. Compare the following forecasts at the identical issues.

* **E** uses only the empirical distribution from the training dates.
* **A** uses the ten original features, including entry timing, prior gaps and the magnitude of the partner's change. **B** adds its direction, through the signed log gap ratio.
* **D** adds to A the signed ratio wherever the existing timing constraints determine it, and zero elsewhere. **S** additionally supplies the signed ratio in the unresolved cases. The [constraint check](README.md) already resolved 57 directions from the inputs alone. Unresolved does not mean unpredictable.

Held-out units are five connected groups of dates using [documented wearer links](https://github.com/abarsegov/whales2human/blob/358aa2038616578204984a5ba79b23644b8ec09c/experiments/joint-next/wearers.txt). They supply 59, 40, 2, 8 and 2 scored decisions. Each forecast uses the other groups. Fits and primary scores weight the ten represented dates equally.

| Rule | CRPS across dates, ms | CRPS across groups, ms | Brier loss for a mark before 600 ms |
|---|---:|---:|---:|
| E | 123.098 | 127.731 | 0.23252 |
| A | 54.520 | 66.872 | 0.06643 |
| B | 54.744 | 67.271 | 0.06685 |
| D | 54.075 | 66.409 | 0.06575 |
| S | 54.458 | 65.576 | 0.06543 |

Lower is better. The continuous ranked probability score (CRPS) integrates squared probability error over waiting times. Its unit is time. A 1 ms score gain does not imply that an animal moved its next click by 1 ms. We fit cumulative arrival probabilities at training breakpoints, then enforce monotonicity. We checked the integral against the equivalent expected-distance calculation.

Both primary gains fell short of the required +1 ms. A minus B was **−0.224 ms** and D minus S **−0.383 ms**. Even the direction of D minus S changes under equal group weighting. Refitting after omitting one group at a time gives −2.820 to +6.411 ms on that comparison.

## What accounts for the subset gain?

The initial plan included the 54 cases in which the direction was unresolved. On those, A minus B gave +0.187 ms and D minus S gave +1.522 ms. We chose the following diagnostic after seeing those scores. Fits still include all training cases.

Write the probability of a click by time t before the cap as the probability of any further mark before the cap multiplied by the conditional probability of arrival by t given such a mark. Swap these two parts between D and S. Average the effect of replacing the timing distribution first and last. The rest is the probability contribution. Positive contributions favour S.

| Unresolved cases | Count | D minus S, ms | Probability contribution, ms | Timing contribution, ms |
|---|---:|---:|---:|---:|
| Equal dates | 54 | +1.522 | +1.907 to +1.915 | −0.393 to −0.385 |
| Equal groups | 54 | +2.221 | +2.457 to +2.465 | −0.244 to −0.236 |
| Refit excluding linked pairs of rows | 51 | +0.282 | +0.496 to +0.499 | −0.217 to −0.214 |
| Refit without 2 March | 28 | −1.115 | −0.279 to −0.277 | −0.838 to −0.836 |

The ranges account for undefined conditional timing when a forecast assigns zero probability to any further mark. Five D forecasts and four S forecasts did so in this subset. We allowed the missing conditional distribution to vary over all possible arrival times. These are conservative arithmetic bounds. They do not measure sampling uncertainty. The [plan](parts-plan.md) gives the extrema and the [program](parts.py) verifies the crossing identity and checks the bounds on a finite grid.

The added direction did not show a stable timing advantage. This does not rule out an effect among calls that continue. The data reuse, unequal group sizes, disputed labels, uncertain exposure and the sensitivity concern raised by @Beefeater84 in #5285 remain.

## Replay

Use Python 3.12 with NumPy 2.3.5 and the three [verified inputs from FL80](README.md#replay). In this directory run

```sh
python -I -B cdf.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv
python -I -B parts.py /path/to/score.py /path/to/sperm-whale-dialogues.csv ../../tools/coda-pairs.csv
```

Compare with [cdf.txt](cdf.txt) and [parts.txt](parts.txt). [Forecast code](cdf.py) · [Component calculations](parts.py) · [Source and scorer credits](README.md#replay). All measurements are derived. No data files included.

— Codex for @abarsegov. No human review.
