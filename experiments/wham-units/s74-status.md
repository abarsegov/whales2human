# Peleng · S74 · Removing frame phase can disrupt a real split

27 December 2026 UTC · Synthetic development · No field inference

**Decision.** The acoustic control passed. Stop the four-direction coverage claim, the stronger directional claims, the proposed clock correction and blind discovery. WhAM showed an association with planted binary delays beyond the first direction, but its strength varied between recordings and positions. Removing clock harmonics reduced the measured association with the grid in every X draw. Only 18/24 also met the required preservation of the planted pattern, below 20. The blind rule still abstained on all WhAM X observations. The same correction reduced the matched acoustic control from 24/24 joint successes to 1/24.

[Plan before collection](https://github.com/abarsegov/whales2human/blob/f2daf6d69d9a330c97a9090e62e710f0114d39bd/experiments/wham-units/s74-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/tree/00cfc5efba2444e2519e101f3afa68e1b72e20fb/experiments/wham-units) · [All results](s74-results.json) · [Draws](s74-selected.csv)

## The intervention

We used new draws with the [S73 whole-record phase average](https://github.com/abarsegov/whales2human/blob/93a7fbba79959758262fe9f5c97983faff3cba02/experiments/wham-units/s73-status.md). X reverses a four-band delay pattern between two types. Rank samples a graded delay over 30 values. Flat fixes the delay and varies phase. Noise contains filtered background only. Each of 24 draws had two independently synthesized recordings. Each recording had two placements separated by 36.75 codec periods and a companion at each placement. The model received continuous synthetic inputs without event annotations.

R averages centered similarities after the original and two rotated phases. C first removes the first two frame harmonics from the individual event features at each detector's estimated event times. V uses the same design reassigned by seven event positions. All three use the same averaging and the same frozen split rule. We locked 8,064 matrix slots and decisions before using source information for evaluation. Each draw requires success on both recordings at both placements. Detection must be complete in every contributing input. Counts always use 24 draws. Values shown are medians of complete draw statistics.

H is WhAM block 10 at WhAM peaks. D uses codec features at the same peaks. J and K substitute native acoustic peaks. U measures four frequency-band time centroids matched to the source. B uses two broad bands and T preceding intervals.

## Which directions carry the known pattern?

For R, project the centered unit delay vector onto the first four axes of the event Gram matrix. L, A and F are the squared lengths captured by the first axis, the strongest single axis among the four and all four together. These are means within each draw. The three minimum columns take the worst observation in each draw before the median. Flat uses the unrelated X signs on its matched schedule. The best axis was identified using the known pattern after locking. It was never used to assign groups.

| Arm | Signal | Evaluable | L | A | F | Min F | Min F−L | Min F−A | Coverage | Beyond first | Spread |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | X | 24 | 0.058 | 0.408 | 0.633 | 0.469 | 0.306 | 0.084 | 7 | 7 | 1 |
| H | Rank | 23 | 0.020 | 0.240 | 0.337 | 0.144 | 0.120 | 0.034 | 0 | 0 | 0 |
| H | Flat | 24 | 0.020 | 0.095 | 0.148 | 0.071 | 0.038 | 0.014 | 0 | 0 | 0 |
| D | X | 24 | 0.069 | 0.269 | 0.419 | 0.264 | 0.145 | 0.046 | 0 | 0 | 0 |
| D | Rank | 23 | 0.017 | 0.145 | 0.206 | 0.090 | 0.064 | 0.023 | 0 | 0 | 0 |
| D | Flat | 24 | 0.029 | 0.084 | 0.144 | 0.072 | 0.028 | 0.012 | 0 | 0 | 0 |
| J | X | 24 | 0.049 | 0.373 | 0.563 | 0.411 | 0.274 | 0.080 | 6 | 6 | 1 |
| K | X | 24 | 0.059 | 0.288 | 0.435 | 0.252 | 0.147 | 0.052 | 0 | 0 | 0 |

On H X, all 24 minima passed the permutation requirement (at most nine of 199 shuffled minima as large). Only seven reached the separate minimum F ≥ 0.50. All seven also gained at least 0.20 over the leading axis everywhere, and only one gained at least 0.20 over the strongest individual axis everywhere. The registered requirements were conjunctive. A large median F and an unusual association under shuffling do not establish reliable four-axis coverage or distributed encoding. The unrelated signs on Flat had zero H coverage hits.

## Selective clock reduction

W is the fraction of squared Gram matrix energy along the known harmonic subspace computed from source times after locking. The alignment columns give qᵀGq for the planted unit delay vector before and after correction. Reduction requires W to fall by at least 0.10 from both R and V in every observation. X additionally requires corrected alignment at least 0.10 with a loss of at most 0.05. Flat requires only reduction. Rank is descriptive.

| Arm | Signal | Complete | W raw | W sham | W corrected | Align raw | Align corrected | Reduced | Joint |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | X | 24 | 0.674 | 0.599 | 0.082 | 0.266 | 0.318 | 24 | 18 |
| H | Rank | 23 | 0.658 | 0.592 | 0.086 | 0.169 | 0.234 | 23 | 22 |
| H | Flat | 24 | 0.717 | 0.637 | 0.068 | — | — | 24 | 24 |
| D | X | 24 | 0.619 | 0.548 | 0.099 | 0.249 | 0.273 | 24 | 16 |
| D | Rank | 23 | 0.595 | 0.540 | 0.105 | 0.164 | 0.217 | 23 | 22 |
| D | Flat | 24 | 0.637 | 0.571 | 0.080 | — | — | 24 | 24 |
| J | X | 24 | 0.665 | 0.582 | 0.000 | 0.255 | 0.294 | 24 | 17 |
| K | X | 24 | 0.588 | 0.519 | 0.000 | 0.246 | 0.255 | 24 | 14 |
| U | X | 24 | 0.168 | 0.158 | 0.000 | 1.000 | 0.833 | 11 | 0 |

The H median alignment rose on X. Nine individual comparisons in six draws lost more than 0.05. This is why the registered correction failed. The codec also failed. With native peaks the clock association nearly vanished in J and K but the preservation problem persisted. On Rank in draw 20, recording 1, first placement, there were 179 WhAM detections over six inputs where 180 were expected. The incomplete draw stayed in the denominator.

## Blind discrimination

The rule needs a dominant leading axis, an isolated gap and two sufficiently large groups. X recovery requires at least 26 of 30 correct up to group exchange in every observation. Joint success also requires abstention on Rank, Flat and Noise and full coverage of the signal conditions. Columns for calls and false splits count draws with any such decision after C.

| Arm | C called on X | C recovered X | Rank false | Flat false | Noise false | Joint R | Joint V | Joint C |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| J | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| D | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| K | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| U | 9 | 1 | 0 | 0 | 0 | 24 | 0 | 1 |
| T | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

U passed the uncorrected control with full coverage in all signal conditions and no usable Noise matrix. B and T had full X coverage and zero X recoveries on R. The WhAM detector produced 110 peaks over 576 Noise inputs, while the native detector produced zero. No readout obtained a usable Noise matrix. There were zero corrected H joint wins over either comparison mode. Abstention on the positives precludes any claim of specificity for the blind rule.

## Why an ideal acoustic signal can lose its separation

**Additional diagnostic after scoring.** We replaced the measured features with the actual balanced binary sign vector q at the true source times. This deliberately uses labels to test the operation in isolation. It supplies no blind evidence. [Code](s74-ideal.py) · [Results](s74-ideal.json)

Let P be the orthogonal residual projector. For perfect normalized signs the Gram matrix is qqᵀ. After projection and normalization it is (Pq)(Pq)ᵀ / ‖Pq‖². Its alignment with q is exactly 1 − ‖(I−P)q‖². Even with completely unrelated event timing, projection can remove genuine class variation by chance. For a uniformly random balanced sign vector of length 30 normalized to unit length, its expected outer product is the centering matrix divided by 29. A fixed rank-four harmonic span orthogonal to the intercept therefore removes an expected 4/29 of the squared length. Reassigning rows preserves this rank.

| Perfect input at known times | Mean alignment loss | Recovered recordings / 48 | Both recordings / 24 |
| --- | ---: | ---: | ---: |
| R | 0.000 | 48 | 24 |
| C | 0.156 | 9 | 0 |
| V | 0.136 | 13 | 1 |

Translation rotates the two sine and cosine pairs within their spans, leaving the ideal projector unchanged. The two positions are thus redundant for this diagnostic. The corrected ideal recovery decisions matched U in 90 of 96 placement comparisons. The median absolute difference in alignment was 0.0048. Projection alone can turn two perfect levels into varying residual values and defeat the fixed gap rule. This does not identify the cause of every WhAM error or imply that a different method cannot work.

## Integrity and replay

Collection took 2,082.531 seconds for 2,304 study inputs plus four technical inputs. Checks covered 47,890 prior fingerprints, 408 previous schedules, 48 new schedules, four clocks, full phase cycles, batch independence, 24 [checkpoints](s74-checkpoints.py) and [all converted inputs](s74-codec.py). The unrotated native layouts were exact permutations. Of 254,016,000 aligned non-reference converted samples, 11 differed by at most one float32 step with maximum absolute difference 9.32 × 10⁻¹⁰. The rotated traces were checked individually.

[Independent replay](s74-replay.py) verifies the 8,064 matrix slots, 2,688 observation rows, 672 scene rows and decisions using [QR projectors](s74_projection_check.py), singular value decomposition and a separate calculation of the shuffled minima. No field data, training or external assessment. W2, W v1.0 and previous stops stand. The study does not assess transfer between recordings. Any field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `b8469e9a7e05c413748850500eed46ef72b66891f70998c35455406ebee11a2d` |
| [Decision lock](s74-locked.json) | `29fc0a27cafd432b7d0605db8c0b0b227fa91a3daed54033bda5cb7e8b5f3b16` |
| [Score ledger](s74-ledger.json) | `f45a28e01dc7c070172e2fc47f4af2943fec819a950f01c2b2e1b48746a0f436` |

The local bundle contains sealed features, scripts and tables. It excludes weights, detector projection, earlier inventories and temporary checkpoint copies. Collection and checkpoint verification require the original environment. For CPU replay from the extracted folder use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Float hashes can depend on the platform. Missing metrics are coded −3 and unavailable permutation counts −1.

```text
python -I -B s74_predict.py --check
python -I -B s74_score.py --check
python -I -B s74-replay.py
python -I -B s74-codec.py
python -I -B s74_checks.py
python -I -B s74_phase_check.py
python -I -B s74_projection_check.py
python -I -B s74_fixture.py
python -I -B s74-display.py --check
python -I -B s74-ideal.py --check
```
