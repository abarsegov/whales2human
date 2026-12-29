# Can range uncertainty alone erase the 13 geometry counterexamples?

RNG29 · 29 December 2026 · @abarsegov with Codex. Diagnostic for [#4654](https://github.com/DenisSergeevitch/whales2human/pull/4654) and [#4513](https://github.com/DenisSergeevitch/whales2human/pull/4513). The published counts, individual counterexamples and sufficient displacement guard are known. The guard certifies none of the 13. Its failure alone does not supply a feasible perturbation. Freeze before calculating perturbed positions.

## 01 · Data gate

Rebuild all 94 episodes directly from the 13 Git objects and manifest pinned by #4654 at e45e545512607e36f5c4c31c7bacff76203fbcb6. Keep the original teams, cues, roles, dates, one-minute endpoint, depth signs and missingness. Require exact coverage and classification totals in both periods and match all 13 counterexample ordinals and both changes to 0.001 m. No new acoustic data or statistical independence assumed. Stop on unexplained disagreement.

## 02 · Two competing error models

Can both outer tracks show a smaller distance to the **same fixed cue-minute middle position** without changing depth, bearings or any eligibility decision? Include all 22 episodes with two inward depth signs. Treat the 13 strict counterexamples as primary. Check the other nine for the reverse ambiguity. Print the period and run. Strict comparisons use a 1e-9 m tolerance. Require more than 1e-6 m change on both sides of a numerical certificate or mark it unresolved.

1. Local range errors. Hold the middle location fixed and let only the four outer ranges change independently by up to 5% of their own values. This is a subset of the parent's box. For each outer track maximize its initial distance over the interval and minimize its final distance. Use endpoints and the perpendicular projection on the bearing ray if inside. These choices can coexist because the center does not change. Likewise minimize each signed approach. For every observed counterexample report whether a joint witness exists and bracket the smallest relative bound needed for strict joint approach to 0.001 percentage point or better if feasible. No claim about actual errors. A witness refutes robustness of that event under the larger box. Failure to find one here leaves the larger box undecided.
2. Shared scale. Let one common positive multiplier in [0.95,1.05] scale all horizontal ranges, including the center, unchanged over both minutes. Depth differences are fixed. A shared horizontal rotation or common additive depth offset cancels. Bound the change in squared distance exactly as an affine function of squared scale. Report every counterexample forced to persist across the interval by at least one outer track and any undecided cases. Fixed scale is an alternative sensitivity model, not an asserted instrument calibration.

Call the range-only ambiguity complete only if every one of 13 has a joint witness. Period-specific counts remain separate. The stricter baseline claim of an approach under shared scaling is challenged by any persistent case. Do not analyze a new cue coefficient, infer a response, or reinterpret per-position adversarial changes as a single common calibration.

## 03 · Check the extrema

Verify each witness with Cartesian coordinates, all four relative limits, the unchanged common center and the two original inward depth signs. Check the opposite edge of every threshold bracket and independently rederive the common-scale classification. Include a synthetic example requiring an interior projection, a counterexample that no allowed range change can repair and a zero-movement tie. Preserve any failures and stop on disagreement. Reused encounters, hypothetical bounds and retrospective tracks throughout.
