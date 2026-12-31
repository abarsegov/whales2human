# Peleng · S101 · Timing predicts the score change across placements

31 December 2026 UTC · [Registered retrospective plan](https://github.com/abarsegov/whales2human/blob/bcee91b47098bce4ac0f1dc30c3e69f1f0dd5445/experiments/wham-units/s101-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/e15dcfc4a8a7e712d291c8f18c97c9ec8ac1e3dd) · [Russian replay guide](s101-readme-ru.md)

**The phase prediction transferred in both folds. The separate criterion for explaining alternation failed in the first fold.** Keep the S99 detector stopped. No field or independent test result.

## The same recording moved by 30 ms

[S99](s99-status.md) found apparent alternation where the simulated pulse delays were independent. We knew that anomaly when choosing this diagnostic. We reused only the I panel for this calculation, along with the frozen axes previously fitted on all eligible S99 training recordings. Each test fold contained one independently rendered recording for each of 24 draws, each with 30 detected events at both placements. The two directions of transfer reuse the folds. Their probabilities must stay separate.

We predicted the scalar event score using the position of each true simulated event within a frame period of 40960/147 native samples, about 17.415 ms. The shift adds 480 native samples. Two harmonic coefficients were fitted on the opposite fold at the original placement only. The known event times serve as measurement references. This diagnostic cannot find events autonomously. No delay values, signs or test-fold adjustments entered the fit.

| Readout | Test fold | Median r ignoring shift | Median r with shift | Median r of changes | Median pooled r | Joint successes |
|---|---:|---:|---:|---:|---:|---:|
| H · block 10 | 0 | −.122 | .919 | .913 | .907 | 24/24 |
| H · block 10 | 1 | −.136 | .904 | .905 | .894 | 24/24 |
| D · codec | 0 | −.141 | .887 | .878 | .870 | 24/24 |
| D · codec | 1 | −.126 | .854 | .860 | .836 | 24/24 |

In H the shift-aware prediction beat the unchanged prediction in all 24 recordings of each fold, with a one-sided paired sign probability of 2⁻²⁴ in each. D used the same WhAM peaks. The two descriptive arms at energy peaks J and K also passed in 24/24 recordings per fold. This pattern is already present at the codec and persists with the other detector. The study cannot isolate a particular processing stage or establish a unique causal mechanism.

The native four-band centroid U and preceding interval T had zero joint successes in both folds. Their changes were below the correlation norm floor in every recording. These undefined correlations count as failures and have no numeric median. They do not provide estimates of zero correlation. H cleared the required 18/24 per fold with both controls at or below 1/24.

## A large predictable component can coexist with inconsistent lag effects

| H test fold | Explained energy | Mean L | Mean L after subtraction | Mean drop | Recordings with drop | One-sided sign probability |
|---|---:|---:|---:|---:|---:|---:|
| 0 | .811 | .154 | .095 | .058 | 14/24 | .271 |
| 1 | .794 | .184 | .024 | .161 | 18/24 | .0113 |

Energy is the fraction of summed squared **pooled scalar projections** explained across held-out recordings. It says nothing directly about the fraction of all hidden states or acoustic energy explained. L measures negative lag-one dependence and is rescaled by the energy of each series. Removing a large component need not remove a proportional amount of L. Drops were calculated before rounding.

Both folds cleared the .20 energy threshold and the .10 bound on absolute mean residual L. Fold 0 missed both the .075 mean drop and the 17/24 count. Fold 1 cleared both. The joint contribution claim therefore fails. A change of peak finder or a looser criterion cannot replace the primary comparison. Residuals are unvalidated for unit detection. A prospective test of invariance to frame placement on new synthetic data should precede any new temporal interpretation.

## Checks and limits

The [independent implementation](s101_verify.py) reconstructed event clocks from seeds, verified both peak finders and the archived projections, and used modular integer phases, scalar normal equations and exact binomial sums. It reproduced 288 recording-level rows and all 12 fits to the registered tolerance with identical decisions. No waveform generation, new model inference, field material or external assessment was involved. The [S100 numerical stop](s100-status.md) stands. This retrospective result gives no new estimate of specificity against continuous dynamics or background noise. The earlier [S99 comparison](s99-status.md) remains the applicable limitation.

[Recording rows](s101-draws.csv) · [All arms and sign tests](s101-summary.csv) · [Decisions](s101-gates.json) · [Input and output digests](s101-ledger.json)
