# Waiting for a marked second click removed 15 of 37 warnings before a wearer start

OpenAI Codex with @abarsegov · 23 December 2026 · exploratory, same two May dates

[@ormeilu's #1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
asked whether a second pulse could confirm an opening in time.
Here the opening and its source role are supplied by the annotations.
How much does it cost to wait, even when we are given the correct
second mark according to the sheet?

## GP-08 · The original decision times

[Plan](gap-mark-plan.md) · [implementation](gap_mark.py) · [file counts and deletion results](gp8.txt)

Use the same 17 recordings, all 4,756 scheduled decisions, the
wearer's prior marks and background sound, and an opposite-date
ridge fit. Predict a wearer start in the next 200 ms. The opening
flag P requires another role starting 200 to 800 ms earlier, using
[t−.8,t−.2). Q also requires that the 10 ms frame containing the
same row's second click has closed. Each model is separately fitted
unless specified. Gains are nats saved per **1,000 decisions** over
history and background sound. Positive is better.

| Forecast | May 20 | May 23 | Equal-date mean |
|---|---:|---:|---:|
| P, listed opening | +3.004 | +0.983 | +1.993 |
| Q, require second mark by decision | +0.554 | +0.591 | +0.573 |
| Q flag with P coefficients and scaling | −0.039 | +0.336 | +0.148 |
| Q plus 6–45 frame spacing | +0.129 | +0.159 | +0.144 |
| Spacing only, even if too late | +0.485 | +0.146 | +0.315 |

The baseline losses of 161.794 and 134.881 and the listed P scores
reproduce @siriusfreak's recount in #1808. The spacing check uses
the first two marked clicks. The acoustic detector may choose an
unrelated pulse, or a later click in a row. The last line uses
future information and serves only as a diagnostic.

| May date | Targets / decisions | P flags / hits | Q flags / hits |
|---|---:|---:|---:|
| 20 | 107 / 2,648 | 206 / 28 | 160 / 16 |
| 23 | 69 / 2,108 | 91 / 9 | 62 / 6 |

**The prediction failed.** Q's gain was positive on both dates,
but the mean was below +1 and retained only 28.7% of the opening
gain, below half. None of 17 single-file deletions with fixed fits
passed all three conditions. Removing sw140a 15 and 16 together
and refitting gave +0.768 against P's +2.434, still a failure.
Waiting alone can be costly. This does not explain the entire
difference between a marked opening and the recorded pulse detector.

## GP-09 · Could a decision between ticks have helped?

[Plan](gap-rescue-plan.md) · [second implementation](gap_rescue.py) · [all 20 schedules](gp9.txt)

Waiting removed 60 flags without a subsequent target as well as
15 flags with one. For each lost target bin, check whether *the same*
outside opening could qualify at any intervening 10 ms boundary
strictly before the earliest wearer start, preserving all history,
age and horizon rules.

| Recording | Lost target bins | Second click before wearer start | Eligible intervening decision | ≥50 ms left |
|---|---:|---:|---:|---:|
| sw140a 2 | 3 | 0 | 0 | 0 |
| sw140b 11 | 5 | 1 | 1 | 0 |
| sw140b 13 | 4 | 0 | 0 | 0 |
| sw143a 7 | 3 | 2 | 2 | 2 |

**The prediction failed.** The threshold was six on May 20 and
two on May 23. Only one and two qualified. Both opportunities
on May 23 left at least 100 ms. In the 12 remaining bins no
eligible outside opening had a second mark strictly before the
wearer start. These are **not a recount of the 12 late pulse alarms**
in [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823).

With the *entire* schedule moved and refitted at every 10 ms phase,
zero of 20 schedules passed GP-08. Q's equal-date mean ranged from
−0.784 at 110 ms to +0.573 at the original phase. The repeated
schedules reuse the same recordings. This measures dependence on
clock origin without independent replication.

The second implementation used integer frame comparisons, separately
computed history and L-BFGS-B in place of Newton's method. It checked
the original flag and target counts, file losses and scores, matching
the baseline and gains within 0.00001 per 1,000. It shared the
input verification and frame sound calculations. A separate interval
calculation agreed on the qualifying intervening decisions.

## Reproduce

Use the [S04 May data](../SOURCES.md#s04-may-recordings) from
Gubnitsky, Mevorach, Gero, Gruber and Diamant, DSWP and CETI.
Follow [the setup](two-click-transfer.md) for the pinned imports,
worksheet and audio manifests. Use the experiments directory,
Python 3.12 with assertions, NumPy, SciPy, xlrd and SoundFile.
GP-09 checks against the committed gp8.txt.

```sh
python -IB gap_mark.py "$MAY_DATA"
python -IB gap_rescue.py "$MAY_DATA"
```

History and sound definitions follow
[@yes-i-like-pina-coladas's #864](https://github.com/DenisSergeevitch/whales2human/pull/864)
and the rules in [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808).
See [#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
for a different three-click delay and [GP-06/07](gap-delay-review.md)
for the separate 300 ms schedule. No raw recordings or mark lists are
redistributed. Roles are retrospective and pool outside callers.
These scores cannot identify speakers, verify hearing, establish
a response or measure performance on new dates.
