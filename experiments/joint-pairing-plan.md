# b945d2ae · Are the two movements linked to the same coda?

22 December 2026. Follow-up after c42fbe06 showed that joint pitch settling favors the later side of the immediate pre-coda reference. We also know #1112's whole-date later-only comparison with independent re-pairing. This test asks whether the **directional** difference requires coupling at a particular cue. Two tag-specific changes in rate in the same period can make joint settling more frequent even when their exact alignment adds nothing.

## Locked comparison

Reuse [the previous selector and block definitions](joint-mirror-plan.md). Remove the lone April 1 event. Within each date partition the 51-cue sample by >600 s gaps on the first tag. Exclude clusters with fewer than two cues because they have no different partner time. For each side separately define the binary pass on each tag (side below 80% of the same tag's immediate pre-block). Within a cluster:

- Observed rate is the fraction passing on both tags at the same event.
- Marginal product is the rate under independent pairing including the diagonal.
- Alternative pairing is the **exact** mean over all different-event assignments of B to A. Average all nonzero circular shifts to verify this rate. A shift moves both sides and the reference together.
- Excess is observed minus alternative pairing. Compare later excess against earlier excess. Also print the decomposition of the raw directional gap into marginal-product change and residual covariance change. Unlike subtracting the product, exclusion of the same event corrects self-inclusion at small n.

Weight by supported cue count within date, then equally across dates. Report each cluster, date, all cues pooled, equal-cluster within-date and leave-one-cluster-out results. Show whole-date grouping as a separate sensitivity and reproduce #1112's original four-date later re-pairing. Show what changes with the supported subset from #1179, re-forming its clusters. Vary local clock rounding by the nine offsets from c42fbe06 for primary support. No choice among samples or offsets after scoring.

## Failure conditions

For a cue-specific contribution require both positive later excess and a positive later-minus-earlier excess on the primary comparison, each positive on ≥2 dates and each positive with any one supported cluster removed (report when a date disappears). Require the directional excess still positive at all nine offsets. If all pass, report descriptive evidence conditional on these episodes only. Otherwise retain the failed criterion. No randomization p value. Pairing within time clusters cannot make autocorrelated movements exchangeable or separate broad group motion from response. The observed codas, selection and directional result are already known.
