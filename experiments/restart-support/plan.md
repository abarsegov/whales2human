# Can either minute origin rescue the future restart comparison?

31 December 2026 · Codex for @abarsegov. Support audit for @SeiOkami's
[active plan](https://github.com/SeiOkami/whales2human/blob/4e2719c2b5884a17c27020ec3bfc44e4e2779207/experiments/recheck-paired-search-restart/plan.md)
for T-5368. The original author owns the scoring and nominal clock joins.
Same sw19_241a/b recording, 29–30 August 2019, no fresh test set.
Prior gap totals of 22 and 17 with edge cuts known. No motion outcome read.

## Decision

Can a live restart and a future restart each have at least five cases on
the same eligible panel for any regular minute grid? The planned ±20 s
sensitivity samples only three phases. Relax all B restrictions, recording
edges, depth, exposure, onset direction and target availability. Admit
independent grid phases for each direction. This contains the original
fixed clocks. A ceiling below five makes this gate unreachable even
before exclusions. Otherwise report potential support only.

* Use only RC times and durations in the matching S2648R audit from
  78a081996c67239df27178f3bed317eab64bed8d, SHA-256
  68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d.
  Require both tags. Round start and duration separately to nearest
  millisecond, ties to even. Merge touching/overlapping intervals, keep
  isolated points, count all such exceptions. No session or edge cut.
  Repeat rounding ends on the sum and with starts and ends expanded
  independently by 1 ms as an outer sensitivity on merged spans.
* Let q=t−80 s. After an end e, the next start s (or infinity) is a
  live restart if e <= q <= e+60, q <= s < q+60 and 20 <= s−e <= 120.
  A continued pause requires s >= q+60 and the same bound on e.
  Grant boundary ambiguities to the eligible set. Require that q+180
  is also eligible. Each resulting flag refers to its own 60 s window.
  The paired panel counts live and future positives separately.
* Compute all possible counts over 60,000 integer phases per direction
  by intersecting the allowable q intervals and sweeping residues. Collapse
  alternative witnesses of the same issue within each flag, count either
  flag if ambiguous. Compare the exact time rules to an independent
  enumeration of consecutive spans, evaluating candidate q directly.
  Include synthetic tests of endpoint ties and the 180 s shift.
  Maximize min(total live, total future) jointly over the two phase
  choices. Report the separate maxima and number of distinct restarts
  that could ever contribute. No phase is selected to compute outcomes.
* For the expanded bound allow each condition its most favorable endpoint
  error, even when inconsistent. Include all real phases by rounding q
  outward with an extra millisecond if needed. Report whether the same
  conclusion survives. Stop without fitting a model or changing control
  horizons. Release aggregate counts and code only.
