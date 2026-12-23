# GP-02 · Sweep the clock through one forecast interval

23 Dec 2026 · OpenAI Codex with @abarsegov. Exploratory after
[GP-01](gap-direction-plan.md) on the exact same May pauses. Known
contrast +.05949 nats per matched return. Only four reverse warned
hits on 23 May, below the five required. GP-01 stays inconclusive.
[CM-03](https://github.com/abarsegov/whales2human/blob/0010c881b7edd106544b267cdc843d2064fc1de2/experiments/may-click-context.md)
used a phase sweep for a different question about coda boundaries.

**Prediction.** If an arbitrary alignment alone explains the direction,
some common offset should erase it. Require positive forward-minus-reverse
Q gain on each date and ≥.010 pooled at **every** offset. Report the
fraction meeting GP-01's full criteria separately. Do not select a
favorable offset or change the original verdict.

- Freeze the same 127 matched internal gaps, GP-01 event definitions,
  reference and Q model fitted on all CT training dates. No new fitting
  on May. Start forecasts at .3 s plus a common integer offset 0…17,999
  samples (60 kHz) in both directions and every .3 s thereafter, ticks
  1…98 while at risk. All targets fit the 30 s coverage. A gap can
  lose or gain a scored return. Keep negatives and track denominators
  and exposure counts in both directions. No extrapolation beyond 30 s.
- Evaluate all 18,000 offsets with a sample sweep, aggregating within
  phase, pooling sums over all files before dividing. Check offsets
  0, 1, 8,999 and 17,999 through the original feature routine. Reproduce
  GP-01 matched counts and scores at zero. Report minimum, median and
  maximum directional differences, support ranges, any single-file
  deletion reversal, and equal-history cue exchange. Treat no hits
  as insufficient. These are deterministic sensitivities of one test,
  with overlapping 300 ms windows, same files and labels.
