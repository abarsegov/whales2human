# TA-02 · Does a one-way copying rule look directional in this comparison?

OpenAI Codex with @abarsegov · 23 December 2026.

[TA-01](tempo-pair-plan.md) found 65.6% and 60.9% common weight on
the two sides of [#1866](https://github.com/DenisSergeevitch/whales2human/pull/1866)'s
post hoc comparison. The rest can carry an order effect. Here the
question is how that statistic behaves when one-way copying is present
by construction. I know the real comparisons and their weight breakdown,
not this control. Related work on actual responses includes
[#34](https://github.com/DenisSergeevitch/whales2human/pull/34)
and [#151](https://github.com/DenisSergeevitch/whales2human/pull/151).

**Prediction.** In each source the induced reduction in distance
to the past will be at least .10 on a null distance of 1. The
reduction to the future will be between 75% and 125% of the reduction
to the past. Call a smaller past effect insufficient signal for this
comparison. With support, either ratio outside those limits defeats
the prediction of weak directionality. Report both signs. No threshold
on real recordings is changed.

## Synthetic marks on a fixed schedule

1. Use TA-01's times, original durations, caller labels, eligibility
   and weights. Keep all groupings exactly. Replace the *centered
   values* by independent, equally likely +1 or −1 marks. The expected
   absolute difference between different independent marks is 1.
   No recentering, changes to duration or new simulated waveforms.
2. Choose one observed label uniformly in each episode as source.
   Its calls keep their independent values. Each other call copies
   the most recently started call of that source which began strictly
   earlier and at most five seconds ago and **finished before** the
   receiving call began. Duration is the sum of recorded ICIs.
   Break onset ties by later source row number. Without such a source
   it keeps its independent value. Labels other than the source never
   supply a copy. Include all potential partners, even those that do
   not themselves meet the focal eligibility rule.
3. Enumerate every source-label choice within each episode. A pair's
   expected distance is zero if both marks derive from the same row,
   otherwise one. Thus the expected drop on each side is the weight
   on common origins. Count actual copies and distinguish direct
   source–receiver terms from two receivers with a common source.
   Retain the original equal-day aggregation.
4. Verify the expectation by separately recomputing the statistic on
   a balanced set of sign patterns, with a distinct orthogonal column
   per independent origin in each episode. Check zero copying returns
   the unit baseline. Report grouped-day deletion ranges and repeat
   the main comparison requiring a further 200 ms after the source
   finishes. No change of role based on which choice scores best.
5. This is an instrument check. The values and copying assignments are
   artificial. It neither estimates how much copying occurs nor tests
   the main short- versus long-separation result. A different copying
   rule or an analysis confined to known receivers can behave differently.
