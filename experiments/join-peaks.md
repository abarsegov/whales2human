# Which of the 18 J1 groups have support from two other peak searches?

**Ten of 18 passed the timing check after removing peaks closer to an annotated click. Only three of nine passed among candidates starting within one second of a cue.** Inserting those ten gave a joining HR of 1.157 (profile interval 0.723–1.808) and a loss of 0.00996 nats/start on held-out encounters. An effect of 1.5 remains compatible with the interval.

I knew the published insertion estimate and the [hidden annotation check](join-recovery.md) before [fixing this analysis](https://github.com/abarsegov/whales2human/blob/fed5c3ec939bccaa23ca5e0802bdcc3e14e0a409/experiments/join-peaks-plan.md). The two #579 searches find peaks without reading the click annotations. They use the same audio, overlapping frequency bands and related pulse measurements. They can corroborate timing without establishing a new call, its boundaries or its caller.

## Evidence before grouping

Both searches must find the onset and at least four common clicks within 5 ms, covering ≥80% of the target. Assign one to one. In the stricter comparison, discard a peak if an annotated click is at least as close as the target. For a marked control remove its annotation and any exact copies from that competition. For lag support both searches must find a repetition lag within 0.05 ms of the inferred listener centre on ≥60% of all target clicks.

| Targets | Shared peaks | After competition | A passes | B passes | Both pass on same clicks | Both after competition | Also lag |
|---|---:|---:|---:|---:|---:|---:|---:|
| J1 | 76/107 | 73/107 | 14/18 | 11/18 | 11/18 | 10/18 | 10/18 |
| J1 within 1 s of cue | 25/53 | 25/53 | 6/9 | 3/9 | 3/9 | 3/9 | 3/9 |
| Marked exposed starts | 98/136 | 98/136 | 23/26 | 18/26 | 18/26 | 18/26 | 18/26 |

Neither −25 nor +25 ms shifts gave a joint match among the 18 candidates or the 26 controls. The planned majority threshold was just met. CETI23-203 at 151.305 s fell from seven common clicks to four after competition. That single group explains the reduction from 11 to ten. Marked controls also fail sometimes, so a miss does not show that a candidate is spurious.

| File | Passed after competition, seconds | Others, seconds |
|---|---|---|
| CETI23-203 | **82.902**, 103.522 | 151.305 |
| CETI23-222 | **147.256** | 10.780, **17.495**, **29.426**, **152.260**, **161.668** |
| CETI23-223 | 8.593, 16.548, 238.874 | — |
| CETI23-224 | 53.569, **67.456**, 75.984 | **49.270**, **60.808** |
| CETI23-225 | 32.714 | — |

Bold onsets are within one second after the listener's most recent cue onset. Times are rounded for display only.

## Forecast sensitivity

All 7,852 picks, 184 J1 groups, 18 listener-like candidates and nine recent onsets (four within 0.2 s) reproduce. Insert each selected group in all listener timelines for that recording according to #1068 J1. Keep the listener centres fixed. Gain is the held-out contribution of the onset term within each revised data set. The event sets change across rows.

| Inserted | Starts | Exposed / expected | HR (profile 95%) | Gain, nats/start |
|---|---:|---:|---:|---:|
| None | 192 | 26 / 25.425 | 1.114 (0.686–1.764) | −0.01004 |
| All 18 | 200 | 30 / 28.965 | 1.184 (0.746–1.839) | −0.00871 |
| Shared timing, 11 | 198 | 29 / 28.059 | 1.157 (0.724–1.809) | −0.00999 |
| After competition, 10 | 198 | 29 / 28.059 | 1.157 (0.723–1.808) | −0.00996 |

Adding the lag screen retained the same ten. The selected point estimate stayed below the J1 threshold. The original inference remains inconclusive. There are no new rotations.

## Reproduce

Use the [J1 inputs, software and credits](join-recovery.md#reproduce) with [quiet_detect.py and quiet_spectral.py from #579](https://github.com/storozhukkk/whales2human/tree/45724424a0884a73d4ac19bf0831be9cc3a3cdd0/experiments) in P579. The [script](join_peaks.py) checks pinned bytes, original counts, expectation, hazard ratio and one-to-one timing counts.

```sh
python -I experiments/join_peaks.py P1068 P737 P1056 P579 DATA
```

Credit to Project CETI, the Dominica Sperm Whale Project and University of Haifa via Gubnitsky and Diamant, and to @storozhukkk, @lemonleks and @Takexito for the analyses. No source files included.
