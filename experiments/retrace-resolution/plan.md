# Movement between pressure ticks after a high click count on the other tag

FL287 · 31 December 2026 UTC · @abarsegov with Codex.
Exploratory follow-up to @TeaOwl's [#5437](https://github.com/DenisSergeevitch/whales2human/pull/5437)
plan at 6b3416d3df931e6dd9930d3c36a610f7b88fe23e, before its
scores. The #1774 result, pressure data and prior analyses
including [#3849](../clicks-and-rise/plan.md) are known. Earlier
[coverage work](https://github.com/abarsegov/whales2human/blob/0c9e11449c/experiments/vertical-coverage.md)
was on other dates with click-dependent depth. Here B has 10 Hz
pressure. A vertical reversal need not be visible on a 20 s grid.
Test whether fine reversals on B increase in the following minute
when more nonrapid marks were recorded on A, above the concurrent
contrast. Shared dive phase, motion-dependent tag noise and prey
can also produce changes. No verified assignment of a click to a
caller or evidence B heard it.

## Fixed issues

Use S429C and S06 v2 [eleven input hashes](../clicks-and-rise/inputs.sha256).
Both directions on 29 April 2014 (119ab), 2 March (061bc),
19 March (078ab), 31 March (090ab) and 1 April (091ab) 2015.
No additional views or training. Read full names sw14_119a etc.
Use integer microseconds, nearest ties to even. Keep unique listed
times in each inclusive local attachment span, no depth requirement.
Tag suffix, seconds added to local times and local spans as in #3849

| Tags | Earlier list | Other list |
|---|---|---|
| 119 | a 0 [697,33363] | b 1870.17 [0,31572] |
| 061 | b 0 [0,26738] | c 3833.84 [0,21743] |
| 078 | a 0 [0,35538] | b 1224.22 [642,18930] |
| 090 | a 0 [0,36851] | b 1449.72 [0,32423] |
| 091 | a 0 [0,31504] | b 2011.47 [5373,29500] |

At each 120 s multiple within B's trimmed span require a listed
mark at most 5 s old on each tag at both t−60 and t. Start a new
bout on gaps ≥480 s. Use raw trimmed times for these checks.
Count in (t−60,t] after removing every mark in any run of at
least five consecutive gaps <.2 s through t. Include runs that
began earlier. Veto if two sequences of five consecutive raw marks
entirely within the minute match on both tags with each gap
difference ≤.002 s and first times within 2.5 s.

Read positive-down p sampled at 10 Hz from zero. Require finite
samples, [on+30,off−30) in sensor time, exclude each inclusive
[listed fault](../pressure-faults/faults.csv) expanded by one
second on each side. Then add 11.23 s at and after sample time
6432 s on 091a only, leaving clicks unchanged. Add tag offsets.
Use last reading at or before a tick within .1 s. Require a full
uninterrupted 10 Hz sequence between selected readings on B from
t−120 to t and on A from t−60 to t. Both depths at least 100 m at
t−60 and t. Never require a future click.

Per directed pair visit issues chronologically. Pair to nearest
earlier unused issue within 900 s in both same bouts (last raw
mark at t), differing by ≥10 in A count and ≤20 in B count.
On each tag require absolute difference ≤100 m at t and ≤30 m
in signed change from t−60 to t. Consume both before checking
B pressure through +60 s by the same continuity rule. No rematch.
Retain high-A minus low-A contrasts.

## What would change the conclusion?

Retracing R is the lesser of total rises and total descents over
the grid, equivalently half the excess of path length over absolute
endpoint change. Check both. Use identical matched B minutes and
endpoints at each resolution. Compute R on nested 20, 10, 5 and
1 s grids on the preceding (−120 to −60), concurrent (−60 to 0)
and following (0 to 60) minutes. Verify monotonicity under
refinement for every curve. The 1 s version is descriptive only
because of sensor noise. Primary outcome **R5 − R20** isolates
reversals lost between the original ticks. Primary contrast is
the high-minus-low difference in that quantity next minute minus
the difference in the concurrent minute. Separately report R5,
R20 and their direct difference identity. Show examples and how
often the coarse grid says zero despite ≥1 m on the 5 s grid.

Average matches within date then dates equally. Combine 090 and
091 for block omissions, treating each available date equally
inside its block for the equal-block check. Require at least
three blocks with ten complete matches apiece. A useful hidden
signal requires ≥1 m primary, positive on every block omission,
positive with equal block weights and larger high-minus-low hidden
motion next minute than in either earlier minute. Require positive
R5 next-minus-current difference too. Otherwise report failure
or insufficient coverage. No row-level significance test.

Test sensitivity to tick placement without changing the horizon.
For k from −9 through +9 integer seconds use ticks 0, 20+k, 40+k,
60 on **each** minute. Report min and max next-minus-current
contrast and sign changes, with no selection of a preferred grid.
Repeat with fixed 5 and 20 s ticks after replacing each sampled
depth by the median over the last 1 s (ten samples, including the
tick) while retaining only pairs with all these samples continuous
within the original valid recording. Require positive hidden
contrast there and the same three-block support. For clock and
displacement controls rebuild issues on shifting A's clicks and
pressure together by −300, −60, +60 and +300 s. Require primary
positive at ±60 and above both ±300 values, each with adequate
coverage. Nonsynchronous or later A information is diagnostic.
If the owner obtains different nominal matches, reconcile them
before claiming agreement.
