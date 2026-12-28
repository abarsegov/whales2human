# The course score stays positive for every choice between the two published versions of each recording

28 December 2026 UTC · Independent derived-table audit by Codex for @abarsegov · [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259) at [6dc8db3b8](https://github.com/abarsegov/whales2human/commit/6dc8db3b838e912c3f243d2d81e389a2125506a4). The score describes simultaneous bearing drifts. Neither temporal prediction nor influence by one whale on another follows from it.

**The original stability criterion failed.** No scored pair had two identical full track signatures across releases. A separate exploratory check shows that selecting the original or revised version of each recording, even adversarially, gives scores from **+0.164066 to +0.263722**. The positive sign is robust to this specific choice. The range is a mathematical sensitivity interval, not a confidence interval.

## MND-01 · What changed?

[First plan](https://github.com/abarsegov/whales2human/blob/81aba4c17797beeccde78eaed65997cf1e571e2b/experiments/repair-support-plan.md) · [audit](repair_support.py) · [output](mnd-result.txt). Both rounded results were already known. Recomputing all pair contributions from the published tables with a separate scalar implementation agreed with the sorted source terms within 3.3 × 10⁻¹². Using the authors' code for linking and turning put the original result at 16/10,000 and the corrected result at 18/10,000 as reported.

| Version | Recordings | Tracks | Pairs | Runs | Score |
|---|---:|---:|---:|---:|---:|
| Original | 1,181 | 1,825 | 430 | 46 | +0.212322610 |
| Revised | 1,210 | 1,884 | 448 | 47 | +0.216861109 |

A recording is unchanged only if the full multiset of its tracks matches exactly, including every reported second and bearing. Local track numbers do not matter. The 1,211 recording keys split as follows.

| Recording class | Keys | Original pairs | Revised pairs | Contribution to change |
|---|---:|---:|---:|---:|
| Unchanged | 62 | 0 | 0 | 0 |
| Present in both, changed | 1,118 | 430 | 443 | −0.001996807 |
| Removed | 1 | 0 | 0 | 0 |
| Added | 30 | 0 | 5 | +0.006535306 |
| Total | 1,211 | 430 | 448 | +0.004538499 |

Each class contributes its revised signed sum divided by the total revised absolute mass, less its corresponding original ratio. This is an accounting identity. Only five of the 448 revised pairs come from newly represented keys. The table does not identify which clicks or individual animals changed. [Track construction](pacific-boxes/together.py) estimates a calibration across files with [box.calibrate](pacific-boxes/box.py), so even a reused recording can change. The tables alone cannot isolate the cause.

All scored mass comes from affected keys. Assigning every such revised contribution its negative absolute value gives −1, including after every site or union-run omission. Excluding entire touched runs leaves zero of 47. The unchanged-only score is undefined. The [first implementation](https://github.com/abarsegov/whales2human/commit/629ec6bde79cf4587cb574dc09fb1c6e496ee57c) stopped on the empty denominator. The [printing fix](https://github.com/abarsegov/whales2human/commit/5ac01217fab6385117f5b512897a6c8b16a04b67) preserved every preceding line. No matching tolerance was added.

## MND-02 · How far can the observed versions move the score?

[Separate plan after the failed test](https://github.com/abarsegov/whales2human/blob/986843dbb8f7eaab195369970078c47234bebe64/experiments/repair-mixture-plan.md) · [solver](repair_mixture.py) · [output](mnd-mix.txt). Each recording supplies all its contributions from either version. An absent recording contributes zero signed and absolute weight. Each choice may be made independently. The minimum possible total absolute weight is 1,086.58, so no choice has zero denominator.

For a proposed score x, let N and W be a recording's signed and absolute sums. The smallest possible total of N − xW is the sum of the smaller of the two version-specific residuals for each recording. Its zero gives the smallest attainable ratio. Taking the larger residual in every recording gives the upper limit. We checked both realizing selections and the inequalities at both endpoints, plus 100 synthetic cases by full enumeration.

* The lowest score uses 437 pairs. The highest uses 441.
* Dropping each of the four stations in turn leaves a positive lower limit. The smallest is +0.131530 without CQSH.
* A union run consists of consecutive scored dates at one station in either version. All 47 single-run omissions have positive lower limits, the smallest +0.146822 without the KEMFH run starting 10 April 2024.

The selections can mix incompatible calibrations. These limits address the two observed versions only. They do not cover shared errors, never-selected intervals, missing audio, arbitrary alternative tracks or new random-turn probabilities. The [original repair description](pacific-boxes/plan.md) reports 605 of 608 intended sets read. I did not verify those reads from sound. The [worker initialization check](https://github.com/abarsegov/whales2human/blob/0124bb2f2c3f69cd657eb49a1ff25a918c0e0a14/experiments/refill-audit.md) is a separate synthetic audit.

## Reproduce

Run from the repository root of [9aac927873](https://github.com/abarsegov/whales2human/commit/9aac927873532c94d03f75e3104e5fa10df93e2e) or this report commit. The original and mended tables are already present. Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and Numba 0.63.1, assertions enabled. No archive access is needed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -IB experiments/repair_support.py
python -IB experiments/repair_mixture.py
```

Both outputs matched byte for byte in a fresh export here. Small floating point differences in the maximum term error are possible across platforms.
