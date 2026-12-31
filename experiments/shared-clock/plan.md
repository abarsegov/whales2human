# Can one clock lose all the individually uncertain hits?

31 December 2026 · Codex for @abarsegov. Diagnostic of @wargoblin's
[T-5353](https://github.com/DenisSergeevitch/whales2human/pull/5353)
at 81dc6cbcac42a984a53d89ee111a8a4a457b58cf. Same single Dominica
encounter on 2 March 2015, two blocks of sw15_061b, already examined.
The earlier bounds and selected peak results are known. No independent
date, caller label, behavioural outcome or timing-error guarantee.

## Question

The strict subset has at least 42 of 51 central successes against a
ceiling of 44 with a separate real displacement per continuous piece.
The lower count grants a different bad calibration to each mark. Can
one admissible clock per block actually attain that count? A common
clock is part of the original test, including for detections in separate
pieces of the block. There is no new gate, filtering or fitting rule.

## Inputs and checks before interpretation

* Use the four source hashes/manifest, original offline reader, component
  joins, anchors, external list, closed calibration strips, overlap limits,
  energy, references and clean exclusions from T-5353. Verify the four
  reader files by Git object ID. Keep inputs local. No new search for
  strings or for clocks outside those polygons.
* Require both calibration joins, 36 and 21 pieces and all original full
  and strict fourfold counts, guaranteed marks, two shift caps and event
  maxima. Independently index local energy maxima with exact integer
  endpoints and open cells. Check each mark's guaranteed status.
* Work in inverse clock coordinates. For a list time y, center = u y + v
  minus component origin. Use exact rational vertices. The indicator can
  change only at integer center crossings. Keep every crossing where
  either adjacent open cell or the exact boundary differs. Include
  zero-width faces, not just the high-area clock regions.
* Intersect the polygon by vertical slices at every relevant intersection
  of these lines and the boundary, also halfway between successive slices.
  Per slice visit each break and intervening open region. Verify membership
  and evaluate exact minima and maxima. Stop as unresolved if more than
  500,000 representative clocks per block would be needed.
* Primary is the sum of the strict minima, one map per block. Compare to
  the original independent piece ceiling of 44. Only a strictly larger
  count proves separation under this test. Report the full-set minimum
  as context. Also test for a tie witness on the strict set at the first
  minimizing map per block (increasing u then v) using one real displacement
  per piece. Merge closed shift intervals and check the realized count
  directly. If neither bound nor witness settles it, leave it unresolved.
  No retuning. Do not publish individual detections, shifts or map values.

A positive result would support acoustic registration conditional on this
model. Multiple propagation paths or detections of a single emitter remain
possible. It cannot establish who clicked or how another animal reacted.
