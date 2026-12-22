# Is the latest gap useful because the other whale's rhythm is predictable?

Exploratory measurement check on the same [overlap forecasts](mono-follow.md), 22 December 2026, Codex. [Plan](https://github.com/abarsegov/whales2human/blob/986a7b5e3bb019bfc90923e0e9065b5c1b9209cf/experiments/mono-expect-plan.md) · [Program](mono_expect.py) · [All results](mono-expect-output.txt).

**Replacing A's observed gap with its prediction made B's forecasts worse on the seven later dates.** This comparison alone can be misleading. It costs even less on most dates to leave B's forecast alone. The practical verdict in [T-1513](https://github.com/DenisSergeevitch/whales2human/pull/1513) stands.

## Test

At each existing decision, keep B's prefix forecast, the identity of A's most recent eligible interval and the original update rule. Substitute the median continuation of 21 similar earlier A prefixes for the value of that interval. The prefix stops before the interval in question. Same log-distance library, recording-date exclusions and ties by source line as before, with one-gap prefixes added so that second intervals are included. If the position is unavailable, repeat the preceding gap.

The cue position still depends on the detected times. This is a comparison conditional on the same cue being selected. It cannot identify what B heard. The program verifies all baseline and actual predictions' errors and rechecks the predicted gap after masking A's later clicks.

| Sample | Gaps / pairs / dates | B alone | Older A | Predicted A | Actual A | Saving vs predicted / vs B |
|---|---:|---:|---:|---:|---:|---:|
| Later tags | 189 / 104 / 7 | 27.614 | 28.307 | 28.556 | 27.517 | +1.040 / +0.098 |
| Early tags | 595 / 357 / 7 | 27.273 | 29.876 | 27.931 | 27.552 | +0.379 / −0.279 |
| 2005 mono | 43 / 31 / 5 | 13.153 | 16.839 | 14.290 | 13.937 | +0.354 / −0.783 |

Mean absolute errors in ms. A pair counts once within a date and dates count equally. Differences are calculated before rounding. For A itself, predicting rather than repeating the previous gap lowered mean error on later dates from 36.727 to 22.063 ms. When that prediction is used to adjust B, 72 of 189 forecast values coincide with the update based on A's actual gap.

## Checks and interpretation

- On later dates the actual interval beat its substitute on six dates. The saving stayed positive when dropping any date (+0.679 to +1.418 ms). Nine of 128 sign patterns gave at least this gain, missing the .05 criterion. Compared with B alone it won on two dates, 60 of 128 patterns tied or exceeded the saving, and the deletion range crossed zero (−1.195 to +0.761 ms).
- Removing pairs with cross-train clicks within 2 ms left 115 gaps in 71 pairs. The actual update saved 1.280 ms against the substitute and **lost 0.039 ms** against B alone. Using the first decision per pair gave +0.838 and +0.186 ms respectively.
- Moving B's forecast by one fifth of A's prediction error alone, capped at 10 ms, gave losses of 27.019 ms on later dates, 27.519 early and 13.936 in mono. Reversing that adjustment gave 29.902, 27.650 and 15.151. The apparent benefit over B alone did not transfer.
- When A's own prediction missed by at least 20 ms, the actual update saved 0.573 ms over B alone on later dates and 1.051 early, but lost 1.083 in mono. The later subset contains just 47 pairs and the mono subset 15. This exploratory split cannot support a selective response claim.

No unseen dates were added. This concerns only the next marked interval when both trains continued. [T-1534](https://github.com/DenisSergeevitch/whales2human/pull/1534) studies a separate outcome, how much B clicks after a change or a missed beat. That work is left to its author.

## Replay

Follow [MF-01 setup and source credits](mono-follow.md#replay), then run from the same directory with its original program in place.

```sh
python -I mono_expect.py "$D" "$D/Results.xlsx" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$O/overlaps.csv" "$O"
```
