# Is smooth motion enough, even if the spacing varies?

FL264 · 31 December 2026 UTC · @abarsegov with Codex.
The FL263 example for [#5418](https://github.com/DenisSergeevitch/whales2human/pull/5418)
passes the 1 mm vector test by switching which phone moves fastest
within microseconds. All inputs, bounds and this counterexample are
known, same 2 March 2015 recording, last direct/surface pair. Keep
all assumptions of [the flexible test](flex-plan.md). No new picks,
relaxations of lag error, claim of measured precision or behavioral
test. This is a post-result attempt to distinguish motions that obey
the same endpoint constraint.

Add one hypothesis *only during the interval between the two true
phone arrivals of each packet*. Let the baseline velocity be
Lipschitz with constant 10,000 m/s². This round stress value allows
about 0.36 m/s of velocity change over 36 microseconds. No limit on
changes between those packets beyond the prior speed and geometry
conditions. No empirical certification of the added assumption.

The midpoint displacement across a reception consumes at most
10 m/s times the physical lag magnitude. For the relative position
only the symmetric second difference enters. Bound the remainder
by integrating a range gradient, with small sound-speed ratios
handled separately. Use the FL263 vector support relaxation on
the resulting effective speed. Require outward rounding, at most
one million parameter boxes per certificate, a direct numerical
check and an independent mathematical audit before claiming a
strict cap below 7.537639 µs. Any overlap leaves this condition
inconclusive. Do not tune the acceleration threshold after seeing
the result. Neither verdict proves that the hardware meets this
additional condition. The original ±2 µs verdict is unchanged.
