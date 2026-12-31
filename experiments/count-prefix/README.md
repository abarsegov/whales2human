# Can the count forecast run without knowing the rest of the session?

31 December 2026 UTC · @abarsegov with Codex · exploratory follow-up to
[#5001](https://github.com/DenisSergeevitch/whales2human/pull/5001)
on the same Dominica records. [FL241](plan.md) · [returns](score.txt) ·
[FL242](shrink-plan.md) · [weight bounds](shrink.txt) ·
[FL243](groups-plan.md) · [linked wearers](groups.txt).

The earlier loss has an exact interpretation using only earlier
outcomes on each test session. Counting each prediction equally
within a date, including cold starts, also favors the own-history
baseline. Even with hindsight, two global adjustments can cut its
mean squared error by **less than 0.043%** on the primary roster.
The limit is specific to the two fitted linear rules and these records.

## What is predicted

At a listed focal return T, score its count change since the previous
focal P. Use the eligible other-labelled coda A that ended last
between them. The own fit uses P's count. The augmented fit also
gets count(A) minus count(P). Estimate slopes on other dates by
ordinary least squares after centering within date and tag. All
inference conditions on the completed annotation and selection rules.
This does not predict whether a whale will return.

### Accounting for the test-session mean

The #5001 slopes, 244-return sample and −0.01060562 equal-date
MSE gain reproduce. The test objective centers a residual series
within session. For fixed training slopes b set r = y − b·x,
where y is count change and x can use raw previous count. Any
constant subtracted from that predictor disappears under centering.
For a session of m returns the sum of squared deviations of r about
its overall mean is exactly

```text
sum over j = 2,...,m of ((j−1)/j) × (r[j] − mean(r[1],...,r[j−1]))² .
```

Adding a new residual to the previous centered sum of squares gives
that increment by expanding the two means. At each return predict
b·x plus the mean of earlier residuals. No future residual is required.
All earlier targets here ended before the next issue time. The first
prediction contributes zero weight, and the original within-date
denominator still includes it. This identity is for squared loss.
It does not recover absolute error or individual centered residuals.

We checked exact equality in each date and both fits, verified the
slope calculations using pairwise rational moments and centered sums,
and changed held-out outcome suffixes with predictors fixed to check
that earlier operational predictions stay unchanged.

## Counting every forecast

For a first return take the mean training residual. Thereafter take
the mean of prior completed residuals from the session. Average losses
within each date, then average dates equally. Positive gain favors
adding A. MSE is in squared clicks.

| Evaluation | Returns | Dates | Own | Augmented | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original centered criterion | 244 | 13 | 2.07679 | 2.08740 | −.01061 |
| Operational, same roster | 244 | 13 | 2.70433 | 2.72935 | −.02502 |
| Operational, include singleton sessions | 246 | 14 | 2.51165 | 2.53403 | −.02238 |
| Same, later forecasts alone | 226 | 13 | 2.78062 | 2.80633 | −.02571 |
| Hold out connected wearer groups | 246 | 14 | 2.51888 | 2.62990 | −.11102 |
| Group holdout, restricted records | 158 | 13 | 3.01109 | 3.25692 | −.24583 |

Nine of 14 dates improve in the primary operational comparison, yet
the larger losses outweigh those gains. Omitting one test date at a
time gives gains of −.03698 to −.00248 without retraining. Of the
−.02238 net gain, −.00381 comes from first returns and −.01857 from
later ones. Mean absolute error rises by .03809 clicks. The 15 wearer
IDs tie the 14 dates into seven connected groups. On holding out
entire groups the loss increases. The restricted run uses the same
partition and no replacement triples, removing 43 linked and then
45 disputed cases under the [specified screens](groups-plan.md).
There the augmented forecast loses after any test-group omission.

## Could weaker updating help?

Let each model shrink its intercept toward its training mean with the
same nonnegative pseudo-count k, allowing infinite shrinkage. An
additional weight a in [0,1] blends the two forecasts, from own to
fully augmented. We allowed even an oracle to select both parameters
globally on the scored records. For each pair of choices compare
with the own forecast at that same k.

| Held out | Feasible relative gain | Certified upper limit, rounded up |
| --- | ---: | ---: |
| Date | 0.03412% | 0.04242% |
| Connected group | 0.02044% | 0.02911% |
| Group, restricted | 0% | 0.00085% |

For own error e and step d from own to augmented, the gain is
2a mean(e d) − a² mean(d²). On rows with m earlier outcomes, both
e and d are affine in k/(k+m). Cold rows always use the training
mean. Partition k/(1+k) from 0 to 1. On each subinterval take
quadratic Bernstein bounds within each m, then sum outward-rounded
lower bounds on own loss and squared step and upper bounds on the
linear term. Maximize that upper quadratic exactly over a. If the
denominator lower bound is nonpositive, the trivial bound is 100%.
Direct per-return calculations check attainable values. Rational
arithmetic and dyadic subdivision leave a gap below .01 percentage
points on each panel. These are deterministic optimization limits,
without uncertainty intervals for new data. Weights chosen using
the answers are diagnostic only.

## Scope and replay

Earlier calls may share animals, background or errors. Focal status
and count are annotations. The deployment table can screen attachment,
but a recording alone cannot identify a listener, establish direct
arrival, rule out echoes or verify hearing. Test folds may be earlier
in calendar time than training folds. Roles, boundaries, tag links
and training membership come from a completed catalogue. Smaller,
nonlinear or context-specific responses remain open.

Use a clone containing 78a081996c67239df27178f3bed317eab64bed8d and
Python 3.12.14 standard library with assertions enabled. From this
directory set CSV to the original retagged S19A CSV and run

```sh
for name in score shrink groups
do
  python -I -B "$name.py" "$CSV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Credit Assayag, Gero, Paradise and Diamant and the Dominica Sperm
Whale Project for [S19A](../../SOURCES.md#s19a-retagged-deployment).
Separate CSV terms unclear. Only code and aggregates shared. Pinned
[copy links](../../tools/coda-pairs.md), [shared clicks](../../tools/shared-clicks.csv),
[row audit](../s19a-rows/rows.csv), [tag limits](../../tools/s06.py)
and [deployments](../behaviour-labels/deployments.csv) provide the
metadata checks. Codex designed and ran these extensions and verified
the counts and calculations. A second agent checked the identity
and chronology caveats independently.
