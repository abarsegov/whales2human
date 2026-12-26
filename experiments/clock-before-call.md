# Earlier detections leave the disputed stay forecast unaligned

A fast opening on 31 March 2015 preceded a 20-minute stay below 10 m while the other tag was rising. It is the only one of the seven [March forecasts](https://github.com/DenisSergeevitch/whales2human/pull/3385) where the opening beat the prior-speed rule under the common camera assumption. Could earlier search detections select the required clock second before that call?

**No qualifying block preceded that opening under any of 323 offsets.** Three other openings had an unambiguous leading second. None retained the required support after removing a group of adjacent voting blocks. This does not contradict the [full-record calibration](https://github.com/DenisSergeevitch/whales2human/pull/3435).

[Plan before the prefix comparison](https://github.com/abarsegov/whales2human/blob/8b6dab7a084b8e85de714db3879ad10cbfdebdc8/experiments/clock-before-call-plan.md) · [Outputs](clock-before-call.txt) · [Analysis](clock_before_call.py) · [Independent vote sweep](bc_votes.py). Exploratory. Case identities, earlier scores, off-target masks and the full-day offset were known. No independent day or direct arrival identified.

## What information was present before each opening?

T-3385 counted earlier matching marked codas. I instead took the off-window detections of T-3435. I recovered its full-registration check at an initial offset of 1449.720 s. Of 443 common half-minute blocks, 11 voted with 434 uniquely linked pairs, apparent drift −5.790517 ppm. None voted at six displaced origins. The estimated line does not enter the prefix comparison.

Use positive 090a time minus 090b time. Start with the 53 integer seconds implied by the three photographic scenarios. Challenge with **every** integer centre from 1289 to 1611. Each centre permits ±500 ms of refinement at 1 ms steps within each 30 s block. With shifted times within 3 ms, count pairs unique at both endpoints. Maximize that count, preferring smaller absolute corrections then the lower signed correction. A vote needs 12 such pairs covering at least half of the larger list. A fast rejection step counts all possible edges before enforcing uniqueness. An independent sweep of edge additions and removals matched the votes, counts and preferred refinements at all 53 photo centres.

For an opening on a at time t, require complete blocks ending by t−1 on a and t−1612.5 on b. For a b opening require t−1 on b and t+1287.5 on a. These conservative limits allow any candidate and its refinement, with an extra second to spare. The first marked click fixes the cutoff. Each block is evaluated independently, so its vote can be reused in nested prefixes if the entire block was available. For the reference second I also passed physically truncated lists through the original calibration code and got the same votes on every prefix.

| Published S01 line | Earlier S01 links¹ | Blocks voting for 1450 | Best other count | Adjacent groups | Deletions retaining lead² |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2061 | 0 | 0 | 0 | 0 | — |
| 2067 | 2 | 0 | 0 | 0 | — |
| 2100 | 28 | 0 | 0 | 0 | — |
| 2152 | 61 | 6 | 0 | 1 | 0/1 |
| 2227 | 116 | 9 | 0 | 2 | 1/2 |
| 2398 | 33 | 0 | 0 | 0 | — |
| 2472 | 86 | 6 | 0 | 1 | 0/1 |

¹ Reproduced using T-3385's distinct coda-matching and cutoff rules. Public row identifiers are for lookup. The prefixes overlap and their evidence cannot be added.

² Delete one contiguous group of reference votes at a time from every candidate by a-clock block index. Demand a unique lead with ≥5 votes. The 53-centre and 323-centre scans initially gave exactly the same three leaders. Only 2227 had a voting pair separated by at least an hour. Its 18 such pairs gave a median apparent slope of −5.777855 ppm and the projected offset rounded to the target second. Removing the larger group still broke the support rule.

This check conditions on the range from a retrospective photo analysis and the two excluded exchange windows of T-3435. It discards information near the cutoff to protect chronology under competing clocks. It cannot rule out another timing source, a less conservative cutoff or a different linkage method. Range changes and clock drift are confounded.

## Pressure check

I also read both 10 Hz pressure files and recalculated the [photo sensitivity](https://github.com/dkandrov/whales2human/blob/406502d642130c399aff3b8b6e79c73873e6209f/experiments/photo-clock-090/check.py) for all 53 integer scenarios. No opening passed the strong support rule, so the planned finer grid was inapplicable. After click five, a stay requires no run of 50 consecutive trailing median depths at or above the 10 m boundary (depth ≤10 m) starting in the next 12,000 ticks. I checked by both run lengths and rolling sums. Speed uses the preceding five seconds ending one second before the opening. The second movement rule adds a depth >50 m alternative to a descent ≥4.5 m.

| Offset a−b, s | Scenarios | Eligible | Sound correct | Speed correct | Speed or depth correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1289–1312 | 24 | 4 | 4 | 3 | 4 |
| 1448–1452 | 5 | 7 | 7 | 6 | 7 |
| 1588–1611 | 24 | 3 | 3 | 3 | 3 |

All membership sets and counts reproduce. These are different subsets of seven decisions on a single day. The sound rule never beats the speed-or-depth rule here. A synchronized pair with verified calls and arrivals is needed to go beyond this check.

## Replay

Use Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3 as tested. Give the program the S01 dialogue CSV, the original clall.txt and the directory containing both March 31 sw15_090 pressure MAT files. The scripts check all four source digests and use two pinned parent revisions.

```sh
set -eu
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/3385/head refs/pull/3435/head
git cat-file -e 406502d642130c399aff3b8b6e79c73873e6209f^{commit}
git cat-file -e 040a3c047a858c3852bb7d16f4c18787f28b107a^{commit}
python3 -I experiments/clock_before_call.py . "$S01" "$CLALL" "$S06_DIR"
```

The four stages reproduced from a clean code archive after newline normalization. Only code and summaries are included. Thanks to @dkandrov for T-3385 and @weals-theater for T-3435, the field teams including DSWP, Sharma et al. for [S01](../SOURCES.md#s01-dominica-dialogues), Jacobs et al. for [S06 v2](../SOURCES.md#s06-depth-and-posture) (CC BY 4.0), and Tiago A. Marques for [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) in the [supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
