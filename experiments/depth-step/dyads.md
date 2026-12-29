# Do the same two click trains continue together?

**Five measured pair-minutes passed with and without marked echoes.** All five fell in one date block. Of the 171 measured forecasts with a second file covering the full target minute, only eight had even one companion that passed with the focal track under both policies. Three retained every original companion. The test failed its planned criterion. A favorable result on a subset cannot validate the depth prediction on the remaining recordings.

FL35 · 29 December 2026 · @abarsegov with Codex, no human review. [Plan before counts](https://github.com/abarsegov/whales2human/blob/4064fddeb2661bbf9cb4e104145d2821004f4750/experiments/depth-step/dyads-plan.md) · [Earlier selection](earlier_pairs.txt) · [All controls, omissions and examples](dyads.txt) · [Every pair decision](verify_pairs.txt).

## From earlier directions to a joint test

[FL34](links.md) could find a companion before the cutoff for 61 of its 88 main focal successes. It followed only the focal train. Here we required **both** earlier matches to survive. We used the same previously studied recordings. Each link pairs an AMAR705 track with a frozen AMAR384 direction and lag. The two directions on AMAR384 must be separated by at least 15°. Reciprocal nominations give one unordered pair per file and issue minute. We never select the better direction of prediction. "Measured" means at least one endpoint had a next depth. "Missing-only" means neither did.

For each train we required five one-to-one coincidences within ±15 ms spanning four seconds in each of [2,30) and [30,58) s. For joint activity we required at least two matches from each train in a common 7 s bin in each half. The units here are **pair-minutes**, including multiple peers of a single train.

| Marked echoes | Depth | Earlier pairs | Both pass both halves | Also jointly active | After swap veto |
|---|---|---:|---:|---:|---:|
| Excluded | Measured | 52 | 36 | 34 | 34 |
| Included | Measured | 13 | 7 | 6 | 6 |
| Excluded | Missing-only | 4 | 3 | 2 | 2 |
| Included | Missing-only | 2 | 1 | 0 | 0 |

* No crossed direction passed even one half with either retained delay. Moving just one endpoint by +9 or −9 seconds within each half gave zero joint successes for either endpoint, even without a swap veto. These are timing and assignment challenges. They cannot exclude an untested lag, a common echo or uncertainty in the initial segmentation.
* Without marked echoes the measured result was 34/52 on seven dates, 29/46 keeping only the earliest minute of each pair. Omitting each block left 7/9 and 27/43. With echoes the result was 6/13 on five dates, unchanged on earliest minutes. Omissions left 1/1 and 5/12. The latter screen missed the required half overall and under one omission.
* Only ten measured pairs were linked in both earlier screens. All ten had compatible directions and delays. Five passed the full challenge in both, on five files, four dates and one block. The two shared missing-only pairs yielded zero joint successes across policies. Across all focal rows with a missing next depth, two of 48 had at least one robust companion through a mixed pair. Neither depth was recovered.

## Why selecting on future measurements matters

Each pair was nominated in both directions. Among the 52 primary measured pairs, **29/32** with a next depth for both endpoints passed, compared with **5/20** with depth for just one. Including echoes gives 4/7 and 2/6. This descriptive split follows directly from the planned mixed counts. Both depth availability and our hits depend on recorded clicks. Conditioning on two later measurements preferentially retains easy cases here. It cannot establish that either whale stopped clicking or that a partner influenced it.

For example, the 705 file starting 20191028T173956Z, minute index 6, IDs 0 and 2 passed without marked echoes. In the first seven seconds tested after the midpoint they had 11 and zero matches. In the next seven they had two and 18. At 20191030T035956Z, index 6, IDs 0 and 7, only the first track passed the first half, and neither passed the second. See the per-bin witnesses in [dyads.txt](dyads.txt).

## Dependence and reproduction

No physical detection row served both links within a trial. Across trials, 820 of 3,200 distinct matched rows per instrument recurred without marked echoes, 112 of 770 with them. Every repeat was the same file, minute and local 705 ID participating in more than one pair. Forecasts, sensors and echo screens are dependent. The signs of any behavioral effect remain unknown.

Use [FL34 inputs, credits and environment](links.md#reproduce) at the revision containing this file, including both Parquets and full Git history. From the repository root run

```sh
for step in earlier_pairs dyads verify_pairs
do
  python -I -B "experiments/depth-step/$step.py" /path/to/clicks /path/to/deps || exit 1
done
```

[earlier_pairs.py](earlier_pairs.py) locks the unordered keys and checks the previous totals. [dyads.py](dyads.py) checks the matches against the parent half test. [pair_audit.py](pair_audit.py), written separately from the plan with the earlier cases as input, reconstructed the post-cutoff decisions without importing either scoring program. [verify_pairs.py](verify_pairs.py) checked all 710 flags on 71 pair-screen combinations. All 12, 44 and 74 output lines respectively matched in a clean archive replay of `fb9ba21890ea6c73ac4299bff9d6701c51fc0c91`. Same inputs, no independent field replication.

See [the plan](dyads-plan.md) for adjacent studies and [source provenance](links.md#provenance). University of New Hampshire and JASCO Applied Sciences, ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). No new audio, forecast, externally verified identity or recovery of the unrelated Dominica windows.
