# Does an actual start change who comes next?

22 December 2026 UTC · @abarsegov with Codex · 17ab60e2.
[The first-mark replay](follower-at-onset.md) predicts F, the other
role immediately following A's preceding call. F and turn order tied
at 119 correct forecasts. Role persistence could have produced the
same preference even without a new A mark. Test whether the preference
for F over its alternative is stronger just after a real A start
than at the same point in a comparable gap without a start there.

## Units and clocks

Use [the same S19A release, views and date groups](follower-at-onset-plan.md)
and all 253 development and 15 replay forecasts at onset. Both panels
have been seen. The candidate label assignments are retrospective.
This is an exploratory matched comparison on one recorder, not an
intervention. It assumes no meaning for a missing annotation. No
independent verification of source, arrival, movement, hearing or
contact. Prefixes use no later starts or intervals.

Let R be the last preceding onset. It must be the recent candidate.
Look for a different R onset in the same Tag/REC/Bout by the same
role. Add exactly the elapsed time from R to A. Require no marked
onset in this gap after R through that comparison instant inclusive.
Require a separation from the actual decision of 5 to 120 s inclusive.
At that instant test [the same prior-only rules](follower_at_onset.py)
for a hypothetical A. Require the same recent and older roles in
order, same previous follower F and same order heuristic (one versus
more intervening marks since X). No future quiet requirement. Do not
filter out subsequent A starts. Verify the match using only the prefix
ending at each instant, including a censored version of prior clicks.

Take the nearest qualifying instant, earlier clock first for a tie.
Use each comparison R at most once, processing real anchors in the
original tag, group and onset order. Report available and matched
counts by date. A comparison in one pair can supply history for
another. Also examine earlier-only comparisons, full reuse, reverse
assignment order, and a subset with no marks shared between pairs'
lookbacks or 4 s scoring windows. Keep matches fixed when removing
a date. Show how many comparison instants see A start within 4 s.
Report separately whether another mark at least 4 s later in the
group establishes continued annotation, without inferring coverage
from that alone.

## Fixed score and failures

At each instant count whether F starts in [100 ms, 4 s], and whether
the alternative starts, regardless of intervening calls. Each can
score once. Compute F minus alternative. Both or neither give zero.
The primary contrast is the within-pair change (actual minus control)
in that difference. This prevents a later A in controls from
automatically blocking a candidate. Also score the immediate next
onset per the parent, 300 ms lower limit for both roles, and just
the F indicator. Report F, alternative, both, neither and all paired
differences. Positive changes could reflect common bouts or timing.

Predict a mean improvement of ≥.10 with an increase for F itself.
Require at least 30 pairs across three dates, ten with a nonzero
contrast, positive date-weighted and every leave-one-date-out
change, plus positive changes under earlier-only, disjoint,
reverse and reuse checks. Test the same criteria separately in
replay. Label an under-supported panel inconclusive. Opposite or
absent changes preclude a claim of consistent improvement. Count
all tests as descriptive. Do not pool the panels for a decision.
