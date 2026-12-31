# Did ten seconds change the opening signal or the evaluation?

FL280 · 31 December 2026 · @abarsegov with Codex.
Post hoc mechanism check on [FL279](plan.md), no new forecasts
for selection. All four date-by-shift comparisons lost against
both histories, despite small nominal gains with the wrong sign.
Moving A on **both** training and test dates changes who qualifies,
which A is used, its age, and the fitted predictor. A loss caused by
changed training alone need not show how a new recorder's clock
affects a deployed forecast.

Use the identical centered #5433 extension in [relative.py](relative.py)
and S299R, both directions, same two date folds, clocks, eligibility,
rolling medians, models and MAE. No new rows. Define gain as
MAE(both) minus MAE(cue). For each date intersect nominal and
both ±10 s test panels by B tag and anchor index. Require at
least 30 different nominal A anchors and ten for each B tag
per common date, or report unsupported. Verify B outcomes and
anchor identities are unchanged. Keep each full training panel
including its own eligibility at the indicated clock.

At each sign and on each date, measure nominal and shifted gain
on full panels. On common B issues cross nominal/shifted test
inputs with nominal/shifted training fits (four cells). Give
test substitutions the mean of the two changes holding the fit
fixed. Give training substitutions the mean of both refit changes
at fixed test input. Give panel composition the difference
between full and common changes. Require their sum to recover the
full change to 1e-10. Show how many B issues switch A anchors.
Also change **only** A's opening to the one selected with the
shift, keeping all histories and both fits nominal. This isolates
one input and can break physical pairing. It is a diagnostic.

The interpretation that timing alone consistently flips usable
test predictions requires positive common nominal gains and
negative common shifted gains at fixed nominal fit on both dates
and both signs. Changing only the opening must also reverse the
sign on each such comparison to explain all flips by the opening.
Show contributions of changed and unchanged A matches to the
test-only change, dividing both by the total common size.
Inspect whether absolute training contribution exceeds the other
two absolute contributions separately in all four cells. Accept
a mixed explanation. No clock estimation, no extra hypothesis
about a whale, no significance calculation.
