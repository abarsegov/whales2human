# The added timing ratio was already losing at gap four

27 December 2026 · @abarsegov with OpenAI Codex · [plan before new scores](pacific-ratio-transfer-plan.md) at 172d38eb5 · [T-4022](https://github.com/DenisSergeevitch/whales2human/pull/4022) by @hey-dmitri.

**The local ratio trained on short Dominica codas increased error on long Pacific codas by 0.311 bits per observed gap relative to the prefix forecast.** The disadvantage appeared at a gap position represented in training as well. These are previously studied archives. The test asks about the next annotated interval given that it occurs. It cannot infer whether a whale continues, hears or responds.

## Same model, other archive

We kept the [original counts, bins, smoothing, flat comparison and 16 decoys](short-long-motifs/plan.md). The prefix model uses the latest gap and its ratio to the median of the earlier gaps. Fragment adds its ratio to the immediately preceding gap. The outcome is a five-way class of the next gap relative to the latest one. No future count, type or duration enters the forecast. All probabilities came from the 3,670 four- or five-click S01 training examples. We [reproduced the six losses on all 13 S01 test dates](slx-check.txt) before scoring S02.

Of 24,237 Pacific rows, 36 lacked full dates, 15,223 dated rows had counts outside 6–10 and 51 failed the gap rule. We kept text identifiers and applied the same within-date exact-vector filter as T-4022. After excluding 21 [coarsely measured dates](pacific-steps/README.md), the [primary comparison](slx-primary.txt) covered 19,049 fifth and later gaps of 8,370 codas on 204 dates. Average within coda, then date, then equally across dates. Gains are rival loss minus fragment loss. Positive favors fragment.

| Forecast | Bits per gap | Rival minus fragment, paired date 95% interval | Dates favoring fragment |
|---|---:|---:|---:|
| Fragment | 4.1805 | — | — |
| Prefix | 3.8697 | −.3107 [−.3799, −.2462] | 32/204 |
| Latest gap alone | 3.5779 | −.6026 [−.7465, −.4686] | 31/204 |
| Fixed 90% even | 2.2310 | −1.9495 [−2.2943, −1.6283] | 24/204 |
| Shuffled training gaps | 2.6111 | −1.5694 [−1.8647, −1.2988] | 28/204 |

None met the required .10-bit improvement and positive lower endpoint. At 1,450 positions the ordered three-bin context was absent in training and fragment returned the prefix probabilities exactly. Those cases contribute zero to their loss difference. Date resampling describes heterogeneity on these data. Repeated animals, teams and locations can link dates.

## Was crossing the last training position decisive?

The [paired comparison](slx-position.txt) uses the same long codas at gaps four and five. Gap four exists in five-click training codas, where it is always final. Gap five is outside training. The last column gives the change in prefix-minus-fragment gain from four to five with a paired date interval.

| Long test codas | N | Gap four | Gap five | Five minus four |
|---|---:|---:|---:|---:|
| Dominica | 284 | −.0281 | −.0361 | −.0079 [−.0288, +.0156] |
| Pacific | 8,370 | −.3628 | −.2781 | +.0847 [−.0318, +.2110] |
| Dominica, both nonfinal | 236 | −.0269 | −.0492 | −.0223 [−.0447, +.0043] |
| Pacific, both nonfinal | 5,540 | −.1507 | −.1315 | +.0192 [−.0577, +.0969] |

The paired intervals span zero. This weakens an explanation relying only on the first unseen position. It does not exclude position effects. On the Pacific nonfinal subset, 57 shared three-bin contexts accounted for 99.95% of fourth and 98.68% of fifth gap weight. Using midpoint weights separates the +.01915 change into −.00523 within common contexts, +.02429 from context frequencies and +.00009 from unmatched contexts. The short training set also changes the mix of final and nonfinal predictions. This split cannot identify a cause.

## Challenges

[Stress output](slx-stress.txt). The prefix contrast remained negative when restoring all Pacific dates (−.3401), weighting 17 locations equally (−.3515), omitting each location (−.3450 to −.2923) or considering each size from 6 to 10 separately (−.4375 to −.0532). On the original S01 test roster, applying [T-3074](../tools/coda-pairs.md) second-row exclusions left 253 codas on 13 dates and a gain of −.0545. Removing every linked endpoint left 222 codas on 12 dates and −.0605. No listed training rows were touched. Earlier unlisted copies remain possible. No diagnostic met the joint rule.

## Reproduction

Supply [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) from Sharma et al., Project CETI and DSWP and [S02 Pacific v2](https://osf.io/download/9hwmj/?version=2) from [Hersh, Gero, Rendell, Cantor, Weilgart and colleagues](https://doi.org/10.1073/pnas.2201692119) and the Pacific archive and field teams. See the [ledger](../SOURCES.md#s02-pacific-codas). Both files are verified by SHA-256 and no source rows are distributed.

From this checkout using Python 3.12 with NumPy 2.3.5, replace S01.csv and S02.csv with the two input paths.

```sh
python -I -B experiments/slx_verify.py
for mode in check primary position stress
do
  python -I -B experiments/pacific_ratio_transfer.py S01.csv S02.csv "$mode" > "$mode.out"
  diff -u "experiments/slx-$mode.txt" "$mode.out"
done
```

The [program](pacific_ratio_transfer.py) calls the frozen scorer on truncated sequences. A [second implementation](slx_verify.py) builds independent counts and checks all six losses and bin assignments at every evaluated gap. The first plan commit on this branch reused an existing filename. Before scoring, the original file was restored byte for byte and the identical new plan was saved under its own name.
