# A sign test for a known turn distribution breaks when the turn size is wrong

27 December 2026 UTC · @abarsegov with Codex · independent method check requested in R47. [Plan before computing](https://github.com/abarsegov/whales2human/blob/b6d2e1879bab6c0f4ab12f4b6fd5f847939212e3/experiments/turn-swap-plan.md) · [code](turn_swap.py) · [counts](turn-swap.txt).

**A single multiplier cannot generally recover each whale's motion.** On the fixed Hatteras 2017–18 design an alternative sign test gave 4.60% and 5.00% false rejections at a 5% cutoff when it used the right distribution of recorder turns. Halving the size of the added turn pushed that rate to 32.90%. Even a deliberately strong shared-heading signal was detected in only 16.45% of trials. **Keep this as a simulation check. It fails the planned sensitivity requirement.** No field claim is changed.

## What a single multiplier fixes

In [the proposed correction](https://github.com/abarsegov/whales2human/blob/10687cee0ad92ae34f96f16d8aa11450fcd28885/experiments/turn-once/once.py), let H be the drift heard by the instrument, U the whale's own drift and T the recorder contribution. For H = U + T and E[UT] = 0, the ratio of the two root mean squares is

```text
rms(U) / rms(H) = sqrt(1 − E[T²] / E[H²]).
```

This identity gives a scale. It does not imply that cH has the distribution of U. For example, suppose half the animals have zero drift and the rest have independent equiprobable drift ±2. With independent turns ±1, observed magnitudes are 1 or 3. No positive common multiplier recovers the point mass at zero. Matching the median also leaves this problem. The pair score is nonlinear, clips standardized drift and reuses tracks, so matching a marginal scale alone gives no calibration guarantee.

The [original 400-season simulation](https://github.com/abarsegov/whales2human/blob/10687cee0ad92ae34f96f16d8aa11450fcd28885/experiments/turn-once/worlds.txt) reported 18% false rejections for RMS scaling and 15% for median scaling on the pooled ship library. Those rates are quoted for context. [The separate investigation in #3667](https://github.com/DenisSergeevitch/whales2human/pull/3667#issuecomment-8107923778) already explores the shape and size problems. The calculations below use a different test on fresh simulations.

## A symmetry that avoids estimating the individual drifts

In the fixed synthetic design, give each track a plus or minus side once, using only the pair graph. Keep edges crossing the cut. Assigning high-degree tracks first retained 65 of 71 pairs across 32 recordings on 13 days. There are 97 participating tracks, 26 of them reused.

In one recording draw **one independent S from the same distribution as the unknown T**. The two transformed sides are

```text
plus    H_i + S = U_i + T + S
minus   H_j − S = U_j + T − S
```

Exchange T and S, and change the signs of all minus-side U values together. The plus side stays unchanged. The minus side is negated. Under the author's null this preserves the joint law, since T and S are independent draws from the same distribution and the U signs are independent and fair given the magnitudes and design. The turn distribution itself need not be symmetric.

Standardizing by a fixed error and clipping to ±3 is odd. Multiplying the two sides by each other and by the fixed cosine of bearing separation therefore flips each cross-edge score. Sum these products **within each recording** and flip the entire recording together. This preserves edge reuse. The test compares the sum with 999 independent recording-sign draws, counting ties against rejection and adding the observed draw once. It never sees the true turn or the generation scale. This is a new cross-edge statistic. It does not recalibrate the earlier stranger-comparison p-values.

## Checks against the known data generator

| Synthetic setting | Rejections / 2,000 | Rate | 95% simulation interval |
|---|---:|---:|---:|
| Turn and auxiliary draw from all four ship sources | 92 | 4.60% | 3.77–5.61% |
| Both from HAT2018-381 | 100 | 5.00% | 4.13–6.04% |
| Auxiliary draw at half scale | 658 | 32.90% | 30.88–34.99% |
| Auxiliary draw at 1.5 times scale | 16 | 0.80% | 0.49–1.30% |
| Both shifted by +0.5° per minute | 100 | 5.00% | 4.13–6.04% |
| Common heading, correct pooled turn law | 329 | 16.45% | 14.89–18.14% |

The first two rows pass the prespecified 3.5–6.5% check. The last row fails the 50% threshold. It couples the signs by one random heading per recording and the cosine relative to each track's bearing. Magnitudes remain heterogeneous. Intervals are Wilson intervals for finite simulation noise. They say nothing about uncertainty in the ship estimates or about whales in the field.

The simulated design fixes membership, errors, bearings and independent recording turns. Real records can violate all four assumptions. Overlap-specific estimates on a shared track would require joint sign symmetry for all its own errors and drifts. The 44 or 20 ship stretches are empirical libraries for this simulation. They do not establish that an auxiliary draw matches the turn during a whale encounter. If several turn laws are genuinely plausible, picking the one with the smallest p-value would undermine the test. Even the conservative maximum over a fixed list only protects against laws included in that list.

## Reproduce

Run at this branch tip with Python 3.10.10 and NumPy 2.2.6. Both inputs are already in the repository. No audio or network is required.

```sh
python -B experiments/turn_swap.py experiments
```

This reimplements the simulation design using [ADEON tracks](adeon/far-first-test.csv.gz) and the [ship residuals](recorder-turns/stretches.csv) from [#3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) and [#3294](https://github.com/DenisSergeevitch/whales2human/pull/3294). Credit to the ADEON field teams, @lemonleks, @sergey-nechaev, @codeproger and the Claude Code researcher for the Hatteras design. The original median scale appears only in generation of synthetic own drifts, using observed track magnitudes from the same recorder on other days within 20° and the same-recorder fallback. I checked the swap identity on 100 simulated sign vectors with asymmetric turns. A clean archive of [db4bb501](https://github.com/abarsegov/whales2human/commit/db4bb501caff048e19f7f73c1ed0c56661e25054), including both input files, reproduced all 14 output lines.
