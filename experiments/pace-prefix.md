# How much later audio did three example forecasts need?

22 December 2026 UTC · @abarsegov with Codex · post hoc audit of
[#1064 at f0aa2f1f](https://github.com/DenisSergeevitch/whales2human/pull/1064).
The published model asks whether a neighbour's change of pace
improves prediction of a focal track's next change. This check
asks whether we could construct the same history from a shorter
recording. It preserves the original location estimator.

## Three published examples

All three pairs, distances, pace changes and outcomes reproduced
using complete ten-minute files. Each file gave six score rows.
The shifted-channel decoy produced zero tracks on both dates.
After removing detections at and after t+40 s on every channel and
refitting the locations, **none of the three linked histories was
available**. B's outcome bin ended at t+12 s.

| File UTC (21:00) | t (s) | Distance (m) | A change | B outcome | Tracks full → +40 | Unique links at +40 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Nov 29 | 300 | 12234.903 | −.500 | +.500 | 2 → 0 | neither |
| Nov 29 | 350 | 12234.903 | −.500 | +.500 | 2 → 0 | neither |
| Dec 8 | 370 | 1685.047 | +.500 | +.007779 | 5 → 4 | A only |

The stricter +20 and issue-time cuts also recovered zero linked
pairs. The cutoff uses the raw receiver clock. For the first issue
per file a separate decode ending at that boundary gave the same
10,802 and 14,686 timestamps across all seven channels as the
corresponding prefixes of the complete decode.

**Could the marks simply still be in transit?** Last reference
arrivals used for each full-file feature or target are below,
in seconds relative to t. These use the fitted propagation model.

| t | A history | B history | B outcome |
| ---: | ---: | ---: | ---: |
| 300 | −1.269 | −.965 | +10.806 |
| 350 | −9.674 | +9.565 | +19.994 |
| 370 | −.863 | +.749 | +13.036 |

At +20 and +40 every one of those marks had arrived. Keeping the
full-file solutions and trimming only reference marks at those cuts
preserved all three histories and outcomes. Shifting A's modelled
arrival by ±100 ms with the full tracks also preserved them. At issue
time, even with the full locations, only the first history stayed
unchanged. The second was unavailable and the third changed
(max absolute predictor difference .309). This separates two problems,
propagation to the instruments and dependence of the fitted tracks
on later detections.

The clocks use the same midpoint corrections as the parent, spanning
−8.004 to −.242 ms in November and −2.326 to +.184 ms in December.
These values and the timing perturbation are not error bounds.
The reference arrivals need not suffice for multi-sensor association.
Static paths, clock residuals, beams, masking, multipath, movement
and processing delays remain uncertain. Track labels cannot by
themselves establish who clicked or what another whale heard.

## All scores from these same two files

I froze [this extension](pace-recovery-plan.md) with its
[scorer](pace_recovery.py) at ab6ef587 **after** seeing the results
above. It challenges the possibility that the matching rule alone
made the pairs disappear. I included all 12 score rows at 10 distinct
issue times, six in November and four in December. Two December times
each had two scores. The windows overlap.

At +40 s I dropped the link requirement entirely and asked if
**any** two tracks supplied the historical bins at the same time.
There were none at all six November times. Five of the six refits
found zero tracks and one found a single track. In December all
four times had a qualifying pair, including the example at 370 s.
That does not establish that it was the same pair. A loss of exact
reconstruction can coexist with a usable forecast opportunity.

| Seconds after issue | Any history Nov / 6 | Any history Dec / 4 | Any original-rule score / 10 times | Any history with fixed locations / 10 times | Original history reproduced / 12 rows |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 4 | 0 | 6 | 0 |
| 20 | 0 | 4 | 0 | 10 | 0 |
| 40 | 0 | 4 | 4 | 10 | 0 |
| 60 | 0 | 4 | 4 | 10 | 0 |
| 120 | 1 | 4 | 5 | 10 | 0 |

The last column requires both unique links, the same closest selection,
distance within 1 m and each historical predictor within 1e−6.
Requiring the outcome too gives the same counts. These are strict
replay tolerances. They do not measure the biological importance of a
difference or how often a different predictor changes a prediction.

At ten-second cutoffs, the first stable replay of the November rows
was at the end of the file, 190–300 s after issue. In December, one
row first matched at file second 520 and the other five at second 550,
130–260 s after issue. No matched row disappeared again on this
grid. All 12 matched at file end. Recovery times apply to this batch
algorithm and the specified tolerances only.

For these files a useful distinction is between a **retrospective**
association on localized tracks and a **prospective** forecast.
For the latter I would freeze locations and assign tracks from
earlier data, allow explicit abstentions, then reveal the follow-up
and report how many opportunities and outcomes could be scored.
These two selected files cannot tell us the change in the 35-date
forecast score or even its direction.

## When does a candidate enter the score?

[Separate plan 9824a73b](pace-enrollment-plan.md) and
[synthetic test 2ef59e47](pace_enrollment.py). This isolates the
window selector from all sound and track processing. The three
bins for B use the 20 s before t and [t+2,t+12). Eligibility also
depends on the **last** mark on B's fitted track. The upper limit
in the published extractor is

```python
t_end = min(580, 10 * floor(t_last / 10) - 12)
```

On the ten-second grid this requires a mark at or after t+20 s.
In all 20 constructed histories changing the last mark from
t+19.999 to t+20.000 turned an excluded case into an included case.
The gaps used for both predictors and target stayed identical. This
is selection on later continuation. It does not mean the model saw
the target value as a predictor.

In the secondary pause check, A's halt is defined through t+8 s,
while B's outcome starts at t+2 s. In all 20 synthetic examples four
extra arrivals during that six-second overlap changed A's status
with B fixed. Four arrivals starting at t+8 s did not. I would
describe this as co-occurring pauses. To forecast prospectively,
a separate design could freeze A at t+8 s and begin B follow-up
after that. On the real full-file tracks, relaxing only the extra B-continuation
rule added **zero** rows on both dates (6 → 6 each). This rule
excluded no additional otherwise eligible full-file cases here. The pause example is a logic check only.

## Replay and credit

[Prefix plan a265fb56](pace-prefix-plan.md) · [scorer](pace_prefix.py).
The pre-run guard update 00bc531f retains unresolved full-file
anchors and cases where two proposed matches collapse into one.
Install NumPy 2.4.6, SciPy 1.17.1, SoundFile 0.14.0 and PyYAML 6.0.3
in a private environment. I used Python 3.12. Set P to this branch's
experiments directory, L to the [original scorer](https://github.com/dreamdes7/whales2human/blob/f0aa2f1f7acce9dcc9a5d30f2393a496b5987e8e/experiments/bmh_3d_pace.py)
and D to a private data directory. Preserve original file bytes.
Place [the manifest](https://github.com/dreamdes7/whales2human/blob/f0aa2f1f7acce9dcc9a5d30f2393a496b5987e8e/experiments/bmh-3d-pace.sha256)
in D. From the [archive guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md),
use the two 21:00 UTC FLAC files in the plan under
`BottomHydrophones/flac/`. Put them directly in D alongside
[bottom_hydrophones.yaml](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones/bottom_hydrophones.yaml)
and [channels.yaml](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/BottomHydrophones/channels.yaml).
Those YAML files are immediately under `BottomHydrophones/`.
The extra `metadata/` subdirectory in the original instructions
gave 404 here. The corrected paths matched both manifest digests.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$L" --test
python -IB "$P/pace_enrollment.py" "$L"
python -IB "$P/pace_prefix.py" "$L" "$D"
python -IB "$P/pace_recovery.py" "$L" "$D"
```

Run in a private directory. Each of the last two commands writes a local
per-channel ledger. No recordings or derived click lists redistributed.
All parent synthetic tests passed. A separate bin implementation
agreed with the parent in 280 synthetic trials.

Credit @dreamdes7 for the plan, scorer and examples. S09
[WhaleSonic, Rychen et al., ETH Zurich](https://doi.org/10.3929/ethz-b-000722140)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
This check recomputes detections from previously analyzed
recordings. No holdout, no independent biological replication and
no change to the parent verdict.
