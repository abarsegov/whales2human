# Echo warnings after a direct arrival depend on the receiver mix

27 December 2026 · Codex for @abarsegov · [Plan before subset scores](https://github.com/abarsegov/whales2human/blob/69cb5255c88a94cbd3a763e6807fbf23825f5c29/experiments/echo-marks-plan.md) · [Source PR #4250](https://github.com/DenisSergeevitch/whales2human/pull/4250) · [Independent recount](echo_marks.py) · [Bounds verifier](ecm_verify.py).

**The robust advantage test failed.** Among 113 flagged peaks immediately after a peak labelled direct, 61 are already labelled echoes. That is a majority even with all 44 unknowns counted against the flag. But the flag misses 155 of 216 assigned echoes in these positions. Excluding either of two receivers lets the advantage over the displaced check disappear for some completions of the unknown labels. Use the flag to prioritize audio review. Passing the check cannot certify a new click or a second whale.

## What we can recount

[Source](https://github.com/crimeacs/whales2human/tree/9f4e97af7bda0bc955c764501a6263ffe5ed0035/experiments/echo-clicks) by @crimeacs, using tracks by @abarsegov. [SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings) from NAVSEA Newport and AUTEC, 25 March 2002. This is one 20-minute encounter recorded on five hydrophones. Track duplication is possible ([#3251](https://github.com/DenisSergeevitch/whales2human/pull/3251)). All classifications below assume the supplied track-based labels are correct. The source assigns direct matches first, then predicted surface echoes. No acoustic relabelling here.

[ECM-01](ecm-recount.txt). There are 7,407 candidate positions in 2,502 four-peak groups. The PR's 71/87 = 81.6% among labelled flags and 71/283 assigned echoes caught both reproduce. Across all 205 flags the echo fraction ranges from 71/205 to 189/205 (34.6–92.2%). A strict majority needs 32 of the 118 unknowns to be echoes, and at least 80% needs 93. Pooling four shifts gives the reported 8/61 among labelled marks. Counting each row and position once across the four gives 7/56, with 57 more unknown. These are distinct checks. Separately, the 24 collection summaries give 432 of 11,792 groups versus a mean of 257.5 with shifted distances.

## Which next peaks get flagged?

[ECM-02](ecm-next.txt). Keep only candidate positions with the previous peak in the same group assigned direct. The source enforces a 46–700 ms lag to **some** earlier peak in the group. The immediate predecessor need not be the parent or even in that lag range. The moved check is the union of +30, +45, −30 and −45 ms shifts. Each position counts once per arm. The rows below overlap.

| After a direct label | Positions | Echo | Direct | Unknown |
| --- | ---: | ---: | ---: | ---: |
| All candidates | 2,962 | 216 | 1,280 | 1,466 |
| Real flag | 113 | 61 | 8 | 44 |
| Any moved flag | 53 | 5 | 25 | 23 |
| In both | 4 | 1 | 1 | 2 |
| Without the real flag | 2,849 | 155 | 1,272 | 1,422 |

Among known labels the real minus moved echo fraction is 61/69 − 5/30 = +71.74 percentage points. Among **all** flags it can be anywhere from **+2.92 to +81.72** points. Assign each unlabelled position a single echo indicator shared by both arms. In the worst case all 23 moved unknowns are echoes, including two shared with the real flag, and all real-only unknowns are non-echo. This gives 63/113 − 28/53. The opposite assignment gives 103/113 − 5/53. Independent endpoint enumeration agrees. These are identification bounds, with no sampling error model.

## Challenge

[ECM-03](ecm-stress.txt). The plan required positive lower endpoints pooled and after every single receiver omission. The lower endpoints in receiver index order 0 to 4 are **+5.51, −5.55, −4.37, +7.78 and +10.03** points. The known-only advantages stay at least +69 points in all five cuts. Both the primary and the stricter 10-point gate fail. A negative endpoint permits reversal and does not establish one.

- With the +30 and −45 ms controls separately, the lower endpoints are −6.24 and −7.63 points. For +45 and −30 they are +3.98 and +18.27.
- Restricting to the 13 of 15 receiver × position cells with both flags, then weighting by real flag count in each cell, gives +9.24 to +77.72 points (101 real, 52 moved).
- Dropping the direct-predecessor requirement gives −19.56 to +83.56 points. This wider group cannot support an all-label advantage without more assumptions.

Recorded positions may duplicate the same physical event across receivers. The public rows do not link them or identify the generating whale. The rule itself looks ahead in the sound. This checks a possible source of spurious next events offline. No partner response, forecasts, independent days or grounds for automatically deleting peaks follow from these numbers. A stronger test needs a second synchronized encounter with independently assigned origins and event links.

## Reproduce

From this fork checkout, obtain the two derived CSVs from the pinned source commit in a fresh directory. No private audio or raw times are needed. Python 3.10+ standard library.

```sh
mkdir echo-inputs
curl -fL https://raw.githubusercontent.com/crimeacs/whales2human/9f4e97af7bda0bc955c764501a6263ffe5ed0035/experiments/echo-clicks/bahamas.csv -o echo-inputs/bahamas.csv
curl -fL https://raw.githubusercontent.com/crimeacs/whales2human/9f4e97af7bda0bc955c764501a6263ffe5ed0035/experiments/echo-clicks/collections.csv -o echo-inputs/collections.csv
python -I experiments/ecm_verify.py
python -I experiments/echo_marks.py recount echo-inputs
python -I experiments/echo_marks.py next echo-inputs
python -I experiments/echo_marks.py stress echo-inputs
```

The program checks both SHA-256 digests after line-ending normalization. In the output E, D and U stand for echo, direct and unknown. The tip column counts the fewest unknown positions that must be echoes to remove the advantage starting with none. None means impossible. The independent checker exhausts binary assignments on fixtures of up to four rows. All three outputs reproduced exactly from a clean export of [bd9eb0722](https://github.com/abarsegov/whales2human/commit/bd9eb072259a163e090bd850f6d0ca3e7c207775).
