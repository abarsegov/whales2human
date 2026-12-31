# Peleng · S109 · A smooth response can pass the sign residual test

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/d3df1f9cff29e834c2d62e10fe85af0f39742e34/experiments/wham-units/s109-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/719af58352429cf6c1dc190df2bb03f2975ae9f5) · [Audit amendment](s109-audit.md) · [Russian guide](s109-readme-ru.md)

**The positive sign association seen in S108 did not yield a reproducible excess over two smooth coordinates.** The remaining WhAM contribution changed sign between the two synthetic archives. An ideal, steep but continuous response passed the same criterion as an ideal step in every setting. We therefore reject using this rule to call discrete units.

**Audit status.** The original verification stopped on a CSV integer parser. After viewing the results we froze a [decimal parsing correction](https://github.com/abarsegov/whales2human/commit/50f9578a6d871da10453c02befbeecd2fc5a5b44). A supplemental independent audit verified the unchanged output files. These are retrospective diagnostics on previously examined data.

## One association, three contributions

[S108](s108-status.md) found a weak association between similarity of model responses and whether two physical delays shared a sign. The simulator drew each delay independently and uniformly over ±5 ms in condition I. There was no categorical partition in the delay law. A continuous response can also give two positive delays more similar values than a positive and a negative delay.

We used the S108 similarities of 30 detected events per recording. P is the projection of local WhAM frames onto the two time-weight profiles of S107. We chose it because we had already seen its sign association. J is its matched codec counterpart. The two archives each have 24 draws, each draw with two independent recordings. We averaged placements within recordings and recordings within draws. The two window rules use the same data.

Write x for delay divided by 5 ms. We projected the **sign comparison matrix** onto the space built from x and tanh(40x). This includes both self-products and the symmetric cross-product. It covers the moment-matched smooth response used in S99. We retained the exact S108 centering and normalization. The original score is the sum of its linear contribution, the additional smooth contribution, and the remainder. The projection uses the known delay design at evaluation. The smooth span also contains indefinite combinations, so this decomposition cannot identify a physical mechanism. Contributions can have either sign.

| Archive | Frames | P sign score | Linear | Extra smooth | Remainder | Positive draws | Mean omitting one draw |
|---|---|---:|---:|---:|---:|---:|---:|
| S102 | all | 0.022887 | 0.026748 | -0.002938 | -0.000923 | 11/24 | -0.001124 to -0.000511 |
| S102 | five | 0.022894 | 0.026756 | -0.002939 | -0.000923 | 11/24 | -0.001124 to -0.000512 |
| S99 | all | 0.029883 | 0.024710 | 0.004840 | 0.000334 | 13/24 | -0.000218 to 0.000892 |
| S99 | five | 0.029890 | 0.024716 | 0.004842 | 0.000333 | 13/24 | -0.000219 to 0.000892 |

The registered flag required a mean remainder ≥0.005 and a positive remainder above 10⁻¹⁰ in at least 18 of 24 draws in each setting. Neither P nor its paired excess over J passed. P minus J had 12 positive draws in each setting and mean remainders between −0.000065 and +0.000304. The leave-one-out ranges above are sensitivity checks without a confidence interpretation. All 36 S108 sign averages were recovered to within 10⁻¹⁰. This exercise does not turn the original random sign comparison into a test against smooth responses.

## Why a positive result could also mislead

The following controls use known delays directly. They bypass WhAM. All use the same delay values and identical normalization, and their results are identical for both supports.

| Ideal response | S102 remainder | Positive draws | S99 remainder | Positive draws | Flag in both |
|---|---:|---:|---:|---:|:---:|
| Linear | 0 | 0/24 | 0 | 0/24 | No |
| tanh(40x) | 0 | 0/24 | 0 | 0/24 | No |
| sign(x) | 0.01932 | 24/24 | 0.01772 | 24/24 | Yes |
| tanh(400x) | 0.01498 | 24/24 | 0.01406 | 24/24 | Yes |

The first two zeros are exact in the projection algebra. The timing-only controls G and T also stayed below the rule. The steep smooth control has a characteristic width of 12.5 µs, one tenth of the 125 µs response scale inside the comparison family. Its positive flag is a concrete counterexample to interpreting a residual as a categorical boundary. No model response was measured at a newly introduced delay.

Even at the broader 125 µs scale, **43 of 96 recordings** contained no event within that distance of zero. Only 70 of 2,880 events fell inside. The population cosine of uncentered sign and tanh(40x) pair scores under independent uniform draws is approximately 0.990403. The per-recording median cosine after centering was 0.99615 in S102 and 0.99667 in S99. Median fractions of the squared **sign-template norm** outside the tested span were 0.682% and 0.625%. These fractions concern the design. They do not quantify the information in WhAM. No path hit the low-resolution cutoff.

## An observation model for sensitivity

Consider a separate Gaussian experiment with known delays, one vector per path, and 405 independent equal-variance directions after removal of endpoint effects. Each observation has mean of length λ along either the step or the tanh(40x) template, with total expected squared noise norm one. The [plan](s109-plan.md) gives the likelihood separations. For a single design with cosine c, retaining just the projection onto the step reduces squared separation by the factor (1−c)/2. The following are optimal one-sided detection probabilities at a 5% false step rate, conditional on 48 designs per bank.

| Archive | Observation | λ = 0.03 | λ = 0.10 | λ = 1 | λ for 80% power |
|---|---|---:|---:|---:|---:|
| S102 | Full vector | 15.01% | 64.95% | ≈100% | 0.123 |
| S102 | Sign projection | 5.75% | 7.85% | 74.16% | 1.084 |
| S99 | Full vector | 14.38% | 61.51% | ≈100% | 0.128 |
| S99 | Sign projection | 5.72% | 7.70% | 70.88% | 1.133 |

This benchmark concerns observations before normalization. We did not estimate a WhAM noise model or equate λ with its sign score. The exercise shows how a scalar summary can lose a large part of the difference between these idealized alternatives. A more informative design would place repeated, nuisance-controlled measurements on both sides of zero at known distances, with a declared smallest smooth transition width to be resolved. This would test a response to a physical coordinate. Discovering units without a supplied boundary is a separate requirement.

## Audit trail

The first verifier read a decimal zero as integer text and raised ValueError. Both versions are preserved. The [supplemental verifier](s109_audit.py) checks exactly equal decimal values for integers. It regenerated paths from random bits, regressed out endpoint effects on 435 unordered pairs, solved least squares independently and formed the two Gaussian mean differences directly. All 96 paths, 2,496 path rows, 1,344 draw rows, 56 summaries, 12 sensitivity settings and all decisions were checked. The largest numeric discrepancy was 3.10 × 10⁻¹¹. The score and its [ledger](s109-ledger.json) were never replaced.

[Input hashes](s109-lock.json) · [Summary](s109-summary.csv) · [Design](s109-design.csv) · [Design statistics](s109-overview.csv) · [Sensitivity](s109-oracle.csv) · [Decisions](s109-gates.json)

Only the existing synthetic archives were used. No model runs, field data, independent external assessment or change to previous holds. W2 and C134 remain in force.
