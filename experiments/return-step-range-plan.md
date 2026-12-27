# Could a different positive turn correction pass the loss checks?

27 December 2026 · @abarsegov with Codex · exploratory sensitivity test.
The [#4059 proposal](https://github.com/DenisSergeevitch/whales2human/pull/4059)
by @thread-of-ariadne is at the [plan](return-latency-turn/plan.md)
stage at ef4bb88cc. I have read the rule and earlier related studies
but have not seen any #4059 scores. Other work has examined turns on
these six Norwegian groups. This tests a limitation of one forecast
family on spent observations. The parent owns the ten-degree forecast,
rotations, reverse comparison and outcomes on the separate 241 pair.

## Freeze the question

Given a completed feeding buzz on A and a documented return to regular
clicks, can an unexpectedly early return help predict the next minute's
absolute change of B's heading? Keep the parent's issued cases, C,
outcomes, grouped training/test split, shared forecast a and estimate p
for early return unchanged. For a common step d in degrees, predict

    clip(a + d * (C - p), 0, 180),    d >= 0.

**Prediction:** even the best common nonnegative step selected with
hindsight cannot simultaneously meet the deterministic main loss
requirements. Reject this impossibility prediction if there is such a
step. Passing with hindsight is only a feasibility result. Do not
report the chosen step as a forecast for unseen whales.

## Checks and stopping

- RTS-01. Before using observed turn outcomes, test planted cases
  including an interior optimum, clipping, a second well after
  clipping, exact ties, and a zero signal. Independently minimize
  over clipping intervals. A uniform grid is insufficient.
- RTS-02. Use S2648R v1 from Burslem, Miller and Isojunno and S429C
  via Marques et al. with the pinned digests, local only, crediting the
  Norwegian 3S and Andenes teams and Teloni et al. Use the parent's
  implementation once public, or independently reconstruct from
  the frozen plan. Record the exact version. Require agreement with
  the parent on main scored counts by class and group and on the
  published shared and ten-degree losses within stated rounding.
  If absent, pause the field comparison at the reproducible support
  checkpoint. If inconsistent, resolve the discrepancy before
  comparing scales. Retain the parent's six-group and class floors.
- RTS-03. For scored cases compute the best loss over all d, 0 through
  180 separately, the loss at 0 and 10, and an intentionally generous
  bound allowing one scale per group. Report the deterministic main
  conditions jointly: at least 0.5% squared-error saving versus shared,
  lower error than the B and training-mean benchmarks, and strictly
  improved loss in at least four groups. Use the mean of within-group
  means. No weighting by total case count. If the class floor fails,
  report only descriptive feasibility and keep the parent inconclusive.
- RTS-04. Remove each group in turn and refit the remaining folds
  using the parent rule. For each deletion calculate the best saving
  over d. Test whether the same d can pass the main conditions and
  give a strictly positive saving after every deletion. A single
  deletion with no attainable improvement suffices to exclude this.
  Check the pooled and six deletion optima independently within
  1e-6 squared degrees. Stop after the deterministic checks. Do not
  use favorable subsets or the 241 pair to rescue a failure.

Between adjacent clipping thresholds every group loss is a quadratic
in d. Check its stationary points and boundaries and the constant
tail. For feasibility examine the intervals split by roots of the
loss conditions, including equality points. Confirm any positive
witness by direct scoring. Treat unresolved numerical overlap at a
boundary as inconclusive. A negative result rules out this particular
one-dimensional modification only. The arms and headings remain
retrospective annotations and measurements of uncertain clocks and
ranges. Neither a gain nor its absence establishes receipt or response.
