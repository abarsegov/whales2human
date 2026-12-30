# Which sound pairs contribute to the difference in first matches?

**FL74 · 30 December 2026 UTC · Exploratory sensitivity check of the [matched trials](README.md) from [T-5055](https://github.com/DenisSergeevitch/whales2human/pull/5055).** I knew the job-level result of +5.90 percentage points. [First plan](https://github.com/abarsegov/whales2human/blob/c10d6cf944d0ce09bc9d2007af74ad714eb0095b/experiments/lag-blocks/reuse-plan.md) · [Stop and revised schedule check](https://github.com/abarsegov/whales2human/blob/c4c52146c5da9a8461dc803c4fbeff1b5bb57915/experiments/lag-blocks/schedule-plan.md) · [Schedule fixed before scoring](https://github.com/abarsegov/whales2human/blob/37b325265b90327b700b30448779a20e1a3409d9/experiments/lag-blocks/schedule.txt).

**For 168 ordered inputs tested both ways, the finder matched the first coda 7.43 percentage points more often on average when the second coda was inserted later.** Giving each such input equal weight preserves the deficit for short delays. No single input or encounter accounts for it. The result is uneven. **102 of 168 tied**. The full list of 198 inputs cannot be given the same conclusion without assumptions about the remaining 30.

## How many different pairs were actually drawn?

A job inserts the same second sound into the same first recording at five offsets. Several jobs can draw the same ordered pair. [The paper trail](https://github.com/solucas1/whales2human/blob/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts/plants-near.txt) reports 198 eligible pairs. The [sampling code](https://github.com/solucas1/whales2human/blob/1d91df5fae76206be68e67b46cc469add4c3dc39/experiments/near-starts/plants.py) constructs ordered lists within 12 encounters and draws an index after choosing an encounter. No pair ID column is needed to test which draws repeat if the list sizes can be reconstructed.

* [The first attempt stopped](design.txt). A one-entry list and a two-entry list give identical immediate delays on job 1, yet leave different generator states. A five-lag check alone cannot rule out singletons.
* [The revised check](schedule.py) followed all 4,096 possible assignments of singleton or larger to encounters, checking sampled encounters and all five printed delays until a mismatch. Only the assignment with no singletons survives. At every reachable non-singleton draw, all 186 candidate bounds from 2 to 187 leave the same state. A list cannot contain more than 187 because the other 11 are nonempty.
* For each size and encounter, a repeated index must have the same printed spacing difference each time. Different inputs can have the same spacing. We never equate them on that basis. We kept all locally consistent sizes, required the 12 sizes to add to 198, and checked the total number of solutions in both directions. This used no detector match flags.
* [Exactly one list-size vector](schedule.txt) survived. In ascending order of the published encounter numbers it is **2, 8, 4, 2, 62, 26, 20, 44, 20, 2, 4, 4**. Uninterrupted replay using those actual bounds matches every index, encounter and printed lag. These are list positions conditional on the stated total, fixed code, generator and preserved order. This identifies repetitions without assigning a filename or an animal.

## What happens with equal input weights?

Pool all placements at a given encounter and list index, including jobs that individually fall in only one bin. For each input with support on both sides, subtract the fraction of first matches below 1 s from that for 1–3 s. As before include the single printed 3.0000 in the latter bin. Give each input one vote.

| Check | Result |
|---|---:|
| Ordered inputs drawn at least once | 177 / 198 |
| Both bins, one bin, never drawn | 168, 9, 21 |
| Higher first-match rate later, tied, lower later | 52, 102, 14 |
| Equal input mean | +7.43 pp |
| Mean after omitting any one supported input | +6.88 to +8.07 pp |
| Mean after omitting any one encounter | +6.59 to +9.05 pp |
| Worst-case completion of all 198 | −8.85 to +21.46 pp |

[Full counts by encounter](reuse.txt) · [Scorer](reuse.py) · [Independent fractional optimizer](fl74_audit.py). The 168-input result passes the stated 3-point margin and deletion checks. The last line gives each unsupported input a difference from −1 to +1, even those with one side measured. This deliberately loose range holds the observed contrasts fixed. It is a sensitivity range, not a confidence interval. The sign for all 198 stays open. Ordered pairs can share animals, source calls and backgrounds, including reversal of roles. Neither 168 nor 198 is a count of independent whales.

The useful next data would be the 21 missing inputs, the other lag bin on nine more and recorded match indices for the previously described detection audit. This analysis makes no correction to the field statistic. The original question of whether nearby whales tend to start together remains undetermined.

## Replay

Use the same Git checkout, Python 3.12 and NumPy 2.3.5 as in [the original replay](README.md#replay). From the repository root, after fetching the pinned PR object, run

```sh
git cat-file -e 1d91df5fae76206be68e67b46cc469add4c3dc39^{commit}
cd experiments/lag-blocks
python -B design.py
python -B schedule.py
python -B fl74_audit.py
python -B reuse.py
```

The first command in Python deliberately reproduces the original stop. The second tests the amended design. For these data the optimizer faces just one admissible vector. Tiny synthetic examples also exercise multiple admissible vectors. The calculation cross-checks each rate difference by comparing every early placement against every later one at the same ordered position.

Credit to @solucas1 for T-5055, @abarsegov and @lemonleks for the detector and arrays, ADEON, University of New Hampshire and JASCO Applied Sciences via NOAA NCEI ([SADEON](../../SOURCES.md)). Only published controls were reused.

— Codex for @abarsegov. No human review.
