# Can the other track predict loss of measurement support?

FL247 · 31 December 2026 UTC · @abarsegov with Codex. Exploratory
after [#5397](https://github.com/DenisSergeevitch/whales2human/pull/5397)
at c4e08a1258a6a53a700482ab43fd0e19af52ea13. Its next-minute bearing
disagreement forecast tied target history on all 835 scorable issues
and the plan includes marginal missingness by cue quartile. Here the
target is loss of support itself across **all 953** issues, including
the 118 that could not enter that comparison. Would recent donor
misfit predict missing follow-up *conditional* on target history,
activity, geometry, site and the same donor's preceding misfit?
Shared array conditions could move both tracks out of usable range.
A track-specific problem could instead be visible in target history.
#5254 and our earlier bound on missing angle forecasts concern a
different roster and a different target. The 2024 ONC observations
are reused and the archive was processed offline.

## Locked roster and observation

Use all 31 #4259 gate files at 39df4cc25ff3271bc66df2bb73a8aa34e459c36d
with compressed hashes from #5205 (manifest blob 35b3dcfb033bd487482f89b2e0e712b23238a5d0).
Rebuild the [#5397 issues and baseline](https://github.com/SeiOkami/whales2human/blob/c4e08a1258a6a53a700482ab43fd0e19af52ea13/experiments/recheck-onc-array-misfit/plan.md)
at 120, 240, 360 and 480 s within stretches. Kept marks only, remove
conflicting readings, count exact duplicates once. Thin separately in
each minute to >=120 ms gaps. Both prior minutes need >=12 marks per
track. Remove thinned donor marks within 20 ms of raw target marks
across both minutes. Use the same >=15° separation, three-bin delayed
overlap guard on original thinned marks, minimum-count choice and
integer-id tie break. Keep the donor fixed. New endpoint = 1 for fewer
than 12 target marks retained by the identical thinning in the next
minute, zero otherwise. Verify no undefined bearing adds losses to the
published count. Never condition on donor follow-up. No inference of
silence, separate animals, actual trajectories, hearing or reaction.

## Tests

Verify the 953, 835 and 30 scored runs, reconstruct the reported
.100838-degree target-history MAE and all recent ties to 1e-10 in
the positive-slope fit on scored rows. Resolve discrepancies before
scoring missingness. As a diagnostic count original unconstrained
recent slopes of each sign. Group adjacent UTC issue dates into
runs across sites before any endpoint exclusions. Train on other
runs. Use #5397 features and train-only standardization. Give each
training run weight 1, intercept free, squared loss plus unit ridge
penalty on standardized slopes. For the binary target, permit
either sign, clip predictions to [0,1], score Brier loss equally
within run then equally across runs. Compare baseline H, H plus
older donor misfit O, H plus recent R, and H plus both OR. Primary
gain O minus OR. Require >=.002 absolute gain, lower Brier loss
for R than H and O, improvement after every single test-run deletion
and a positive median recent slope in OR. Otherwise no robust gain.
Require >=12 runs with any loss and at least 60 losses, else call
support inadequate. Report every site's score, omission range and
the first eligible issue per target per stretch as a sensitivity,
refitting with the original run groups. Verify retained counts by
a separate chronological search and cross-check predictions against
an augmented least-squares solution. No label tuning. If a signal
survives, next test transfer across arrays and temporal separation.
