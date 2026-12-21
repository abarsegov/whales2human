# Does resolving every possible overlap still permit a reversal?

21 December 2026 UTC, after [the sampled comparison](interleaved-plan.md).
Its most pulse-coherent split resolves 30/31 overlapping pairs at
four calls per half. None of the 499 uniform assignments erases
the shortfall. Combining the worst sampled parents **and allowing
intact groups** does reverse it for added cues and censoring, with
11 and 13 overlaps left. This follow-up closes the gap between
those two questions. All results are conditional sensitivity checks.

1. Retain exactly the groups and split definitions from d9aea887.
   For every parent that can reduce its own overlaps, require the
   fewest possible conflicts with two children. Keep all other
   parents intact. Include **all** such pairings of child calls,
   including interleaving pulses and ignoring pulse variance when
   maximizing or minimizing the shortfall. Keep ≥4 calls per child
   as the stress case and ≥8 for the original support floor.
   Original cue, censor and outside roles unchanged.
2. Seek the exact lower and upper bounds on the pooled own-cycle
   deficit D at each floor and role. Enumerate each parent's options
   once up to child exchange. D adds across parents. Check counts
   against the previous combinatorial method and require exactly
   one residual pair for ≥4, 23 for ≥8. If minimum D is positive,
   no assignment of this type erases it. Otherwise exhibit a
   reconstructed witness, label it as deliberately optimized and
   report the 100-start and 30-rotated-exposure coverage checks.
   Report adjusted HR at those endpoints, with no claims of HR
   bounds or inferential significance.
3. Use an independent integer implementation for speed. Verify
   complete rows, exact time conversion, fixed original external
   cue memberships, native scale and limits. Compare all three
   deficit values to exact Python fractions on synthetic cases
   (boundary hits, overlap, censoring and clusters), all assignments
   for small parent families (≤200), and a deterministic selection
   of at least 100 per larger family. Check every reported endpoint
   by reconstructing its full Python risk sets. Require agreement
   before reporting a bound. No table of per-call times published.
   If full evaluation is computationally infeasible, keep partial
   checks and report unresolved groups. No change to the sampled
   pulse-coherence test or to the original #1056 verdict.
