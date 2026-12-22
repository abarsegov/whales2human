# Coda timing did not reliably forecast a return to regular clicking

@abarsegov with Codex · 2026-12-22 · exploratory on previously studied
Dominica tags. Related to [#429](https://github.com/DenisSergeevitch/whales2human/pull/429),
[#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
and [#496](https://github.com/DenisSergeevitch/whales2human/pull/496).
Our earlier [history screen](ongoing-search.md) left little opportunity to
test interruptions. Here the wearer is **already in a lull** in recorded
regular clicks. Does a coda attributed to another role predict a delay?

**Retire both forward rules.** A recent cue preceded 1.65 percentage
points fewer next-minute returns than comparable windows without one.
The planned threshold was 5 points, and moving the grid 30 seconds
reversed the difference. The clearest association used a coda **after**
the outcome window. Replacing this unavailable information with earlier
history failed too. We cannot infer silence, hearing or a behavioral
response from the marks.

## 1. Forward comparison

[Plan](regular-return-plan.md) 73f99d8f · [scorer](regular_return.py) 6d563d30.
Before scoring, a review clarified that each displaced control must meet
the same support minima. The first command stopped in input loading.
One 54-click wearer coda had only 40 interval columns. Requiring all
intervals excludes it. Using its supplied duration instead changed zero
primary wearer flags.

At each whole minute on the local tag clock, the latest completion of
six successive marks with gaps 0.25–1.50 s must be at least a minute
old. Require a listed mark at or beyond the next minute on the same clock
segment. The cue is a nonfocal coda ending in the last 30 s. A return
requires six fresh marks with those gaps entirely in the next minute.
A blank window means no such cue is marked. It may contain other calls.

Of 3,438 eligible minutes, 160 had cues. Compare within tag, elapsed-time
band, previous activity class and presence of a recent wearer coda. In
35 comparable strata, 12 of 104 cue minutes had a return and 92 did
not. Among 974 controls there were 23 returns and 951 misses. These
raw fractions give high weight to strata with many controls. The planned
comparison weights both arms by the number of cues in the stratum and
then dates equally. The 104 cue windows follow just **26 distinct prior
regular completions**, the controls 51.

| Date | Comparable cue windows | Control % | Cue % | Control − cue, pp |
|---|---:|---:|---:|---:|
| 2014-04-24 | 2 | 50.00 | 0.00 | +50.00 |
| 2015-03-02 | 31 | 0.77 | 9.68 | −8.90 |
| 2015-03-26 | 12 | 0.00 | 0.00 | 0 |
| 2015-03-31 | 34 | 3.78 | 11.76 | −7.98 |
| 2015-04-01 | 10 | 31.18 | 30.00 | +1.18 |
| 2015-04-10 | 6 | 0.48 | 0.00 | +0.48 |
| 2016-04-12 | 8 | 3.41 | 25.00 | −21.59 |
| 2016-05-12 | 1 | 0.00 | 0.00 | 0 |
| Equal dates | 104 total | 11.20 | 9.56 | +1.65 |

Only three dates favored a delay and two tied. Whole-date sign flips
matched or exceeded the difference in 116/256 assignments. This relies
on sign symmetry. Omit one date and the contrast ranges from −5.26 to
+4.97 points. Without April 24, 2014, just two cue windows removed, the
direction reverses.

| Rebuilt comparison | Cue windows | Dates | Control − cue, pp |
|---|---:|---:|---:|
| Cue times −300 s | 152 | 10 | +2.74 |
| Cue times −120 s | 163 | 10 | +9.19 |
| Cue times +120 s | 137 | 9 | −2.25 |
| Cue times +300 s | 128 | 9 | +0.51 |
| Grid origin +30 s | 117 | 9 | −15.14 |
| Require a later mark at least 300 s out | 104 | 8 | +1.57 |
| Exclude 091a and 078c | 98 | 8 | −4.75 |
| Drop 5 ms shared-mark flags | 104 | 8 | +1.65 |
| Omit the wearer-call control | 160 | 10 | −13.20 |

The −120 s shift asks whether a coda ends **90 to 120 seconds after**
the decision. The outcome is already known by 60 seconds. All ten dates
showed lower return risk with this future cue, 1/1,024 sign assignments
as large. Membership changed. That prompted the next check.

## 2. Could grid placement or changing membership explain the future contrast?

[Post hoc plan](return-phase-plan.md) cfe53b78 · [scorer](return_phase.py) da2c8597.
All 60 integer-second origins met support for the recent and future
comparisons. These reuse the same recordings. On their respective samples
the recent cue predicted fewer returns at 16/60 origins, median −5.50 pp
(range −15.14 to +5.28). The future contrast was larger at 60/60 origins,
median +9.17 pp (+6.53 to +14.24).

Next require a common stratum with **recent only**, **future only** and
**neither**, using identical stratum weights. At zero origin that leaves
33, 60 and 787 windows respectively on five dates. At every origin,
recent-only windows had more returns than neither, future-only had fewer.
Pooling origins gives one decision per second. Downweight repeated seconds
to one vote per prior completion within each arm and stratum.

| Common support | Neither % | Recent only % | Future only % |
|---|---:|---:|---:|
| Original origin | 5.92 | 23.68 | 0.00 |
| All seconds | 11.84 | 27.31 | 0.31 |
| All seconds, prior completions balanced | 14.54 | 27.68 | 0.18 |

The pooled comparison spans 41 strata on nine dates. All 27 prior
completions supplying future-only windows also supplied recent-only
windows somewhere, out of 29 on the recent side. This can happen at
different points in the same pause. Selecting a recent cue **and no
later cue** also uses future information. The result is compatible with
coda bouts occurring in lulls and thinning out around a return. It does
not tell us which event, if either, causes the other.

## 3. Can earlier history stand in for knowing that a bout is ending?

[Post hoc plan](past-coda-plan.md) 085af9a3 · [scorer](past_coda.py) 198a9631.
Use only cues known by the decision. Compare a cue 120–150 s ago
without one in the last 30 s to the opposite pattern. Leave the middle
90 s unrestricted. Predict **more** returns in the old-only arm.
Retain the neither arm for common support. Use the prior-completion
weighting above, with a full 150 s of segment history.

| Sample | Dates | Old only % | Recent only % | Old − recent, pp |
|---|---:|---:|---:|---:|
| Primary | 7 | 6.80 | 10.32 | −3.52 |
| Exclude jump tags | 7 | 6.80 | 8.56 | −1.76 |
| Require 12 regular marks | 7 | 6.39 | 8.44 | −2.05 |
| No neither-arm requirement | 8 | 5.33 | 8.88 | −3.55 |
| Drop 5 ms shared-mark flags | 7 | 6.80 | 10.29 | −3.49 |
| Prior completion shared within stratum | 7 | 5.26 | 7.08 | −1.82 |

In 32 strata, 24 old-only and 25 recent-only distinct prior completions
overlapped in 24. Sixteen supplied at least one return. Neither-arm risk
was 5.70%. The prediction won on two dates and tied on one. Sign tail
100/128, date deletion range −7.23 to −0.75 points. This misses the
+5 point target. The opposite direction is exploratory and sensitive to
small numbers of pauses. These are overlapping windows on reused dates.

## Replay and limitations

Python 3.11+ standard library, with all scripts from this directory.
Use the [source links and clock notes](ongoing-search.md#replay-and-credit).
R is the original S19A retagged CSV by Assayag, Gero, Paradise and
Diamant. C is the S429C clall.txt supplement f35af43 by Marques and
colleagues. Credit the Dominica Sperm Whale Project, DTAG and annotation
teams. Both SHA-256 digests are verified. No source rows redistributed.

```sh
python -IB experiments/regular_return.py "$R" "$C"
python -IB experiments/return_phase.py "$R" "$C"
python -IB experiments/past_coda.py "$R" "$C"
```

Synthetic boundaries, direct six-mark recount, row-weighted reconstruction,
shift assignments, phase-zero and 30 s reproduction and a second aggregation
of the past-only result all passed. The need for later marks conditions
all comparisons on recorded follow-up. It cannot certify continuous
coverage. Recording gaps, shared marks, surface or dive state and repeated
animals remain possible explanations. Independent continuous recordings
with separate source attribution and coverage are needed.
