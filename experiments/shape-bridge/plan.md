# Is there room for an intervening voice in the 5R1 shape comparison?

FL238 · 31 Dec 2026 UTC · @abarsegov with Codex. Exploratory support
audit. [#5399](https://github.com/DenisSergeevitch/whales2human/pull/5399)
at f6b451f117ffdad9af58eefe3e521a40782a98a9 found no similarity gain in
wearer timing shape over local shuffles. This leaves open a different
prediction. Given P and T, successive listed wearer 5R1s, does the shape
of a complete intervening 5R1 marked on another role (A) improve the
forecast of T over P alone? Holding form fixed removes the count/type
route in #4998. #473 tested duration with an overlapping rival.
All 14 Dominica S19A dates here overlap existing work. No holdout.
I know the published outcomes. No P-A-T counts have been calculated.

## Eligibility before measurement

Use S19A, original line numbers with header 1, and the three #5399
fault tables. Verify all four SHA-256s. Keep sw133b out and exclude
sw106a ends from 30625 s. Normalize calendar dates. Wearer requires
Focal 1 and Whale 1. A requires Focal 0 and Whale >1. Keep the tag
with most wearer rows labeled 5R1 with 5 clicks before quality screens
per date, lexical tie break. Also quantify the maximum with ANY one
tag per date, no pooling across recorders. No biological identification.

Build P-T as in #5399. Within nonempty date/tag/REC/Bout, order
all wearer rows on start and line before exclusions. Reject tied
wearer starts, separations >30 s and touching or overlapping endpoints.
Endpoints must be exact 5R1 five-click, four finite gaps >=.015 s,
no other positive gap. End by sum of gaps. Reject both sides of focal
copy conflicts and all members on a tag repeated in one connected
component of the copy graph. Drop joined/doubled and shared-click
locators. Require the same half-open minute from first wearer start
with >=3 clean wearer 5R1s. Verify 93 parent edges on eight dates
after excluding singleton dates. Repeat for the known shared-click
relaxation (112 on nine). Stop and document any mismatch.

Require at least one A fully inside the open gap (P end, T start) in
the same group with the same shape eligibility and fault screens.
Use one opportunity per P-T regardless of how many A qualify.
Count support by date and recorder, including the number of distinct
dates with >=2 edges and total edges on those dates. To credit
recipient-specific support would additionally need independent tag
attachment and arrival confirmation. These counts are ceilings for
that stricter question.

## Could a design change rescue support?

On clean rows remove the block requirement for P-T, retaining the
30 s cap. Show a further generous upper bound by admitting any marked
A onset strictly between P and T starts with label 5R1 and count 5,
ignoring duration and A quality, including missing focal status with
Whale >1. Also count any labelled completed intervening type with
5 clicks and same quality, to isolate the form restriction. Calculate
the best one-view ceiling date by date. No stacking alternative views.
Check the opportunity counts with an independent enumeration joining
from A to its two wearer neighbours.

Before using any T shapes require #5399's minimum six dates with >=2
qualifying comparisons each and 24 such comparisons in total on
the primary preselected views. No weaker fallback. If it fails, stop
without a shape estimate and record the shortfall. If it passes,
freeze a separate forecast and decoy plan before scoring, requiring
wearer-history, local activity and timing controls. A failed support
screen says nothing about whether animals adjust their clicks.
