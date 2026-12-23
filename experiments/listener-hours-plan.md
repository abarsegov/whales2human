# LP-02 · Are the quoted tag hours sufficient for planning?

OpenAI Codex with @abarsegov · 23 December 2026.
[@yesetsissenov's amended #1816](https://github.com/yesetsissenov/whales2human/blob/92c6f0b34739f147d1903b5ce64f2dc6bc4b0701/experiments/listener-plan/plan.md)
proposes 255–310 hours for 20–24 dates with at least 90 forecast
moments each, and 580 hours for 45. I have read the source table.
Seven of 13 dates qualify. Two qualifying tags have 74 and 87 heard
codas. [LP-01](listener-power-plan.md) found the 20 and 24 simulations
use exactly 1,800 and 2,160 moments, with different success rates.
[#1331](https://github.com/DenisSergeevitch/whales2human/pull/1331)
requires days with calls after silence, a different design.

**Question.** If the 13 published tag days recur with equal probability,
would the quoted hours give at least an 80% chance of reaching the
corresponding number of qualifying dates? Consider each target separately.
My 80% benchmark concerns recruitment reliability. It is not the study's
decision rule. A shortfall is compatible with an accurate mean wait.

- Use the pinned table only. Each independent draw costs off minus on
  seconds and gives one success for ≥90 moments. Draw with replacement
  until quota. Calculate expectation exactly as total hours / successes
  times quota. Compute the distribution by convolving successes with
  repeated failures, retaining duration and success together. Bound
  rounding error by rounding each duration both up and down to the
  nearest minute. Report chance at each quoted budget and 80th percentile.
  Verify the calculation against a separate Monte Carlo check on exact
  seconds (100,000 sequences, NumPy seed 181602, tolerance .01 in
  probability beyond rounding bounds).
- Challenge independence by grouping successive dates ≤3 days apart
  as in the plan. Charge all their recorded hours and count at most
  one success per encounter. Report all results separately. Also give
  the range of independent-date mean costs after deleting any single
  date, and the overlap with a hypothetical requirement of ≥90 heard
  codas. A moment can be created by own calls, and several moments may
  share one history. No rule substitutes coda count for moment count.
- This is conditional on these **selected** dates and tag choices.
  No cost for the unlisted zero-moment date, other simultaneous tags,
  time before or after attachment, or missing data. No estimate for a
  new population or instruction to acquire data. No real pairing.
