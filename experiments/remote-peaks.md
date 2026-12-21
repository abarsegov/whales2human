# The searches agree on many clicks but disagree on grouping

Exploratory follow-up to [the hidden-call and train checks](remote-picks.md). Neither of #579's audio searches retained a train matching a #1056 insertion candidate under the onset and coverage rule. That comparison includes grouping, filtering, cadence and length constraints. **Before grouping, both searches support the onset and most clicks for 13 of 25 candidates.** This meets the planned majority threshold by a single group. The physical clicks and the boundaries of a new call are different questions.

## Before forming trains

[Plan](remote-peaks-plan.md) and [script](remote_peaks.py). For each target I used the two original #579 methods on the waveform, up to the point where they return individual peaks. A group passes timing with a matching onset and ≥4 peaks covering ≥80% of its clicks within 5 ms. Joint timing requires both searches on the same clicks. The lag check also needs positive waveform autocorrelation peaks within 0.05 ms of the inferred listener centre on ≥60% of **all** its clicks. This differs from C3's envelope measurement but uses the same recording. Extra peaks in the interval do not penalize this test.

| Target | Shared peaks | A timing | B timing | Either | Joint timing | Joint with lag |
|---|---:|---:|---:|---:|---:|---:|
| Unmarked groups | 96/141 | 19/25 | 13/25 | 19/25 | 13/25 | 10/25 |
| Nine whose individual omission flips the gain | 32/54 | 6/9 | 4/9 | 6/9 | 4/9 | 2/9 |
| Marked, another span masks ≥1 click | 698/860 | 151/169 | 138/169 | 164/169 | 125/169 | 107/169 |
| Marked, no other mask touches a click | 827/1,008 | 168/192 | 148/192 | 169/192 | 147/192 | 108/192 |

Search A detected 125 of 141 candidate clicks and B detected 96. At −25 and +25 ms shifts, respectively, joint timing passed 0 and 0 unmarked groups, 1 and 0 of 361 marked controls. The corresponding counts allowing either search were 0 and 0 unmarked, 1 and 11 marked. A shift can land on another sampled peak. These are descriptive controls.

Two specific concerns remain. At CETI23-222 182.108 s, the 12-pick group flagged in [Addendum E](https://github.com/lemonleks/whales2human/blob/0eb06dd2e171e1d354b34d6630138f58788f7471/experiments/remote-shortage-checks.md) has 9 peaks in A and 4 in B, with 4 shared and 2 also agreeing on lag. At CETI23-223 17.514 s both searches support all five picks and lags, yet the group may continue an earlier call. At 21.342 s only 3 of 5 picks pass both.

## Forecast sensitivity

I inserted only the groups meeting each stated screen into the original #1056 timelines, reusing its scoring code. O counts starts less than two seconds after a cue ended and E_own matches the elapsed time since the listener's own previous end. Gain is leave-one-encounter-out improvement in nats/event. Intervals use the encounter jackknife.

| Rule | Added | Events | O / E_own | HR (95% interval) | Gain |
|---|---:|---:|---:|---:|---:|
| Original annotated rows | 0 | 192 | 20 / 33.03 | 0.437 (0.230–0.832) | +0.02033 |
| All C3 groups | 25 | 212 | 32 / 42.56 | 0.611 (0.299–1.249) | −0.00040 |
| Joint timing | 13 | 201 | 26 / 37.94 | 0.529 (0.299–0.937) | +0.01076 |
| Either timing | 19 | 207 | 28 / 40.02 | 0.547 (0.298–1.006) | +0.00798 |
| Joint timing and lag | 10 | 199 | 24 / 37.86 | 0.467 (0.287–0.758) | +0.01995 |
| Joint excluding both possible tails and the E case | 12 | 200 | 26 / 37.49 | 0.539 (0.295–0.983) | +0.00900 |

In these nested subsets the gain stays positive. The two timing screens attenuate the original gain, and the interval for either search includes 1. These are neither independent replications nor a new decision under the primary rule. These screens may preferentially retain louder, isolated calls. A matched peak does not establish an independent onset or tell us who made it. Conversely, an unmatched peak may be a real click.

## Reproduce

Use the [same data, credit, pinned dependencies and directories](remote-picks.md#reproduce). S62R belongs at source with Project CETI, the Dominica Sperm Whale Project and University of Haifa. No audio or annotation files included.

```sh
python -I experiments/remote_peaks.py P1056 P465 DATA P579
```

The script checks all 66 inputs and both initial insertion fits. It verifies counts against a separate ordered one-to-one matching algorithm. Output includes all 25 groups with recording and onset, individual and shared timing counts, pulse agreement counts, passing screens and all forecast summaries.
