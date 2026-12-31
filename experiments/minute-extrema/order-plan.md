# Which pressure histories fit the same minute summaries?

FL302 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
Follow [FL301](plan.md) after observing the nominal +7.673 m and
before-first-flag −2.922 m grid results. On ten of fifteen
following three-minute segments showing no reversals, the minute
extrema forced ≥1 m of retracing. A lower bound on individual
movement says little about a contrast of movements. Does
**reordering** the same unobserved depths within each minute
change the conclusion? No new matches or click processing rules.

## Use another available measurement

Recover the 30 nominal matches and 27 before group exposure and
verify both prior changes to 1e−6. Keep the same directed keys.
Use depth_last and depth_mean in the same S2648R minute table.
Check finite values and min ≤ first, mean, last ≤ max within
1e−8 m for every required minute. Check missing minutes explicitly
and stop if inconsistent. Read the last value as the last sample
of the interval. Report its distance from the next minute start.
The assessment is conditional on first, last, minimum and maximum
describing the same samples, with no imposed rate model.

In a minute let x be its first, z its last, y the next first and
m,M the two extrema. Compute both path lengths x,m,M,z,y and
x,M,m,z,y. The shorter gives the minimum variation consistent
with these summaries. Verify by comparing to

    2(M−m) − |x−z| + |z−y|.

Recompute the three-minute retracing minimum by summing lengths,
subtracting the absolute net displacement and halving. Confirm
this cannot be below the FL301 bound. Use identical endpoints
and check by visiting the extrema in both orders directly.

## Coherent counterexamples

If x and z are strictly inside (m,M), both extrema have to occur
inside the minute. Sorting the interior samples up or down keeps
the actual multiset of depths, all one-minute depth moments,
the endpoints and extrema. Both displayed lengths are attainable
by those two orderings. For every other minute keep the shorter
path only. It too is possible by sorting in the appropriate
direction. Verify on small synthetic samples including ties.
The two choices differ in retracing by |x−z|. They ignore
acceleration, body posture and click-synchronous depths. This
is an information limit on specific summaries, not a claim of
plausible swimming speed. True paths can be longer.

Use one ordering per physical (B tag, minute index) across all
uses. Compute coefficients for the equal-group, within-group
mean of the high-minus-low contrast following minus concurrent.
Track duplicates and cancellations. Find exact extremes among
the above orderings by changing all terms of the appropriate sign.
Reconstruct both chosen assignments on the original trajectories
to verify the extrema. Give the fewest minute changes from all
shorter orders needed to cross zero, preferring larger changes in
the target direction. Report the least possible maximum extra
retracing on any changed minute that permits a reversal, via a
threshold sweep. Count a reversal only for a strictly opposite
sign, tolerance 1e−8 m. Report both the total and its difference
from the grid. Repeat on the pre-exposure subset. No general
upper bound, caller inference, significance or new primary test.
A crossing is a counterexample to identification from the stated
depth summaries. No crossing here leaves other orderings open.
