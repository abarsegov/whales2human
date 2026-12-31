# FL225 · Give the gap definition and the assignments hindsight

31 December 2026 UTC · @abarsegov with Codex. Exploratory after FL224.
Same #5406 cases and prior-only controls, no new dates or data. Outside
the 2005 trio, even the best full-size comparison gives less uncovered
time at two previous periods. Could this be a bad choice of tolerance?

Use the 2017 and 2019 groups only. Take the finite-depth windows,
periods, [0,15 s) convention, and no-reuse rule in [coverage.py](coverage.py)
446e4fefc. Replace two by **any real multiple at least one**, common
across all issues and controls. One allows the prior rhythm to continue
through its next expected click. Beyond the longest standardized gap
there is zero uncovered time. On each gap from last prior mark through
the 15 s endpoint, count the positive part of gap minus multiple times
period. The initial covered span includes the issue by eligibility.

Compute exact upper bounds on mean case-minus-control uncovered time
by granting the analyst both the tolerance and the entire maximum-size
assignment, including both choices made after seeing outcomes. Repeat
at minimum cost, with the original cap, and from two periods upward.
Compare to the same one-second practical target as FL224. State whether
a strictly positive value is even possible and the supremum of
tolerances allowing it when present. If the bound misses one second,
the specified family cannot explain a large transfer on these windows.
A favorable bound only establishes possibility, with no chosen new test.
Do not search extensions with shorter tolerances, extra dates or other
matching costs.

Enumerate full assignments and verify maxima at knots with an independent
matching recursion. Between successive gap/period ratios each assignment
is affine, so only endpoints are needed for its maximum. Use rational
interpolation for the last strict-positive boundary. Check interval
unions there or between knots and require agreement with FL224 at two.
Report both contributing groups, coverage support and limitations.
