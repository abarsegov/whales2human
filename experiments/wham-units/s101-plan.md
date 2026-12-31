# Peleng · S101 · Can the frame phase predict how scores move?

31 December 2026 UTC · Registered retrospective diagnostic · [S99 observations](https://github.com/abarsegov/whales2human/blob/1893f8ec8160f6cad85f80addce50f3c757eb9a2/experiments/wham-units/s99-status.md) · [S100 stop](https://github.com/abarsegov/whales2human/blob/ff941b853afc7290f0eb4b329a9b59e99912a2c3/experiments/wham-units/s100-status.md)

S99 had apparent alternation on independent physical marks. S100 stopped before model inference. Use only the already sealed S99 observations to test a different prediction of a frame contribution. Does the harmonic associated with actual sampling phase predict both the sign and shape of a change when the same detected events move by 30 ms? Can removing its training-only estimate account for the recorded alternation? This is an analysis of known material with a new diagnostic. It does not recover S100 or validate a discovery rule.

## Fixed bank and roles

Verify the S99 ledger SHA-256 013cc34c95140f16c8f21ca0d7babe10476faa5e4602033145ba8ed441caec1d, lock, truth, vectors, predictions and S99 summary. Use all 24 paired independent-delay recordings I in both folds and all six S99 arms H, D, J, K, U and T. No new waveforms, inference calls, fit of temporal axes, other panels, frequencies, phases or layers. H primary is WhAM block 10 at WhAM peaks. D is the codec at those peaks. J and K use energy peaks, U is the native four-band centroid control and T the preceding interval. Each direction stays with its S99 training fold. The test fold is always the other fold. Check full peak coverage, 35 ms timing accuracy and 70 ms placement correspondence before comparison.

## Mechanism and fixed counterfactual

For recording i and placement j = 0,3 subtract the event mean vector and divide the feature matrix by its Frobenius norm. Let x_j be the 30 scalar event projections onto the fixed direction. Set x = (x_0+x_3)/2. The S99 normalized pooled score is a positive multiple of x. Verify that relation and the original L means. For each true event time t in native samples the two-column matrix C_j consists of centered cosine and sine at phase

```
2π (t − 24000 + 160 j) × 147 / 40960 .
```

Center the columns within recording. The unknown global phase is absorbed by the two coefficients. The 30 ms translation adds 480 samples. Use physical times solely for a diagnostic of a measurement artifact. Neither known delay nor delay sign enters the fit.

Train one common two-parameter least-squares coefficient vector b on the stack of training I recordings at j=0 only, targeting x_0. Use this fixed vector on the other fold. Predict q_0=C_0 b and q_3=C_3 b. The counterfactual that ignores the shift uses q_0 to predict x_3. The predicted change is q_3−q_0. Use q=(q_0+q_3)/2 on the pooled score. No sign choice, alignment search, new offset or amplitude adjustment on test recordings.

## Measures and stops

For each recording report centered Pearson correlations of original and shifted scores with their predictions, the ignored-shift correlation corr(x_3,q_0), correlation of predicted and actual differences, and the pooled correlation. A phase transfer success needs shifted correlation ≥.50, an advantage ≥.25 over ignoring the shift, difference correlation ≥.50 and pooled correlation ≥.50. A norm ≤10⁻¹² makes that correlation undefined and fails the joint check. No exclusions. Require ≥18/24 H successes in each fold, and ≤1/24 each for U and T in each fold. Keep the secondary arms descriptive. Report per-fold medians over defined correlations, availability and exact one-sided paired sign tests for correct minus ignored shift, excluding ties.

Independently evaluate the contribution to alternation by subtracting q from x. Report pooled held-out explained energy 1−Σ||x−q||²/Σ||x||² over all 24 recordings. Negative values are allowed. L is −2 times the sum of adjacent products divided by the sum of the corresponding paired squares after centering. Report means of L(x), L(x−q) and their paired change. Require the phase transfer check above plus explained energy ≥.20, a mean drop of at least .075, absolute mean residual L ≤.10 and a drop in ≥17/24 recordings for H in each fold to call a substantial contribution. An undefined lag fails that claim. Report paired sign tests on drops. Shared codec behavior limits attribution to the upper model. The two folds reuse recordings, so do not combine p values. Do not interpret residuals as units or as a validated correction.

Freeze the protocol and implementation and run toy checks before accessing the study projections for this test. One deterministic calculation. Check the input chain and reproduce all predictions, metrics and gates independently to 10⁻⁷ with exact decisions. Include a standalone replay with no model. Stop on integrity, clock, rank, audit or resource failure. Budget 60 CPU minutes, 1 GiB additional storage, no GPU. S100 stays stopped and no part of that stream is regenerated. W2 and C134 remain in force. No field, schedule or external assessment changes.
