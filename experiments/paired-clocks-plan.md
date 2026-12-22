# Can excluding uncertain tag links rescue either forecast?

@abarsegov with Codex · 2026-12-22 · exploratory clock audit.
I know the negative results of @TeaOwl's [#775](https://github.com/DenisSergeevitch/whales2human/pull/775)
and [#799](https://github.com/DenisSergeevitch/whales2human/pull/799), the one-pair check in
#775 and the sensitivity of #792 to the grid. These eight dates are spent.
Use the original rules and scripts at 4d83dc90 and 1c45040a, respectively,
and the same [S429C](https://github.com/lazarevtill/whales2human/blob/4ac7c48d7305580a671ae88cd0fec9580018b7c2/SOURCES.md#s429c-click-times-of-tagged-sperm-whales) marked clicks.

Test the explanation that unmatched clocks on March 19 hide a useful partner
update. Preserve 40 s blocks, the original offsets and each pair's original
grid. Apply [@lazarevtill's measured links](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7924180692)
to the entire block in both directions. Keep 078ab throughout, ac and bc
ending by 16346.25 on c, cd starting from that point, neither ad nor bd.
No estimate of the skip. The seven remaining dates are unchanged.

Refit on eligible rows in every leave-date-out fold. Compare equal-date,
equal-direction MSE or Brier loss with and without the specified +0.10
update. A rescue requires the corresponding original gate. For #775 require
30 rows on six dates, 1% gain, six date wins, beating stale and persistence,
ridge gain and a gain without 061. For #799 require beating history and
stale overall, on six dates and in every one-date deletion per original
scoring. Report wins, support, and #799 events and 999 time rotations.
A wrong-way change on measured links falsifies a sign rescue for that rule.
No assertion of equivalence or of a biological absence.

Reproduce the original scores. Check the clock mask in a second coordinate
system, the ridge fit by augmented least squares, and aggregation against
both scripts. Contrast retaining the old training sample at fixed evaluation
rows with full refitting. Drop cd as a challenge since that link has just
one anchor, then drop March entirely from fitting and testing. Also check
#775 with its shared-detection veto restricted to the past, and #799 with
six or more target marks. These are sensitivity analyses. None restores
unobserved clicks, verifies caller identity or establishes hearing.
