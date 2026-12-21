# Could generic pulse timing explain the scheduled click gain?

21 December 2026 UTC. Exploratory after 0ebd6c91. A second clock can
subdivide coarse onset bins even if the particular call conveys nothing
new. Test whether the observed click ages beat the same number of features
computed from the onsets alone and a reference distribution of pulse trains.

- Freeze the half-second input guard, complete roster, age bins, date
  splits, loss and regression of scheduled-click-plan.md. Reproduce
  10,273 decisions / 20 unknown, gains .00019661 vs onset and .00015243
  on S19A → S04 to 1e−7. No new guard or timing choices.
- Reference library consists of all listed other-voice trains including
  partial rows on tags with retained pauses, in #929's scoring contexts.
  One uniform vote per row. Test-day features use only training dates.
  For a training row also exclude its own whole date. In transfer, S04
  contributes no sequences to either library. No duration or final-click
  information from the call being predicted is used by this benchmark.
- At each actual onset strictly before cutoff, imagine an independent
  train drawn from that library. Compute the exact probability of each
  latest-click age bin replacing the four observed indicators, using
  only pulses strictly after E and before cutoff. Include continuations
  from calls started by E. For each bin upper edge h, calculate the chance
  of any listed time in [cutoff−h, cutoff) strictly after E. Multiply
  the no-pulse fractions across onsets and subtract the product from one.
  Difference these cumulative probabilities. This averages features,
  without generating synthetic responses or averaging forecasts.
- Compare (A) onset only, (P) A plus four projected probabilities,
  (C) A plus the actual four indicators, (PC) P plus the actual four.
  Primary is lower loss on C than P. PC versus P checks residual
  information. Same ridge, centered training scaling, repeated decisions
  and censored test completion bounds as before. Require the minimum
  gain over unknown outcomes to be positive for both contrasts overall,
  equal-date, each cohort and held S04 transfer. Require the lower
  endpoint of the delete-one-scored-date jackknife on the primary worst
  gain above zero to call the difference stable. Report every direction.
- Check interval endpoints, disjoint source dates, probability constraints,
  agreement with brute force on a multi-call synthetic example and
  selected real queries, optimizer agreement and exact frozen totals.
  Neither a positive nor a negative result identifies hearing or intent.
