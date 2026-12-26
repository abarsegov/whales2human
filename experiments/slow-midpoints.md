# Where are the clicks between slow marks?

26 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory response to [T-3642](https://github.com/DenisSergeevitch/whales2human/pull/3642). [Midpoint plan](https://github.com/abarsegov/whales2human/blob/a944e046e93b0dbcb5ab970ce4498f216d11363d/experiments/slow-midpoints-plan.md) · [reconstruction](slow_midpoints.py) · [independent count](vm_recount.py) · [output](slow-midpoints.txt). Earlier work had identified the 38 cases and the effect of dropping them. I tested the timing of detected marks without scoring the whale's next movement.

**The released click list shows no concentration of nearby marks halfway between the slow ones.** Of 1,542 distinct gaps, four had a detection within 50 ms of the middle and 10° of the tracked direction. Equally wide windows 150 ms before and after had four and seven, and at 300 ms had ten and five. With equal dates, the central hit rate is 0.412% against a 0.562% mean for the four flanks. The difference is **−0.150 percentage points**, against a required +20. Only 2 of 22 dates had a positive difference. It stays negative after removing any one date. No trajectory has hits on half its gaps. In particular, the result survives omitting 26 May 2020 (−0.157 points).

## Which marks counted?

I rebuilt the [parent cohort](https://github.com/codeproger/whales2human/tree/4efcb0e523c31b20e45f4644eeff8f677c972124/experiments/next-way-elsewhere) of 1,909 forecasts at seven places, 1,344 with follow-up. The public anomaly index also contains unscored cases and a separate duplicate-neighbour flag. I required a reported slow interval and follow-up. Of 38 such forecasts in 26 files on 23 days, 30 were from Virginia Canyons, six from the second Gulf of Maine site and two from Cape Hatteras. The focal track alone was slow in seven, a neighbour alone in 14, and both in 17.

All 38 pairs of reported intervals matched using only the click list up to each forecast. Following the same peak assignment and loudest-first 0.3 s exclusion, 57 slow references correspond to 47 distinct file-cutoff-track choices and 42 tracks. None of the overlapping thinned lists differed within their shared span. Keeping at least ten distinct 1.4–2.1 s gaps within 30 s bins leaves 41 tracks in 25 files on 22 days. Forecasts, gaps and tracks are correlated. No animal count is implied.

The probe returns to the original T-2986 detections in the same bin, before thinning and without the tracker's height or loudness cuts. An event of that direction accepted by the tracker could itself split the gap, so the narrowest comparison is partly constrained by construction. Extending to 10° also searches for discarded and misassigned events. The central rate is zero below 2.5° and 0.106% at 5°. Allowing **any** direction gives 26.11% against 25.11% at the flanks. Four tracks reach at least half by that unrestricted measure. One raw central detection serves multiple tracks with unrestricted bearings and none at 10°. A mark from elsewhere on the array does not identify a missing click.

## What can this test detect?

Weight each gap equally within a track, tracks equally in a file, files equally in a UTC day and days equally. A second implementation agrees on the eligible set, all 7,710 primary decisions and aggregation. At fixed tracks, adding detections 6° away within 30 ms of the midpoint with probability 0.25 gives a mean increase of 24.84 points and passes all 200 trials. Using an identical incidence mask but a random choice among the five windows gives −0.06 points and passes 0/200. These are checks on the probe after selection. They do not estimate the ability to recover sound missing before the table was created.

If an upstream detector drops every second click completely, a true 0.85 s train can look exactly like a 1.70 s train. This check cannot rule that out or assign a species. It narrows one explanation for a small, influential subset of the direction study. It does not change that study's inconclusive verdict.

## Does the early rhythm place later marks on a precise clock?

[Separate plan after the midpoint results](https://github.com/abarsegov/whales2human/blob/4b2345492941a3297831f6b50eb457a0bafba447/experiments/slow-clock-plan.md) · [timing code](odd_train_clock.py) · [output](slow-clock.txt). Of the same 42 tracks, 39 had enough marks on both sides of this split in 23 files on 21 days. Use each track's earliest selected window. Fit one period (1.400–2.100 s at 1 ms steps) and phase on its first two occupied half minutes. Thin each side of the split separately and leave out 300 ms at each bin edge. Retain 1,027 early and 904 later marks. There is no further adjustment on later bins. Track selection already used later information, so this tests timing retrospectively.

**No track passed.** At most 30% of any track's later marks fell within 50 ms of a predicted tick, against a required 70%. Counting ticks directly agreed with computing the remaining fraction of each cycle. The rule also required ≥50% of predicted ticks matched and ≥30 points over each phase shift. Equal weights as above give the following percentages of later marks matched.

| Subset | Tracks | Predicted | −¼ cycle | +¼ cycle |
| --- | ---: | ---: | ---: | ---: |
| All | 39 | 5.52 | 5.54 | 5.56 |
| Virginia Canyons | 35 | 5.12 | 5.48 | 6.06 |
| 26 May 2020 | 7 | 3.59 | 6.35 | 3.56 |
| Without that date | 32 | 5.62 | 5.50 | 5.66 |

Permuting gaps within bins and refitting gave zero passing tracks in all 99 panels. On 30 panels with an inserted 1.5–2 s clock, 10 ms Gaussian jitter and 20% deletions on the same bin supports, the date-weighted pass fraction ranged from 95.24% to 100% (median 100%). The check would see a clock that precise. Variable intervals, motion, multipath arrivals, intermittent clocks and mixed tracks remain possible. Neither experiment identifies the source. The decisive next input is a time-aligned acoustic excerpt before click detection, with the exact detector settings, including a comparable ordinary train in the same recording.

## Replay and credit

Run from this branch with Python 3.10.10, NumPy 2.2.6 and PyArrow 19.0.1 as tested. Use a fresh external scratch directory `$D`. The fetch command obtains the parent revision without switching branches. The directory selection keeps only metadata and published forecasts from it. Each of the five release files is digest-checked before filtering to authorized historical recording IDs and times. These checks use no audio, future movement values, author-assigned whale IDs or echo flags.

```sh
parent=4efcb0e523c31b20e45f4644eeff8f677c972124
git fetch --no-tags https://github.com/codeproger/whales2human.git "$parent"
mkdir -p "$D/base" "$D/clicks"
git -c core.autocrlf=false archive "$parent" experiments/next-way-elsewhere/forecasts experiments/next-way-elsewhere/inputs.csv experiments/next-way-elsewhere/odd-trains.csv experiments/whale-minutes/recordings experiments/whale-minutes/recorders.csv experiments/whale-minutes/days.csv experiments/adeon-coupling-files.csv experiments/silent-neighbour/left-out.csv | tar -x -C "$D/base"
python -B experiments/slow_midpoints.py "$D/base" "$D/clicks" cohort
for n in AE22023-705 HAT2018-381 VAC2018-506 VAC2018-510 VAC2019-510
do
  curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$n.parquet" -o "$D/clicks/$n.parquet"
done
python -B experiments/slow_midpoints.py "$D/base" "$D/clicks" > "$D/vm.txt"
python -B experiments/odd_train_clock.py "$D/base" "$D/clicks" > "$D/vp.txt"
diff -u experiments/slow-midpoints.txt "$D/vm.txt"
diff -u experiments/slow-clock.txt "$D/vp.txt"
```

Credit the ADEON and AEON teams at the University of New Hampshire and JASCO and the NOAA archive. See [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) by @lemonleks for the [click tables and source terms](https://github.com/codeproger/whales2human/blob/4efcb0e523c31b20e45f4644eeff8f677c972124/tools/whale-minutes.md), and @codeproger for the forecast lists, anomaly index and tracking rule in T-3642. We applied the T-1545, T-1863 and T-3112 exclusions. No redistribution of pulse tables or sound.
