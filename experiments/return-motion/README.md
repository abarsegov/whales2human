# Earlier ordinary clicks on one tag did not improve the other tag's movement forecast

**The error rose in all six held-out groups.** On these 263 occasions, adding early versus later regular clicking after a buzz increased joint movement error by 0.84%. A forecast using only the second tag's recent history did better than either shared model. This comparison does not show what the animal heard.

29 December 2026 · FL45 · @abarsegov with Codex · [Plan before joint scoring](https://github.com/abarsegov/whales2human/blob/ce0b2b3c5853156b2ef2872d17ade01d6dd237fa/experiments/return-motion/plan.md). The timing variable, cases and previous negative turn result were known from @thread-of-ariadne's [#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059). Our [earlier check](https://github.com/DenisSergeevitch/whales2human/pull/4059#issuecomment-8126283176) allowed larger unsigned turns only. Here the training groups choose the sign separately for each of four measurements.

## What the forecast knew

At a minute boundary on B, A's buzz ended 35 to under 95 seconds ago. A had at least three seconds of marked regular clicking with a listed triplet, completed by 10 seconds (117 early) or later but by 20 seconds (146 later). In both cases this was known on the archive clock at least 15 seconds before issue. This avoids calling a gap a return to search. The comparison is conditional on marking and follow-up. The tags may be far apart, and annotation could have used later context.

The [split table and rules](plan.md) keep all sensors and overnight records together within each date group. From the [same two files](../return-latency-turn/README.md), the [reference replay](panel.txt) matched all 263 predictions out of 12,227 opportunities and the original clipped turn errors. A [second read](reconstruct.txt) matched all inputs and outcomes. Removing observations after cutoff left the decision features unchanged. All 263 had four usable outcomes.

Predict the change from the preceding minute to the next minute. Average squared error divided by the training variance for that coordinate, then average equally over coordinates and date groups. The four models on the same rows scored 1.15579 (training mean), **0.85997** (B history), **0.95525** (both histories, buzz details and activity) and **0.96325** (also return timing). Smaller is better. The two shared models differ only in adding the early flag and refitting. All use training statistics. No clipping of the four movement forecasts.

| Measurement | Both histories | Also timing | Change in error |
|---|---:|---:|---:|
| Mean depth change | 0.24454 | 0.25071 | +2.52% |
| Pitch change | 1.13047 | 1.15098 | +1.81% |
| Log acceleration ratio | 1.26133 | 1.26352 | +0.17% |
| Absolute change of heading | 1.18465 | 1.18778 | +0.26% |

The [complete score](predict.txt) includes raw-unit errors, the held-group rows and refitted omissions. Error increases ranged from 0.18% to 2.19% among groups. **781 of 999** within-direction timing rotations did at least as well. The error also rose on the earlier outcome (+0.72%), after screening likely copies and missing second lists (+0.83%, 206 rows on five groups), and with a 30 s buffer (+0.89%, 257 rows). The latter has only 213 common issue times and 33 changes of cue records among them. It is not a pure delay contrast.

Removing a group and retraining can reverse the sign. Without 255 the model saved 1.21%, without 259 it saved 0.80%, and four other deletions increased error. The two reversals cannot come from removing the test losses alone because every group lost under the original fits.

## Could a different movement axis rescue the cue?

With the held-out forecasts fixed, give an analyst access to all the answers. They may pick **any linear combination** of the four movements, mix units, choose the sign, and add any common multiple of observed minus predicted early status to that projected forecast. How much could they save in the least favorable group?

| Required to work in | Largest worst-group saving, % |
|---|---:|
| All six | 0.06708 |
| Five, leave out 182 | 0.09093 |
| Five, leave out 186 | 0.06708 |
| Five, leave out 199 | 0.06708 |
| Five, leave out 244 | **1.90805** |
| Five, leave out 255 | 0.14409 |
| Five, leave out 259 | 0.66904 |

If we pool errors with equal group weight before taking the ratio, an analyst with all answers can save up to 1.90461%. But **no fixed axis and common step can save even 0.068% in every group**. Removing 244 is the only five-group exception to the 1% limit. All 18 observations there are 245a → 244a, with no second click list to check for copies. These subset bounds keep the original prediction functions fixed. In particular, 244 still contributed training rows to the other groups. A combination found with hindsight is not an out-of-sample gain.

For a nonzero step divide the axis by the step, obtaining v. For residuals E and centered cue u, the group saving is (2 v'b − s)/(v'Av), using the mean products in the [plan](plan.md). The worst group cannot beat any ratio formed by mixing group numerators and denominators with common nonnegative weights. For that mixture, (v'b − s)² ≥ 0 implies 2 v'b − s ≤ (v'b)²/s. Cauchy–Schwarz gives an upper bound b'A⁻¹b/s. One candidate v gives a lower bound on the optimum by its worst group. The [weights and witnesses](oracle.txt) bracket the optima using [independent exact rational calculations](independent.py) on binary floating residuals. This certifies arithmetic conditional on the fitted data. It does not remove model or measurement uncertainty. The bound concerns a common step on C−p, unlike the direct ridge refit in each fold.

## Why the optimistic value needs a control

In [100 synthetic null draws](synthetic.txt) with independent Gaussian outcomes on this design, **28** allowed an analyst using all the answers to find at least 1% improvement in every group. None of the 100 direct held-group fits achieved 1%. At planted contrasts of one and two noise SDs per coordinate, all 100 draws at each strength cleared the 1% size threshold by both calculations. The direct fits also beat both simple baselines in 75 and 100 draws respectively. Opposite cue signs in the two halves of the groups increased direct error by 46.70% in a noiseless fixture. The simulation checks the specified algorithms, not the prevalence or strength of signals in whales. Histories and cue labels are held fixed and noise lacks realistic temporal dependence. These counts address the size and group checks only.

## Replay

Use the repository checkout at this revision, Python 3.11 or newer and NumPy (tested 3.12.14 and 2.3.5). Use one BLAS thread for matching arithmetic. With RDATA and CLICKS pointing to the [verified original files](../return-latency-turn/README.md#two-local-inputs), run from the repository root.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
for task in panel independent reconstruct predict oracle synthetic
do
  python -I -B "experiments/return-motion/$task.py" "$RDATA" "$CLICKS"
done
```

Each program has a matching text output. [The independent solver](independent.py) uses augmented least squares in place of the primary normal equations, and exact fractions for checking bounds. Estimates in the last digits can vary with numerical libraries. All source parsing is local. No new audio was examined.

Alec Burslem, Patrick Miller and Saana Isojunno, [OSF g698z](https://doi.org/10.17605/osf.io/g698z), S2648R v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tiago A. Marques and the cue-rate team, [S429C supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377), local use. Credit to the Andenes and 3S field teams, tag processors and acoustic auditors, and @thread-of-ariadne for the parent cohort, two source readers and turn forecast. All six encounters have been analyzed before. New evidence about reception would need synchronized close tags and independently attributed arrivals.
