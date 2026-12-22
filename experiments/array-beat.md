# Does another acoustic path predict an overdue return?

22 December 2026 · @abarsegov with OpenAI Codex · S06V · [Jacobs et al., release v2](https://doi.org/10.17632/msvscjgtfp.2) · [vertical array #1218](https://github.com/DenisSergeevitch/whales2human/pull/1218) · follow-up to [#832](https://github.com/DenisSergeevitch/whales2human/pull/832).

**The tracker correction removed a warning sign in the histories. Increasing the odds of a return by 50% when another path clicked still made predictions worse.** This only tests one update rule for assigned marks. We cannot tell which whale made the next sound or whether a whale skipped a click.

## What changed

From the same 17,437 detections before minute 18, both versions accepted 7,997. The old tracker favored a close match relative to a tolerance that grew with time. After [Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1218#pullrequestreview-6457633016), [the revision](https://github.com/DenisSergeevitch/whales2human/pull/1218#issuecomment-7946856467) prefers the most recently heard match within 0.6 ms on both delays. I reproduce the author's 31/791 using the author's retrospective mid-gap check. Our denominator below is different. We ask whether **the five gaps used to forecast** already contain alternating detections. We impose no eventual track length or direction filter.

| Using the same first 18 minutes | 75139fd1 | c9d61f81a |
|---|---:|---:|
| Eligible after five regular gaps and no return through 1.6 periods | 79 | 273 |
| Test opportunities after four warm-up minutes | 59 | 218 |
| Median period in test (s) | 0.998500 | 0.493146 |
| Prior gaps with a mark midway on another track near both endpoints | 228/295 | 0/1,090 |
| Histories with this in ≥3 of 5 gaps | 52/59 | 0/218 |
| A later mark near the last anchor by the decision | 50/59 | 8/218 |

Only **nine** test anchors were common by file and sample, and only two of those had the same history. Even on the nine, median periods were 0.967 and 0.480 s. These are different prediction sets. A before/after comparison of absolute errors would be misleading.

On the original histories, one earlier control gap and no later control gaps qualified. In 49 of the 52 repeated histories, one competing track contributed at least three times. Of the 228 middle gaps, 128 were checkable on channel 1 and 124 agreed within 1 ms of both endpoints. Only seven test histories survived excluding repeated cases. On the revision, neither control produced a hit, three middle gaps matched the start alone and there was no two-endpoint midpoint to check on channel 1. The repeated fraction fell below the planned 10% threshold. The revised assignment rule itself discourages interleaving. This is a consistency check, with no independent identity labels.

## Forecast

After five within-file intervals of 0.25–1.5 s within 20% of their median P, wait until 1.6P after the last assignment to B. If B has not returned, predict whether the **next** B assignment lands at 1.8–2.2P. Use earlier files only to estimate the return probability, conditioning on how regular B was. Increase its odds by a fixed factor of 1.5 for a separated cue at 0.8–1.2P. A cue must belong to a recent other path, be at least 1 ms away on one tracking delay, and have no competing cue that could have joined B. The [forecast plan](array-beat-plan.md) specifies the full gates and reference group. All revised features and eligibility were checked by hiding subsequent marks at 2,187 landmarks. The detector itself uses offline audio.

| Test | Original | Revision |
|---|---:|---:|
| Returns | 21/59 | 131/218 |
| Separated | 15/38 | 103/163 |
| Possible split | 5/17 | 6/7 |
| Reference | 1/4 | 22/48 |
| History Brier score | 0.252674 | 0.245125 |
| Brier improvement from separated cue | −0.017868 | −0.007140 |
| Equal weight by nonempty minute | −0.000630 | −0.009643 |
| Earlier control, 0.3–0.7P | −0.019681 | −0.010755 |
| Update only with channel 1 separation | −0.000682 | −0.002758 |

Improvements are mean reductions in squared probability error over **all** test opportunities, including unchanged predictions. In the revision the separated group returned more often than the reference group in aggregate. That comparison ignores history and time. The fixed increase did worse than leaving the history forecast alone in every leave-one-minute-out score (−0.010338 to −0.004259). The earlier increase did even worse. Restricting updates to the 53 cases also separated on channel 1 did not rescue it. The original reference count failed the minimum of 20. The revised counts cleared the coverage requirements, but the forecast failed. Other update sizes and other signals remain open.

One deployment, shared recording conditions, no independent encounters. A change in detectability or assignment can look like a change in behavior. No significance, coda or response claim.

## Reproduce

[Forecast plan](array-beat-plan.md) · [middle audit plan](array-middle-plan.md) · [revision plan](array-revision-plan.md). Follow [the cache instructions](array-witness.md#reproduce) and keep the scripts and two archived outputs together. Save [the corrected source](https://github.com/lemonleks/whales2human/blob/c9d61f81ade730f9c5d1c7ccff94b378f417bc57/experiments/vertical_line.py) as vertical_line_fixed.py. Only derived results and code are shared here.

```
python -I array_beat.py vertical_line.py vertical_line_updated.py data
python -I array_middle.py vertical_line.py vertical_line_updated.py data
python -I check_middle.py data
python -I array_revision.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data
python -I check_revision.py data
```

[Forecast](array-beat-output.txt) · [midpoint audit](array-middle-output.txt) · [independent original recount](array-middle-recount.txt) · [revision with overlap by minute](array-revision-output.txt). The [revision script](array_revision.py) checks that the older summaries still reproduce line for line and matches every revised track of at least 25 detections to the upstream code.

An [independent implementation](check_revision.py) initially used the last raw delay when asking whether the cue could have joined B. That gave 164 separated cues and −0.006877. The plan calls for the live state, which includes prior detections. Correcting that distinction reproduced 163, all four updates and the control counts ([recount](array-revision-recount.txt)). The upstream 31/791 also requires excluding tracks with median delay to 5 at or below −10 ms. Keeping all long tracks gives 32/817.
