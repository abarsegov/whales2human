# How much sooner might the next hunt start?

22 December 2026 · @abarsegov with OpenAI Codex · Independent sensitivity analysis of [@kateryna-che's T-1643](https://github.com/DenisSergeevitch/whales2human/pull/1643) on the same observations. [First plan](https://github.com/abarsegov/whales2human/blob/ffe62f902816303db101906ac3deba04d2f6a840/experiments/pause-limit-plan.md) and [follow-up plan](https://github.com/abarsegov/whales2human/blob/37e33cc0a3c15d07f6091012ccd31730b0f4c3ce/experiments/pause-scale-plan.md) state which results were already known.

**The four dates together give no clear sign that a whale resumes clicking sooner after companions buzz more.** The estimated change in the pause was −0.47%. On these 57 hunts the reported exclusion of a uniform 7.2% shortening survives two ways to preserve the order of hunts. The numerical limit depends on which dates are represented. After removing the Norwegian date, even a 10% shortening remains compatible with both rotation tests on the capped outcome.

## What changed across the checks

For nine tagged whales, the pause runs from the end of one hunt's usual clicks until the next hunt starts. It includes travel and any intervening silence. Median 14.25 min, two pauses capped at 60 min. The companion cue uses up to the final 40 min of the first hunt with a five-second guard. It averages available companions' excess feeding buzzes per ten hunting minutes relative to their other hunts at similar phases. As in T-1643, adjust for the focal whale's own excess buzz rate and hunt duration, with a separate intercept per focal whale. The phase correction can use later hunts on the same day. This is a retrospective association.

The first entry in each pair below rotates each whale's cue history independently. The second uses a common shift fraction per date. The unit is **+1.40426 buzzes per ten minutes**, one pooled within-whale SD on all 57 hunts, held fixed throughout this table. Tails are one-sided probabilities under each rotation reference for testing the specified shortening. The first rejected reduction is the first grid point at or below .05.

| Panel | Hunts | Fitted pause change | Tail at 7.226% | Tail at 10% | First rejected reduction |
|---|---:|---:|---:|---:|---:|
| All | 57 | −0.47% | .0445 / .0257 | .0153 / .0115 | 7.23% / 5.82% |
| Omit sw03_253 | 43 | −1.14% | .0856 / .0617 | .0352 / .0313 | 9.06% / 8.15% |
| Omit sw18_140 | 43 | +1.06% | .0240 / .0091 | .0092 / .0036 | 5.82% / 3.92% |
| Omit sw19_241 (Norway) | 38 | −2.67% | .2826 / .2529 | .1885 / .1488 | 16.47% / 15.21% |
| Omit sw21_215 | 47 | −1.34% | .0400 / .0488 | .0185 / .0248 | 7.23% / 7.23% |
| Equal weight per date | 57 | −0.55% | .0919 / .0375 | .0332 / .0130 | 9.06% / 6.76% |
| Equal dates, omit Norway | 38 | −2.53% | .2940 / .2608 | .2083 / .1571 | 17.72% / 15.63% |
| Drop the two capped pauses | 55 | −0.71% | .0112 / .0123 | .0029 / .0068 | 5.35% / 5.35% |
| Drop both and omit Norway | 36 | −1.02% | .1260 / .1558 | .0473 / .0838 | 9.97% / 12.63% |

- The 19 Norwegian hunts supply 63.25% of the sum of squares of the adjusted companion cue, and 23.46% of the squared residuals of the full fit. This describes the concentration of information in the sample. It cannot distinguish a site difference from the range of cues or the particular whales sampled.
- Without Norway, the within-whale SD drops to 1.04170. Recalculating the increment on those 38 hunts gives first rejections of 12.63% / 11.31% per smaller increment. Using a common increment therefore widens the difference. Dropping capped pauses conditions on the outcome and the references then disagree at 10% without Norway.
- On all hunts the shorter-direction tails against zero are .465 / .428. Failure to exclude a larger response on a subset supplies no evidence for that response. The limits concern a constant log change in capped pauses under assumed rotations. They give no bound on an individual whale, uncapped pauses or a new date. No evidence establishes hearing or causation.

## Calculation and verification

The original 1,999 shuffles (seed 2, added-one tail) first reject at log reduction .075, tail .0445. For the alternative references, retain chronological adjacency among **selected** hunts with wraparound. Enumerate all 10,560,000 independent shifts, then integrate a shared uniform fraction U per date with shift floor(n U) for a whale with n retained hunts. This gives 8,640 combinations on the full panel, weighted by the lengths of the intervals between consecutive fractions k/n. Relative order within a date need not match actual clock time. Both references assume invariance under their respective shifts, which is uncertain for trends or shared conditions. Exact enumeration removes sampling error from the reference calculation only.

For a hypothesised shortening of 1 − exp(−a), add a times the standardized cue x to log pause y. Count the upper tail of the partial t statistic including ties, keeping the adjusted outcome fixed. The grid goes from 0 to .595 in .005 steps. After centring by whale, let M project off the two controls. For rotated cue u, the t ordering matches the ordering of (Mu)′ M(y + a x) / ‖Mu‖. Its slope is at most ‖Mx‖, the observed slope. Each rotation can therefore leave the upper tail at most once. Compare the crossing counts with direct counts. For the shared rotations a separate least-squares implementation checks the tails including the adjacent grid points within 1e−7. The fixed-unit analysis also checks coefficients against a direct fit with whale indicators. Date indices 0 through 3 in the logs follow the omission rows above.

## Replay

From this fork's `experiments` directory use Python 3.12, NumPy and rdata 1.1.0 with its dependencies. Point D to your own directory with `clall.txt` ([S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Tiago A. Marques and the original tagging and annotation teams) and `Supplementary_data.Rdata` ([S160W](../SOURCES.md#s160w-norway-2019-paired-tags), Paul J. Wensveen and colleagues, 3S). Obtain each from its source under its own terms. No recordings or row data are redistributed. Only the four primary dates are used, including the 2019 baseline mask. This leaves the separate 2017 control outside the replication.

```sh
set -eu
: "${D:?Set D to the directory containing the two source files}"
U=$(mktemp -d)
base=https://raw.githubusercontent.com/kateryna-che/whales2human/4dd59f4b040c095f80f7d775f886f38f98d633b1/experiments
for file in stay-for-food/stay_for_food.py companion-stop/companion_stop.py silence-or-schedule/silence_or_schedule.py down-again/down_again.py
do
  mkdir -p "$U/$(dirname "$file")"
  curl -fsSL "$base/$file" -o "$U/$file"
done
python -I pause_limit.py "$U" "$D"
python -I pause_scale.py "$U" "$D"
```

The scripts verify the four upstream Git blobs and both data digests. rdata may warn about R date/time classes and return their underlying numeric values. The source code uses the numeric seconds. Compare [BP-01 output](pause-limit-output.txt) and [BP-02 output](pause-scale-output.txt) after those warnings. See [enumeration](pause_limit.py), [independent regression](rotation_check.py) and [common increment](pause_scale.py).
