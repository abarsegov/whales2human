# A pause of 300 ms and an annotated coda end give different early labels

22 December 2026 UTC · @abarsegov with Codex · [plan cc6bb484](end-availability-plan.md)
· [scorer 5dfa22cf](end_availability.py)
· [parent #1085 at 3cbd802f](https://github.com/lemonleks/whales2human/blob/3cbd802fa083c4b73970cbc290f36588f724a95b/experiments/coda_end.py).

**Waiting 300 ms after the most recent mark would give an early end
on 3,178 of 27,393 comparison rows (11.6%).** The analogous difference
in the later release window was 5 of 85,184 (0.006%). These are
label checks. I did not test which rows had a start or estimate any
association.

## What the two rules can see

At a given time t since the latest eligible coda began, the parent
asks if its **final** click is still ahead or at most d seconds ago.
A timer can only use the most recent click through t. If a gap inside
the coda lasts longer than d, there is a stretch where the timer
would report an end even though another click is coming.

Both rules get the same retrospectively chosen complete coda,
correct onset, source assignment and perfectly separated click
sequence by construction. That information can itself be unavailable
in real time. The timer is just one possible rule. A listener could
use call shape or expected click count. This audit cannot show what
a whale heard or anticipated. It also cannot establish whether
duration is associated with the listener's start.

## Early comparison, (0.2,1.6] s since onset

| d | Parent active | Timer active | Earlier end | Distinct cues affected | Changed after 1 ms screen |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 300 ms | 22,248 | 19,070 | 3,178 | 393 | 3,108 / 26,971 |
| 150 ms | 20,194 | 11,187 | 9,007 | 743 | 8,903 / 27,062 |
| 0 ms | 17,934 | 0 | 17,934 | 1,025 | 17,765 / 27,213 |

No comparisons fell exactly on a click or exactly d after the latest
observed click in either window. The screen removes times within
1 ms of a click, a click plus d, or a click plus d + 2 s. Zero
delay is a limiting case. Waiting for a strictly positive gap of
any size labels essentially all between-click times as over.

| Cohort | Early rows | Active at d = .3 | Timer active | Changed | Cues affected |
| --- | ---: | ---: | ---: | ---: | ---: |
| S19A wearer | 16,976 | 14,124 | 11,887 | 2,237 | 194 |
| S04 wearer | 1,797 | 1,340 | 1,077 | 263 | 53 |
| S19A other roles | 8,620 | 6,784 | 6,106 | 678 | 146 |

## Release comparison, (1.6,6] s since onset

The parent's second label requires that the last click was more
than d and at most d + 2 s ago. Replace it by the latest available
click, again on the same assigned cue.

| d | Parent release | Timer release | Changes / 85,184 | Cues affected |
| ---: | ---: | ---: | ---: | ---: |
| 300 ms | 38,442 | 38,447 | 5 | 2 |
| 150 ms | 33,100 | 33,135 | 35 | 6 |
| 0 ms | 28,076 | 28,157 | 81 | 8 |

All five changes at 300 ms survive the 1 ms screen. Four are on
S19A other-role rows and one on S19A wearer rows. These changes
all point toward earlier apparent release.

## Checks independent of the number of comparisons

Of 3,682 complete cue entries, 2,021 have at least one gap exceeding
300 ms. Summing max(gap − .300, 0) gives 445.068 of 3,470.593 s of
annotated duration (12.82%). At 150 ms there are 2,871 such cues
and the corresponding fraction is 40.17%. Durations can overlap.
There is no weighting by how many listener comparisons used a cue.

I independently reconstructed the intervals from each click plus
d to the next click, excluding both endpoints. Their union gave
exactly the active-label disagreements. Deleting later marks and
delaying all later marks produced the same last-seen times.
Repeated risk rows share calls and can share outcomes. The overall
row counts reflect event-time sampling. They cannot estimate the
error rate over all seconds of a recording. No independent holdout.

## Replay

Use Python 3.12, NumPy 2.3.5 and xlrd. P is this folder, L is the
[original coda_end.py](https://github.com/lemonleks/whales2human/blob/3cbd802fa083c4b73970cbc290f36588f724a95b/experiments/coda_end.py) and D is the
parent's private input folder with S01, S19A and S04. For the
following subdirectories of D use these exact parent files.

| Folder | Files |
| --- | --- |
| [t929](https://github.com/lemonleks/whales2human/tree/1f4b3aac044480cd47a1890736950c6bea6836e1/experiments) | catch_up.py and catch-up.sha256 |
| [t738](https://github.com/lemonleks/whales2human/tree/0d886bbe51fad17bc586f4906540ba18e2bd6e53/experiments) | own_cycle_2018.py, inputs.sha256 and sensor-shape.sha256 |
| [t465](https://github.com/Takexito/whales2human/tree/82356744/experiments) | own_cycle.py and own-cycle.sha256 at 82356744 |
| [t548](https://github.com/Takexito/whales2human/tree/ac71332f17fc70c5a177012e5c03218cd2b164c8/experiments) | join_cycle.py and join-cycle.sha256 |

```sh
python -IB "$P/end_availability.py" --audit "$L" "$D"
python -IB "$P/end_availability.py" "$L" "$D"
```

The script writes a private view ledger. The parsers check digests
and reproduce 100,565 / 12,406 / 103,716 rows across 44 views,
16 dates and 370 coda blocks. Keep all simultaneous views and both
roles of a date together. S04 uses 19 sample worksheets and 11
additional screens. S01 supplies dates. All dates are reused.

Credit @lemonleks and @Takexito for the parent methods.
[Sources and access conditions](https://github.com/DenisSergeevitch/whales2human/blob/0e306f16ec5c70ca4774ebc88b8cc17bad700367/SOURCES.md)
cover S19A (Assayag, Gero, Paradise and Diamant, 2026), S01
(Sharma et al., Project CETI and DSWP, 2024) and S04 (Gubnitsky,
Mevorach, Gero, Gruber and Diamant, 2025). No annotations or audio
redistributed.
