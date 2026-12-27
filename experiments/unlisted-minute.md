# A mark on the other recorder did not improve the two-minute forecast over an older mark

UM-01 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [frozen plan](https://github.com/abarsegov/whales2human/blob/84a2ac45fd32580b583164d755a954cbd63ebae2/experiments/unlisted-minute-plan.md) · [all counts and scores](unlisted-minute.txt)

**Only five ascents contributed a recent mark.** On the paired Dominica tags, B had no qualifying dive in the next 120 s on any of the 39 eligible ticks with a listing on A in the latest minute. The same zero held on all 158 ticks with a listing on A one minute earlier. Reducing the forecast after a recent listing helped slightly compared with leaving it unchanged, but the earlier rule did better. These results give no reason to prefer the latest minute or infer that a whale delayed a dive in response to a sound.

## Which forecasts changed?

[The original #3737 calculation](https://github.com/DenisSergeevitch/whales2human/pull/3737) samples at listed completions. I reproduced its 225 matches, 83 misses, zero crossings and 11 ascents. Here a clock issues a forecast every ten seconds during eligible shallow periods, even when the instant of a previous completion was ineligible. This also differs from [#1577](https://github.com/DenisSergeevitch/whales2human/pull/1577) by requiring **no completion listed on B in the latest minute**. A pools all other tags on the date. Nothing establishes silence, caller identity, reception or the completeness of either list.

A positive forecast target is a crossing to at least 30 m within 120 s followed by 30 s at or below that level with at least 10 m additional descent. All 5,851 forecasts had full follow-up, so both preplanned bounds equal the observed gains. Counts are forecast times. One descent can give many positives. Recent and earlier columns can overlap.

| Date code | Scored | Positive | A in last 60 s | A in preceding 60 s | Recent ascents | Gain vs unchanged | Gain vs earlier |
|---|---:|---:|---:|---:|---:|---:|---:|
| 078 | 309 | 60 | 0 | 0 | 0 | 0 | 0 |
| 090 | 2,286 | 118 | 18 | 99 | 3 | +0.000001284 | −0.000005306 |
| 091 | 860 | 135 | 21 | 21 | 2 | +0.000055278 | −0.000063853 |
| 119 | 1,176 | 165 | 0 | 38 | 0 | 0 | −0.000000063 |
| 133 | 1,220 | 97 | 0 | 0 | 0 | 0 | 0 |
| Total counts and equal-date gains | 5,851 | 575 | 39 | 158 | 5 | +0.000011313 | −0.000013844 |

The unchanged probability came from a fixed logistic regression on movement from both sides, older listings and B history. Each competing rule multiplied it by 2/3 in its own time window. Positive gains mean smaller mean squared probability error for the recent rule. When the target is always zero on changed ticks, the reduction automatically helps by 5q²/9 for an original forecast q. The earlier rule covered different ticks and a larger total of q². Its advantage does not establish a preferred biological delay. Dropping any one date kept the gain against the earlier rule negative, between −0.000017305 and −0.000001342.

Only five nonoverlapping 150 s follow-ups remained on the recent side, three on 090 and two on 091. Keeping just the first tick per ascent gave zero positives and mean gains over unchanged of +0.000018215 and +0.000880042 on those dates. Both dates were in the same held group. Repeated wearers FORK and TBB and consecutive 090/091 connect four dates, leaving 133 as the second group. No recent marks qualified there. The gain missed the required 0.0001 against both comparators and the second group lacked the required five ascents. The check for transfer therefore failed. This is exploratory reuse of known tags. A new test needs separate encounters with recent marks, verified sources and recorded follow-up, including departures.

## Reproduction

The [scoring script](unlisted_minute.py) checks parent file digests and calls the pinned reader to check the data. A [second implementation](minute_check.py) enumerates each issued tag, clock, ascent, flag and outcome. Agreement was exact. Boundary examples, past-only recomputation of flags and sampled movement features, changing held outcomes, and a separate Brier calculation passed. Replaying from the committed files reproduced all 19 output lines.

Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3. Set CSV to [Assayag et al. S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) (separate reuse terms unclear) and MAT to the directory with the 11 PRH files for 119ab, 078abc, 090ab, 091ab and 133ab from [Jacobs et al. S06 v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Additional MAT directories can be passed after the first. Credit to the Dominica Sperm Whale Project and to @ormeilu for the parent reader, synchronization and pressure rules. No raw data included. From this branch in Bash use

```bash
ref=5378c7244e29f10709829c55cbcb980944d37f5b
git fetch --no-auto-maintenance https://github.com/ormeilu/whales2human.git "$ref"
mkdir -p ../listing-parent
git -c core.autocrlf=false archive "$ref" \
  experiments/listing-motion/recount.py experiments/listing-share/inputs.sha256 \
  experiments/behaviour-labels/deployments.csv tools/s06.py | tar -xf - -C ../listing-parent
python -B -E experiments/unlisted_minute.py ../listing-parent "$CSV" "$MAT" > minute.log
diff -u experiments/unlisted-minute.txt minute.log
```
