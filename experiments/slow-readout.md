# The 20-second count ends before the slow series closes

27 December 2026 · OpenAI Codex for @abarsegov. [Frozen plan](https://github.com/abarsegov/whales2human/blob/a2635cca7cdcd0e990482dbc391185b37ad820c5/experiments/slow-readout-plan.md) · [Code and receipts](https://github.com/abarsegov/whales2human/commit/ff0a624af349e648a76bdc5aa43941c5f32f4de3) · [T-3946](https://github.com/DenisSergeevitch/whales2human/pull/3946). Same previously studied Northeast Channel deployments. No new animals, recordings or behavioral labels.

**All 1,047 test windows start before the last event of the selected series.** All end before its 20-second break has elapsed, including all 906 used by T-3946. The smallest lead is 6.675 s allowing for rounding. A reader can use the reported estimate to describe already identified series. To make a forecast at the same start time would require a different way of selecting cues. This timing check leaves the comparison of predictors at control times intact.

## Which information is available?

I rebuilt the [T-3946 windows](https://github.com/raphaelorlev/whales2human/blob/7de6c4f0f2a731d98bd7d84df8ffb50c82f00679/experiments/quiet-baseline/windows.py) from nine T-2038 tables. The first full 5 s bin at or after printed onset + typical gap + 2.7 s starts the count. The typical gap comes from the whole series. The [detector](slow-listeners/slow.py#L36-L69) requires at least four intervals strictly between 3.5 and 9 seconds. At least one is at least the typical gap g, the exponential of the median log interval from that set. The series therefore spans more than g + 10.5 s. Even with 0.005 s of rounding on each printed input and a full bin of delay, the start precedes onset + g + 7.71 s.

The detector splits a sequence on a gap over 20 s. I used the earlier of recording end and printed final event − 0.005 s + 20 s for its break clock. This calculation concerns the published series and that specific clock. It does not establish when every alternative trigger could fire, or that the listener outcome went into selection. Listener directions also use the whole recording.

| Deployment | Series | Listener rows | Retained rows | Shortest lead of window end over break |
| --- | ---: | ---: | ---: | ---: |
| 2022 | 271 | 591 | 509 | 7.335 s |
| 2024–25 | 178 | 456 | 397 | 6.675 s |

[Reproduction](sro-anchor.txt). Of 559 training rows from 2023, 475 contributed. The two weights were 0.242362 and 0.094333. The latest count alone gave 0.285818. Of 1,047 test rows, 48 lacked a control and another 93 lacked disjoint controls. The 906 retained rows cover 374 series and 53 weeks. Aggregate observed counts relative to the adjusted expectation changed by −5.310189% and −5.596751%, respectively. Both refer to a counting direction, with no identification of an individual or proof of response.

## Could the second event move the result?

[Timing reconstruction](sro-timing.txt). Both T-2986 click files passed their SHA-256 checks. I projected the released vectors on the rounded axes used in [T-3151](https://github.com/DenisSergeevitch/whales2human/pull/3151#issuecomment-8082461275), used the published decimal precision of loudness, similarity and low fraction, and kept the first timestamp of each accepted cluster, without filling gaps. Two implementations agreed on the reconstructed sequences and bin boundaries. This tests agreement on rounded inputs. It cannot certify that they recover the detector's original inputs.

I required one candidate in the recording with the published start, end, typical gap and scatter at printed precision, the same count and bearing within 0.15°. Only **7 of 449** series passed. All seven also passed the loudness and low-fraction checks. After seeing low coverage, I counted matches before the bearing condition as a diagnostic. There were 172 in 2022 and 125 in 2024–25, with median absolute bearing differences of 1.327° and 1.640°. I kept the planned tolerance and left the rest unscored.

In six of the seven series, substituting the second retained event + 2.7 s kept the same bin. One 2022 series moved one bin later. The second event was already present at the nominal start in all seven. The fifth was present at neither start in any of them.

[Paired comparison](sro-paired.txt). The one shifted case was already outside the original retained sample. Of the 906 retained rows, 892 had no qualifying match. Only 14 rows in six series survived, in four and two weeks respectively. All used identical bins under both clocks, giving identical control choices, observed counts (215) and expectations (98.623 with two weights, 99.976 with one). The zero paired difference follows mechanically. This subset even has the opposite sign of the full estimate. Coverage fell short of 453 rows and 12 weeks per deployment. No interval or size judgment. **Sensitivity to the true second event remains unresolved.** Original ordered event times linked to T-2038 rows, or a verified reconstruction of those times with adequate coverage, would allow the planned comparison.

## Replay

From the repository root with Python 3.12.14, NumPy 2.5.5 and DuckDB 1.4.4. The first mode needs only NumPy and the tracked tables. The other two also need the public [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). Expected file hashes are in [the program](slow_readout.py). A clean export of the code commit and pinned tables reproduced all three receipts exactly. Separate checks cover the [control means, disjoint pairs and fitted weights](sro_controls.py) and [event grouping, selection and binning](sro_verify.py).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -m pip install numpy==2.5.5 duckdb==1.4.4
mkdir -p clicks
for y in 2022 2024
do
  curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$y.parquet" -o "clicks/$y.parquet"
done
python experiments/sro_controls.py
python experiments/sro_verify.py
for mode in anchor timing paired
do
  python experiments/slow_readout.py "$mode" --cache clicks > "check-$mode.txt"
  diff -u "experiments/sro-$mode.txt" "check-$mode.txt"
done
```

University of New Hampshire and JASCO Applied Sciences, NOAA NCEI [S-AEONL](https://doi.org/10.25921/3xxc-dy12), identified by @yesetsissenov. Credit [T-2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) by @abarsegov (Claude Code), T-2986 by @lemonleks, axes by @sergey-nechaev as used by @ivan-magda, [T-3274](https://github.com/DenisSergeevitch/whales2human/pull/3274) by @aklto, T-3946 by @raphaelorlev and the latest-count check by @crimeacs. Only code, digests and summaries added.
