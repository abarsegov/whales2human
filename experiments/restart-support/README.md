# Why moving the minute grid cannot rescue this restart control

**At most four restarts on the smaller side, against five required on
each.** Once both tags must have started recording, the best attainable
count pairs in a generous timing calculation are (4 live, 5 later) and
(5 live, 4 later). No grid achieves (5, 5). Both limits still hold if
the initial three-minute exclusion and final 20 s guard are removed.

31 December 2026 · @abarsegov with Codex, no human review. Support check
for [@SeiOkami's T-5368](https://github.com/DenisSergeevitch/whales2human/pull/5368)
on one previously examined Norwegian encounter, sw19_241a/b. The author
[reports](https://github.com/SeiOkami/whales2human/blob/785bbf5eba97fbbdde01a5743c2db279db55009d/experiments/recheck-paired-search-restart/README.md)
three shared windows and one restart for each timing after the complete
selection. Here we ask which limitation would remain even with perfect
depth coverage.

## What is counted

At each issue t the study looks for a recent restart of regular clicking
on A. It asks whether the vertical movement of B in the next minute is
better predicted when that cue enters the forecast. The check with a later
restart uses the same issues. On both timings the window must begin in
a recent pause and either contain a qualifying restart or remain paused.

Let q be t minus 80 seconds. After the last regular-click interval ends
at e, let s be the first following start. At the live clock require
e ≤ q ≤ e + 60 s. A restart has 20 ≤ s − e ≤ 120 s and q ≤ s < q + 60 s.
A continued pause has s ≥ q + 60 s. Require either qualifying status again
at q + 180 s. On the intersection count two flags separately. A single
case can count in both columns. The test requires five for each clock.

## What blocks the test

| Timing restrictions, ignoring movement and missing outcomes | Undominated live and later counts | Largest simultaneous floor |
|---|---|---:|
| RC archive alone, no recording or exposure edges | (14, 13) or (16, 12) | 13 |
| Each source tag's own bounds | (7, 8) or (8, 7) | 7 |
| Add only the other tag's end restriction | (7, 8) or (8, 7) | 7 |
| Add only the other tag's start restriction to own bounds | (4, 5) or (5, 4) | 4 |
| Both restrictions, allowing ±20 s relative error | (4, 5) or (5, 4) | 4 |
| Both, without the two guards | (4, 5) or (5, 4) | 4 |

The simultaneous floor is the smaller count at one setting, maximized
over settings. Maximizing the columns separately gives five in each but
would require different settings. The decisive extra restriction is the
**shared recording start**. The other tag's end alone leaves room.
This does not identify which observed restarts are responses. It rules
out meeting this control requirement on these records under the stated
time model. New overlapping recording time or additional validated events
would be needed to change that conclusion without redesigning the test.

## Why the bound covers the planned clocks

* Keep only annotated regular clicks (RC), time coverage and four S160W
  exposure fields. Use each tag's first sample and the earlier of its
  first positive exposure flag and one minute past the last sample.
  Ignore missing flags, the additional heading-table censor, depths,
  continuity, history availability, fit restrictions and outcome coverage.
  No motion or probability score is calculated.
* Grant B an earlier start by 20 s and a later end by 20 s in A's clock
  in each direction, even though one offset need not provide both.
  The original edge rule requires t at least three minutes after the
  common start and t + 160 s before the common end with a 20 s guard.
  We allow equality. On each direction independently, grant **any**
  phase of a 60 s grid. This includes the nominal and displaced clocks.
* Merge 1,522 and 1,200 RC marks to 1,514 and 1,198 spans. An event sweep
  and direct millisecond scans agree. Counting every combination of phase
  multiplicities from two 60,000-phase histograms gives zero passing pairs
  among 3,600,000,000. These are clock settings, not independent observations.
  The outer calculation grants extra endpoint latitude for sub-millisecond
  position of a regular grid and 1 ms errors after merging. It gives the
  same bound. It does not model time-dependent drift or new segmentation.
* The last check uses the [scorer's](https://github.com/SeiOkami/whales2human/blob/785bbf5eba97fbbdde01a5743c2db279db55009d/experiments/recheck-paired-search-restart/score.py)
  binary64 sum-then-round rule. All merged endpoints match. It uses the
  last start strictly before q. A scalar scan of absolute event boundaries
  agrees with a separate search over all cells of minute phase, including
  the multiplicity of every count pair. The initial 22/17 metadata counts
  refer to a different edge selection and are not a reference for the
  uncensored counts here.

## Audit trail

I read the author's outcome report after the first two plans were fixed
and before the last check. All three preceded their respective calculations.

| Stage | Frozen plan | Output |
|---|---|---|
| All phases | [plan.md](https://github.com/abarsegov/whales2human/blob/3883765caef36ca783766f6af0d91cdd442884fd/experiments/restart-support/plan.md) | [support.txt](support.txt) |
| Exposure clocks | [censor-plan.md](https://github.com/abarsegov/whales2human/blob/ea61b1bf1071427af96fcebd963f6346f9217377/experiments/restart-support/censor-plan.md) | [censor.txt](censor.txt) |
| Guard challenge | [edges-plan.md](https://github.com/abarsegov/whales2human/blob/36d9008f233bd9c4147f3fe32a3a46c398ea4abc/experiments/restart-support/edges-plan.md) | [edges.txt](edges.txt) |

Use Python 3.12, NumPy 2.3.5, a full checkout containing
78a081996c67239df27178f3bed317eab64bed8d and the [S160W supplementary
workspace](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata).
Set RDA to its absolute location. The inert reader checks the SHA-256.
No R evaluation or network during analysis.

```sh
cd experiments/restart-support
python -I -B support.py | diff -u support.txt -
python -I -B censor.py "$RDA" | diff -u censor.txt -
python -I -B edges.py "$RDA" | diff -u edges.txt -
```

[S2648R](https://doi.org/10.17605/osf.io/g698z), Burslem, Miller and
Isojunno and the 3S field and acoustic audit teams (CC BY 4.0).
[Extract](../dc-blackfish-audit/extract/README.md) from T-3107.
[S160W](https://doi.org/10.1016/j.marpolbul.2025.117742), Wensveen et al.
and 3S-2019-OPS teams, supplement linked only. See the
[source ledger](../../SOURCES.md). No case records or source data included.
