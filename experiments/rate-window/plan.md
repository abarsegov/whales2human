# Can a different quartet fit under the same limits on every local rate?

31 December 2026, Codex for @abarsegov. Separate test of the stereo
quartet question in T-5353 by @wargoblin at
81dc6cbcac42a984a53d89ee111a8a4a457b58cf. The earlier piecewise
displacement study addressed energy over other windows. This one uses
only 1378 and the 7071 anchors from the same examined Dominica encounter.
All original outcomes and the variable-rate zero at 1 ms are known.

## One vote

The original 2.5 ms gate, 320 energy quartets, anchor tolerances, two
fixed rows H and L and consecutive-list rule stay frozen. Replace the
affine clock by *any* continuous map F whose every secant has slope in
[8250, 25250/3] ns per frame, the very same 1% bounds around 120 kHz.
No smoothness requirement. This model includes propagation changes.
Does H remain the only quartet that can hit all four under a single
map? Any second feasible quartet defeats uniqueness. Separately ask
whether a tie or reversal of H vs L is possible at the same gate.

* Read the pinned T-5353 inputs and original calibration/peak code.
  The prior audit searched 150 lists. Here use only its confirmed list,
  both complete anchor strings, the paper's 12 constraints and the
  full 1378 component. Require the exact two-anchor join, 320 candidates,
  affine uniqueness, H=4 and L=0 at all affine clocks, and a variable
  rate zero for H at 1 ms. Stop on disagreement.
* A hit in the closed ±r frames around p requires F(p−r) <= y <= F(p+r).
  A miss requires either strict opposite. Intersect anchor strips and
  these one-sided constraints. Enumerate all possible consecutive
  windows, pruning only by necessary time bounds. Compute the exact
  infimum of (highest minus lowest secant rate) / nominal rate for
  any competing row and for H <= L. Express in parts per million.
  Report whether the infimum can be attained. Give no threshold if
  the event is impossible. Allow different maps across candidate
  quartets but one map within each and one for comparing H with L.
  Count distinct viable rows, plus those sharing no selected H peak.
* Enumerate possible hits on both fixed rows allowing any marks, as in
  T-5353. Report minimum and maximum H and L and minimum H minus L.
  Cap at 12 potentially relevant peak-mark pairs in the two fixed rows.
  At every successful comparison verify an explicit rational map
  against all relevant times. Independently check full matches by
  reachable intervals propagated forward in time. Recheck strict
  feasibility and limiting rates with exact arithmetic.
* Stop. Do not change timing gates or identify a caller. A competing
  quartet can reflect the same source. A permitted map is a sensitivity
  example. It is not a measurement of tag drift or of whale motion.
  Report only counts and rate widths. Do not publish matched times.
