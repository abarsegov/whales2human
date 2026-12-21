# Which early waits end, and how much does refitting help?

21 December 2026 UTC · exploratory diagnosis, not a new validation.
In early_risk.py adding 63 cued steps across the three panels added
zero cued hits. Yet refitting raised development's incremental cue
gain from .002681 to .008584 on these same expanded observations.
Separate allocation among pauses at the same point in the cycle
from an improved forecast of how many end. Check absolute log scores.

- Use the 'all' panel of early-risk-plan.md. Same observations,
  development date exclusions and fitted parameters as the fixed
  and refitted comparisons. No new coefficients. Evaluate all four
  combinations of the old/new history vector and the old/new scalar
  cue increment. Split the change in incremental log score between
  history and increment by averaging contributions over both orders
  of replacement. Check whether the history change accounts for
  at least half the positive development change. Report absolute
  changes in baseline and cued log score on this identical target.
  A larger increment can coexist with worse absolute performance.
- Within each date and exact 200 ms elapsed bin from the last wearer
  start b, condition the forecast on the number of wearer hits there.
  For n such steps with k hits and predicted logits z, use the
  probability for the subset proportional to exp(sum of its z).
  Normalizer is coefficient k of the product of (1 + u exp(z_i)).
  The change in log probability for the realized subset measures
  allocation at fixed k. The rest of the original gain measures the
  change in the modeled probability of k. This decomposition of the
  independent Bernoulli working score is an identity. The steps are
  dependent and not simultaneous. No exact significance test.
  No pairing to future pauses was used to train or place a forecast.
- Show both components with the old and the refitted models and
  changes after refitting. Keep the original denominator of all
  eligible pauses per date and equal date weights. Count informative
  groups with both outcomes and both flag values, their hit totals
  and cued hits. Show every date and the single-date deletion range.
  Check ties and zero-information groups, brute-force small groups,
  and compare to an independent convolution of count probabilities.
- If refitted allocation is nonpositive in development, later or
  May or after removing a date, do not claim that which wait ends
  is robustly recovered. Ask separately whether most of the refit
  improvement in development lies in the count component. These
  are diagnostics of a failed exploratory forecast. No recovery of
  true exposure or missing calls, no causal or timing conclusion.
