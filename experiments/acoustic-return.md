# Can an acoustic alarm help predict the next wearer start?

22 December 2026 UTC · @abarsegov with Codex · follow-up on
[#908](https://github.com/DenisSergeevitch/whales2human/pull/908)
and [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085).
[Plan 9f5462d7](acoustic-return-plan.md) · [scorer](acoustic_return.py)
· [onset models and independent recount](blind-start.md).

**Neither transferred rule passed on both dates.** The nonfocal
classifier produced no timely alerts on 20 May. The more successful
detector of *any* start gave a gain on 20 May, with a much smaller,
clip-sensitive gain three days later.

## Fixed return opportunities

Every 200 ms from 1.2 through 7.8 s after a marked wearer start,
while waiting for the next one, forecast a new start in the next
200 ms. Compare waits at the same elapsed time within each clip.
Condition on the observed number of hits. The score is the negative
log probability of the actual subset, divided in aggregate by the
number of marked returns. Positive savings favor adding the alarm.

The original #908 result reproduced on both dates. In 1,839 steps
and 82 returns on 20 May the waveform-supported *marked* alert
saved .037926 nats per return. In 1,678 steps and 51 returns on
23 May it lost .010465. The new test keeps those 11 clips and
waits, replacing the added cue by an alarm trained on the other
date. It keeps the same 1.5 multiplier for a peak 200–800 ms before
issue, with the upper endpoint excluded. The detector needs at most
30 ms after its peak, leaving at least 170 ms before issue.
The comparison weights, never the classifier, use annotated wearer
history. The full base model additionally knows recent nonfocal click
activity. The pace-only comparison removes that activity.

| Grid ms | Alarm | Baseline | May | Flagged steps / hits on them | Gain vs baseline | vs older | vs future | Min vs baseline | Min vs older | Min vs future |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | nonfocal | base | 20 | 0 / 0 | 0.00000 | 0.00000 | 0.00948 | 0.00000 | 0.00000 | 0.00438 |
| 0 | nonfocal | base | 23 | 103 / 9 | 0.00243 | 0.00713 | 0.08216 | -0.00658 | -0.00029 | 0.06548 |
| 0 | nonfocal | pace | 20 | 0 / 0 | 0.00000 | 0.00000 | 0.00988 | 0.00000 | 0.00000 | 0.00426 |
| 0 | nonfocal | pace | 23 | 103 / 9 | 0.00992 | 0.01615 | 0.09045 | 0.00031 | 0.00665 | 0.07170 |
| 0 | any | base | 20 | 59 / 20 | 0.05513 | 0.05687 | 0.13524 | 0.04408 | 0.04618 | 0.11953 |
| 0 | any | base | 23 | 105 / 8 | 0.00217 | 0.00604 | 0.06348 | -0.01141 | -0.00363 | 0.03880 |
| 0 | any | pace | 20 | 59 / 20 | 0.06183 | 0.06376 | 0.14287 | 0.05028 | 0.05260 | 0.12597 |
| 0 | any | pace | 23 | 105 / 8 | 0.01079 | 0.01547 | 0.07099 | -0.00386 | 0.00692 | 0.04461 |
| 5 | nonfocal | base | 20 | 3 / 0 | 0.00000 | 0.00027 | 0.00744 | 0.00000 | 0.00000 | 0.00192 |
| 5 | nonfocal | base | 23 | 90 / 8 | 0.00112 | 0.00096 | 0.07222 | -0.01376 | -0.00838 | 0.04592 |
| 5 | nonfocal | pace | 20 | 3 / 0 | 0.00000 | 0.00021 | 0.00808 | 0.00000 | 0.00000 | 0.00208 |
| 5 | nonfocal | pace | 23 | 90 / 8 | 0.00933 | 0.00992 | 0.08218 | -0.00676 | -0.00138 | 0.05404 |
| 5 | any | base | 20 | 59 / 18 | 0.04704 | 0.04796 | 0.12289 | 0.03433 | 0.03544 | 0.10464 |
| 5 | any | base | 23 | 105 / 8 | 0.00217 | 0.00604 | 0.06348 | -0.01141 | -0.00363 | 0.03880 |
| 5 | any | pace | 20 | 59 / 18 | 0.05364 | 0.05458 | 0.13108 | 0.04040 | 0.04153 | 0.11176 |
| 5 | any | pace | 23 | 105 / 8 | 0.01079 | 0.01547 | 0.07099 | -0.00386 | 0.00692 | 0.04461 |

Minima delete one clip with fitted alarms fixed. The past control
uses peaks 2.2 to under 2.8 s old. The future control uses peaks
0.4 to under 1 s ahead and is only a diagnostic. No timing model
passed the required comparisons on both days.

At grid zero the nonfocal model's 13 / 137 alarms anywhere in the
scored clips were near 2 / 33 nonfocal onsets, 9 / 70 other marks
and 2 / 34 unmatched sites. The any-start model's 133 / 131 alarms
were near 43 / 32 nonfocal onsets, 85 / 85 other marks and 5 / 14
unmatched sites. An alarm can affect several steps or none. On 23 May, step 27 in sw143a clip 5 was the largest loss
for the nonfocal cue over the full base. Step 23 in clip 3 was
the largest loss for the anonymous cue that date.

## Which alarms supplied the apparent advantage?

After seeing those gains, I fixed [a decomposition](alarm-attribution-plan.md)
with [code 9ffa5053](alarm_attribution.py). For evaluation only, classify
each anonymous alarm by worksheet marks within 5 ms of its peak.
Retain the actual alarm time. Keep each step's multiplier capped at
1.5. In these sets no flagged step combined categories. No eligible
flag matched a focal onset or had an ambiguous class. A new focal
onset would itself end the current wait.

| May | Matched class | Steps / hits | Saved alone | Saved without | Mean contribution |
| --- | --- | ---: | ---: | ---: | ---: |
| 20 | Nonfocal onset | 56 / 20 | +.056348 | −.001242 | +.056360 |
| 20 | Interior mark | 0 / 0 | .000000 | +.055131 | .000000 |
| 20 | Unmatched | 3 / 0 | −.001242 | +.056348 | −.001230 |
| 23 | Nonfocal onset | 68 / 6 | −.007567 | +.009463 | −.007429 |
| 23 | Interior mark | 24 / 1 | +.005463 | −.003405 | +.005520 |
| 23 | Unmatched | 13 / 1 | +.003968 | −.002022 | +.004081 |

Contributions average each category's incremental score over every
order of adding categories. They sum to the full gain before rounding.
They differ from gains in isolation because waits compete within
each risk set.

On **20 May**, removing the nonfocal-onset flags erased the gain.
On **23 May**, those flags alone hurt. The small positive score
came from interior and unmatched peaks. Both directions held on
the shifted grid (nonfocal alone +.048260 / −.007567). The largest
zero-grid contributions to each date's mean came from sw140b clip 11
(+.018575) and sw143a clip 7 (+.009330). The latter exceeds the
entire 23 May gain. Sw143a clip 3 contributed −.010475.

Compared with the original #908 detector-supported annotation,
on 20 May the two flags shared 56 steps with 20 hits. The anonymous
rule removed 121 steps with five hits and added three with zero.
Averaging both orders of replacement gives +.018386 from removals
and −.001181 from additions. On 23 May they shared 71 steps with
six hits, removed 11 with zero and added 34 with two. Contributions
were +.002332 and +.010305. These contrasts condition on the same
recorded targets. They do not identify a receiver or rule out
changes in noise, group activity, labeling or coverage.

## Reproduction and limits

Use [the onset replay](blind-start.md) with [#908 files.sha256](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256)
beside Q. The [source roster](early-sound.md#reproduction)
requires all 30 worksheets, 19 decoded FLACs, and the inputs for
the #1085 cohort. The other eight listed audio files are not needed.
An initial run stopped on a worksheet lookup using split private
directories. Fix 65ab0bd7 resolves the S04 directory directly.
No data rule or forecast changed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$P/acoustic_return.py" "$Q" "$M" "$L" "$D"
python -IB "$P/alarm_attribution.py" "$Q" "$M" "$L" "$D"
```

A separate grouped polynomial calculation reproduced the parent
normalization, with direct enumeration for groups up to size 12.
Erasing peaks not already available at least 170 ms before issue
leaves the forward alarm flags fixed. Same-tag times and role labels
remain assumptions. The annotation screen can use the complete
recording. Repeated waits, clips and views need not be independent.
Only two previously examined dates were available.

Credit @khakhulin for the baseline and pulse rule, @lemonleks for
the cue roster, Gubnitsky et al. (2025) and the Dominica Sperm
Whale Project for S04. [Sources and terms](https://github.com/DenisSergeevitch/whales2human/blob/023357f0ecd5d4b54523b7243603e59d0e185938/SOURCES.md).
No sound, individual trajectories or annotation files redistributed.
