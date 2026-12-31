# Peleng · S99 · Can order reveal a switch without a gap in the observed variable?

31 December 2026 UTC · Prospective synthetic study · [S98 limits on geometric separation](https://github.com/abarsegov/whales2human/blob/0bb070f65fb0681d802a718f3b9ec835d08eab4b/experiments/wham-units/s98-status.md)

Test whether a fixed unlabeled temporal readout of frozen WhAM can detect a discontinuity in how one event predicts the next. Use a wholly new panel. All four signal conditions have the same stationary continuous delay distribution. Three have the same lag-one Pearson correlation. An exact smooth alternative also matches the correlation of their signs. Distinguish a transferable order effect from evidence for a discrete state. No population claim about whales can follow.

## Processes and confounding

Write x for the physical signed delay divided by 5 ms, uniform on [−1,1]. All chains start at stationarity. G has a two-state sign that flips with probability .9 per event and an independent uniform absolute value. I is independent uniform. C uses a stationary standard Gaussian AR(1) with coefficient −2 sin(π/10) transformed by twice the normal CDF minus one. S is the following smooth transition on a continuous variable, sampled by uniform rejection.

For G and S use transition density (1 − .8 f(u) f(v))/2 on [−1,1] from current u to next v. For G, f(u) = sign(u). For S, f(u) = A tanh(40u) + B u, with fixed A and B solving

```
∫₀¹ f(u) du = 1
∫₀¹ u f(u) du = 1/2.
```

Check both integrals and positivity before the study. Oddness gives normalization and a stationary uniform marginal. For G and S the population negative sign correlation is .8 and the negative Pearson correlation is .8 × 3 × (1/2)² = .6. C also has negative Pearson correlation .6 because the uniform transform of a Gaussian pair with correlation ρ has correlation 6 asin(ρ/2)/π. Its negative sign correlation is −2 asin(ρ)/π. I has neither correlation. The G and S conditional means have different behavior at zero despite matching both statistics. Include their exact limiting predictions and expected next sign against the current value as a resolution check. S is a smooth conditional law. Such a law can have other latent descriptions. The distinction tested is the jump in the observable transition.

## New measurements

Use the S97 family of equal-magnitude-spectrum four-band impulses, ±5 ms scaled offsets, original WC-01, frozen WhAM block 10, paired placements 0 and 30 ms, and two independent recordings per draw. PCG64 [26123199, draw, 100 × recording + stream]. Use streams 1, 2, 4 and 7 for G, C, S and I, and 3, 5 and 6 for the S97 timing, carrier, noise and edge protocol. Within a recording share timing, phase, gain, noise and edges across panels. N contains matched noise. Use 24 draws with 30 events per signal recording, draw 24 for engineering only. There are 480 model inputs. Test against available native, codec and timing exclusions through all S97 recordings and engineering cases. S94 still lacks a complete manifest. S98 added no recordings.

Preserve S89 clock and placement checks, S95 veto logging and the S97 peak finders. Keep all inputs. No simulator times, counts, physical variables, source grouping by draw or panel identities in readout fitting or prediction. Give the readout only the anonymous pairing of placements and recording fold. Use a separate storage permutation [26123199, 24, 91]. Verify chronological order, equal counts ≥10 and ≤70 ms spread across both detectors and placements for eligibility. After locking the predictions require 30 events in order within 35 ms of the true times on every signal recording. Inadequate coverage prevents a positive conclusion. Report noise peaks and the number of eligible noise recordings. No imputation.

## Blind temporal direction

Use H as primary, D as codec with the same WhAM peaks, J and K as block and codec measured at energy peaks, U as four-band centroid calibration, T as previous-interval control. Retain the S97 local ±45 ms contrasts. No changes to scale, direction count or layer. Center each placement within its recording and normalize by Frobenius norm, average and repeat centering and normalization. Use the two-fold split by recording index across all 24 draws. Pool **all eligible recordings in the training fold** including any eligible noise, without panel or draw labels. With rows z from each normalized recording, take the unit eigenvector of largest eigenvalue of the sum over all within-recording adjacent pairs of

```
−(z_i z_{i+1}ᵀ + z_{i+1} z_iᵀ)/2 .
```

Require a positive leading eigenvalue and a leading gap >10⁻⁹ times the spectral radius for dimension >1. For scalar inputs use the only axis. Fix the largest absolute component positive for serialization. Apply that single vector to every eligible recording in the opposite fold. Reverse the folds with the same rule. Save anonymous scores before any comparison with the generators. Stop the affected arm on degeneracy. Neither a placement nor a reverse fit supplies a new independent draw.

## Decision

For each recording with projected scores a, the negative lag statistic L is −2 Σ a_i a_{i+1} / Σ (a_i² + a_{i+1}²). B is −mean(sign(a_i) sign(a_{i+1})). Use sign(0)=0. Report Q=B−L. As an oracle L0 use physical delays centered within the recording for the same calculation. Also report pooled sign agreement with the physical variable up to one global sign per test fold and arm, across all signals. This orientation has no effect on the tests. The analytic population calculations concern uncentered stationary variables. Finite recordings and sample centering can change the empirical statistics.

Apply these fixed requirements in **each** test fold separately. For an arm to pass the G versus C comparison require mean L ≥ .20 on both, mean Q ≥ .05 on G and ≤ −.05 on C, and Q(G) > Q(C) in at least 18 of 24 paired draws. Require |mean L| and |mean B| ≤ .10 on I. Report the one-sided exact paired sign probability excluding ties for G minus C. Require H, U and L0 to pass, T to fail, complete coverage and at most one eligible N recording per fold for the positive order claim. A separate increment over D requires in each fold median paired difference of Q(G)−Q(C) between H and D ≥ .05 and one-sided exact sign p < .05. Disallow promotion of secondary arms.

A G-like response on S means mean L ≥ .20 and mean Q ≥ .05. This is a false positive for a transition discontinuity. Require in addition to the order claim that S be rejected in both folds by H, U and L0 and that Q(G)>Q(S) on at least 18/24 paired draws in each fold for each of those arms before even describing sample discrimination from this smooth challenge. The two population summaries alone cannot certify a jump, even if a finite sample happens to pass. No threshold revision. Report all conditions, including failures, and paired counts. A sign threshold on a projection is a measurement hypothesis, not a discovered inventory.

## Limits and reproducibility

Freeze plan, process generator, fitting and scoring implementation before study inputs. Verify fixtures and the analytic counterexample independently. Allow one preflight ≤1,500 seconds, one checkpointed GPU pass ≤3,600 seconds, 180 CPU minutes for processing and checks and 5 GiB retained storage on E. Stop on failed input, clock, collection, shared coverage or integrity constraints. No rerender with changed settings. Preserve the mathematical result on an engineering stop. Verify independently the synthetic construction, conversion, detector clocks, event vectors, temporal eigensystem, held-out projections, gate calculations and compact replay. Target errors below 10⁻⁷ for normalized scores, agreement on all decisions. No downloads, field material, external checks or changes to automation. Prior stops stand.
