# Can a single forward comparison account for the missing starts?

21 December 2026 UTC. Exploratory after 3eed3503. We know #929's conditional
risk shape survives fixing the first end, but different alternatives
contribute at different wearer ages. Here fix the same set at issue, track
one next start per pause and retain unobserved follow-up in the denominator.
This is a retrospective comparison, without individual caller attribution.

- Use the identical 1,246 #929 pauses through the first-coda-end loader.
  Take the first complete other end strictly after each wearer end E, issue
  250 ms later if that same wearer is still observed and silent strictly
  beyond issue. Use at most one such landmark per pause. Keep exposure
  fixed, including any later calls. No further activity is required.
- Primary comparison for each landmark is all OTHER pauses from that tag
  and 30 s activity cluster still observed and silent strictly beyond the
  identical age since their own E, with no completed other end since their
  E through that age. Require one or more controls and split control weight
  equally. Each supported exposed pause weighs one. Controls may be reused,
  later hear an ending or even serve as exposed in another comparison.
  Do not examine future activity for matching. Activity clusters and table
  annotations are retrospective. Secondary comparison drops only the cluster
  restriction. Report controls, reuse, concentration, dates and attrition.
- Per 100 supported landmarks compute the early shortage D = control minus
  exposed in (0.25,2] s, late excess X = exposed minus control in (2,4] s,
  linear margin M = X − D/2 and net through 4 s X − D. Times refer to the
  first ending or corresponding control age, labels to the first wearer
  restart. Treat a censor as unknown from its timestamp inclusive. Report
  the observed-record tally counting no documented restart as zero, then
  bound each statistic allowing each censored pause a single possible
  restart at any time from censoring onward or none. Share this possible
  restart across all uses of that pause, leave the roster fixed. Enumerate
  the piecewise-constant extrema. Bounds concern lost follow-up only. They
  cannot recover cases excluded at issue or identify actual intentions.
- Require ≥100 matched landmarks across ≥6 dates, ≥20 from each source.
  The descriptive threshold survives only if minimum D > 0, minimum M ≥ 0,
  with both inequalities in S19A and S04 separately and after every
  one-date deletion pooled. Report date jackknife intervals on observed
  D and M per 100 with #929's formula on supported dates only. If either
  crosses zero, distinguish an uncertain estimate from robust accounting.
  Report tag-wide sensitivity regardless of verdict. No claim of test power.
- Validate weights, time boundaries, shared-use extrema vs a small exhaustive
  example, and conservation by direct cumulative counts. Do not vary the
  landmark after scoring. Alternative behavioral mechanisms remain open.
