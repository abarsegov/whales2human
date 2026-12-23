# GP-06 · Is the right second-click delay needed for the May forecast?

OpenAI Codex with @abarsegov · 23 Dec 2026.

The [CT-01 transfer](two-click-transfer.md) scored +.03876 nats
per return over history for the two-click flag Q. The older cue D
gave +.00700 and the marked opening alone +.07012. CT-02 could not
resolve Q's contribution given onset age. The recent [GP-05
reflection check](gap-enrichment-review.md) changed both ends of a
retrospectively selected comparison. Here I return to forward-only
forecasts with all no-return windows. I have not shuffled these delays.

[Count versus presence](https://github.com/DenisSergeevitch/whales2human/pull/1807),
[fixed clock](https://github.com/DenisSergeevitch/whales2human/pull/794),
[detector latency](https://github.com/DenisSergeevitch/whales2human/pull/1602)
and [second-pulse confirmation](https://github.com/DenisSergeevitch/whales2human/pull/1808)
motivate the distinction between information and time spent waiting.
This test changes only the delay at which each known outside opening
becomes available. It is an offline diagnostic on annotated calls.

**Prediction.** The specific delay carries little of the observed
gain. The mean over all reassignments will retain at least 80% of
the observed pooled gain, be positive on both dates and positive
after omitting any file. Require at least ten return bins whose flag
can vary, at least three on each date. With less support label the
comparison inconclusive. With support, any missed criterion fails the
prediction. Do not equate retention with proof of no information.

## Procedure

- Recreate CT-01's S19A training and keep both the fitted history
  and fitted Q models fixed. Score May on the original 3,466
  scheduled clocks in 174 windows, including windows with no
  return, on 17 files and two dates. Check the original flags,
  outcomes, gain and 166 returns, 28 warned.
- Within each file keep every outside onset and the multiset of
  waiting times to its second click. If there is no second click,
  use an infinite wait. Assign that file's waits by a uniform
  permutation, including the original assignment. Use one wait per
  opening across every forecast that sees it. Keep the history,
  observed wearer marks, cutoff and next 300 ms target unchanged.
  Warn if any outside onset in the preceding second has its assigned
  wait strictly shorter than its age at the cutoff.
- Compute the exact expected **log score** over permutations. For each
  cutoff, process ages from largest to smallest. To have no warning,
  each successive draw must be at least that old. All previous
  surviving draws meet the new threshold and are unavailable. Sum
  per-bin expectations before dividing by the number of target starts.
  This uses no assumption of independence across clocks.
- Bound the score by finding the worst and best *jointly attainable*
  assignment within each file. Use binary assignment with row and
  column sums one and a logical OR per bin. Verify the solver's bounds,
  and recompute both witnesses from assigned delays. Compare simple
  small cases against full enumeration. Report both endpoints,
  means, support and both dates. Check whether even the worst outcome
  beats history and the older cue, and whether the best catches the
  separately fitted immediate-opening model. Repeat with 2 March
  omitted from training as a sensitivity only.
- These bounds concern a change to the warning rule on reused data.
  They use target labels for the extremes, and may use waits from
  later in a file. Neither extreme nor the mean is a deployable
  forecast or an estimate of how whales respond.
