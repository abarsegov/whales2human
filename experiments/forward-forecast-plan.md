# Will the ending improve a three-outcome forecast on unseen dates?

21 December 2026 UTC. Exploratory after 007062a2. Unlike #949's event
likelihood at changing ages, use one fixed comparison set per first ending.
Ask if the apparent early shortage and late excess contribute useful
information beyond the wearer's rhythm and surrounding activity. This
diagnostic deliberately balances the two roles. It cannot estimate an
unselected timeline's event probability. The data and timing choices are
already familiar. No causal claim or new recordings.

- Rebuild the exact same-cluster roster, 497 anchors and 7,091 control uses.
  At each anchor and control age score the first wearer start in (.25,2] s,
  (2,4] s, or neither by 4 s from that anchor or comparable time. Both roles
  are silent at issue, 250 ms after the reference. Give each anchor weight
  .5 and its controls .5 in total. Split entire dates for fitting, so no
  role of a pause can straddle folds. No tag or date identifiers as features.
- Baseline uses log(1+seconds) since wearer end at issue, its square, the
  preceding wearer gap capped at 60 s and logged, a missing-gap indicator,
  logged duration of the wearer's last coda, logged counts of complete
  wearer and other ends in the last 60 s through that wearer end, the
  #929 five non-band covariates at issue (including running and recent
  onsets). Follow #929 conventions for retrospective completion and flags.
  Use zero plus indicator when a previous gap is unavailable. The enlarged
  model adds just the binary first-end marker. Include a sensitivity omitting
  #929's five current terms to separate the value of older activity and
  the concurrent context. No tuning or further features.
- Fit multinomial logit with the third category as zero reference, training
  role-weighted centering and SD scaling (constant columns set to zero),
  intercepts unpenalized, penalty one half the squared norm of the other
  coefficients. Use known outcomes only for fitting. Confirm gradients.
  At test use Brier loss summed over three categories. Positive gain means
  baseline minus enlarged. Score every use. Record no documented start as
  neither, then bound the difference given missing endings using a single
  unknown restart per censored pause across roles from censor time onward.
  Keep fitted probabilities fixed. These bounds cover evaluation loss only.
- Primary gain is pooled per anchor. Require strictly positive lower loss
  gain in S19A and S04, over all held-out scores, and for an equal-date
  average, with the enrolled marker decreasing early and increasing late
  average predictions on actual anchors. Give the range of single-date
  scores and a delete-one-scored-date jackknife interval for the pooled
  lower gain (no refits for that sensitivity). Require its lower endpoint
  above zero to describe the evidence as stable. Report the gain on the
  exposed and control roles separately, and against an intercept-only
  training frequency. Describe possible selection by activity clusters,
  limited days, known coding conventions and time since wearer call.
- Verify exact cohort and roster counts, weights, absence of shared dates
  across folds, probability sums, independent loss algebra, and boundaries
  of the common-censor calculation. Compare an independent solver if the
  conclusion depends on a close numerical result.
