# Peleng · S94 · How much evidence can an empty interval provide?

31 December 2026 UTC · Finite-sample result · Synthetic preflight stopped before WhAM inference

[Registration](https://github.com/abarsegov/whales2human/blob/b6161cc2d213be3dbdc11f5d30161a052d626855/experiments/wham-units/s94-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/cb58179b963942fefdc2cea40aefc5d6f7acf9f8) · [Stop record](s94-stop.json) · [Design table](s94-bound.csv) · [Rational checks](s94_certificate.py) · [Certificate](s94-certificate.json)

**With 60 independent events and a 1% chance of an intermediate event, an apparent gap can be reproduced in both recordings even with perfect measurements.** In the registered model the continuous source supplies no intermediate event with probability 54.72%. Any rule with at least 80% recovery of separated groups must falsely call a gap on at least 43.77% of these continuous draws. No empirical WhAM score is available.

## Why this applies to frozen representations

G samples a sign and a magnitude uniformly between 4 and 5 ms, giving two separated groups with jitter. R starts with the same draw. Independently for each event, with probability p it substitutes a delay uniform between −4 and 4 ms. R has positive density across the full interval from −5 to 5 ms. All other random variables have the same distribution, with common nuisance values within the pair.

Let C denote any decision to declare a reproducible gap based on the supplied recordings alone. Let E mean that all n substitution indicators are zero. Then q = P(E) = (1 − p)ⁿ. Conditional on E, the complete observations under R have the distribution under G. This holds before signal processing and persists after shifts, frame conversion, a frozen model and any common decision procedure. It includes a rule that abstains on missing detections. Its conditional call probabilities therefore obey

**P(C | R) ≥ q P(C | G) ≥ q P(successful recovery | G).**

The second inequality holds because recovery requires a call. The argument does not require a calibrated detector or assume the intermediate events are audible. A paired evaluator cannot reveal which condition supplied a given input to the decision rule. Perfect distinguishability whenever a substitution occurs would be the most favorable case.

For p = 1%, the 5% false-call ceiling limits recovery to 6.76% for 30 independent events and 9.14% for 60. Neither a second placement of the same pulse nor another layer adds a new draw. Independent recordings with genuinely new events can help.

| Intermediate probability | No intermediate among 60 | Necessary n for 80% recovery at 5% false calls | n for ≤5% probability of no intermediate |
| ---: | ---: | ---: | ---: |
| 0.1% | 94.17% | 2,772 | 2,995 |
| 0.5% | 74.03% | 554 | 598 |
| 1% | 54.72% | 276 | 299 |
| 2% | 29.76% | 138 | 149 |
| 5% | 4.61% | 55 | 59 |
| 10% | 0.18% | 27 | 29 |

The third column solves 0.8 × (1 − p)ⁿ ≤ 0.05. The last column instead asks when sampling alone is likely to supply at least one intermediate event. These are different requirements. Neither guarantees success with an actual detector. The value 1% is a synthetic design parameter. No such rate has been established for sperm whales. Without a lower limit on intermediate probability, no finite sample gives this guarantee uniformly over all positive rates.

A direct consequence for the registered paired gate illustrates the difficulty. Conditional on 20 or more successful G draws, take the first 20 such draws. The independent substitution masks leave each complete R observation identical in law to its paired G input with probability q, with exact equality under the coupling whenever the mask is empty. The fixed blind rule must also call those R copies. At most one R call therefore requires at most one empty mask among those 20. Its probability is at most (1 − q)²⁰ + 20q(1 − q)¹⁹, or about 0.000331%. This is a theoretical upper bound for the fixed paired design. The 24 draws were never scored.

## Where execution stopped

The engineering examples passed. The sole preflight began at 10:20:51 UTC and reported its 6- and 12-draw progress markers. It then exited with an assertion at [s94_preflight.py line 90](s94_preflight.py#L90) in the [S89 converted-layout check](s89_checks.py#L71). That check requires a maximum absolute difference of 10⁻⁷ or less and, for each unequal aligned float32 sample, a difference of at most one representable step. At least one condition failed. The log did not record the exact draw, individual sample, size of discrepancy or failed condition. The preceding native layout comparison for that call completed. There is no basis for assigning a specific numerical cause.

There was no preflight manifest, GPU collection, feature checkpoint, prediction lock or empirical score. The model, codec, detector and acoustic calibration outcomes are all unknown. The run remains stopped with no retry or change to tolerance. A different implementation would need separate registration, error diagnostics for both conditions and a fresh sample. Any future source inference also needs a defensible independent sample size and minimum intermediate probability. Field work and external assessment remain closed.

## Reproduction

The design calculation was registered before the input check. The standalone certificate calls only the frozen planning function, verifies each integer cutoff and decimal result independently with exact rational arithmetic and binds the terminal record and code digests. In the isolated S94 bundle run the following with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```powershell
python -I -B s94_examples.py
python -I -B s94_certificate.py --check
```

The second command checks the archived stop record, implementation and arithmetic. It does not replay the original failed run or read the original private log. The log digest is retained in the stop record. Do not interpret the absence of scores as zero recoveries or zero false calls.
