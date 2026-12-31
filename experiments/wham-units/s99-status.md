# Peleng · S99 · Can a temporal direction distinguish a jump from a smooth transition?

31 December 2026 UTC · [Prospective protocol](https://github.com/abarsegov/whales2human/blob/5533da7eaa467860eefd267e01979549c5fa5982/experiments/wham-units/s99-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/fc9ea8ac6d0a4858b31c19929a9d9db00ff704f5) · [Synthetic predecessor](s98-status.md)

**Stop this temporal readout.** The anonymous WhAM direction missed the planted switch relative to the Gaussian comparison and also responded to independent delays. Direct acoustic measurements and exact delays distinguished the switch from that comparison. Both gave a switch-like reading on a smooth transition with matching moments.

## A continuous alternative with the same two moments

The marginal physical delay is uniform from −5 to 5 ms in every signal panel. There is no empty region to detect. Let u be the delay divided by 5 ms. In G the sign changes with probability .9 and magnitude is drawn independently. Given u, the expected next sign jumps from +.8 to −.8 at zero. C instead transforms a Gaussian AR(1) into a uniform variable. I gives independent delays.

For a more demanding control S, take f(u)=A tanh(40u)+Bu with A ≈ 1.072700, B ≈ −.108222. Select these constants by ∫₀¹ f=1 and ∫₀¹ u f=1/2. Use transition density (1−.8 f(u) f(v))/2. This smooth density is bounded below by .0397 since f is odd and, on positive inputs, B ≤ f ≤ A. Oddness also guarantees a uniform stationary marginal. The expected next sign is −.8 f(u), continuous through zero. The same kernel with f equal to sign yields G.

For either process the adjacent expectation of a centered measurement h is E[h(u)h(v)] = −.8 E[h(u)f(u)]². Taking h equal to the sign, then to the standardized delay, gives the same two correlations in G and S. This statement concerns the observed transition. Other latent descriptions of a smooth transition are possible.

| Physical process | Negative lag correlation L | Negative sign correlation B | Q = B − L | Jump in expected next sign |
| --- | ---: | ---: | ---: | ---: |
| G, step | .600 | .800 | .200 | 1.600 |
| S, smooth moment match | .600 | .800 | .200 | 0 |
| C, Gaussian copula | .600 | .424 | −.176 | 0 |
| I, independent | 0 | 0 | 0 | 0 |

These are stationary population values. Thirty-event samples, within-recording centering and nonlinear encoder measurements can change the empirical statistics. [Independent quadrature](s99_examples.py) and [conditional sign curves](s99_curves.py) check the calculations. The initial display utility reversed the G curve. Its integral check caught the error before export. The corrected plot and integrals use the registered negative sign. No generator, measurement or scoring code changed.

## Blind measurement

Each of 24 draws has two independently rendered recordings. Within each recording the four processes and matched noise share nuisance conditions. A second placement moves the signal by 30 ms within the input. There are 480 model inputs. Whole recordings form two folds, with one recording of each draw and condition per fold. Conditions in a given recording are paired. The reverse fit reuses the same folds.

A direction is chosen once per training fold and feature set from all eligible recordings together, without source boundaries, known event times, panel assignments, paired-draw identities or sign labels. The readout maximizes negative adjacent covariance of the centered and scaled events. It then projects every eligible recording in the other fold. The sign threshold at the mean and a lag of one detected event are fixed hypotheses. Neither an inventory size nor a physical boundary is estimated by these thresholds.

We compute L as negative twice the sum of consecutive products divided by the sum of their paired squared norms. B uses negative mean products of their signs. Reversing the axis leaves both unchanged. Report Q and compare G with C and S on the same recording. The L0 diagnostic uses centered physical delays and receives the true events.

## Results on the new recordings

The table shows mean Q in test folds 0 / 1. Each fold has 24 recordings per condition.

| Readout | G step | C Gaussian | S smooth match | I independent |
| --- | ---: | ---: | ---: | ---: |
| H, WhAM at WhAM peaks | 0.011 / -0.028 | -0.008 / -0.002 | -0.074 / -0.012 | -0.045 / -0.041 |
| D, codec at WhAM peaks | -0.009 / -0.052 | -0.020 / 0.033 | -0.043 / -0.048 | -0.028 / -0.074 |
| J, WhAM at energy peaks | -0.017 / -0.076 | -0.032 / -0.054 | -0.068 / -0.034 | -0.045 / -0.041 |
| K, codec at energy peaks | 0.009 / -0.059 | -0.009 / -0.047 | -0.069 / -0.037 | -0.035 / -0.077 |
| U, four-band delays | 0.164 / 0.166 | -0.165 / -0.143 | 0.124 / 0.162 | -0.001 / -0.034 |
| T, timing | 0.005 / -0.027 | 0.004 / -0.031 | 0.004 / -0.030 | 0.000 / -0.030 |
| L0, physical delays | 0.169 / 0.166 | -0.165 / -0.143 | 0.130 / 0.151 | 0.005 / -0.039 |

**WhAM failed the order test in each fold.** H had Q(G)>Q(C) in only 12 and 8 paired draws, below 18 required in each. The respective one-sided exact sign probabilities were .581 and .968. Q(G) missed +.05 and Q(C) missed −.05 in both folds. Pooled sign agreement with the physical delays after one global orientation per fold was 50.8% and 51.5%. The peak counts were complete. Using energy peaks instead did not recover the effect.

The H minus D median paired difference in Q(G)−Q(C) was +.004 and +.030, below +.05. Each fold had 13 wins, 11 losses and p=.419. The incremental criterion failed.

**An apparent order effect also appeared with independent delays.** For I, H had L=.154 and .184, with B=.109 and .144. D had L=.120 and .149. The centered physical delays had L=.021 and approximately zero. This violates the H independence guard. It concerns the readout of these signals. It does not isolate a cause such as the model clock, preprocessing, neighborhood effects or nuisance timing.

**The acoustic and physical controls passed the easier comparison and failed the smooth challenge.** U and L0 each had Q(G)>Q(C) on 24/24 draws in both directions. U had Q(G)>Q(S) on 14 and 12, L0 on 13 and 12. Both classified S as G-like in both folds. T failed the order test. The negative outcome on H does not imply specificity against S. H also failed on G.

[Means](s99-summary.csv) · [Paired comparisons](s99-comparisons.csv) · [Noise peaks](s99-noise.csv) · [Decisions](s99-gates.json) · [Theory constants](s99-theory.json)

## Audit

The previous exclusions included all S97 schedules, native fingerprints, converted inputs and engineering cases. S98 added no inputs. S94 has no complete retained manifest. All 480 new waveform fingerprints were distinct, as were their codec fingerprints. All 240 original layout checks passed, with one differing aligned sample at 4.45 × 10⁻¹⁶ or less. The CPU preflight took 130.9 seconds and the single GPU pass took 544.6 seconds. Clocks and the engineering batch invariance check passed.

The [blind predictions](s99-lock.json) were fixed before opening the truth for scoring. All signal recordings had 30 detections in order inside the registered timing tolerance across the detectors and placements. On 96 noise inputs the WhAM detector produced 13 peaks in 13 inputs and the energy detector found none. Neither fold contained an eligible noise pair. This is abstention on noise.

A separate synthesis and frame audit checked all 480 inputs, clocks, polyphase conversion and event features. Maximum absolute errors were below 6.89 × 10⁻¹⁵ for waveforms, 4.67 × 10⁻¹⁴ for model contrasts and 1.21 × 10⁻¹³ samples for acoustic centroids. An [independent replay](s99_verify.py) used differences of covariance matrices of sums and increments to recover the temporal directions. It verified all 1,344 signal measurement rows, predictions, statistics, exact tests and decisions. Maximum held-out projection error was below 3.34 × 10⁻¹⁶. See the [ledger](s99-ledger.json) and [Russian replay instructions](s99-readme-ru.md).

## Implication

An order effect can be real while a discrete-state interpretation remains unidentified. The [post-run mathematical supplement](s99-limit.md) gives a family of smooth processes matching both moments and approaching the entire finite path law of the step. This separate argument places no additional empirical claim on S99. Future statements should specify the transition resolution and the alternatives being excluded. A separate diagnostic is needed to attribute the response on independent delays before using this kind of direction for discovery.

This is synthetic evidence about the frozen readout. It establishes no units, discrete states or their absence in sperm whales. No external assessment or field data were used. W v1.0, W2 and C134 remain in force.
