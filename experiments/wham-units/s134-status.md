# Peleng · S134 · A shared wrong sign can survive a change of placement

31 December 2026 UTC · [Registered diagnostic](https://github.com/abarsegov/whales2human/blob/3130ae06cc9d0e7779ae4ae92c9435589bdc66dc/experiments/wham-units/s134-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/76b8ec7e779ae3ecc0b0fc11b821b2155a8fe98d) · [Proof](s134-proof.md) · [Русский текст и воспроизведение](s134-readme-ru.md)

**Both placements of WhAM H2 were wrong in 119 of 988 sign agreements on uniform delays (12.04%) and 228 of 888 agreements on balanced delays (25.68%).** On the balanced panel, matching the sign and coarse magnitude interval in the comparison reduced the apparent excess of same-event agreement from 6.30 to 0.92 percentage points. The remaining contrast did not pass the registered test. Agreement alone cannot be used as a calibrated probability of correctness.

This uses [S131](s131-status.md) synthetic responses. We changed neither the waveforms nor the frozen model. Each panel has 24 draws, two recordings per draw and 30 events per recording. The two placements differ by 30 ms. H2 is the second matched WhAM projection with the original full fit. U is an acoustic four-band reference. Both use polarities determined earlier on different synthetic data. No response was selected for strength.

## What happened to each event?

| Panel and method | Both correct | Both wrong | Opposite answers | Unavailable | Wrong among nonzero agreements |
|---|---:|---:|---:|---:|---:|
| I · uniform H2 | 869 | 119 | 452 | 0 | 119/988 = 12.04% |
| B · balanced H2 | 660 | 228 | 552 | 0 | 228/888 = 25.68% |
| I · uniform U | 1,438 | 2 | 0 | 0 | 2/1,440 = 0.14% |
| B · balanced U | 1,416 | 22 | 0 | 2 | 22/1,438 = 1.53% |

U had no opposing nonzero answers. It still made shared mistakes on both panels. U and H2 respond to the same signals and do not provide independent labels for one another. The denominators above count events, not independent recordings. The panels have deliberately different delay distributions and share nuisance conditions.

## Comparison with whole-draw permutations

For each placement encode correct as +1, wrong as −1 and missing as zero. Q averages the products of these codes at corresponding events. For H2 there are no missing calls, so (1 + Q)/2 is the fraction of agreeing correctness codes. At a single event this equals raw sign agreement. Across different events it compares **correctness relative to each event's own truth**, even if the two true signs differ. Q₀ averages over permutations of entire second-placement draws. It need not equal the product of the two pooled marginal means.

| Alignment | Method | Q | Q₀ | Q − Q₀ | First half | Second half | Two-sided p | Flag |
|---|---|---:|---:|---:|---:|---:|---:|---|
| I · event order | H2 | .37222 | .27106 | .10116 | .04815 | .12731 | 1/32,768 | Yes |
| B · event order | H2 | .23333 | .10729 | .12604 | .11528 | .10880 | 1/32,768 | Yes |
| M · B matched | H2 | .23333 | .21493 | .01840 | .02685 | .01389 | 13,104/32,768 | No |
| I · event order | U | 1 | .99468 | .00532 | .00509 | .00509 | 47/32,768 | Yes |
| B · event order | U | .99861 | .93987 | .05874 | .03819 | .07454 | 1/32,768 | Yes |
| M · B matched | U | .99861 | .94323 | .05538 | .03634 | .06898 | 1/32,768 | Yes |

Each p uses 32,767 uniform permutations plus the observation, with ties included. Halves show separately centered contrasts. We used .05/6 for all six comparisons. A flag rejects independent permutation of second-placement error vectors under the specified alignment. It does not locate the source of dependence. An unflagged result supplies no equivalence bound.

In M the original paired responses are unchanged. In each recording the comparison now aligns events by their true sign, absolute interval and order within that cell. For H2, observed balanced agreement stays at 61.67%. Agreement of correctness codes expected under permutation rises from 55.36% to 60.75%. The residual p is .39990. The choice of which events count as comparable thus matters substantially. Shared event difficulty is a plausible contributor. M uses generator information, leaves variation within intervals, and is unavailable as a blind acoustic alignment.

## Why this matters for temporal structure

Under a signal-independent multiplicative error model with time-independent error pairs, recovering a true lag moment by dividing the cross-placement lag product by the contemporaneous product requires an additional condition. In particular the contemporaneous mean product must equal the product of the error means. For H2 the latter was .27120 on I and .08998 on B, below the measured .37222 and .23333. The corresponding ratios were .729 and .386. These are descriptive factors under hypothetical restrictions. We did not apply a correction. Both original-order H2 tests block the exchangeable error model on these panels.

The [construction](s134-proof.md) addresses a separate question. Under a causal common observation error with memory, two reversible processes can give **identical paired sign sequences in distribution at every length**. One has a jump in the conditional mean of the next sign. The other has a continuous, bounded-slope response. Both have adjacent sign correlation −.8 and physical delay correlation −.6. Their true lag-two sign correlations differ.

| Maximum absolute conditional mean c | True lag-two excess above .64 | Upper bound on proxy error at each event |
|---:|---:|---:|
| .805 | .00265833 | 2.4691% |
| .801 | .00053300 | 0.4988% |
| .8001 | .00005333 | 0.0500% |

The proxy error bound is before the optional placement noise. The smaller bounds here accompany smaller physical differences. The example allows different unknown observation mechanisms and concerns signs only. It does not imply that WhAM has this error mechanism or that the original acoustics are indistinguishable.

## Verification and stop

The earlier S131 compact audit, S125 orientations, S133 exact controls and small failure fixtures passed. The second implementation regenerated all 196,608 randomization scores directly from event products. Contingency counts, exact fractions, tests and decisions agreed. Every paired word through length four (340 words) had the same probability under the sharp calculation and the three finite proxy examples. The all-length result follows from the conditional argument in the proof. Evaluation and verification used 5.125 and 4.750 CPU seconds respectively.

[Event tables](s134-events.csv) · [By draw](s134-draws.csv) · [Tests](s134-tests.csv) · [Analytic bounds](s134-bounds.csv) · [Decisions](s134-gates.json) · [Hashes](s134-ledger.json)

Stop this calibration route on the two original-order panels. Keep the earlier stops including W v1.0, W2 and C134. No new model call, field recording or external evaluation was used. The diagnostic relies on known synthetic signs. It does not establish blind discovery, discrete units, or transfer across animals or devices. Field inference requires independent closed verification by the coordinator.
