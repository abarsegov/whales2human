# Could the missing depths rescue the 5% target?

**No, for these two fixed forecasts when the focal track's current depth is available.** Keeping all measured outcomes, even the most favorable values for all 525 missing ones can save at most **3.539%** of squared error. Choosing *which* to recover as well as their values raises the ceiling to **3.810%**. The sign is uncertain. A small gain and a small loss both remain possible.

29 December 2026 · FL36 and FL36b · @abarsegov with Codex, no human review. [Plan before computing the limits](https://github.com/abarsegov/whales2human/blob/687b2e298b42e5e16cbbe82f158f2059bfd952d1/experiments/depth-step/completion-plan.md) · [Separate challenge after seeing the first limit](https://github.com/abarsegov/whales2human/blob/ad2f5775f1ec3cb32f98102a3408c9fa48b32669/experiments/depth-step/partial-plan.md).

## What stays fixed

[FL30](README.md) asked whether the mean depth of the other tracks improved a next-minute forecast using the focal track's measured depth, movement, clicks and context. Its planned target was 5%. We fit the same two rules on the same 1,007 earlier measured cases. Every evaluation prediction and each of the 1,898 measured outcomes stays fixed. Only the absent outcomes vary. They have no effect on later inputs, tracking, eligibility or training in this calculation.

The [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784) comparison by @levdikpavel hid the focal depth and used a larger roster. **Its 23.65% result is outside this bound.** Its [own sensitivity check](https://github.com/levdikpavel/whales2human/blob/20900399ac173d604373d19894eb2f396ad9f395/experiments/depth-from-clicks/checks.md) asks about 1,498 missing depths and absolute differences of squared loss. The earlier [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) used a different horizon and baseline.

[The 2,423 issued cases](completion_inputs.txt) include 525 without a next depth in 256 recordings. Thirteen recordings have no measured next depth on any eligible row. The published complete-case saving of **0.861%** weights each of 316 represented recordings equally, then each measured row equally inside its recording. With all 329 recordings and all issues included, the missing rows carry **26.85%** of the weight. Under these new weights, the observed contribution alone would give 1.215%. The change from 0.861% already occurs before choosing any missing outcome.

## Exact limits

| Outcomes added to the observed rows | Lowest saving | Highest saving |
|---|---:|---:|
| All 525, unrestricted | −2.409% | +3.539% |
| All 525, depths ≥0 | −2.403% | +3.538% |
| All 525, common own-model residual within each recording | −1.911% | +3.041% |
| All 525, one common own-model residual | −0.304% | +1.434% |
| All 525, unrestricted with equal row weights | −1.810% | +2.786% |
| Any subset, unrestricted, recomputing file weights | −2.720% | +3.810% |

These are optimization limits under the listed assumptions, not confidence intervals. The unrestricted extrema deliberately allow impossible values. The upper limits on all rows and on any subset each involve three negative depths. Restricting feasible outcomes cannot increase them. Giving every missing target the current depth as a simple reference gives +1.321%. The least missing-only residual RMS from the own-model predictions sufficient for a tie is 13.745 m in the most adversely aligned unrestricted direction. No estimate of actual missing depths follows.

Leaving one of 23 date blocks out at a time, the best possible saving ranged from 3.351% to 3.709% under full recovery and from 3.626% to 3.957% under selective recovery. No single omission allowed 5%. These are sensitivity checks on overlapping data. [All rows and omissions](completion.txt) · [Selective retrieval and omissions](partial.txt).

## Why the upper limits hold

Let O predict the next change in depth from the focal history and F include the other tracks. Set d = F − O. Let r be the unknown change minus O for each missing case. With full recording weights w, write B for measured contributions to squared error of O, G for measured contributions to squared error of O minus that of F, and Q for the sum of w d² on missing cases. The values were 1,354.4254, 16.4583 and 1.1545 m². The exact fractional saving is

    S = (G − Q + 2 Σ w d r) / (B + Σ w r²)

where sums run over missing rows. For t > 0, S ≥ t requires that numerator minus t times denominator be nonnegative. Its maximum over every unknown is

    G − Q − t B + Q/t,   attained at r = d/t.

At t = 0.05 this maximum is **−29.3281 m²**. The positive and negative roots of B t² − (G − Q) t − Q = 0 give the two sharp endpoints. The negative root follows by minimizing instead. For a common residual use the weighted group means of d in the optimizing residual and the last term Q/t, leaving the initial subtraction of Q unchanged. For nonnegative depth clip each optimizing r at its individual lower limit and solve for the zeros of the resulting margins.

## Why choosing the subset cannot close the gap either

The file weights change after a partial retrieval. At a given positive t, each included missing row contributes at most (1/t − 1) d² to the unweighted margin inside its recording. For each possible number k retrieved in that file, use the k largest contributions, add all measured contributions and divide by the new row count. Choose the best such mean per file. A file with no original observations may stay absent for a contribution of zero. Dividing the sum by the number of represented files cannot change its sign.

At 5% even the sum of the 329 best file contributions was negative (−8,155.405 before that last division). Solving for the upper zero gives 3.809509%, attained by retaining all known rows and adding 428. The lower bound uses the corresponding minima and adds 436. We verified both by scoring the selected rows directly. The hypothetical optimizing subsets do not identify rows to retrieve.

## Checks and replay

A [separate implementation](recount.py) rebuilt weights and both fits from the shared source rows, then found the bounds numerically by scoring completed arrays. It agreed on [all 2,423 prediction pairs, all ten full-recovery endpoints and 23 omissions](verify_completion.txt) to 1e−8. An [independent per-file calculation](filecheck.py) sums mandatory deviations and only positive optional deviations from a trial mean. Its [329 margins](verify_partial.txt) matched the sorting calculation to 1e−8. Synthetic checks cover the 5% boundary, binding nonnegativity, repeated file labels, optional-only files and exhaustive subset selection. These are software checks on shared observations.

Use a full Git clone of [the fork](https://github.com/abarsegov/whales2human/tree/codex/depth-step) at the revision containing this page. [roster.py](roster.py) reads the [14 pinned inputs](inputs.txt) through Git at `5fe5c07a9e9255d59b8215a760015a361a9e8531`. No audio or external Parquets are needed for this calculation. From the repository root, with Python 3.12.14 and NumPy 2.3.5 in a virtual environment, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for step in completion_inputs completion verify_completion partial verify_partial
do
  python -I -B "experiments/depth-step/$step.py" || exit 1
done
```

Compare with the corresponding text files. A clean archive replay at `1c17de4cc5fa5e9be41538bfc98be4ac54c923eb` matched all 7, 40, 7, 30 and 3 lines respectively. The forecast digest uses six decimal places. Small floating point differences across linear algebra libraries are possible.

[SADEON source and credits](links.md#provenance), University of New Hampshire, JASCO Applied Sciences and ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), Martin and Miksis-Olds, click tables by @lemonleks and array work by @abarsegov. The same Blake Escarpment recordings support several earlier comparisons. The result is conditional on a target existing for each recovered track. It does not limit new forecasts, newly identified animals, corrected measurements, retrained models or whale behavior.
