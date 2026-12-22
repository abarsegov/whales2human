# Can the second annotation even cover the eight exposed starts?

22 December 2026 UTC. Post hoc follow-up to [the marking audit](mark-coverage-plan.md).
The published comparison has no target-ID matches to the 93 exposed
starts. Eight were on the four pairs named in #1083. This is a test
of the comparison's coverage, not a detector of unmarked codas.

- Start from the 957 events and cue exposures of #1083. Travel in
  the opposite direction, from each actual target to the paired
  recorder. Search *all* of its annotations before filtering labels,
  independent of the earlier nearest-neighbour algorithm. Check the
  unflagged complete wearer cue or cues preceding the target as well.
- Classify whether the target projects into a paired activity cluster
  enlarged ±30 s, into the first-to-last mark span, and within 50 ms
  of any start and of a matching complete pattern (all gaps within
  2 ms). Use the same affine clocks as #1083. Confirm the time search
  on the original target axis. Repeat at .25, .5 and 2 s. Check the
  nominal ±30 s margins against 0 and 60 s on the same clusters.
  Keep ties and any labels. Report the unexposed comparison as well.
- Account for the three original model-cue cases by duplicate flag,
  far-class membership and event status. For the other 62 explain
  how many would lie after any complete labelled wearer end without
  the duplicate exclusion. A matching pair of complete patterns with
  either side labelled wearer entails #548's duplicate flag. Check
  that invariant directly.
- If no projected coverage for the exposed targets, do not call the
  zero a detection failure. If there is coverage, report it with
  the raw counts. Either way neither unmatched starts nor presence in
  a cluster proves what the distant tag actually heard. Unknown
  simultaneous deployment and attachment remain limitations.
