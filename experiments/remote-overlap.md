# Which annotated listeners carry the first two seconds of the remote shortage?

Exploratory follow-up to [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056), 21 December 2026 UTC. The question is whether the same pattern appears when each distinct click sequence in a sheet is counted once and when the inferred listener's own codas never overlap. The original finding was known before all three plans. These are checks on the same observations.

## What is repeated?

[#579](https://github.com/DenisSergeevitch/whales2human/pull/579) and [#1033](https://github.com/DenisSergeevitch/whales2human/pull/1033) had already counted 78 extra rows. I get the same 78 by comparing complete ordered numeric click tuples within each sheet, before time conversion. The same row numbers survive when matching on #1056's parsed times.

| Workbook | Rows | Exact pairs | Distinct | Rows with no copy |
|---|---:|---:|---:|---:|
| CETI23-037 | 80 | 38 | 42 | 4 |
| CETI23-224 | 97 | 40 | 57 | 17 |

The other 31 sheets have no exact duplicates. Keep one row per tuple, including all unmatched rows. Keeping the last copy instead of the first gives the identical event design. I rebuilt listener groups from the retained calls.

Of 74 overlapping pairs of own rows across the original inferred groups, 39 are exact copies. This counts **all pairs**, whereas #1056 reports 69 overlapping adjacent pairs. Another four pass a partial match screen, leaving 31 others. No own/cue repeat passes. An overlap means positive time shared between the spans from first to last click.

Across all annotations, eight nonidentical pairs match at least four clicks one to one within 5 ms and cover ≥80% of the shorter row. No additional equal-length trains with ≥4 clicks match throughout within 10 ms. On the same waveform the local peaks for matched times in all 78 exact and eight partial pairs agree within 0.2 ms. This is a consistency check with overlapping search windows. Moving the second row by either 25 ms produces zero matches on those overlap candidates. Partial matches stay in the analysis. None of this identifies a whale.

## Does the original decision change?

**No under either correction.** The time window is [0, 2 s) since a cue ended. O counts starts with a recent cue. E is the sum, at each observed event, of the fraction exposed in that listener's risk set at the same elapsed time since its own last end. R counts exposure in expectation under rotated cue clocks. Fitted hazard ratios (HR) also adjust for other and own activity. Bounds are encounter jackknife intervals. Encounter IDs come from file numbers, with letter suffixes grouped. True independence is uncertain.

| Input | Groups / encounters | Events | O / E | R | HR (95% interval) | Gain in nats/event | Positive* |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 27 / 15 | 192 | 20 / 33.030 | 53.78 | 0.437 (0.230–0.832) | +0.02033 | 5/6 |
| 1,106 distinct rows | 24 / 15 | 188 | 20 / 32.363 | 52.41 | 0.448 (0.238–0.841) | +0.01916 | 5/6 |
| Both files out | 21 / 13 | 177 | 19 / 29.516 | 48.43 | 0.486 (0.248–0.952) | +0.01184 | 4/5 |

\* Leave-one-encounter-out gain positive among encounters with ≥10 events. The pooled gain includes all scored events. These are conditional risk-set comparisons, using listener groups inferred from entire recordings. They do not demonstrate advance identification of the next caller in a live stream.

In order, median odd/even pulse discrepancy was 0.00548, 0.00548 and 0.00544 ms (186, 180 and 163 calls), below 0.02. All three clear the coverage and volume rules. Removing the largest encounter, CETI23-203, gave cue coefficients −0.718, −0.689 and −0.590. Each original lower-tail rotation test gave p = 0.002, the smallest possible with 499 draws. Each version regenerates offsets with the original seed. I checked shifted exposure at every observed start by direct comparison and verified the decision against the individual criteria. The two changes are exploratory sensitivities, with no extra independent tests implied.

## Dependence on internally overlapping groups

Originally 19 of 27 groups had internal overlap. Those groups supply 120 events and 9 vs 19.1665 starts, 78.0% of the pooled shortfall E − O. A 100 ms minimum produces the same groups. This share measures concentration, not the proportion attributable to an error. Removing all recordings containing an affected group leaves 34 events on just two encounters.

As specified in [the repeat plan](remote-repeat-plan.md), the 39/74 exact copies demote blanket group removal to a stress test. Even after collapsing copies, 15 of 24 groups still overlap. The narrower screen flags a group with >100 ms of overlap containing at least two clicks per train, all combined adjacent spacings >15 ms and different train lengths or at least one corresponding gap differing by >2 ms.

| Groups left | Events | O / E | R | HR (95% interval) | HR range dropping one encounter |
|---|---:|---:|---:|---:|---:|
| Original, no overlap (8) | 72 | 11 / 13.863 | 24.19 | 0.719 (0.362–1.428) | 0.551–0.883 |
| Distinct, no overlap (9) | 72 | 11 / 13.863 | 24.35 | 0.719 (0.362–1.428) | 0.551–0.883 |
| Original, narrow screen removed (22) | 146 | 16 / 23.111 | 39.37 | 0.556 (0.286–1.080) | 0.403–0.629 |
| Distinct, narrow screen removed (19) | 142 | 16 / 22.444 | 38.01 | 0.576 (0.310–1.071) | 0.426–0.629 |

Each subset reuses its parent's rotation offsets. Rebuilding retained risk sets gives the identical design. No new p-values. Excluding all overlapping groups misses **both** minimums (100 events and R ≥30), retains less than half the shortfall and fails the planned robustness requirement. Even the narrower exclusion widens the interval across 1. Long and busy groups have more chances to overlap. The data still point toward fewer starts, but they cannot separate a behavioral effect from errors in assigning calls to whales.

## Replay

Use [the S62R source and conditions](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s62r-remote-codas). Credit Project CETI, the Dominica Sperm Whale Project and University of Haifa, Guy Gubnitsky and Roee Diamant. Keep the [33 WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) and [33 sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) under DATA/Remote/ with original filenames. No source data included.

P1056 contains [remote_shortage.py and paired-opening.sha256](https://github.com/lemonleks/whales2human/tree/febfb20514019865979b5bd50ab9d45d878c13eb/experiments). P465 contains [own_cycle.py](https://github.com/Takexito/whales2human/blob/82356744f9dd2a83442171f62051976493ed624e/experiments/own_cycle.py). All inputs checked by SHA-256. Tested with Python 3.12, numpy 2.3.5, scipy 1.16.3, soundfile 0.13.1, xlrd 2.0.2.

```sh
python -I experiments/remote_overlap.py P1056 P465 DATA
python -I experiments/remote_repeat.py P1056 P465 DATA
python -I experiments/repeat_replay.py P1056 P465 DATA
```

In sequence, [group exclusion](remote-overlap-plan.md), [repeat classification](remote-repeat-plan.md), [full rule replay](repeat-replay-plan.md). The scripts print per-group diagnostics, overlapping pairs that pass the narrow screen, paired row numbers and the decision inputs. The tag comparison is a [separate measurement check](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7926445405).
