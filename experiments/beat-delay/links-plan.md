# FL214 · Hold the eligible control links fixed

31 December 2026 UTC · @abarsegov with Codex. Explanatory check after
FL213 found a direct order witness at +482 through +499 ms. At +482
all 31 original links remain and a 32nd becomes usable. A proof based
on that link might concern selection rather than changed detection
history. Check the distinction on the same #5387 data and original
FL212 grid, with the same hindsight score class and LP checks.

Find the first grid time after the nominal next detection in the
pivotal case and verify it against the interval endpoint. Check its
two-deadline status at 0 and +482 ms. Describe the gained link's
deployment group and whether it involves the pivotal case. At +482
compare direct dominance with and without the added link. Recompute
hard and graded pooled bounds on both graphs. Find all grid offsets
with direct dominance using only links present at both times.

Recompute the guaranteed score margin with common offsets. Preserve
nominal, non-trio, no-pivot and earlier constraints unchanged. For the
clock constraint first admit only +482 ms and retain only nominal
links, then use (i) all offsets retaining every nominal link, (ii)
all retaining nominal maximum sizes per group and (iii) the whole
grid. Always drop new links, keeping current detection outcomes and
rematching on the intersection. Empty pooled comparisons are unresolved.
Use the same cap on LP iterations and frontier sizes as FL212–213.
Do not alter the original headline test or treat an availability
filter using outcomes as a valid prospective design. Distinguish a
single dominating matching from an upper bound that mixes constraints.
