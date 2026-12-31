# Can the flexible relationship be learned on other dates?

FL251 · 31 December 2026 UTC · @abarsegov with Codex.
Adaptive follow-up to FL250 and #5419. The free (unanchored) oracle
beats both comparators across clocks. Removing April 24 leaves at
most 0.00693 m over the date-specific constant. The anchored bound
missed the 0.05 m screen against that constant by about 30 micrometres
and the same date-specific function cannot be known in practice.
Treat that threshold as fragile. No independent confirmatory data.

## Freeze before fitting for transfer

Use the same S19A / S06 rosters and errors as FL249. On the other
two dates at nominal clocks, minimize equal-date mean absolute error
with a nondecreasing signed shift in first/last gap ratio. Allow the
fitted curve to choose the change of sign. Compare to (i) a single
signed shift fitted with identical loss, (ii) the recipient-only
recent forecast and (iii) travel. Hold out *all* calls and windows of
one date together. No individual identifier as a feature. A retained
individual across dates could still aid generalization. Do not claim
that dates imply disjoint animals. No tuning by test scores.

Resolve ties over step functions on distinct training ratios using
the exact loss with rational inputs, then smallest total absolute
step across distinct ratios, then prefer the smaller signed step
from right to left. Constant uses smallest magnitude then signed
value. Use only training knots (zero, clipping and exact fit points).
Extend by the previous value between ratios and the nearest endpoint
outside. As diagnostic only, repeat with a fixed zero at ratio 1
(insert a knot even if unseen) and with equal training call weights
to check leverage of the single call on 16 April. Verify loss against
independent enumeration on weighted training panels and planted
cases. Include a reversible timing-order check by permuting test
ratio labels within a day in expectation, averaging every possible
prediction per row, without refitting or treating rows as independent.

Score the nominal alignments first, then every allowed offset of
each held-out date with training clocks fixed. Primary gains average
dates equally. Retain only if the free equal-date rule saves at least
0.05 m over both the fitted constant and recent forecast at nominal
clocks, beats both on the two multi-call dates individually, keeps
both aggregate signs over the test-clock sensitivity sweep, and
beats the expected shuffled test assignment at nominal. Otherwise
retire this transfer method. An oracle failure cannot rule out every
trained rule against a weaker comparator. No significance testing,
new parameter search or claims about caller intent or hearing.
