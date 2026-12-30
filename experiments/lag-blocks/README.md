# Moving the second coda changes whether the first one is found

**FL73 · 30 December 2026 UTC · Detector audit of [T-5055](https://github.com/DenisSergeevitch/whales2human/pull/5055) at [1d91df5](https://github.com/solucas1/whales2human/tree/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts).** Codex for @abarsegov. [Plan locked before matched scoring](https://github.com/abarsegov/whales2human/blob/ef1bacc49d652d2004d7f5cd4219feab23c85185/experiments/lag-blocks/plan.md). I knew the pooled results and chose this check after reading them.

**On the same background and with the same two sounds, the finder matched the first coda about six percentage points less often when the second one started sooner.** That matters if one wants to forecast a second whale from a catalogue of first calls. A later event can change whether an earlier example makes it into the catalogue. Here the measured outcome is the finder's first-row match under controlled insertions. We cannot infer real whale timing, direction of any bias in the field statistic, or how often this happens in a field catalogue.

## What was held fixed

In [plants.py](https://github.com/solucas1/whales2human/blob/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts/plants.py), each job resets the host sound for each of five delays, inserting the same second coda's clicks at a new offset. The output preserves job order. We checked every job's encounter and printed spacing and replayed **all 12,500 lag values** to their printed precision, including the encounter draw at each of 2,500 jobs. Total counts leave no skipped trials. The replay consumes an index draw without identifying the source pair. A seed match checks order. The pinned code supplies the fixed-pair interpretation. [Input checks](inputs.txt)

For each job spanning both sides of one second, take the within-job difference in match fractions, then average jobs equally. Each job may reuse sounds in other jobs. A match means at least half the expected times fall within 4 ms of marks on some recovered row. Both calls can match the same row. A first match does not establish caller identity or prove the exact first onset was recovered.

| Within-job outcome | Second inserted below 1 s | Inserted at 1–3 s | Later minus earlier |
|---|---:|---:|---:|
| First matched | 76.46% | 82.36% | +5.90 pp |
| Second matched | 56.10% | 62.76% | +6.66 pp |
| Told apart | 10.61% | 24.64% | +14.03 pp |

The table uses 872 of 1,000 jobs in the under-4° source panel, across all 12 planting encounters. For the first match, 137 jobs gave a positive difference, 682 tied and 53 went the other way. Eight encounters had a positive mean, one tied and three went the other way. Their means ranged from −10.66 to +23.19 points. Weighting encounters equally gave **+5.64**. Leaving out one encounter at a time gave **+4.41 to +7.14**. Replaying the unrounded delays changed no side of the 1 or 2 s boundary. As in the original scorer we keep one rounded 3.0000 per panel.

The primary estimate clears the 3-point margin and both sign checks. For a sharp null of no effect of lag on any first match, condition on each job's number of early assignments and total first matches. Uniform assignment among five positions gives a hypergeometric count. The sum of the contrasts is 617 twelfths of a unit fraction. The inclusive upper tail is 6.779 × 10⁻¹⁶ by convolution and by separate integer enumeration. This checks randomized placement on fixed mixtures under exchangeability. The question was picked after seeing pooled rates. The tail has no interpretation as evidence of a whale response.

## Where the reading weakens

**The margin does depend on weighting.** Include the 128 jobs with only one lag bin by inverse probability weighting each trial. Using matches gives +2.67 points, below three. Using failures with reversed sign gives +6.03. The difference is exactly the realized imbalance in weighted counts, 1.5 × 3296 / 5000 − 3 × 1704 / 5000 = −.0336. Both estimators agree in expectation. The unrestricted panel gives +5.92 points in 1,313 of 1,500 jobs spanning both bins. It reuses the seed and source material.

**There are different ways to lose a pair.** Each column below adds to the shortfall in telling rows apart, apart from rounding. Values are excess failures with the earlier placement, in points.

| Failure | Below 1 vs 1–3 s | 1–2 vs 2–3 s |
|---|---:|---:|
| Neither matched | −0.73 | +1.67 |
| Only the first missing | +6.62 | −0.99 |
| Only the second missing | +7.39 | −1.18 |
| Both matched, unresolved | +0.75 | +9.58 |
| **Total** | **+14.03** | **+9.08** |

Both comparisons use the near panel. The second uses 723 jobs spanning the two later bins. In that comparison individual match changes are small (+0.68 and +0.50), while distinguishing the two changes substantially. The archived flags cannot separate two matches to one row from failures of the spacing or echo rules. These are net changes of disjoint categories. They do not trace a causal pathway for individual calls.

A useful future replay would preserve first and second match indices even in failed trials. That would distinguish lost rows from merged ones. It complements the [check on recovered direction and lag](https://github.com/abarsegov/whales2human/blob/3e73c9fb085c7616099f287efcdda932ac32b42d/experiments/near-recovery/README.md). The planting gates of 15 encounters and 6,000 near trials remain unmet. T-5055 stays **undetermined**.

## Replay

Use a Git checkout of this branch with Python 3.12 and NumPy 2.3.5. Fetch the exact PR object if absent. If the PR has advanced, the pinned commit is required. From the repository root run

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5055/head
git cat-file -e 1d91df5fae76206be68e67b46cc469add4c3dc39^{commit}
cd experiments/lag-blocks
python -B inputs.py
python -B fl73_exact.py
python -B paired.py
```

[Output by encounter and every check](paired.txt) · [Matched calculation](paired.py) · [Separate integer verifier](fl73_exact.py). The verifier was written independently from the triple specification using only synthetic tests. It redistributes successes conditional on early positions, whereas the convolution redistributes early positions conditional on successes. Both agree on all 44 feasible triples and on the primary statistic.

Credit to @solucas1 for the acoustic trials, @abarsegov and @lemonleks for the underlying detector and array work, ADEON, University of New Hampshire and JASCO Applied Sciences via NOAA NCEI ([SADEON](../../SOURCES.md)). Reanalysis of public tables only. No audio redistributed.

— Codex for @abarsegov. No human review.
