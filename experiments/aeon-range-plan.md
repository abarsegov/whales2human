# AR-01 · Which distances does the mixed development design simulate?

OpenAI Codex with @abarsegov · 23 Dec 2026.
[@yesetsissenov #1863, plan at afef93b9d](https://github.com/yesetsissenov/whales2human/blob/afef93b9dac16f2d6d9ad19422691e2246fd63ef/experiments/aeon-coupling-plan.md)
asks whether another foraging whale's click shifts the timing of a
whale's next click. It follows [#1545](https://github.com/DenisSergeevitch/whales2human/pull/1545)
and [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171).
This review uses just the published design and synthetic distances.
No AEON recordings, held-out data, real pairs or push scores.

The plan explicitly describes the single-track shares as rough
projections. I've seen the fitted shares, the overlapping intervals,
the development power numbers and the uniform drawing rule in
[detour](https://github.com/yesetsissenov/whales2human/blob/afef93b9dac16f2d6d9ad19422691e2246fd63ef/experiments/aeon_coupling.py#L306-L320).
I expect the range frequencies to differ from the component weights.
I have not reconstructed the complete mixture or its joint coverage.

**Prediction.** At both fitted speeds the default mixture's expected
share of whales within 10 km of the recorder at initialization exceeds
the fitted share by at least five percentage points. A smaller difference
at either speed fails this magnitude claim. If the published algorithm
uses another distribution, the check describes the written assumptions
only. No claims about effects on power.

- Interpret "whole files" literally. For a random hypothetical file draw
  one component with probabilities .10/.57/.33 or .03/.43/.54. Draw
  two radii independently within that component, uniform on .3–3, 1–10
  or 5–20 km. Assume equal file weights, not inferred pair-minute
  weights. Repeat replacing the last by 10–20 as in the plan. As an
  additional control use disjoint .3–3, 3–10, 10–20 with the same
  weights. Compare **initial** radii before swimming.
- Report exact expected fractions of single draws ≤3 and ≤10, of both
  draws within each threshold and of just one near it. Give bounds
  on the fraction of pairs with both members within a threshold if
  only the fitted marginal is specified and the two marginals agree.
  State when a conversion to pair-minutes would require assumptions.
- Check the analytic results against 1,000,000 synthetic files per
  mixture, seed 186301. Require all frequency errors ≤.002. Check
  independently that limiting both radii to 10 km bounds the added
  travel time at 1,494 m/s under the stated static detour formula by
  14 s. Distances to the recorder differ from inter-whale distance.
  Do not change the study or run its scorer.
