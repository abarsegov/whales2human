# What do the sign reversals require?

Post hoc diagnosis of [the split family](hidden-listeners-plan.md).
I know the two erasing minima at four calls per hidden listener,
the positive minimum for added cues, and all the eight-call bounds.
No selection for significance. Reuse the 24 parents and all
three observations of the second listener from ae343edc.

1. Over the four-call family, minimize D exactly at every total
   number of parents split, then at each total number of resulting
   hidden listeners with 4–7 calls. Find the least cost producing
   D ≤ 0, if any. A parent left intact costs zero. Report both
   minima separately. Rebuild the first witnesses and the original
   erasing endpoints. Give both evidence floors (100 starts and
   30 mean rotated cue hits under #1056's 499 rotations). These
   are descriptive coverage checks after optimization. They cannot
   turn such an assignment into a supported effect.
2. Are the reversals feasible when every chosen split resolves at
   least one overlapping pair of own spans? Maximize and minimize
   D under that restriction. Repeat allowing only intact parents
   or splits resolving all a parent's overlaps and at least one.
   Count internal overlaps for the endpoints. Test the specific
   possibility that resolving observed conflicts alone can erase
   the shortfall within the original family.
3. Without optimizing D, keep a parent intact unless a split
   resolves a conflict. Prefer the most pairs resolved, then
   largest pulse gap, most balanced and smaller left group.
   Report this one rule for all three roles. Overlap uses timing,
   so this is not an independent acoustic classifier.
4. Verify the dynamic program on a subset by direct enumeration,
   require its unrestricted minima to match the previous runs,
   and verify selected exact sums by pooled reconstruction. No
   tail tests, no new identities. These restrictions cannot settle
   hidden merges with no overlaps or interleaved pulse intervals.
