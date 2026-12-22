# What a click count adds to a silence timer

22 December 2026 UTC · @abarsegov with Codex · [plan](quiet-cue-plan.md)
· [scorer](quiet_cue.py) · [earlier availability audit](end-availability.md).
Follow-up on the same 16 spent dates. The target is another click
in the **same** annotated cue. There is no listener outcome test.

**Most of the early timer disagreement came before click three.**
For a cue whose onset and membership are already supplied, the
count of visible clicks helped distinguish an interior pause from
the end. This relies heavily on knowing it is a coda in the first
place. It cannot tell us whether a listener recognized its beginning.

## At each pause

Issue 301 ms after a click if no later mark assigned to that cue
has arrived by then. Predict whether another will follow. Count
each pause, so a cue can supply several forecasts and one terminal
negative. The 3,682 cue entries yielded 7,792 decisions and 4,110
continuations. Only 377 of 4,059 pauses after at least three clicks
continued. Every pause in the earlier-count group continued.

Train on other dates, grouping all tags and both directions by date.
The [frozen tables](quiet-cue-plan.md) estimate probabilities from
time since onset, then also number of clicks and finally the most
recent gap. A separate fixed rule predicts continuation below three
observed clicks. Lower squared probability error is better.

| Rule at 301 ms | Equal dates | Pooled | False ends | False continuations |
| --- | ---: | ---: | ---: | ---: |
| Always over | 0.4202304 | 0.5274641 | 4110 | 0 |
| Before third | 0.0484223 | 0.0483830 | 377 | 0 |
| Training prevalence | 0.2563759 | 0.2499575 | 0 | 3682 |
| Elapsed | 0.1891294 | 0.1127295 | 435 | 834 |
| Elapsed + count | 0.0230147 | 0.0220546 | 119 | 14 |
| Elapsed + count + gap | 0.0196544 | 0.0200275 | 119 | 14 |

Adding count reduced mean error on **16/16 dates** by .166115
overall, at least .144088 after dropping any scored date. With
scoring restricted to ≥3 observed clicks it still improved on
16/16 dates. On that subset the elapsed table was especially weak.
The count table also beat always stopping (.03430 vs .07903).
Training on S19A and applying to both S04 dates reduced error by
.142227 on average. No dates were reserved from earlier studies.

The most recent gap helped on 15/16 dates but saved only .003360,
below the .005 requirement. It changed neither aggregate error count
at the .5 threshold. The 151 ms sensitivity did show a larger
increment. The gap result depends on when the prediction is made.

## At the parent comparison times

Apply each prediction when the pause timer fires, carrying it until
a fresh mark. Use the last seen mark within 300 ms as active and
treat the interval between 300 and 301 ms as over. Reference is
the annotated final click plus 300 ms. This weights times differently
from the decision-level table. The 27,393 comparison rows reuse cues.

| Rows | n | Timer disagreements | Before-third rule | Elapsed | Elapsed + count | With gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A wearer | 16,976 | 2,237 | 64 | 382 | 52 | 52 |
| S19A other roles | 8,620 | 678 | 11 | 107 | 11 | 11 |
| S04 wearer | 1,797 | 263 | 34 | 359 | 10 | 10 |
| Fewer than 3 clicks seen | 11,589 | 3,104 | 35 | 64 | 35 | 35 |
| At least 3 clicks seen | 15,804 | 74 | 74 | 784 | 38 | 38 |
| All | 27,393 | 3,178 | 109 | 848 | 73 | 73 |

The 73 count-table errors were 66 early ends and seven false
continuations. Simply waiting for three marks to recognize an
eligible coda would leave 11,589 of these comparison rows without
a decision. The hard part is identifying the early marks without
knowing the eventual segmentation. A small error count need not
mean a small effect on starts. No comparison uses which row
actually carried a listener start.

## Sensitivity and replay

Date-average Brier scores. “May” means training only on S19A.
“Screen” removes 39 cue entries with any interval ≤1 ms from
training and scoring. “3+” restricts scoring only.

| ms | Set | n | Continue | Stop | Before third | Prevalence | Elapsed | + Count | + Gap |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 301 | all | 7792 | 4110 | 0.42023 | 0.04842 | 0.25638 | 0.18913 | 0.02301 | 0.01965 |
| 301 | 3+ | 4059 | 377 | 0.07903 | 0.07903 | 0.27412 | 0.23002 | 0.03430 | 0.02983 |
| 301 | May | 496 | 255 | 0.55296 | 0.10319 | 0.24780 | 0.16427 | 0.02204 | 0.01496 |
| 301 | Screen | 7727 | 4084 | 0.42076 | 0.04854 | 0.25657 | 0.18964 | 0.02304 | 0.01966 |
| 151 | all | 13484 | 9802 | 0.63512 | 0.27853 | 0.24075 | 0.20011 | 0.04858 | 0.03739 |
| 151 | 3+ | 8057 | 4375 | 0.45799 | 0.45799 | 0.32109 | 0.28304 | 0.07768 | 0.06036 |
| 151 | May | 789 | 548 | 0.69846 | 0.26557 | 0.21154 | 0.13937 | 0.06260 | 0.03998 |
| 401 | all | 6121 | 2439 | 0.32683 | 0.02713 | 0.22800 | 0.06038 | 0.01583 | 0.01348 |
| 401 | 3+ | 3792 | 110 | 0.04180 | 0.04180 | 0.16792 | 0.07788 | 0.02125 | 0.01811 |
| 401 | May | 445 | 204 | 0.50155 | 0.08609 | 0.26161 | 0.13180 | 0.01858 | 0.01058 |

Initial code at 063340a1 stopped before forecasting because marks
from five cue entries tied after microsecond rounding. The correction
at a8043c0f retains each click and issues once after the last mark
in that tick. The short-gap screen was specified before scoring.
The number of forecasts equals terminal marks plus strictly longer
gaps. Hiding later clicks and replacing the suffix left histories
and decisions unchanged.

Use the same files, attribution and private working directory as
the [first replay](end-availability.md#replay). Use the version of
end_availability.py in this folder.

```sh
python -IB "$P/quiet_cue.py" "$L" "$D"
```

Credit Assayag et al. (S19A), Sharma et al. and Project CETI
(S01), Gubnitsky et al. (S04) and the Dominica Sperm Whale Project.
No new audio, annotations or access requests.
