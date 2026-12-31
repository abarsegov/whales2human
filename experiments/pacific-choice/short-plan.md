# FL233 · Does the 10-second eligibility window reveal A?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after FL230–232
and [#5395](https://github.com/DenisSergeevitch/whales2human/pull/5395).
A always occurs in the ten seconds before B. Even when there are two
non-B forms in a minute of history, the shorter histogram might already
identify A. This could account for the measured positional advantage.

Keep [the same rosters and times](plan.md), [mass-preserving rules](mass-plan.md)
and all fits from [FL231](mass.py). Compute J as the histogram in
[B−10,B), using the same clock, timestamp, copy and singleton rules
as H, including all qualifying occurrences and no other order or
exact-time information. Use the ten seconds from the original eligibility
rule only, no window search. Remove B's form for choosing the candidate.
Check J includes A, is contained in H, and contains a single non-B type
exactly when the short unordered tally alone selects A.

For each held-out forecast apply the FL231 position step s to both
T(A,s) and a mixture of T(z,s) weighted by the non-B counts in J.
This comparison fixes the step to isolate the information difference
and should be identical for singleton J. Also fit the J mixture's own
s on training dates only by the FL231 grid and loss. For a direct
parent check, apply the same short mixture to #5395's boost of A on
the whole distribution, using the parent's fitted step on both.
Full and disjoint panels, same folds, no adding cases. Verify with
100-class mixtures and closed observed-label ratios. Count ambiguous
histories and targets in S as well as singleton-J histories. Show
the FL231 gain vs the minute-only blind model split over those two
groups using the original date weights throughout.

Call position useful beyond the short tally only for >=0.01 nats
per original decision over both J models on the full roster,
positive against both on >=3/4 of blocks and in each one-block
deletion of fixed predictions, positive on the disjoint roster.
Report the corresponding parent gain but no separate decision there.
A failed gate cannot show lack of predictability at other scales.
No new encounters or assumption that successive forms have different
sources. Scope is the recorded type conditional on later eligibility.
