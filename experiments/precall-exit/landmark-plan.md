# Can the clock or reuse account for the pre-onset comparison?

FL237 · 31 Dec 2026 UTC · @abarsegov with Codex. After FL236.
V outscored E by 0.251, but adding rate to V changed only two
comparisons, both against the observation. At fixed count, a faster
series ends earlier. The pressure reference and observation interval
then depend mechanically on the very score we are testing.

## Common landmark

Use exactly FL236's 38 records, same matches, V, E, R, VR and weights.
Without inspecting pressure to set the delay, take L = 1 plus the
ceiling of the longest Duration among all 38. This common elapsed
time puts every coda in the past. If L exceeds 10 seconds, stop with
insufficient common horizon. Use k=floor(10*(a+L)). Verify k>i and
coverage through floor(10*(a+30)). Start every clock from z[k] and look
for a sustained departure in the next 10*(30-L) samples, never using
anything beyond the original 30 s of follow-up after each listed end.
Check floor-grid length explicitly, cap at the earlier sample if
binary64 leaves a one-sample shortfall. Count a start only with
ten observed consecutive samples on one side at least 2 m away.
No qualifying departure scores 301. Count crossings, new/dropped
informative pairs and wait order reversals. Include an intermediate
comparison from original ends but with the same shortened follow-up
length to identify horizon effects. Do not reselect for stillness.

## Reuse

For all three clocks, bound the gains V-E and VR-V over every
maximum-size set of informative pairs with no case reused. Maximize
cardinality within tag, then minimize/maximize correct-order differences
at that size, allowing half credit. Because tags are disjoint this
also maximizes total pairs. Preserve equal tag then date weighting.
Use exact integer dynamic programming and check against a separate
integer optimization. These are identification ranges conditional
on selection, without probabilities on matchings. Also report the
minimum and maximum full-panel gains after deleting a date.

With >=12 informative pairs on >=4 dates per clock, the recent-motion
advantage is robust to both challenges only if the full V-E exceeds
0.05 and both omission and disjoint lower bounds are positive on all
clocks. Apply the same test to VR-V. Otherwise report where each fails.
A loss of comparisons or change of rank is possible. No fitted delay,
no winner selection and no claim about an unobserved cause. The new
clock still conditions on selection by the original end.
