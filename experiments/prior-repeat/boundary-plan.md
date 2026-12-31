# Are four unavailable histories doing the work?

FL258 · 31 December 2026 UTC · @abarsegov with Codex.
Post-score diagnostic. FL257 found any positive mixing fraction
feasible somewhere on 24 April when using all 22 histories and
none after restricting to the 18 with previous shortening observable
and rebuilding bursts. This does not isolate selection from changed
weights. The earlier comparison and #5425 are known. Same archived
tags on this one date. No tuning or validation.

Retain all 24 April clock states and original per-call burst
weights. Omit the four unavailable histories without redistributing
their weights except for a common normalization. Add them back in
every subset, still holding all other relative weights fixed.
Record shortening counts, whether some clock and positive share
can beat the same three competitors, the minimum number of restored
cases and whether any single history is necessary. Use earlier
line references from #5424 if relevant. Check an example whenever
feasible against the independent rational solver.

At full support, on the 18 fixed-weight issues, and after regrouping
the 18 issues, also isolate the prior vs current contrast.
For every camera alignment bound (prior loss minus current loss)
divided by share on (0,1]. It suffices to inspect its limit at
zero and the values at residual knots and one. Within a piece
it is constant plus a constant divided by share. Check also the
first-issue-per-burst weighting on the regrouped subset. An upper
bound below zero would show that the earlier label alone blocks
every strictly positive borrowing share there. An empty simultaneous
intersection without this property requires a weaker conclusion.
Do not interpret missing histories as randomized or independent.
