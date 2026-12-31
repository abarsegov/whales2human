# Peleng · S105 · A short path limits even an ideal jump detector

31 December 2026 UTC · [Registration](https://github.com/abarsegov/whales2human/blob/1a9e95ebc6de63aea373ceff2a194ddedbb2d449/experiments/wham-units/s105-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/f138af7581025a55d21776684c86dafa6ba65b38) · [Russian replay guide](s105-readme-ru.md)

**One 30-event path was insufficient for reliable discrimination of the two specified laws.** With exact physical delays, known event order and both laws given, the best equal-prior accuracy was estimated at 63.81% (simultaneous 99% Monte Carlo interval 62.94–64.68%). With false jump calls limited to 5% under the smooth law, the maximum detection probability was bracketed at 15.55–21.58%.

In [S104](s104-status.md) the chosen order statistic also failed on true delays. S105 separates two questions. Even an optimal rule has limited power on a single short path. Information does accumulate across independent paths if the same mechanism generated them and the measurement retains local detail.

## How much evidence survives each observation?

Each column after the first two gives a probability in percent. The two accuracy columns refer to one path per law where applicable. Under equal prior odds a single-path decision classifies one path. A paired decision receives two independent paths in random order, exactly one from each law, and identifies the one with a jump. The final column is the chance of reaching at least 18 correct assignments with 24 independent pairs under that optimal rule.

| ID | Observations | Single | Pair | At least 18 of 24 |
|---|---|---:|---:|---:|
| E | Exact signed delay | 63.81 | 69.90 | 38.44 |
| R | Rounded to 62.5 µs | 62.35 | 67.66 | 29.79 |
| F | Sign and a flag for magnitude ≤125 µs | 61.44 | 66.72 | 26.49 |
| Z | F with the sign erased inside the flag | 58.59 | 62.40 | 14.31 |
| B | Sign alone | 51.68 | 52.40 | 2.04 |

The paired E interval was 69.03–70.77%. Mapping it through the binomial tail gives **34.96–42.06%** for reaching the earlier 18-of-24 criterion. A failure to clear that threshold is common even with a correct likelihood and ideal observations. This is a prospective reference with random ordering, independent pairs, separate decisions and fair tie breaks. It does not change an earlier decision, calibrate a previously selected statistic or furnish a p value for the archived experiment.

### Maximum detection probability with false jump calls at most 5%

The entries are simultaneous Monte Carlo brackets in percent. Each column concerns one decision across that many independent, stationary 30-event paths from a common unknown law. The 80% target and replication counts were fixed before drawing data.

| ID | 1 path | 4 paths | 16 paths | 48 paths |
|---|---:|---:|---:|---:|
| E | 15.55–21.58 | 39.75–48.38 | **90.55–94.83** | **99.13–100** |
| R | 12.99–18.57 | 32.38–40.84 | **81.55–87.51** | **99.00–100** |
| F | 11.63–16.84 | 28.42–36.74 | 79.87–86.47 | **99.01–100** |
| Z | 8.43–13.47 | 17.89–24.85 | 52.01–60.92 | **92.31–96.19** |
| B | 3.83–7.63 | 5.09–9.05 | 7.18–11.85 | 11.97–17.52 |

Bold cells meet the target on the unrounded lower limit. F at 16 paths remains unresolved. All other nonbold cells exclude 80%. The 16-path result for E is the first successful size **among the four tested**. There is no estimate here of the minimum size or of the required number of field encounters.

Preserving a sign near zero matters. At 16 paths the lower limit with F exceeds the upper limit with Z by about 19 percentage points. The two measurements differ only at absolute delays ≤125 µs, which occur in 2.5% of events. Signs alone provide some information through overlapping transitions, yet even 48 paths leave the upper detection limit below 18%. This is consistent with the earlier [analytical sign bound](s102-resolution.md). Absolute magnitudes alone are iid uniform under both laws and convey no discrimination at all.

## Why the benchmark is optimal for these inputs

G has a jump in the conditional sign expectation. S has the specified smooth transition at steepness 40. They have the same uniform marginal on [−5,5] ms and matching adjacent sign and amplitude correlations. With delay normalized to x in [−1,1], the transition density relative to uniform is 1−.8 f(x)f(y). G uses sign(x). S uses A tanh(40x)+Bx with A ≈ 1.072700 and B ≈ −.108222. The [parameter file](s105-model.json) includes both sets of within-bin moments. Conditional on iid magnitudes, sign products are independent with probabilities obtained from this density. Summing the product probabilities over signs gives one, explaining the magnitude result.

The [likelihood calculation](s105_oracle.py) integrates hidden within-bin magnitudes at every step. Given preceding posterior mean h of f, a bin with uniform moments m and q of f and f² has relative probability 1−.8hm and updates h to (m−.8hq)/(1−.8hm). A bin about zero can have m=0 and still propagate information through q. Multiplying marginal sign transitions would incorrectly give chance accuracy on B.

With L the log likelihood ratio of G to S, posterior odds under equal priors are exp(L). The optimal conditional probability of success is logistic(|L|). With the two possible pair assignments the corresponding log odds are the difference of their L values. Averaging these conditional probabilities under the appropriate mixture gives the two optimal accuracies. For a false-positive constraint the most powerful test accepts G at the largest ratios, randomizing at the boundary if needed.

## Uncertainty and verification

The single run used 65,536 independent G,S replicates, each with nested independent paths per law. Within each replicate the same paths feed every channel. Hoeffding bounds on posterior means and two-sided empirical CDF bands use a common radius of .00869239. Family error .01 is divided over 100 slots, with 90 used, including ten disjoint same-law null checks at half sample size. Independence across channels or group sizes is unnecessary. The intervals describe simulation uncertainty under the stated generators and numerical assumptions.

For each power bracket take the descending S score at zero-based rank floor(N × (.05 ± radius)). The strict upper tail at the smaller budget is a feasible rule after the band allowance. The inclusive tail at the larger budget covers every possible rejection at an optimal cutoff. Apply the bands to G and widen cutoffs by twice the numerical margin. This handles discrete scores conservatively. All 20 combinations and their decisions appear in the [results](s105-results.csv). All ten [same-law checks](s105-null.csv) passed with accuracies from 49.62% to 50.27%.

The [independent audit](s105_verify.py) used adaptive integration, reconstruction from PCG64 words, backward unnormalized likelihood propagation and direct products. On the fixed subset of 864 paths, all 360 grouped log ratios agreed within 6.30 × 10⁻¹². Every reported decision and interval was recomputed from the grouped scores. Checks of information ordering and replication passed. The [ledger](s105-ledger.json) records the input and output hashes.

## Implications for WhAM

When the waveform and the analyst's auxiliary data are generated from the path through the same conditional channel under both hypotheses, any waveform decision can also be simulated from the exact path. Thus E provides an upper benchmark in this particular experiment. Leakage of the law through rendering, metadata or training invalidates that comparison. The R quantizer is only an illustration. A 16 kHz waveform can retain sub-sample timing information. None of the other coarsenings is assumed to represent WhAM.

The experiment gives an ideal observer every event, calibrated zero, scale, order and the two known laws. Repeated shifts of a recording supply no independent replications. A detector that has to find events and estimate calibration faces additional uncertainties. This result provides no evidence that biological units exist and no uniform test against arbitrarily steep [smooth transitions](s99-limit.md). No new model calls, field recordings or external assessment. W2, C134 and prior stops remain in effect.
