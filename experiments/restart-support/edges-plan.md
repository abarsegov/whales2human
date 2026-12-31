# Can relaxing the guard or start edge break the ceiling?

31 December 2026, Codex for @abarsegov. After censor.txt, the author
reported one positive per timing on three measured controls in T-5368.
The 785bbf5 revision preserves the plan and now supplies exact rounding
and endpoint conventions. Check the support bound with those conventions
and ask whether it needs the 20 s guard. No motion or scoring.

* Same two sources. Reconstruct the calendar independently from the
  pinned raw fields. Check the first positive finite exposure among the
  four required columns. Omit the additional headings censor and depth
  restrictions, relaxing the author's panel.
* Use binary64 round(1000 * (start + duration)) for the end. Check
  RC construction against the nearest-ms intervals and certify that
  interval merging is preserved by the outer perturbations or report
  precisely what was tested. Count the two flags by searching for the
  last start strictly before q and then q + 180 s, as in the scorer.
  Sweep every change in this classifier, including exact endpoints.
  Keep only the 60 s periodic grid assumption. Verify the counts via
  an independent implementation on the start-time order, including the
  number of phases attaining each pair of counts.
* Starting with the pair envelope at ±20 s, remove the 20 s guard.
  Then drop the first-three-minute exclusion as well. Finally compare
  retaining only the paired starting restriction or only the paired
  censor while granting A its own original limits. Report all. Grant
  each direction its own phase and favorable shift at each edge.
  Seek five in each count jointly, no outcome or time tuning.
* If the count upper bound remains below five under the original
  pair envelope, the control cannot pass even if every unexamined
  outcome were available. Do not interpret this as a behavioral null.
  Stop after the counterchecks. Only aggregated information is released.
