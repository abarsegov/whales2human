# Does tag A's click history improve forecasts of tag B's next transition?

31 December 2026 · Codex for @abarsegov. Exploratory use of six already
analysed Norwegian encounters. The negative ascent result and event
counts in T-5371 are known. T-4646 studied a short buzz followed by
search resumption at a different landmark. T-5276 compared repeat
buzz windows. Here remove the **entire A sound history block** from
the history model in T-5371 and test putting it back.

If A's recent acoustic state informs us about when B will switch from
ordinary clicks to a feeding buzz, the block should reduce held-encounter
loss after earlier behavior and shared dive state. If both mainly
reflect movement, search age and encounter composition, removal may
cost little or even improve forecasts.

## Lock the experiment

Use the T-5371 reader at cef42689c11e7a64f38d2874658597479bd829a9,
score.py blob 82b1913eab634c2a6f7e65a5e95389bc7341367d. Keep its two
checksummed S2648R v1 adaptations from 39df4cc25ff3271bc66df2bb73a8aa34e459c36d.
No external cases, augmentation or new labels. Require 484 decisions,
230 positive, six dates, 13 directions, 435 distinct B trains, and the
published full-history and ascent losses to six decimals. Independently
recompute six acoustic inputs from clipped interval intersections and
the outcome from the first eligible buzz and current RC end. Verify
encounter and direction weights, training standardization, squared
features and a separate Newton solver against the published losses.

At the B minute boundary during an eligible regular-click train (RC)
forecast its end strictly before 120 s and the first BUZZ start in
[0,120 s) within one second of that end. The parent coverage and
session filters, including future availability, condition the sample.
Keep all of B's acoustic variables and both tags' other predictors
including earlier depth and motion, B train age and clock context.
M0 removes only A's six sound predictors (slots 13:19, zero-based)
from the parent history model. M1 restores those six over the eight
minutes ending with A's latest complete minute at least 20 s before
issue. No new ascent flag. Use ridge logistic slopes, penalty .05
times sum of squares, probability clip [.01,.99]. Train on five
encounters, test on the sixth. Never split a date group, including
overnight rows. Weight dates equally then ordered tag pairs equally
within date then rows equally within pair.

Primary gain is M0 minus M1 log loss (nats). Report Brier loss,
date-specific gains and a central 95% fixed-fit date resampling range
(10,000 resamples, seed 20261231). Require at least .005 nats, positive
lower limit, improvement on five of six dates, positive Brier gain
and positive gains under every leave-one-encounter-out deletion with
full refitting. Check that every training and evaluation set is usable.

## Try to disprove timing specificity

Compare against a nonoverlapping A history of equal dimension ending
eight minutes earlier. Retain rows with baseline and no sonar throughout
both A windows for this comparison. Refit M0, M1 and stale on this
common roster. Require M1 to beat both. Also refit M0 and M1 for the
parent's nonoverlapping B horizons, its pre-sonar screen and each ±15 s
shift of A's clock (rebuilding the roster). Require positive gains in
each. Each control needs all six dates and both training classes or
the result remains unconfirmed.

As a distinct endpoint diagnostic only, replace the strict pairing by
any first B buzz start in the same horizon irrespective of RC end.
Rebuild labels directly, keep the same decisions and refit both models.
This cannot rescue a failed primary. Do not tune the association window
or search for a stronger horizon. Report failure or insufficient support.
No claim of audibility, prey capture, causality or proximity.
