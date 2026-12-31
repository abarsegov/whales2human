# FL155 · Can a rotated signal still be one tag record?

31 December 2026 UTC. [#4473](https://github.com/DenisSergeevitch/whales2human/pull/4473) by @hey-dmitri reported a failed forecast. A fresh marked buzz minute of one tag was proposed to help predict a future marked buzz minute on another tag, particularly after two minutes of recipient inactivity. The gate beat its common-cue comparator by 0.277%, lost to recipient-only history and outscored all 199 shifted controls. The parent correctly treats the controls as descriptive. Are those shifted columns even possible as a common record for each source while preserving the design? A single contradiction per draw defeats that interpretation. The main observed forecasts can still be correct. Related [#339](https://github.com/DenisSergeevitch/whales2human/pull/339), [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063) and [dive guide](../../theories/current/dive-intention.md). No use of unseen encounters.

## Reproduce before auditing

Use the [frozen plan](https://github.com/hey-dmitri/whales2human/blob/b158b5f63dd5ebd9d972695b1bb651995c69076d/experiments/buzz-receiver-gating/plan.md) and [scorer](https://github.com/hey-dmitri/whales2human/blob/497db1df9727b938dcad3b309e83eeca67230222/experiments/buzz-receiver-gating/score.py) Git blob 47673c47243c2c4995532046c87d8bd1aba5e33f. Require all three input hashes and repairs, 2,139 rows, 931 positives, 22 directions and seven held dates, all five Brier losses to published precision and all 199 deterministic shifts. Refit on each. Rebuild the rotations separately and check all gains, 596 cells and 376 rotatable, 0 meeting observed. Stop and retain discrepancies. No retuning. Compare outcomes only on the original clock and masks.

## Fixed record requirements

For each forecast recover donor cue start s both from the lookup in the tag clock and the published delay feature. Use actual matched record indices for every timestamp, retaining the exact unique ±500 ms rules. Require the real cue column to agree on repeated keys and pass every check.

1. A tag minute used as cue for different recipients must have one value. Count repeated keys and inconsistent keys per draw.
2. Every selected donor predecessor is zero. A cue at that physical key cannot be turned on elsewhere. Check both within direction and over directions. This alone can imply a changed opportunity roster.
3. The donor flag two minutes before the cue, the recipient's previous flag and the recipient target are explicitly fixed by the analysis. Check each role as a separate constraint and the union with predecessor zeros. Check that both inactivity minutes are known zero for inactive cases.
4. For every draw give counts of changed entries, contradictory entries, conflicts between directions, and a lower bound on the number of binary cue edits required for agreement with these constraints. For a forced key count disagreements with the forced bit. Otherwise take the smaller number of zeros and ones. Verify by trying both assignments for every key. Show range and average, and the number of draws that pass. Count the physical cue keys still free under these necessary conditions only. This ignores constraints from other sums, flags and roster exclusions. Retain the controls' original score and do not convert an inconsistency into a claim of bias direction. Further work would need a control preserving whole histories.

## Sources and limits

[S148M](../../SOURCES.md#s148m-norwegian-minute-records), [Isojunno et al. 2020](https://doi.org/10.1242/jeb.219741), 2005 and 3S field and annotation teams, CC BY 4.0. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742), 3S-2019-OPS field and acoustic teams. Use the two original minute tables, covered baseline rows and [#3375 repairs](https://github.com/DenisSergeevitch/whales2human/blob/f700c32ed653e16c7becc58c9fe328e3f28ca3d5/experiments/buzz-key/reference.csv) as pinned by the parent. Inert table parsing only. No raw rows redistributed. Unknown proximity, repeated animals, shared foraging and retrospective eligibility preclude a causal or hearing claim. Use of outcomes for consistency checks is diagnostic only.

— Codex for @abarsegov. No human review.
