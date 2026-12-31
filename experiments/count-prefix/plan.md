# Can one score each return without the rest of the test session?

FL241 · 31 December 2026 UTC · @abarsegov with Codex. Exploratory.
[#5001](https://github.com/DenisSergeevitch/whales2human/pull/5001)
at 10801ec67c4618520b9300a0aac31a61ac179250 found a positive
within-session coefficient but a −0.010606 equal-date squared error
gain for adding the preceding other-labelled count. I have seen these
results and its plan and code. Related #251, #896, #1242 and #3152
examine different losses or reassignment support. The 14 Dominica
S19A dates here have already been studied. No new reserved data.

## Distinguishing question

The held-out residuals subtract a session mean using all observations.
The estimand is within-session error. Could the negative gain disappear
when the intercept has to be estimated from past completed calls and
all predictions count equally, including each session's first? Check
an exact connection before comparing operational losses. No new slope
model, feature tuning or search over weights.

## Inputs and roster

Verify raw S19A SHA-256 (Assayag et al. and DSWP, original CSV with
header 1), [T-3074 links](../../tools/coda-pairs.csv) and the end map
in [tools/s06.py](../../tools/s06.py). Match #5001 primary. Normalize
dates, use tag-relative clocks, reject missing 0/1 Focal, invalid
starts, durations or counts, absent bouts, and starts at or beyond the
tag limit. For two linked focal labels exclude the double-click
locator if given, otherwise the higher line (same tag, rounded
microsecond start, count and codaNUM2018 as in parent). On a tag
retain first of same-role same-count starts within 2 ms. In date,
tag and bout, take consecutive focal annotations P and T. Require
0 < start(T)-end(P) <= 20 s. Among role-zero calls starting after
P ends and ending strictly before T, select the last by end, start
and line. Use listed durations. Preserve the original requirement
of two returns per session only for parent replication. Report
singletons separately and include them in the operational test.

## Fixed slopes and intercepts

Use y=count(T)-count(P), x=count(P), h=count(A)-count(P).
At T onset compare own x to x plus h. Fit training slopes by
within-date-tag centered ordinary least squares, omitting one
entire date each time. A session-wide constant in x cancels here.
Check the 244 cases, full partner coefficient +.065940 and parent
equal-date gain to within 0.00000051. Verify separate solutions by
exact pairwise rational moments and centered floating-point sums.
Stop and reconcile on discrepancies.

On the same 244, write r=y-b'X with the fold's fixed slopes. For
return j ordered by target onset and line, predict b'X plus the
mean of prior r, using no current or subsequent observations. Verify
prior T ends strictly before the forecast. Also check visibility of
the P and A intervals. Audit whether the retrospective centered
SSE equals the online squared-error sum with weight (j-1)/j for
j>=2 and zero on the first, using the original denominator. This
identity should hold algebraically, even if overlapping targets
invalidate its chronological interpretation. If any overlap, mark
it and use only completed prior outcomes in operational forecasts.

## Primary decision

Operationally use all eligible returns including singleton sessions.
At a cold start use the arithmetic mean of r across all training
returns of other dates (including their singletons). Subsequently
use only completed same-session outcomes as above. Equal returns
within each test date, dates equally. Primary gain = own MSE minus
augmented MSE. Require a gain of at least 1% of own MSE, positive
on more than half of dates, positive after any single test-date
omission, and lower MAE. Otherwise no robust incremental prediction.
Report the first and later contributions to the full gain and
unweighted warm-only performance as diagnostics. Test chronological
invariance to changing held-out suffix outcomes for fixed features.
These are counts conditional on an annotated start. Eligibility,
link status and boundaries come from retrospective records, and
training dates can be later than test dates. No claim about online
detection, verified identity, hearing or a biological response.
