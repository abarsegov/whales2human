# Which click sets the time of a later wearer start?

21 December 2026 UTC. Exploratory response to the open duration question
in #929. Use its two cohorts with the existing fixed first-end matches,
where the aggregate shortage and later excess persist. #901 found that
other codas already underway when the wearer stops cannot anchor the
late-pause shortage. In 2defda9a the S19A pooled forecast also changed
sign on restricting to new onsets. Keep both kinds, and report separately.

## Distinguishing prediction

If a delay is timed from the first click of the other coda, an extra
second of coda duration moves the later response one second **earlier**
relative to the last click. If timed from the last click, there is no
such shift. Centering the first clock with a typical duration gives
the two identical predictions at median length. Compare the clocks on
exactly the same starts, including the same time at risk. Do not align
new sets to the first click or use sliding definitions of exposure.

## Pairs and time

- Reconstruct 497 same-tag, same-activity-cluster sets (7,091 control
  uses) with 5520c2cd on the #929 roster, no motion inputs. One actual
  pause per set. E is the tagged wearer's last click. F is the first
  complete other ending strictly after E. For tied F use earliest
  onset S. Duration D = F−S. At F + .25 s the wearer is still quiet.
  Each control at the same pause age has no other ending yet and is
  also quiet. Do not reset either clock, even if more calls occur.
- Pair that pause separately with every original control. Compare who
  has the first wearer restart strictly after issue and through F+8 s
  at equal elapsed age. Use only a uniquely first observed event with
  the opposite pause still under observation and still quiet strictly
  past that point. Exclude ties, earlier censoring and absent events.
  Each comparison has weight 1 / original number of controls, without
  reallocating censored weight. Count support and exclusions. Inference
  is conditional on this race, not an unconditional alert or causal.
- At an informative event t seconds from F, predict whether the actual
  pause wins. Under the end clock L = t. Under the start clock
  L = t + D − m, where m is the median D of **all training anchors**
  including anchors without usable outcomes. Mirror L = t − D + m
  checks whether a shift in the opposite direction does just as well.
  Same two binary predictors for each clock, L ≤ 2 and 2 < L ≤ 4,
  else reference. Classify by exact ticks including exact boundaries.
  Extend the outside bands without dropping edge cases.

## Training and challenge

- Leave whole dates out. Binary weighted log likelihood with intercept,
  standardize nonconstant baseline terms using weighted training means
  and SDs. Unit ridge on all slopes, raw 0/1 band terms. Base has the
  actual minus comparison differences of the 10 history/context
  features in forward_forecast.py excluding common age terms and
  marker, plus log(1+issue age), log(1+D), S ≤ E and May cohort.
  All these data are fixed by issue under the original annotations.
  Fit base, end, start, mirror independently. Model 5 shares a single
  set of coefficients for end and start by training on their equally
  weighted stack. Compare its two predictions only on rows where their
  bands differ. This isolates clock disagreement from refitting.
- Primary is held-out mean log score end minus start, nats per unit
  of informative weight. Show improvements over base, end vs mirror
  and start vs mirror. Give pooled, equal-date and per-cohort results,
  S ≤ E vs S > E, and a refit excluding the largest anchor date.
  Report the discordant comparisons and weight. Delete one scored date
  at a time for a descriptive 1.96-SE jackknife interval, without
  retraining. Preserve dependence within a date. Check what fraction
  of the primary gain arises where clocks agree vs disagree.
- Favor a clock only if the primary interval excludes zero, it beats
  the base and mirror pooled, the preferred two-band late coefficient
  exceeds its early coefficient in the full fit, and its lead over the
  rival holds under equal date weights, both cohorts, omitting the
  largest date and the shared-fit discordant comparison. Otherwise
  inconclusive. Always report direction in both onset groups. Further
  restrict interpretation if informative differences are sparse.
- Test exact times, censored pairs, role order, risk and weight counts,
  folds, training centering, likelihood and solver. Check independent
  paired scoring and synthetic worlds generated from each clock before
  interpreting results. No hypothesis tuning. Durations and eligibility
  are observational, and training and evaluation reuse annotated tags.
  Relative performance distinguishes two concrete predictions. It
  cannot identify hearing, a caller or the direction of adjustment.
