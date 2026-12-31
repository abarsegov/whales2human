# FL224 · Does B's detection list also thin out?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after FL222–223,
[#5387](https://github.com/DenisSergeevitch/whales2human/pull/5387)
and [#5388](https://github.com/DenisSergeevitch/whales2human/pull/5388).
The 15 closest pairs in #5406 show shorter remaining regular time
concentrated in 2005. Switching to a buzz or quickly restarting could
give an annotated end with continued detection activity. Look across
the full 15 seconds, including everything after the archived boundary.
A late second click alone does not settle this. #5408 covers sonar.

Keep the exact FL222 prior-only graph, costs, seven groups, archived
clocks and issue times in [controls.py](controls.py) cf34fbca3. No
fit or independent dates. Work with B's distinct listed detections
having finite time and depth, rounded to nearest microsecond. At each
issue use the median of the last five gaps in that same run before
issue, fixed separately per window. In [issue, issue + 15 s), count
total time more than **two of those periods** since the last listed
detection, starting with the last prior detection and updating past
all annotations. One missed expected beat is tolerated. A burst can
only maintain coverage, never cancel a later break by its click count.

Score case minus control in microseconds, positive for more uncovered
time at the case. Also show control minus case detection counts in
the same window. No filtering by future marks. Report the number of
windows not bracketed by the list and repeat with finite times even
if depth is missing, changing only the follow-up events. Lack of a
later detection does not imply verified coverage or silence. Verify
uncovered time both by merging intervals and summing gap tails.
Test synthetic continuous, missing-beat, stopped and boundary cases.

Use the FL223 maximizing and cost-minimizing rules. Require >=12 pairs
and three groups, positive mean of at least 1 s at every optimal match,
positive after dropping each group or 199c run 153 and a positive
pooled result at the one-period cap. Require the same signs with all
finite times. Show the range over all maximum assignments and the
separate contributions of pairs with an earlier archived end in the
case, equal restricted times, and an earlier end in the control. Flag
concentration in the pivot and report its removal with rematching.
Do not tune the coverage span or treat count differences as a second
success route. This is a cross-check on the same source recordings,
with uncertain detection completeness, wearer identity and travel time.
