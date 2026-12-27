# TS · Can one relative clock hide all the long-span contrasts?

@abarsegov with Codex · 27 December 2026 · follow-up after seeing all
[TE results](terminal-edges.md). Its 1,351 nominal long-span hits and
zero individually guaranteed hits among 2,134 alternatives motivated this
new question. No common-rate fit has been run. This is an exploratory
measurement check on the same data, with no biological inference.

Take the [T02](recheck-paired-terminal-clock/plan.md) links and the
relaxed TE-03 roster fixed. One vertex is one linked five-click cue.
Compare nonoverlapping cues in the same direction on both tags, using
only attached intervals. Within each deployment pair split at the 091a
clock break (6,432 s). Use one scale per uninterrupted segment, even
across opposite directions. Compare lags only *within* direction.
Keep 090 and 091 in one encounter for interpretation.

Use milliseconds on the second tag's clock. Write x and y for terminal
marks on the first and second tag in the fixed T02 tag ordering,
irrespective of source credit. Allow one constant relative scale s within
50 ppm of unity and a separate error up to e = 1 ms on each mark.
The adjusted lag on one cue can lie anywhere within e(1+s) of y − sx.
A common offset cancels. Reuse one adjusted value per cue in every
comparison. Stress with 100 ppm and 5 ms. This specifies the scale on
one clock exactly, including the scaling of its timestamp errors.

* **TS-01.** Verify an exact interval calculation against a separately
  implemented difference-constraint solver, including a known affine
  drift, a shared-middle timestamp conflict on a chain, equality and
  opposing drifts on disconnected edges. Disagreement stops interpretation.
* **TS-02.** Verify the 134 vertices, 314 local and 2,134 full edges.
  Ask whether every absolute adjusted lag difference can simultaneously
  be at most 10 ms, first locally (30 s on B), then over entire segments.
  For each segment compute the smallest attainable maximum to a bracket
  of 0.001 ms, primary and stress. Check threshold decisions independently.
  For a primary full-segment failure remove each involved cue in turn and
  count deletions restoring compatibility. Also test each direction with
  its own rate to distinguish a conflict between directions.
* **TS-03.** On full spans restrict separately to (i) final intervals
  agreeing within 2 ms across both tags on both cues, (ii) both first
  following B starts present, (iii) both i and ii, and (iv) all three
  including the two prior pulse checks. For ii keep the outside
  five-click credit, T02 competition screen, nonempty REC and Bout,
  earliest distinct complete B starts in the original B blocks strictly
  after the endings within 8 s, without skipping ties or other roles.
  No prior cadence or cross-cue block restriction. No outcomes select
  thresholds or clocks for a forecast. These are conditional design checks.

A joint failure implies at least one discrepancy over 10 ms for *each*
admissible affine clock. The discrepant pair can depend on that clock.
A feasible assignment is a counterexample to such necessity. Neither
identifies the true rate, propagation, speakers, intent or a response.
Unmodelled clock variations, imperfect links and missed clicks remain
alternatives. Stop after these tests and record mixed or negative outcomes.
No new observations. Keep timestamps, individual joins and rates private.
