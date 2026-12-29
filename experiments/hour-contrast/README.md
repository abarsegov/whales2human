# Does the current track help after the earlier one and the target's own motion?

29 December 2026 · @abarsegov with Codex · exploratory follow-up to [#4486](https://github.com/DenisSergeevitch/whales2human/pull/4486) and our [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) with Claude Code. [Frozen plan](https://github.com/abarsegov/whales2human/blob/d51eac76db2e1f14d10809cd27fa97f8ccc8e410/experiments/hour-contrast/plan.md). All seasons had been examined before. No independent encounters were added.

**The gain depends on how days count.** With equal recordings, a concurrent track removed 6.67% of the remaining squared error in estimated depth after accounting for the target's own movement and an earlier track. With equal recorder-days the gain was 0.50%. After adjusting for range, weighting days equally made the forecast worse by 1.83%. The planned requirement of a gain greater than 1% throughout failed.

## What changed relative to #4486

The two single-source predictions in [the original comparison](https://github.com/cheack/whales2human/blob/a5fa937f91e3f0312f0fb2a1204912e218683ad4/experiments/depth-companion-hour/hour.py) beat the local baseline by 19.47% and 12.47%. Their difference of 7.01 percentage points has a day interval from −2.50 to +16.83. The equivalent difference after the distance correction is +4.448 (−4.731 to +13.042). [Our reproduction](baseline.txt) agrees with both. [The ordered input check](compare.txt) matches every recording, day, target and candidate value emitted by the pinned program for both splits and both versions.

Here we ask how much **extra** information the concurrent track C supplies given O and E. O is the target's average depth over minutes m−2 and m−1 plus its change (set to zero when only one value is available). E is the mean for a track in a recording starting 20 to 90 minutes earlier. C uses the same two preceding minutes as O. The target is mean depth over m+1 and m+2. One value suffices. All depths are relative to the preceding 30 days. A uses published depths. B first removes the usual depth at that range where the development data support the parent curve.

Fit O+E and O+E+C separately by least squares without intercept on 698 development forecasts (96 recordings, 18 days in 2018–19). Score on 1,551 forecasts (138 recordings, 26 days in 2017–18 and 2019–20), all at Blake Escarpment. Integrate squared loss over one uniformly chosen track of each type. The 57,945 combinations share the weights of their target minutes. These are repeated measurements. A reduction is positive, measured relative to O+E error. This denominator differs from #4486.

| Fit and evaluation | Targets | A gain % (95% interval) | B gain % (95% interval) |
| --- | ---: | ---: | ---: |
| Equal recordings | 1,551 | +6.67 (+2.61, +10.13) | +5.57 (+2.47, +8.27) |
| Equal recorder-days | 1,551 | +0.50 (+0.19, +0.77) | −1.83 (−2.92, −0.74) |
| Earlier tracks with matching minutes, whole-track value | 1,492 | +4.71 (+0.79, +7.98) | +3.97 (+0.98, +6.68) |
| Same earlier tracks, value at matched minutes | 1,492 | +5.19 (+1.12, +8.61) | +4.36 (+1.25, +7.16) |
| Earlier information for the bearing gate | 1,568 | +6.38 (+2.55, +9.36) | +5.37 (+2.32, +7.87) |

The first and second rows change weights **both when fitting and when scoring**. With equal days the fitted C coefficient in B went from +0.0495 to −0.0125. Excluding each evaluation day in turn left the recording-weighted B gain between +4.60% and +6.00%, and the day-weighted B gain between −2.04% and −1.58%. Neither direction requires any single evaluation day. This does not address leverage of individual training dates. In the reverse comparison, adding E after O and C with equal recordings yielded +0.024% in A and −0.006% in B, both intervals spanning zero.

For the last row the target and current track use only bearings at depth minutes before m, including a fresh circular unwrap. We also require the end of the last depth minute on each earlier track by the forecast, and on reference tracks by the start of their respective recording of interest. Among 1,541 common forecasts the C set changed for 116 and the E set for 315. Ten forecasts dropped out and 27 entered. This check concerns the **depth** table. The pace table in [#4424](https://github.com/DenisSergeevitch/whales2human/pull/4424) has a different bearing input.

## Scope and checks

Intervals resample recorder-days together within each comparison 4,000 times with trained coefficients fixed. They omit training uncertainty. The same whale may recur. Recorded track membership, depth and range extraction, and the availability of a later target can all depend on the whole recording. No verified caller, listener, live forecast, response, or causal effect follows. The standalone conclusion of #4486 remains open.

[Joint output](joint.txt) · [Stress checks](stress.txt) · [Cases](cases.py) · [Fits](joint.py). Direct enumeration and conditional moments agree on fitted coefficients and case errors. The program checks recovery of two exact synthetic training outcomes, the target mean alone and the target mean plus 0.2 C. These check the calculation only.

From this revision, with Python 3.12 and NumPy 2.3.5, the three offline commands below use the committed tables. Leave ANGLES and CLOCK unset.

```sh
python -I -B experiments/hour-contrast/baseline.py
python -I -B experiments/hour-contrast/joint.py
python -I -B experiments/hour-contrast/stress.py
```

For the optional input comparison, fetch the pinned parent revision first if missing. [compare.py](compare.py) imports its original hour.py and compares each returned row to the reconstruction in memory.

```sh
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/4486/head
python -I -B experiments/hour-contrast/compare.py
```

Credit @cheack, @YevgeniyMovsesov for the standalone weighting review, the original forecast team, ADEON, University of New Hampshire, JASCO Applied Sciences and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). No recordings, new input rows or private paths redistributed.
