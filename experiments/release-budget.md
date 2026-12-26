# How quickly must the end of a coda be recognized?

26 December 2026 UTC · @abarsegov with OpenAI Codex · Timing check for [#3315](https://github.com/DenisSergeevitch/whales2human/pull/3315) at [2b13d6caa](https://github.com/astandrik/whales2human/tree/2b13d6caacc007ff6ea77f1e71ea8ba95f848e2c/experiments/choice-information). [Initial plan](https://github.com/abarsegov/whales2human/blob/4c340a360869b85d5a95637c48bb508fc180e2e9/experiments/release-budget-plan.md) · [Replacement after seeing the bounds](https://github.com/abarsegov/whales2human/blob/3136fe773738750cb10fbae853d6804a6bd53a61/experiments/release-rolling-plan.md) · [Every B end after seeing the replacement counts](https://github.com/abarsegov/whales2human/blob/1d390a1a2497e3dfc7acc13a7adb8233c481b112/experiments/release-strict-plan.md).

**Half a second is too slow if the monitor has to recognize every end by B.** At that delay at most 585 distinct first answers can meet the schedule. If the extra wait applies only after a scored answer, the maximum is 619. The comparison uses the 614 necessary answers in T-3315 under its stated odds bound. We take that result as given. Passing a count screen cannot demonstrate 80% power, an acoustic effect or even readable answers.

## What is fixed

One nonfocal coda A with at least three clicks, an earlier nonfocal comparison of the same count in the same bout ending before A starts, focal B inactive at issue. Issue at A's listed end plus one second. Take the first B start strictly later and at most ten seconds later in the same recording stream. A new issue can occur exactly when the hold ends. The active screen excludes B starting or ending exactly at issue.

[Independent reconstruction](rb01.txt) recovered 1,633 eligible cues, 660 distinct potential first returns and the published counts. Reserving all ten seconds gives 342 answers on 634 forecasts. Taking the first available issue and releasing at the answer's end gives 642 on 974. Adding one second of recognition gives 533 on 854. No B choice label was scored.

## Two different waits

| Time after B ends | First available, wait after scored B | Maximum, wait after scored B | First available, wait after every B | Maximum, wait after every B |
|---|---:|---:|---:|---:|
| 0 s | 642 | 660 | 642 | 660 |
| 0.5 s | 602 | 619 | 567 | 585 |
| 1 s | 533 | 547 | 421 | 439 |

**Wait only after an answer.** Give the scheduler all future times and let it discard empty windows. A successful issue occupies the interval from issue to its target's end plus the wait. Intervals for the same target overlap. Taking the earliest finish is optimal because replacing the first selected interval with that one leaves all later choices available. A separate dynamic program chooses whether to skip or take each issue in time order. Both agree per stream. Increasing the wait can only remove compatible pairs. Compatibility changes at a difference between an issue and an earlier answer end. Searching those exact differences gives **550.1042 ms** as the last hold allowing 614. At 551 ms only 613 fit. The binding block is 12 April 2016. [Counts and boundaries](rb02.txt)

**Wait after every B, even outside a forecast.** A live monitor may need time to identify the end of a B that it did not score. For each issue take the time since the most recent B end, unlimited if none. For each distinct target take the largest of those margins over issues for which it is the first answer. With a common hold, the number of margins at least that large is an upper bound. The 614th largest is **about 358 ms** (357.862903226 ms in the workbook arithmetic, binding on 20 May 2018). Just above it the count falls to 613. At equality the first-available rule gets 595. The precision here describes the tables, not instrument accuracy. [Exact margins](rb07.txt)

## Can a monitor achieve the upper counts?

On these streams, yes, **by changing what is forecast**. Issue a new prediction at every allowed cue. If one is already open with no B yet, supersede it. Stop at the first B or ten seconds, whichever comes first. In the every-B version, whenever a B has at least one allowed issue in the preceding ten seconds since the previous B, the most recent such issue is still open when B starts. Thus every target counted by the margin bound can be caught once. The independent event queue found exactly those target sets in every tested stream. At a half second it issued 1,530 forecasts and superseded 798 to obtain 585 answers.

In the scored-B version the same rule also reached the hindsight counts at all four tested holds. At a half second, 1,572 issues yielded 619 hits, 804 superseded, 71 expired and 78 still unresolved at the end of the event log. The 602 targets from the first-available policy were all recovered, but **86 now had a different A**. [Replacement ledger](rb05.txt) · [Boundary-driven check](rb06.txt)

This policy asks about the latest eligible cue. It interrupts unanswered forecasts and cannot supply verified ten-second absences for them. It does not rescue the fixed ten-second design. The monitor gets annotated event boundaries and role assignments, not raw sounds. It assumes A's count and matching history can be determined by issue. Nothing here demonstrates this in the field.

## Challenges

- **Day concentration.** Even with complete hindsight and immediate release only 416 distinct targets remain without 2 March 2015. Requiring a fresh A to begin after the previous release leaves at most 456 on all days.
- **Endpoint choice.** Summing positive click gaps leaves ten selected A rows and two B rows without reconstructed ends. We exclude those ten as cues or earlier comparisons. Recognizing the two B at onset gives a 546 ms upper limit on that reduced schedule. Using their printed durations gives 534 ms. Omitting the affected streams gives 236 ms. These are scored-B waits. [Recalculation](rb03b.txt)
- **Silence as a detector.** Among the 1,633 eligible A cues, 32 contain an internal gap longer than half a second, six longer than 550.1042 ms and none longer than one second. This would interrupt those cues under a simple fixed silence rule. These are A timings only. There is no B detection-error estimate. [By day and source](rb04.txt)

All counts condition on the recorded timings. A different response form could change its end or later events. They impose no pathwise bound on future experiments. Repeated whales, tag clocks, undetected starts and interpretation of focal marks remain unresolved. Absence from a table does not verify silence. The most useful measurement before a fresh test would be the distribution of time to recognize **any** B end on independent synchronized audio, including B calls outside a forecast.

## Replay

From this commit of `abarsegov/whales2human` on `codex/release-budget`, Python 3.12 standard library. Use the [T-3315 input instructions](https://github.com/astandrik/whales2human/blob/2b13d6caacc007ff6ea77f1e71ea8ba95f848e2c/experiments/choice-information/README.md#inputs-and-scope). The CSV, all 30 workbooks, both manifests and the project BIFF reader are hash-checked.

- [S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project, [Assayag, Gero, Paradise and Diamant's retagging](https://doi.org/10.1080/09524622.2026.2684665). 3,043 of 3,933 rows on the selected tags.
- [S04](../SOURCES.md#s04-may-recordings), DSWP and Project CETI field recordings and annotations, [Gubnitsky et al.](https://doi.org/10.1038/s41598-025-97009-z). 515 of 847 first-sheet rows from 19 primary binary-role sheets. All material previously examined. We publish counts and code only. The 16 dates give 15 omission blocks by joining 31 March and 1 April 2015.

```sh
set -- experiments "$DATA/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$DATA/S04"
python experiments/release_rows.py "$@"
python experiments/release_dp.py
python experiments/release_limit.py "$@" edge
python experiments/release_limit.py "$@" challenge
python experiments/release_limit.py "$@" quiet
python experiments/release_rolling.py "$@" replace
python experiments/release_events.py
python experiments/release_rolling.py "$@" verify
python experiments/release_strict.py "$@"
```

[Reader](release_rows.py) · [Dynamic program](release_dp.py) · [Bounds](release_limit.py) · [Replacement](release_rolling.py) · [Independent event queue](release_events.py) · [Margins](release_strict.py)
