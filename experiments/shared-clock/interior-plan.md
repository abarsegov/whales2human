# Does the tie require fractional shifts or a clock exactly on the edge?

Follow-up to shared.txt, 31 December 2026, Codex for @abarsegov. Same
T-5353 strict set. A 42–42 tie was attained at the first minimizing maps.
All earlier scores known, one encounter. This is a numerical check of a
counterexample. No inference about plausible delay histories.

* Re-read the already identified S429C list only. Use the same short
  calibration strings, joins and crop overlaps. Check the calibration
  windows by testing intersections of pairs of strip boundaries in
  forward clock coordinates including the rate bounds. Require the same
  two placements and strict sample sizes. Recompute pressure energy from
  stereo samples independently. With the same reference and gate compare
  sums directly for each allowed integer shift, keeping one per component.
  Also report the subset displaced only by whole milliseconds.
* Try the lexicographically first maps in the original enumeration,
  the largest admissible forward slope then largest intercept at that
  slope. Report whether these endpoints attain the central 24 and 18.
  If not, use the actual first minimizing maps of shared.py as additional
  witnesses, with the same integer checks. Validation requires a tie
  or reversal together with the same clock for both scores in a block.
* Evaluate inverse clock mixtures from each endpoint toward the mean of
  its vertices. Use the same fraction for both blocks, 1, 1/2, ..., 1/1024,
  and 0. Require strict calibration inequalities at positive fractions.
  Publish all scores. A tie or reversal at any positive fraction shows the
  example can be interior. Do not claim optimality over untested maps.
* Stronger stress, sufficient only. Hold membership fixed and grant
  independent center perturbations of up to one sample and common shift
  perturbations up to one sample in each component. Bound central successes
  upward, shifted successes downward. Use the widest and narrowest gates
  for the peak and each unshifted reference sample. Restrict chosen shifts
  so all perturbed shifts remain inside 20–200 ms in magnitude. Require a
  nonnegative displaced-minus-central lower bound at a positive mixture.
  This is a stability diagnostic for the scoring rule, no estimated error
  bound on actual instruments. No further searching on this sample.
