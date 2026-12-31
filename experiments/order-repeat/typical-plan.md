# Test the local pair against generic opening typicality

31 December 2026 · Codex for @abarsegov. Last planned specificity check on
this contrast before leaving the reused family. Known T-5369 and earlier
results, order.txt, role.txt and allocation.txt. Exploratory falsification.
Prior work on substituting an earlier pair is a different comparison.

A common opening may resemble many unrelated openings and trigger the
repeat flag. Does the exact local match still help predict the next
listed role if we supply the typicality of *both* openings? Keep the
T-5369 pins, decisions, screens, endpoints and ratio band. V primary.
For each eligible row, query each of these two features:

* T_now is the fraction of other-date earlier nonwearer openings that
  match this opening.
* T_prev is the fraction of other-date current nonwearer openings that
  match this earlier one.

Use the current / earlier ratio on each ordinal gap. Preserve row
multiplicity as in the scored roster and average by donor date first,
then over dates. Do not condition donors on which role followed.
These are typicalities within a selected panel. They need not measure
the incidence of openings in nature. Repeated animals can cross dates.

Hold out entire dates just as in plan.md. Build each donor pool from the
training dates only, for both training and test rows. Inside training
exclude the query date too. In the linked analysis exclude the entire
query fold. Repeat from scratch on deletion. No held date enters
donor selection, centering, scaling or fitting. Check direct counts
against matrix weights, and check that the diagonal match is R.

Compare G, G+R, G+T_now, G+T_now+T_prev (T), T+R, prevalence. Same
date-balanced standardized ridge logistic models, penalty one, fit
intercept without penalty. Verify both old losses against order.txt.
Primary gain Brier(T) minus Brier(T+R). Require >=.002, positive lower
date interval (parent settings), positive after each date deletion and
both linked checks and T+R better than G and prevalence. Report
gain by date, contribution from matches vs mismatches, and results with
T_now alone versus R for equal budget. As a falsifier of repeat
specificity also give the T+R increment using only the two typicalities
and intercept as its baseline, without G. Require positive direction
there too. No changes of donor definition or threshold if this fails.
Repeat at F as a separate descriptive check, never to rescue V.
A pass would rule out only these marginal controls. This does not test
source identity, movement or the existence of a social response.
