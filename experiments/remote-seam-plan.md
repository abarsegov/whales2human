# What if the rotation wraps the last click itself?

Exploratory review response, 21 December 2026 UTC. Renat Bogdanov
[asked about the seam](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927005704).
The [May replay](https://github.com/DenisSergeevitch/whales2human/pull/516#pullrequestreview-6438168171)
already distinguishes start-based wrapping from a post hoc end-based
sensitivity. We know all three primary p-values in remote-overlap.md.

- Same inputs, #1056 and #465 commits and observed designs as the
  [repeat replay](repeat-replay-plan.md). Run original, exact-only
  collapse and both affected files out. The remote scorer uses an
  empty flag set. The separate #465 mask review is outside this test.
- Recreate all 499 offset sequences with the original random generator,
  seed, sorted tags and cluster order. Assert agreement with every
  returned line and end for start-based wrapping before changing it.
  For positive-length clusters [a,b) compute a + ((end + u − a) mod L)
  instead, L = b − a. Check via a second path applying an extra wrap
  to original spills. Keep degenerate clusters fixed. Count affected
  row-draws, rotations, equality at the boundary and event exposures.
  Test synthetic crossing, equality and non-crossing cases.
- Change no risk set or observed fit. Recompute E_rot, median rotated
  coefficient and p_lower with 499 full adjusted fits per version.
  Verify event cues via direct inequalities. Compare to previous
  E_rot, p and observed estimates. Call the decision sensitive if
  E_rot <30 or p_lower >.05 or the original verdict otherwise changes.
  No new discovery claim. Even unchanged ranks cannot guarantee a
  valid randomization null. Preserve the start rule as the primary
  replay and explicitly label the alternative.
