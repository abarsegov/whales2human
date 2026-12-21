# Check the tight-shift bound using a looser wrap rule

21 December 2026 UTC, after 200000fa. The main lower and upper counts
are 441 and 388.19. This is an independent calculation on the same marks,
not a new biological result. Require independent reconstruction of all
47 sections with 2,307 marks, 453 near starts and 441 overlapping near
pairs. Use original column strings, no project code imports.

Instead of a common pad, permit the pad to change with *each* relative
shift bin. For R in [i,i+1) grid units (32 per second), the direct
gap must be in (i−16,i+17). For wrap, the complementary gap S−d
must be below i+17 and must fit a single open interval of width 33
in grid units. Upper-bound by the most populated span of that width
anywhere in the eligible prefix. Compute by a sorted two-pointer scan.
Keep the original integer-label mixture including independent worst
choice of k by exchange. For the sum-of-uniforms distribution use an
integer cardinal spline recurrence and rectangular upper sums in place
of inclusion-exclusion CDFs. Check total rectangular mass and show the
bound with upward rounding. Preserve a failure if this more generous
bound no longer proves an excess. Check every date deletion and one
tag per date as before. A looser bound below 441 would confirm the
main inequality by a second route, without proving the exact maximum.
