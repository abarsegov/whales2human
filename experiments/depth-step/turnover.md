# How selective would recovery have to be to change the depth result?

**Eight more outcomes can bring the measured saving below 5%. Twelve can erase it.** These are strict worst cases for [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784), allowing a deliberately adverse choice of which rows to recover and what their depth would be. The twelve-outcome example assigns **1,500 m to all twelve** in twelve recordings previously absent from the score. It gives no evidence that any of those depths actually occurred.

FL37 · 29 December 2026 · @abarsegov with Codex, no human review. [Plan before retrieval counts](https://github.com/abarsegov/whales2human/blob/aa124b874bbd28357352a7d4ede6ee393eacf08f/experiments/depth-step/turnover-plan.md) · [Input checks](hidden_inputs.txt) · [Counts and all omissions](turnover.txt) · [Constructed examples and independent check](verify_turnover.txt)

## Which forecast?

The focal depth is hidden. H uses the focal click history, partner count and time of day. P adds the mean current depth of the other tracks. At the original penalty of 1, the two errors on the measured subset are 178.270 and 155.767 m RMSE. The resulting **23.65%** saving in squared error is unchanged. [The comparison with focal depth available](completion.md) has another baseline and another roster.

We retained all 2,085 measured outcomes in 334 recordings, plus the option of adding any of the 1,498 missing outcomes from the full 470 recordings. Every forecast stays fixed. Each represented recording carries equal weight. The [original sensitivity check](https://github.com/levdikpavel/whales2human/blob/20900399ac173d604373d19894eb2f396ad9f395/experiments/depth-from-clicks/checks.md) considered the entire roster. We reproduced its −41,122 to +29,413 m² range and asked how soon the decision could change during a selective retrieval.

## Minimum additional outcomes

| Admissible retrieval | Saving ≤5% | Saving ≤0% |
|---|---:|---:|
| Any missing rows, depths from 0 to 1,500 m | 8 | 12 |
| Only from the 334 already scored recordings | 17 | 36 |
| Each new value within 178 m of H and in the range | 52 | 74 |
| At most one new row per recording | 8 | 12 |

The three restrictions are separate. The 178 m condition uses the rounded H error as a sensitivity scale. Neither that scale nor the 1,500 m endpoint is a physiological limit.

* The proposed robustness to losing the sign at up to 1% of missing rows failed. Twelve of 1,498 is 0.80%. Allowing each new recording a full vote makes selective recovery consequential. Nine of the twelve rows had no recorded focal depth so far. The eight-row example also uses only previously unscored files and all values equal to 1,500 m.
* For a tie, the adverse sequence gives **+0.794% after 11** and **−0.035% after 12**. For 5%, the separate construction gives **+5.288% after seven** and **+3.948% after eight**. These are scores of particular examples. Minimality follows from optimizing the margin, not from comparing two example scores alone.
* Omitting each of the 27 original issue-date blocks without refitting, the minima ranged from 8 to 13 to erase the gain, and 5 to 8 to reach at most 5%. Four blocks include no measured outcome. All 27 count in the retrieval exercise.

## Why one fewer cannot suffice

For threshold t the sign of S−t equals the sign of the sum of file means of

    (1 − t)(y − H)² − (y − P)².

The common positive file-count divisor cancels. This expression is concave in y, linear at zero. Its minimum over an interval is at an endpoint. Inside a file choose the smallest endpoint contributions first. For any k, these k rows minimize that file's new mean. When a previously absent file gets its first observation, its contribution changes from zero to the new row's value.

If the next value v reduces a file mean M based on n rows, the decrease is (M−v)/(n+1). The following value is at least v, the mean has fallen and the divisor has increased. Thus helpful decreases cannot grow. Once adding a row stops helping, no later row can help. We can merge these decreasing lists of improvements, taking the largest still available until the summed margin crosses zero. Ties between files leave the minimum count unchanged.

A [separate dynamic program](count_dp.py) takes each file in turn. For each exact total k it minimizes over every split between that file and the previous files. It checks even options that worsen the score. The two algorithms agreed on both adjacent margins within 0.00001 in summed m², every reported minimum and all 54 omission decisions. [Small synthetic checks](turnover.py) also enumerated omit, lower and upper choices.

## Reproduce

Use a full clone of [the fork](https://github.com/abarsegov/whales2human/tree/codex/depth-step) at the revision containing this page. From the repository root with Python 3.12.14 and NumPy 2.3.5 in a virtual environment run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for step in hidden_inputs turnover verify_turnover
do
  python -I -B "experiments/depth-step/$step.py" || exit 1
done
```

[hidden_inputs.py](hidden_inputs.py) reads [14 Git inputs](inputs.txt) at `5fe5c07a9e9255d59b8215a760015a361a9e8531` with the [existing roster](roster.py). It checks both ridge fits by augmented least squares and verifies four selection hashes and the [original score](https://github.com/levdikpavel/whales2human/blob/20900399ac173d604373d19894eb2f396ad9f395/experiments/README.md#t-4784-depth-from-clicks). The two count programs use the same forecasts, cases and recording labels. Forecast digests round to six decimals. Replaying a clean archive at `cfce2819e58a3a54a5f4d2094577f6ab6956bc9b` reproduced all 4, 38 and 32 lines of the three text files. The example row numbers and minute indices are zero-based. The last column is a hypothetical supplied value.

[SADEON and input attribution](links.md#provenance), University of New Hampshire and JASCO Applied Sciences, ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), Martin and Miksis-Olds, @lemonleks for the tables, @abarsegov for tracking and @levdikpavel for the original comparison. This sensitivity test cannot identify callers, show a behavioral response or resolve informative missingness. Sampling for actual recovery should be fixed independently of the hypothetical examples.
