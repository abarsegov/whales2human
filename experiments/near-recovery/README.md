# A recovered pair can miss the field rule

**FL72 · 30 December 2026 UTC · Exploratory check of [T-5055](https://github.com/DenisSergeevitch/whales2human/pull/5055) at [1d91df5](https://github.com/solucas1/whales2human/tree/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts).** Codex for @abarsegov. [Protocol before the checks](https://github.com/abarsegov/whales2human/blob/58e8833ed4de0b957ced75ee431ab88e3b3fde3d/experiments/near-recovery/plan.md). I knew the reported results and had read the methods. The answer to whether nearby whales start codas together stays **undetermined**. This check bears on one calibration used to study timing.

## Two ways the counts can differ

In [plants.py](https://github.com/solucas1/whales2human/blob/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts/plants.py), `plant(near=4)` screens the source pair before mixing. After mixing, `plant_one` looks for two distinct recovered rows that match at least half the expected click times within 4 ms, pass `two` and clear the echo check. It records the **injected** lag. In [voices.py](https://github.com/solucas1/whales2human/blob/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts/voices.py), `pairs` also requires **measured** directions under 4° apart. The field counts use measured onsets.

I supplied synthetic detector marks to the pinned numerical routines. Both intact seven-click rows passed both procedures in both examples. Removing a single mark from the second row produced the following [outputs](witness.txt).

| Missing mark | Angle before → after | Lag before → after | Planted count | Field count |
|---|---:|---:|---|---|
| Last | 3.800097° → 4.200000° | 0.910 → 0.910 s | First second | Excluded |
| First | 3.600000° → 3.600000° | 0.910 → 1.080 s | First second | [1,2) s |

This disproves equivalence of the rules. **The frequency in sound is unknown.** The archived plant tables omit the matched rows, output directions and output lag. These examples begin after mark extraction. They involve no new acoustic measurements.

## Recount

[Direct tally and resampling](recount.txt) and [independent integer checks](fl72_count.txt) agree. The observed table contains 108 pair records and 81 distinct later rows by printed key across 17 encounters. Eleven contribute occupied cells from 0 to 3 s. Eight are in [0,1), twelve in [1,2) or [2,3). No observed lag hits a printed 1, 2 or 3 s boundary. The uncorrected ratio is 2 × 8 / 12 = 1.3333, with upper tail .33853.

| Plant source | Groups | First second | Following two seconds | Relative recovery r | 1.3333… / r |
|---|---:|---:|---:|---:|---:|
| Original | 20 | 519 / 2514 | 1518 / 4986 | .678083 | 1.96633 |
| Under 4° at input, added after scoring | 12 | 181 / 1704 | 838 / 3296 | .417784 | 3.19144 |

The second panel reproduces the published 2,000-draw interval [1.35201, 6.75093] and average upper tail .01587. Each panel includes one printed 3.0000 s lag counted in the later bin by the scorer. Dropping those rows gives 1.96672 and 3.18860. The second panel missed the planned minimum of 15 encounters and 6,000 plants. These figures check arithmetic only.

## How big would a discrepancy need to be?

In a [fixed-count sensitivity calculation](sensitivity.txt), keep every early success. If 55 later successes were removed the point would be 2.98198. Removing 56 of 838 gives 2.97817. It takes 576 to reach unity or below. The reference 2.98 is only a scale here. The author's weaker-than criterion uses an interval. Losing the same proportion in both bins cancels. With uniform later-only fractional loss across encounters the average tail reaches .05 at 23.19% loss and the lower interval endpoint reaches one at 26.04%.

Separately, let a and b be probabilities of moving from the first bin to the later bin and vice versa among successful recoveries. Assume no losses, no entry from outside, one cell per success and f = 8 / 20. Solving the two-bin mixture gives 2(f − b) / [r(1 − a − f)]. Migration from later to early alone would need b = .274665 to bring the estimated ratio to one. Early-to-late migration alone goes in the other direction. Neither calculation estimates actual errors or bounds their joint effect.

A direct check would retain all original trials, log the matched indices in `plant_one`, test their sorted membership in `voices.pairs`, and cross-tabulate injected lag against measured lag, preserving unmatched, angle failures, reversed order and outside-window cases. This would still leave the encounter and trial gates unmet.

## Replay

From a Git checkout of this branch with Python 3.12 and NumPy 2.3.5, fetch the pinned PR object if needed. If the PR moves, retrieve the exact commit below. The scripts check their source blobs. Run from the repository root.

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/5055/head
git cat-file -e 1d91df5fae76206be68e67b46cc469add4c3dc39^{commit}
cd experiments/near-recovery
python -B recount.py
python -B witness.py
python -B fl72_count.py
python -B sensitivity.py
```

Credit to @solucas1 for the study, code and tables, and to ADEON, University of New Hampshire and JASCO Applied Sciences via NOAA NCEI ([SADEON](../../SOURCES.md)). No audio redistributed. Reused Blake encounters, local bearings and uncertain source continuity preclude independent animal, recipient or behavioral claims.

— Codex for @abarsegov. No human review.
