# How separate is the unpaired current check, and what remains possible on the paired tracks?

ULN-01 to 03 · R77 · [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259). Audit of [alone.py and its published output](https://github.com/abarsegov/whales2human/tree/cff0ca80f8a18c2f01ef34d1d377744dcaaead40/experiments/pacific-boxes). The pooled and unpaired counts and scores are known. No chain intersections or separate paired scores examined before this plan. Published Clayoquot 2024 table only, no raw currents or further sites.

## ULN-01. Rebuild the units before comparing them

Verify the pinned 2024 table and alone.txt. Reconstruct all pair membership, including short tracks, and the original greedy linked names (one-to-one, up to 2 h and 30 degrees) with two implementations. Then retain tracks of at least six windows as in alone.py. Check the source counts of 380 total and 233 unpaired, 168 and 139 linked names, 68 and 66 dates, and printed median absolute drifts 0.109 and 0.105 degrees per minute. The source also required an available current hour with at least 20 of the surrounding 25 hours. If row counts match, that gate omitted no further eligible rows. If counts are larger, treat the excess as missing, never impute which hours passed. Stop on smaller counts, incompatible nesting or implementation disagreements.

## ULN-02. Where is the overlap?

Define P as paired rows surviving the six-window check, U as the rest of those eligible rows. Test separation at the linked-name level first. Also report U rows sharing a ten-minute recording, UTC hour, date, or consecutive-date run with P. Define runs using the union of all eligible dates before missing hours. Count U jointly distinct in linked name and date run from P. Give a separate comparison against all tracks in the original pairs including shorter ones. Distinguish an unpaired track from a separately verified animal. If excess rows exist, use conservative removal bounds. For name and date intersection also use the identities implied by the published set sizes. No new test of current significance.

## ULN-03. Does the published score rule out +0.46 on P?

The published hourly all-track score is +.10, U is −.10. Each score is signed mass divided by absolute mass, using clipped standardized angular drift times the projected current. If P has share f of the absolute mass, derive P's allowed score from the two rounded values (±.005). Give the share range needed for P = +.46, the published **all-track** simulation median at 0.2 m/s, as a diagnostic benchmark only. Compare to the counterfactual f = 147/380. Row share need not equal weight share.

Challenge compatibility jointly using the published slow and tide scores as well. With hourly = slow + tide, enumerate six unit signed contributions (slow,tide) equal to ±(1,0), ±(0,1), ±(1,−1) for each group. Solve linear constraints for nonnegative mixtures with positive denominators (at least 1e−6), global hourly mass one and all six rounded observed scores inside their intervals. Test P hourly +.46 and +.20 separately. Check all mixture scores directly, and repeat at exact printed centres. If feasible these are aggregate examples, not reconstructed currents. They need not satisfy the actual hourly sharing, rolling means, geometry, simulation settings or resampling distributions. No inference on the speed or cause from this relaxation. An exact subgroup score would require the original hourly projections or the group's signed and absolute contributions.

Record each step and stop. No turning a post hoc comparison into a new primary vote.
