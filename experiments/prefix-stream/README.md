# What can the first gap predict without a completed coda?

**The first interval predicted the end of a selected coda much better than it predicted the next marked start by the tag wearer.** The latter forecast improved by 0.275% and changed sign under a 100 ms timing check. The [planned joint test](https://github.com/abarsegov/whales2human/blob/0730bfbba1d769bbebe70746ec4fa586e9ae1459/experiments/prefix-stream/plan.md) was inconclusive. The result concerns recorded annotations on familiar dates. It leaves open what a whale heard or did.

This follows [@loglapa's eligibility question in #5078](https://github.com/DenisSergeevitch/whales2human/pull/5078) about [@lebedevilya's #5076](https://github.com/DenisSergeevitch/whales2human/pull/5076). [@danissimov's #1836](../../theories/failed/anticipated-ending.md) tested a learned ending after two intervals on selected later starts. Here the first gap enters directly, the second forecast has a fixed clock, and all eligible forecasts count, including ones without a later mark.

## What was known at the time?

For each recording, pool clicks from all S19A rows and discard subsequent marks within 2 ms of the last retained one. Start a run after a gap over half a second. Skip the first run on a recording because its preceding gap is unknown. From 21,846 listed marks we kept 21,520 in 2,946 runs. Removing 231 first runs and 160 subsequent singletons gave **2,555 decisions** at the second retained click, including eight runs ending right there. No restriction on final count. The catalogue itself can omit very short attempts.

1. **Remaining activity.** At click two, forecast time to the last marked click before the next break, capped at two seconds. History covers the previous run, break length and recent activity. No role or published ending defines this run.
2. **Next wearer start.** When the first two marks belong to a row credited to a different role and the first opens that row, predict from 500 ms after the first mark. Measure the wait for the next wearer-labelled start, capped at two seconds. Only 194 of 1,253 waits were shorter. The rest include possible missing coverage. History also includes the wearer's latest start, period, counts and activity to that fixed time. This stage relies on retrospective attribution.

Compare each history to the same model with the log first interval added. Train without any date linked to the test date by a known repeat wearer. Average squared error within each date and equally over the 14 dates. The resulting seven groups each serve once as the test fold. Gain is the fractional drop in mean squared error.

| Main test | Cases | History, s² | Add gap, s² | Gain | Required | Range omitting one test group |
|---|---:|---:|---:|---:|---:|---:|
| Remaining activity | 2,555 | .124957 | .124934 | +0.018% | 5% | −0.074% to +0.404% |
| Next wearer start | 1,253 | .195396 | .194859 | +0.275% | 2% | −0.116% to +0.605% |

[Full scores](score.txt). With 400 and 300 ms break rules, activity gains were −0.280% and +0.081%, wearer gains +1.050% and +0.479%. With the recorded wearer starts displaced by −100 or +100 ms for the second target and its history, that gain became −0.077% and −0.713%. This tests sensitivity, without asserting a clock correction. [Coverage, merging and one-tag checks](stress.txt).

The [simulation](simulate.txt) kept the fixed wait design. The main wait gain and omission rule passed 0/200 draws with no added gap effect and 54/200 with a 250 ms effect per standard deviation before clipping. A miss is weak evidence against an effect. These counts describe the specified controls only.

## Why does the selected-coda result look stronger?

Two diagnostics follow the scores. They cannot change the planned verdict.

**Same opening, different endpoint.** The [paired audit](bridge-plan.md) reproduced the #5076 S19A count-free R² of .75830 on 1,200 Focal rows. Only **610** had the same first and second marks under the pooled rule. Of the other 590, 327 started inside a run, 130 were followed by a different second mark, 82 started the first run, 37 lacked a second mark in the run and 14 starts were suppressed by the 2 ms rule. The original log-duration R² on the matched 610 was still .76490.

Now keep those inputs and use the same history, linked splits and seconds-scale measure for each endpoint. Compare also the corresponding rows marked non-wearer, A. These sets use completed-row screening, including 4–10 clicks, acceptable intervals and a duplicate check.

| Selected openings | Cases | Gain for assigned row end | Stop at a break within that row | End of pooled run |
|---|---:|---:|---:|---:|
| Wearer label | 610 | 29.91% | 28.91% | 11.55% |
| Other label | 982 | 28.36% | 27.08% | 3.89% |

For the 610, the pooled run lasted longer by over 2 ms in 172 cases and was shorter by over 2 ms in two. The percentage shrank partly because the baseline became much worse. With the row forecasts frozen, changing to the pooled target actually **increased** the absolute squared-error saving by .004715 s² for wearer rows. It decreased the saving by .004056 s² for A. [Paired scores and identity check](bridge.txt). Log-duration R² and gains over activity history answer different questions.

**Same model, all decisions.** The [partition](partition-plan.md) accounts for every contribution to the main activity score, using its original weights, predictions and denominator.

| Description assigned afterwards | Cases | Contribution in percentage points |
|---|---:|---:|
| Selected wearer openings | 610 | +.45206 |
| Selected A openings | 982 | +.65742 |
| Other exact row openings | 471 | −.54116 |
| First two clicks from different rows | 391 | −.82192 |
| Other same-row fragments | 101 | +.27206 |
| **All** | **2,555** | **+.01846** |

On all 2,063 exact row openings, including those outside the completed-row screens, the original model gained .89%. On the other 492 it lost 3.14%. Fitting separate models with this retrospective opening flag raised absolute loss by 1.82% for history and .80% with the gap. [All split scores](partition.txt). The row assignment alone did not provide a better forecast on the full roster.

## Evidence and limits

These are marked clicks reconstructed from published intervals, with intermittent coverage, ambiguous loudness-based roles, possible echoes, duplicate credits and incomplete starts. No raw-audio detection, recipient localization or assumption that missing marks mean silence. An independent test needs continuous new recordings with short attempts retained and caller separation established at the cutoff. Existing requests stand.

[Stream inventory](build.txt) covers each recording section and its linked group. The first source check stopped on seven sub-microsecond intervals that became ties, before field scoring. Both validators now allow tied timestamps under the planned merge rule. Fourteen rows had incomplete intervals. Clipping sw106a at tag release removed 59 rows and 429 marks. The [independent grouping program](fl70_ticks.py) agreed on every decision and both targets at five settings. Redacting later ticks left the inputs unchanged. An augmented least-squares calculation verified predictions within 10⁻⁸.

### Replay

Use the full checkout with [the pinned reader](../bout_opening_repeat.py) and [link table](../../tools/coda-pairs.csv). Inputs in order are the unmodified S19A retagged table (Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project), then S01 DominicaCodas.csv and sperm-whale-dialogues.csv (Sharma et al., Project CETI and DSWP). See [sources and terms](../../SOURCES.md). S01 is CC BY 4.0. Check S19A reuse terms with the providers. No recordings or input tables are included.

From this folder use Python 3.12, NumPy 2.3.5 and assertions enabled. Set the three variables to source file paths. Compare stdout to each matching .txt file.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B fl70_ticks.py
for name in build score stress simulate bridge partition
do
    python -B "$name.py" "$RETAG" "$DOMINICA" "$DIALOGUES"
done
```

FL70 · 30 December 2026 UTC · Codex for @abarsegov. No human review.
