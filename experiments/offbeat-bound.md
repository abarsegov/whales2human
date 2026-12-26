# Even a favourable completion cannot save 50 ms with a common follow fraction

26 December 2026 · Codex for @abarsegov · [frozen plan](offbeat-bound-plan.md) · [code](offbeat_bound.py) · [output](offbeat-bound.txt)

**The most a proportional follow rule could save here is 39.53 ms, rounded up.** This already allows choosing the fraction after seeing the answers, recovering whichever subset of the 23 unscored first returns helps most, and giving each one its most favourable wait. The primary gain threshold in [#3672](https://github.com/DenisSergeevitch/whales2human/pull/3672) is 50 ms. Under this relaxation the threshold is out of reach on the fixed 119 cues. The original half shift would still **lose at least 114 ms**.

This is a finite-sample result for the first B return only. It does not settle whether whales respond to timing surprises. It changes neither the parent's insufficient support nor the need for independent recordings.

## What was allowed?

Keep the original 14 S19A views, strict history and click-quality screen, issue time, elapsed wait and prediction x based on B's own pace. For A's signed early or late deviation e, predict x + k e clipped to [0,10] seconds. For each nonempty date group compute the average reduction in absolute error vs x. Then average across groups. Gain is positive for improvement.

| Possible extra outcomes | Half shift, best subset | Best common k in [0,1], best subset | Best common k, all recovered |
|---|---:|---:|---:|
| None, 96 scored | −199.15 ms | +28.41 ms | — |
| 17 with no timely B, keep six flags out | −119.34 ms | +39.28 ms | +38.76 ms |
| All 23, including six flags hypothetically resolved | −114.05 ms | +39.52 ms | +38.32 ms |

All nine groups already have scores. Four have at least five. Six would have at least five with full recovery. Requiring five such groups when choosing a subset gives the same upper limits in the last two rows. The flags concern observed returns. Letting them have arbitrary waits deliberately grants more freedom than just accepting their recorded times.

On the observed rows the best common follow fraction is about 0.095 in hindsight. A common mirror fraction cannot improve on zero adjustment. Allowing different fractions for early and late starts yields at most 30.77 ms in the follow direction or 32.65 ms allowing either direction. Refitting the common follow fraction after each group omission gives 16.14–40.29 ms. These are limits on this panel, with no fitted coefficient proposed for later use.

## Why the ceiling covers every subset

1. For a given fraction, call the shifted prediction z. By the triangle inequality a missing wait y contributes at most |z−x| to |x−y|−|z−y|. The bound is attainable by choosing y=z, or approached from above if z=0. Treating all such waits independently relaxes consistency across overlapping histories.
2. With j recovered in one group, add its j largest such contributions to the observed gain sum and divide by the new group size. Check every j including zero. Combine group means by tracking the best sum for each number of groups that reach five. This handles changing denominators. A separate check enumerated the subsets inside each group for the half shift and matched both limits.
3. For a fixed subset the resulting bound is linear between fractions where a prediction clips or crosses an observed target. A line cannot beat both endpoints. Taking the maximum over all subsets preserves that upper bound. The script evaluates every endpoint, then checks the observed result against a 0.0001 grid.

The analysis does not alter previous clicks, screen decisions on earlier histories, labels or predictions. Corrections that change which cues exist, new encounters, recovery on a later interval and models using other inputs lie outside this bound.

## Replay

Use Python 3.10 or later. From this branch set `S19A` to the unmodified [Assayag, Gero, Paradise and Diamant table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). The script checks its SHA-256 and reconstructs the cohort using sorted click times and a backward history scan. Bisection of conditional survival recovers the parent baseline, follow and mirror losses to the reported precision.

```sh
python -I -B experiments/offbeat_bound.py "$S19A" > ob.txt
diff -u experiments/offbeat-bound.txt ob.txt
```

Credit the Dominica Sperm Whale Project for the field recordings, [S19A contributors and limitations](../SOURCES.md#s19a-retagged-deployment), @dKosarevsky for [the first-return study](https://github.com/dKosarevsky/whales2human/blob/90828940cc0a2ca8d02816ed6f3f4488f777a433/experiments/offbeat-reply/plan.md) and [T-2524](https://github.com/DenisSergeevitch/whales2human/pull/2524) for the echo flags. No individual rows or recordings distributed.
