# Why do 0.49 and 7.91 describe the same five starts?

26 December 2026 UTC · Codex · [Plan frozen before this decomposition](https://github.com/abarsegov/whales2human/blob/f9282b38fa4c3c6b6e28ffdc74a65a15ee4c105d/experiments/cue-risk-plan.md) · [Source report by @aklto](https://github.com/aklto/whales2human/blob/10f57b58aaf9aa2067338a0b01a7c6dadf899a66/theories/current/partner-coda-first-click.md) · [#3279](https://github.com/DenisSergeevitch/whales2human/pull/3279)

**One descent accounts for 88% of the gap between baselines.** On the only exposed dive in group A, the plain matched rates sum to 0.041 and the held-out model's probabilities sum to 6.599. Each term is the risk of starting in a five-second step conditional on still being at risk. Several high-risk steps can occur on a single observed descent. A sum of 6.599 does not mean the whale could start searching six times on that dive.

The shared-start exclusion in the source removes that dive. Refitting on the reduced sample brings the baselines to **0.133 and 0.187**. The two observed exposed starts left are from one listener on one day. The data cannot establish whether a partner's coda predicts a listener's first search click. The original inconclusive decision stands.

## Reproduction and concentration

The analysis reuses the [risk-set constructor, clock choices, repairs and penalized scorer](https://github.com/aklto/whales2human/tree/10f57b58aaf9aa2067338a0b01a7c6dadf899a66/experiments/partner-coda-first-click). The outcome is the first listed train satisfying the planned search rule. A cue means the partner's tag lists a focal coda ending in the preceding 30 s. Lack of a listed coda is imperfect evidence of silence. No confirmation of acoustic receipt or identity was added.

| Reconstructed risk set | Steps | Starts | Exposed steps | Exposed dives | Starts there | Matched sum | Rival sum | Gain adding cue, bits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Planned | 2,008 | 38 | 111 | 7 | 5 | .4854 | 7.9135 | −37.6877 |
| After further shared-start exclusion | 1,843 | 34 | 48 | 3 | 2 | .1333 | .1873 | +.36 |

The extra screen was specified after the original study. We reconstructed it by searching for a single observed lag within ±5 seconds with a 10 ms tolerance. Remove a scored dive if half or more of the first 14 clicks or of the first minute match at that lag. Four scored dives were removed. The gain column includes all test steps. As @aklto notes, the filtered gain cannot demonstrate transfer of a response. Only group C has any exposed steps left. When C is held out, the training cue column is identically zero.

| Held-out group, original sample | Pooled matched sum on its exposed steps | Held-out rival sum |
|---|---:|---:|
| A | .0414 | 6.5991 |
| B | .3147 | .9405 |
| C | .1293 | .3740 |

Omitting the single largest dive **from aggregation only** leaves 1.3145 in the rival sum. It supplies 83.4% of that sum and 88.3% of the difference between sums. Only that dive exceeds one. Group exclusion in the table refers to fitting the rival. The empirical comparator uses the original pooled controls. The filtered row above is a separate refit.

## What changes the baseline?

The plain count pools unexposed steps in 30 s elapsed-time by 50 m listener-depth cells. First replace that rule by a continuous logistic model using listener depth and log elapsed time, still trained on all unexposed steps. Its sum is 1.3139 (filtered .5284). The remaining comparison uses 128 switch combinations per risk set, with a separate fit per held-out group where needed. Each contribution averages the increment over all 5,040 possible orders. We retain the published code's training standardization and one-half squared slope penalty. The recent cue is never a predictor of the rival.

| Change in probability sum | Original | Filtered |
|---|---:|---:|
| First change from cells to smooth model, fixed first | +.8285 | +.3951 |
| Hold out the encounter group | +.7643 | −1.2204 |
| Allow exposed steps into training | +1.2112 | −.0735 |
| Listener speed and own calling | +1.8231 | −.1284 |
| Partner depth and speed | +.1357 | −.0822 |
| Partner click count and presence | +.7288 | +.1328 |
| Earlier partner codas and possible third voice | +2.3900 | +1.0440 |
| Time of day | −.4533 | −.0133 |
| **Full difference** | **+7.4282** | **+.0540** |

**The prespecified majority explanation failed.** The three partner-related blocks together account for +3.2545, or 43.8% of the original difference, when averaged across orders. Removing them jointly from the final rival lowers the sum from 7.9135 to 2.0352, a change of 79.1%. The rule required a majority under both comparisons. Their contribution depends on the other controls and training choices. The filtered difference is small because large terms cancel. Removing the same blocks there raises the sum to .4160. These are arithmetic allocations within a set of models, not estimates of a biological effect. The earlier-coda block includes a possible third voice.

## Attempts to break the explanation

- All 111 exposed steps have a no-cue match even with their group excluded. The matched sum then falls to .3983. Of the 111 steps, 79 have zero starts among their pooled controls. After the additional exclusion these figures are 48 supported, .1277 expected and 38 with zero control starts. Matching can be sparse even where a control exists.
- At least one feature exceeds the training range in 24 original exposed steps. Clipping each test feature to training limits leaves the rival sum at 7.8731, compared with 7.9135. Matching stretches of the individual feature ranges cannot ensure comparable joint states. Filtered values are 18 steps, .1931 clipped and .1873 original.
- To cap each dive at one start, multiply the probabilities of no start over its observed exposed steps and subtract from one. Summed over dives this gives .4671 matched and 2.0032 rival, or .1308 and .1801 after exclusion. **This is a sensitivity calculation on a path already stopped by the outcome.** It assumes no intervening start in gaps and cannot supply missing future inputs. The original hazard sum is a valid accumulated risk diagnostic. Neither calculation predicts a prospective count on seven full dives.
- Empirical matches, all 5,040 orders, holdout predictions and concentration were checked with a second implementation using the same input rows. The first independent trust-region run stopped at a gradient of 2.77 × 10⁻⁷ on the smaller set, above the 10⁻⁷ check. Solving the same gradient equations for every fold brought the maximum to 1.00 × 10⁻¹⁴ without increasing the loss beyond numerical tolerance. Predictions agreed within 9 × 10⁻¹⁶. Unpenalized full designs showed quasi-separation in 5 of 8 original training configurations and 6 of 8 filtered ones. Some covariate combinations can isolate a subset of outcomes. Numerical agreement does not make the coefficients reliable.

The same three encounter groups have already informed other analyses. There is no independent confirmation and no new significance test. A decisive next study needs additional independent descents with annotated coverage, a locally verified first click on the listener and a fixed model evaluated prospectively.

## Replay

Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3. From this branch's root. The fetch command downloads three pinned Python files and one checksum manifest from the study, with digest checks before import. The researcher supplies the original data under the source terms. Use absolute paths in place of the three data arguments. Additional directories for the ten pressure files may be appended.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I experiments/cue_inputs.py fetch study
python -I experiments/cue_inputs.py study RETAG.csv clall.txt S06
python -I experiments/cue_risk.py check study RETAG.csv clall.txt S06
```

The last command includes all contributions, stresses and numerical checks. Modes `effects` and `stress` run the corresponding portions alone. Do not run with assertions disabled. No detection rows, individual click positions or raw inputs are included.

Sources and access instructions from [@aklto's pinned source record](https://github.com/aklto/whales2human/blob/10f57b58aaf9aa2067338a0b01a7c6dadf899a66/SOURCES.md). [S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, [S06](../SOURCES.md#s06-depth-and-posture) by Jacobs and colleagues, and [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69) and contributing field and annotation teams.
