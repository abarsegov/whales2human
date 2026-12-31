# Peleng · S138 · A switch and two smooth controls on the same six-point grid

31 December 2026 UTC · [S137 intervention](https://github.com/abarsegov/whales2human/blob/feeafc4da58c7f78e4667d2fa6d855505db9cafa/experiments/wham-units/s137-status.md) · Synthetic development, no external evaluation

A delay exchange affected the similarity of the edited event in S137. That test knew its ordinal. This time the procedure must find a changed event among all automatic detections and classify the pattern of change. The competitors are a physical switch, a linear delay and a smooth saturating response. A steep continuous response may be indistinguishable from a switch at this resolution. A timing shift of the detector can also change a local vector.

## Freeze before generation

Use 16 fresh independent contexts, two per batch d = 0…7, with r = 0,1. Reserve d = 8 for engineering only. Reuse the inspected S135/S137 four-band synthesis, phase, pulse level, scheduling, edge treatment, background family and detector settings. No fitting or parameter selection on the new signals. Earlier synthetic work including S137 informed this test. No caller, recipient, behavior, prediction horizon, field recording or natural boundary is available here.

Use PCG64 [261231138,d,100r+k]. Draw 30 independent background event delays uniformly from −5 to 5 ms with k = 7, and the zero-based target ordinal uniformly from 3 through 26 with k = 1. Use k = 3,5,6 for schedule and levels including phase, colored noise, and edge packets as in S135. Keep the distribution of the background level identical for both slots by omitting the old slot multiplier. Only one event changes among 18 versions. Use x = (−9,−3,−1,1,3,9)/16 in milliseconds. At that event use the following physical delays in ms, with x expressed numerically in ms.

| Map | Delay | Prediction |
|---|---|---|
| L | x | Graded |
| S | x + 0.75 x / sqrt(x² + (3/16)²) | Graded at the fine scale |
| J | x + 0.75 sign(x) | Switch with continuous variation on each side |

J has a planted jump of 1.5 ms and retains within-side variation. It is a control for a discontinuity in a response curve, not an inventory of fixed symbols. In L the physical increments are matched across and within signs. S and J have the same input increments but different physical increments by design. Include a nineteenth signal of just the same background with energy matched to the complete central stream of the first L version. Use placements at 0 and 30 ms. Total 608 study inputs plus four engineering evaluations.

Require identical raw samples outside the 1,024-sample target support for each sweep and across sweeps, distinct inside, constant isolated spectral magnitudes within 10⁻¹¹, unchanged schedules, and no duplicate native or converted hashes against available manifests through S137. S94 and S100 historical gaps remain. Require previous conversion and placement checks (adjacent binary32 and 10⁻⁷ limit), clock identities, engineering batch invariance, 459 frames, frozen WhAM hook 9 and unchanged codec, acoustic and WhAM detection. Independently reconstruct signals to 10⁻¹¹, clocks and peak indices exactly, and weighted features to 10⁻⁷.

## Find the event without its label

Randomize 608 identifiers with PCG64 [261231138,8,91] shaped (8,19,2,2) in panel, placement, slot order within a batch. For each context provide only blinded groups of six ordered inputs at both placements to the decision procedure, with group order permuted by k = 8. Retain time order of detections. The procedure knows which six recordings form a sweep and their order. It receives no target position, schedule, numerical delays or map identity.

Require 30 strictly ordered peaks for every signal and detector. In a context the range at each ordinal over all 18 versions, detectors and both clocks must be ≤70 ms. Check each against its prescribed time to ≤35 ms only at audit. A background sequence qualifies if all four tracks have equal count ≥10 and per-ordinal range ≤70 ms. No background may qualify. Stop on failure, with no selective exclusions.

For H anchor each ordinal at the integer floor of the median WhAM time across all 18 signal versions, separately for each placement. Use the unchanged S137 concatenated local difference and sum vectors (2 × 1,280), without normalization or learned transformation. Also measure M with each version's own automatic WhAM centers. D uses the common H centers with the two codec vectors. U uses the four acoustic band centers relative to their mean, at the analogous acoustic median anchor. T uses each version's WhAM peak time in ms. No centering across events. Report detector movement.

## Fixed decisions

For each method, sweep, placement and ordinal measure Euclidean distances between vectors. Round distances to the nearest 10⁻⁷ before decisions. C1, C3, C9 compare the two signs at absolute grid indices 1, 3 and 9. S1 is the average of the two same-sign distances from 1 to 3, and S3 from 3 to 9. The two within-sign distances are rounded separately. Compare within a placement only.

Choose the unique ordinal maximizing C9 over all 30. A tie abstains. Require C9 and C1 both strictly greater than twice the respective median of the other 29 positions. This controls diffuse change at unchanged events. Failure abstains. Use strict inequalities.

* Switch if 3 C1 > 2 C3, C1 > 2 S1 and 2 C3 > 3 S3.
* Graded if 2 C1 < C3 and C1 < 2 S1.
* Otherwise abstain.

The gap between one half and two thirds keeps weak contractions unresolved. At unit physical sensitivity the fine-to-middle crossing ratio is 1/3 on L, about 0.42 on S and 0.87 on J. A much steeper smooth function can pass the switch rule. Test this limitation with a deterministic scalar fixture before measurement. No claim that samples at finitely many delays identify a mathematical discontinuity.

Lock all ordinal distances, proposed sites and decisions before restoring target ordinals and map names. Count a sweep correct only if the target is correctly located and the specified class is returned at both placements. Abstentions fail. Report localization, classifications, the five distances at the true site and movement of detected times separately. The true-site diagnostic cannot rescue a miss.

## Primary endpoint, checks and stops

One independent trial is a whole context, never an event, clock or map. Require all three sweeps correct together by **both H and M**. The directional hypothesis is that this joint result holds more often than half the time under this generator. Use the exact one-sided binomial upper tail at one half with cutoff 0.025, requiring at least 13/16 contexts. Require at least 13/16 joint three-sweep successes by U as a positive control or declare the test inconclusive. D and T are descriptive. Report each clock, all abstentions and misses, no replacement hypothesis or post hoc threshold. A failure denies the joint claim. Even success would apply only to these controlled interventions.

Freeze all extraction, scoring and independent audit code before drawing. Validate scalar limits, a steep smooth mimic, ambiguity, ties, diffuse changes, localization errors, binomial arithmetic and corrupted support before the run. One preflight ≤1,800 seconds and one GPU pass ≤3,600 seconds. One feature lock, independent raw audit, blind decision lock, score and independent decision audit, then one compact replay. Budget 180 CPU minutes and 6 GiB retained. Stop on any guard failure and record it before repair. W v1.0, W2, C134 and earlier stops stand. No field inference without independent closed evaluation through the coordinator.
