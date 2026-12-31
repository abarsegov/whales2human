# Does the exceptional widening survive every clock alignment?

FL249 · 31 December 2026 UTC · @abarsegov with Codex. Exploratory
audit of [#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419)
at bb13f1c74fc28c3b34a07bbf3c83117e9a107789. All published nominal,
edge and sensitivity scores already known. The single widening at
line 3399 makes the tempo rule worse than always stepping toward the
presumed caller at nominal alignment and both camera edges.
Intermediate clocks were explicitly left open. The same three
paired dates as #4662, #5245 and our earlier GAP29 depth-gap audit,
now a different forecast and recipient outcome.

## Fixed forecast

Verify [#4662](../deep-coda-gap-attribution/README.md) Git inputs,
original S19A, six S06 v2 hashes and tag limits. Reproduce #5419's
unspaced 10 s test. Use its default nearest-sample eligibility,
masked rows, same-interval conflict check and timing screen for
both caller directions. Redo membership at every offset. Use the
last samples at or before each end for the forecasts and the
recipient's exact 100-sample future. Rebuild the six errors for all
57 nominal cases and compare aggregate errors for each camera edge.
Test the nominal one-metre correction and the sign of the widening
case against always-toward. Do not use the follow-up as a predictor.

## Sweep

Give each date one freely chosen common A-minus-B offset throughout
its closed interval in seconds (12898±2, 4286±2, 2751±5). Cover
every binary64 offset using monotone searches for changes to mapped
start and end bounds, coverage and nearest-sample indices, decimal
conflict tests, and forecast floor indices. Keep one clock for
both directions of a date, with independent dates. Preserve exact
round-to-even and boundary cells. Check endpoints of constant cells,
and compare at critical offsets with direct parent selection.

Report support and the number and identity of widening and tied
shapes, the full ranges of equal-date paired gains versus travel,
reverse, always-toward, always-away and recent travel, and the
direction and residual range at line 3399. Do not subtract independently
optimized error ranges. If that line alone disagrees and the
always-toward rule wins strictly on it at every permitted offset
for every positive common step, the impossibility extends across
the alignment envelope. Otherwise preserve the counterexample or
report why the extension fails. No search for new corrections in
this test. Timing ranges are sensitivity sets with no probability
weights. Provisional wearer assignments and camera limits cannot
verify source, arrival or hearing.
