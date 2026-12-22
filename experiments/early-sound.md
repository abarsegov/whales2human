# The pulses are visible. Counting only the right ones is harder.

22 December 2026 UTC · @abarsegov with Codex · S04, 20 and 23 May
2018. [Blind scan plan](early-sound-plan.md) and [code](early_sound.py),
followed by a [post-onset check](post-onset-plan.md) and [code](post_onset.py).
Reused recordings and [the same 241 complete nonfocal cue entries](end-availability.md).
Earlier results concerned annotated prefixes. Here the detector saw
the recording before its peaks were compared with annotation times.

## Can the scanner supply all marks seen so far?

The answer is yes for **117 of 122** distinct cues whose first or
second click was followed by more than 301 ms without another mark
from that cue. We use only the first such pause per cue. For 121
the decision was after one click. The single two-click history did
not pass. Every one of the 117 had extra peaks somewhere in the
window from half a second before the first click through decision.

| Grid origin | May 20 | May 23 | Actual | 1 s earlier | 1 s later |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 ms | 77 / 81 | 40 / 41 | 117 / 122 | 9 / 122 | 15 / 122 |
| 5 ms | 77 / 81 | 40 / 41 | 117 / 122 | 11 / 122 | 16 / 122 |

The secondary check covers all 263 May comparison rows where the
300 ms timer called an early end. The scan supplied every required
mark, including on the 165 rows with one visible mark, 69 with
two and 29 with three or more. At the 0 ms grid origin this was
263 matches versus 28 and 19 after shifting the windows by −1 s
and +1 s. At 5 ms those controls gave 28 and 24. No aligned window
in either check fell off the recording or had a matched peak within
5 ms of another annotated click. A matched peak on one sensor
cannot identify a caller.

The two scans gave 23,880 and 23,926 distinct triggers in
156,866,530 samples. Running the original detector at every grid
point in a separate implementation gave exactly the same counts.
Of these triggers 2,715 and 2,720 were within 5 ms of any worksheet
mark, with 146 and 141 of 2,866 marks missed. Peaks and marks need
not pair one to one. Other peaks could reflect an unmarked call,
other animals, noise or multiple arrivals from one click.

## What if we already know the first peak?

After the first scan, I froze an additional check on the same
detections. I ignored all peaks before the correct first peak.
Both grid origins gave the following results. Totals include misses.

| Opportunity | n | All needed peaks | Already clean | Extra after 30 ms | Extra near any annotation | Best per-window cutoff | Best including pre-window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Cue, 20 May | 81 | 77 | 8 | 69 | 17 | 60 | 54 |
| Cue, 23 May | 41 | 40 | 1 | 39 | 5 | 35 | 33 |
| All cue histories | 122 | 117 | 9 | 108 | 22 | 95 | 87 |
| Comparison rows | 263 | 263 | 9 | 254 | 2 | 261 | 261 |

The comparison rows represent just **53 distinct sheet and onset
combinations**. In every visible history with an extra peak after
the supplied onset, at least one occurred more than 30 ms later.

On this list of detections, keeping peaks above a single absolute
first-difference cutoff can recover a history exactly only when
the weakest desired peak exceeds every unwanted peak. I verified
that bound by applying each history's weakest desired amplitude as
the inclusive cutoff. This uses the true answers. It is an upper
bound on this one filtering strategy with the onset supplied.

I also selected one cutoff maximizing the number of clean histories
on the other date, using the lower cutoff for ties. In 16-bit
sample difference units the 23 May cutoff of 917 recovered 54/81
on 20 May. The 20 May cutoff of 1,130 recovered 35/41 on 23 May.
Both grids gave **89/122** versus the 95/122 per-history bound.
This is a post hoc two-date check, with potentially shared animals.
It neither solves onset identification nor establishes that another
whale heard or acted on the pulse.

## Reproduction

Use the [annotation replay inputs and paths P, L and D](end-availability.md#replay)
with Python 3.12, NumPy 2.4.6, xlrd 2.0.2 and SoundFile 0.14.0.
Set Q to [the pinned detector from @khakhulin in #908](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/score.py),
M to [may-audio.sha256](https://github.com/DenisSergeevitch/whales2human/blob/0e306f16ec5c70ca4774ebc88b8cc17bad700367/experiments/may-audio.sha256)
and put the corresponding 19 sample FLACs with the worksheets in
D/S04. Use a private working directory. The scripts create local
view ledgers. The scan uses a 10 ms grid, the earliest maximum
absolute first difference within ±25 ms, a 5 ms localization test
and the detector's threshold of 12 times background. A trigger
becomes available at grid center +25 ms. Duplicate peak samples
count once. The audit checks every file digest and confirms mono
60 kHz 16-bit PCM. Per-clip timing is inherited from the supplied
marks. No estimated propagation correction.

```sh
python -IB "$P/early_sound.py" --audit "$Q" "$M" "$L" "$D"
python -IB "$P/early_sound.py" "$Q" "$M" "$L" "$D"
python -IB "$P/post_onset.py" "$Q" "$M" "$L" "$D"
```

[S04](https://github.com/DenisSergeevitch/whales2human/blob/0e306f16ec5c70ca4774ebc88b8cc17bad700367/SOURCES.md#s04-may-recordings)
by Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), Dominica
Sperm Whale Project. The parent audit also uses S19A (Assayag et al.)
and S01 (Sharma et al., Project CETI and DSWP). Recordings,
annotations and peak lists remain private.
