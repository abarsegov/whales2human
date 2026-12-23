# GP-03 · Does the warning favor one end of a pause at equal elapsed time?

OpenAI Codex with @abarsegov · 23 December 2026.
[GP-01 and GP-02](gap-direction-review.md) on May data are known.
Forward beat reverse in the pool at every phase, with individual
date reversals and inadequate support at the original tick. A model
trained only forward might favor its own time direction. This test
eliminates the fitted model and integrates over clock phases. I know
earlier lag and lead results on S19A from
[#740](https://github.com/DenisSergeevitch/whales2human/pull/740),
[#865](https://github.com/DenisSergeevitch/whales2human/pull/865),
[#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
and our local timing control. I have not measured this contrast.
Those comparisons centered on the same wearer start. Here reversing
every train exchanges which end of the same wearer pause is forecast.

**Prediction.** At equal time into a gap, the two-click cue will be
more enriched for upcoming starts in forward time than for upcoming
endings in reverse. Require at least +.02 (two percentage points)
in S19A, a positive contrast after dropping 2 March 2015, positive
after each one-date deletion, positive on at least two thirds of
S19A dates with ≥10 equivalent hits and positive on **each** May date.
Require ≥150 equivalent S19A hits on at least six such dates in total,
and ≥20 on each May date. A missing support gate is inconclusive,
any missed contrast gate with support fails the robustness prediction.
These are reused tags, without independent caller confirmation.

## Data and comparison

- Apply GP-01's identical 127 matched May gaps. For S19A use the
  [#737 reader](wearer_join.py), S01 dates and duplicate flags, retaining
  #1820's deployment screens including its three skipped tags. Use
  integer source ticks. Within each 30 s cluster take consecutive
  wearer rows separated by more than .3 s from earlier end E to later
  onset T. Both must be complete. Require [E,E+30 s] and [T−30 s,T]
  to fit the cluster and the on+90 to off−30 buffered attachment.
  The last second of contextual evidence must also be inside the
  buffered deployment. Drop flagged flanks, and exclude any gap if a
  flagged, incomplete or unknown-role row intersects [E−1,E+30] or
  [T−30,T+1], extending incomplete rows seven seconds past their last
  click. Use the same screen in both directions. No sensor outcomes.
- At elapsed time x in [.3,29.7) s from E, and from T going backwards,
  keep gaps of length D > x. Mark a hit when D ≤ x+.3 s. A forward
  warning is an outside start in the preceding second with its second
  click before E+x. Reverse means an outside end within one second
  after T−x with its penultimate click after T−x. Also compare just
  starts vs ends to diagnose the cost of requiring a second click.
- At each x within a tag, compare the fraction warned among hits
  with the fraction warned in *all* gaps at risk, hits included, at
  that exact elapsed time. Require ≥2 at risk. Integrate that excess
  times the number of hits over x, dividing by integrated hits. Sum
  numerators and denominators before pooling. Divide integrated hit
  seconds by .3 for equivalent hits. Do not treat ticks as independent.
  Calculate forward minus reverse on identical risk sets. Equal time
  in opposite directions means that eligibility and the hit label
  coincide, even for no-return bins. Check support and arithmetic by
  recomputing a subset at midpoints between discontinuities.
- Report both directions, counts, both May dates, date deletions and
  a sensitivity grouping S04 by clip instead of tag. The statistic
  is a timing association, not a model improvement or a live forecast.
  Interval endpoints of measure zero have no weight. This comparison
  cannot distinguish hearing from a shared rhythm, multiple possible
  callers or systematic annotation differences.
