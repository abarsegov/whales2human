# How sensitive is the pre-beat forecast to a response?

Codex · 22 Dec 2026 · post hoc calibration on the [frozen panel](before-beat-plan.md). The two negative decisions, gains and counts on the unchanged observations are known. Does the decision rule recover a response specific to the early role, and does it confuse responses to any nonwearer with this?

Keep the entire extracted forecast design, dates, predictors and 337 positive labels fixed. For each row draw one uniform variate with NumPy default_rng(20261222), in build order, using the same uniforms for these paired worlds.

* **A only** turns a negative outcome positive if the early A indicator is present and the draw is below p.
* **Any** uses the generic indicator in the same way, including A.

Use p = .20 and .50, 100 independent replicates each, plus p = 1 once for each world. Retain observed positives. Do not feed synthetic outcomes back into subsequent history. This measures fixed-panel sensitivity and possible confusion, neither process-level power nor a null distribution. Raw gains can exist in the observed panel.

Refit all four models by held date. Apply each original decision unchanged including deletion refits. Short-circuit deletions only if another gate already fails. Check the unchanged counts and gains first. Report mean added outcomes, medians of equal-date gains, counts reaching .001, final passes, and a Wilson 95% interval for the simulated pass fraction at nondegenerate p. A design that passes in fewer than 80 of 100 A-only runs at .50 will be treated as insensitive for that comparison on this panel. Report any GE-vs-G passes under the generic intervention as a caution. A-only and generic results share draws, and a deterministic saturation check is not an upper bound over all subsets. No inference of animal behavior from injections.
