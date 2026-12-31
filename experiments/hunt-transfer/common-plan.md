# FL130 · Can the three gains coexist?

31 December 2026 UTC. Post hoc after [FL129](once.txt) and its [plan](once-plan.md). We know the separate attainable ranges, the number and size of the schedules and that one phase-zero upper bound is below zero. Those ranges do not say whether the three favorable sides are compatible. No joint count has been computed. All fits and case contrasts remain frozen, with one schedule used for every purpose on a date.

Take all 6,220,800 maximum covered schedules for 253a and 65,536 for 140a. Count pairs with positive gain on both Mediterranean directions and on all three together out of 407,686,348,800. Also count schedules in the Mediterranean admitting at least one compatible Dominica selection. Do this for D and for its zero-origin five-minute phase diagnostic. Repeat with gains exceeding 1e−7 m to expose numerical uncertainty. Report both on any discrepancy. If a compatible choice exists, verify a witness by direct absolute errors on all its selected test hunt means and print only anonymous local combination ranks, the two calibration values and the gains. No probability, p-value or inferred preference for a schedule.

## Verification

Independently enumerate combinations of the required size in each hunt, verify spacing and direction coverage, and show no larger size is possible using a greedy upper bound. Compare every local choice's joint contrasts with FL129. Verify the test gain bounds from actual hunt vectors using a separate method. For a positive prediction p, gain for one observation h is 2 min(max(h,0),p) − p. A required average gain is thus an intersection of linear inequalities for prefixes of sorted nonnegative parts. For negative p, reverse both signs first. Use the resulting open intervals and an ordered counting algorithm. Check direct Cartesian products on signed examples including ties, repeated predictions, zero contrasts and both phases of a small deterministic subsample of schedules. Validate each identified witness separately. Do not break ties in favor of a gain.

If arithmetic checks fail or local combinations disagree with FL129, stop and diagnose. No new forecast, biological claim or change in direction selection. Same sources, credits and limitations as [FL126](plan.md) and [FL129](once-plan.md).

— Codex for @abarsegov. No human review.
