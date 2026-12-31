# Peleng · S93 · Does the duration of local feature changes order events across recordings?

31 December 2026 UTC · Registered before S93 extraction · Retrospective synthetic diagnostic

[S89 source panel](https://github.com/abarsegov/whales2human/blob/35e8ed88950c421a21af4ad86555dbe5f0671fee/experiments/wham-units/s89-status.md) · [S92 motivation](https://github.com/abarsegov/whales2human/blob/a7fd9b62c7f3b5531123fa77739609797d9adeb7/experiments/wham-units/s92-status.md)

## Question and limits

Can a single scalar computed on one automatically detected event order two physical delay magnitudes across renderings, without a candidate pool, synchronized reference edit, known phase or calibration on examples? In S89, event-vector geometry transferred poorly. In S92, the comparison pool mattered. Here test the temporal dispersion of successive feature changes. Predict smaller dispersion when the four underlying components are closer together. No fitting, pooling of events, rank normalization, threshold learning or layer search. A reverse ordering is a diagnostic only.

S89 outcomes are public and informed this question. Reuse its 24 draws once, including failures. No fresh validation claim. The continuous tanh generator is sampled at two effective absolute delay levels in P. Recovering their order cannot establish discrete units, a boundary convention, a natural class count, or generalization to real animals. No model calls, field material, external evaluation, or changes to W v1.0, W2 or C134.

## Locked features

Check S89 ledger SHA-256 47e5b862490105ec328d28f3bd5ba1eeb16e679b8274f554ad4d71af33d0919b, its lock, seal, preflight, 24 sealed chunks, native signal digests, and model projections. Use existing blind detector outputs and frame arrays. Before reading S89 target values in the S93 pipeline, persist and hash sufficient statistics, widths, detector counts and peak times. No identities, target times, pulse signs or pair membership as feature inputs. Detector peaks are the only event anchors. Signal arrays must have the previously certified 30 detections per stream. Stop on mismatch, missing support, nonfinite values or integrity error. No top-30 truncation. Noise has only detector outputs. Report its actual counts.

Each draw has two independently rendered contexts with shared identities and four shifts each, k in (0,3,256,259) times 10 ms. These give two distinct frame offsets per context. A displacement of 256 steps is exactly 147 frame intervals. Compute eight scalar arms in ms.

* H primary uses frozen WhAM block 10 at WhAM peaks. D uses its codec at the same peaks. J and K use the respective arrays at native energy peaks. Index frames starting at min(96,14+round(441k/768)) on the S89 grid. In ticks of 1/(16000 × 88200) s, the midpoint of the transition from frame j to j+1 is (24000−160k) × 88200 + (j+1) × 1536 × 16000. Use the nearest such midpoint to the peak (earlier wins an exact tie) and two transitions on either side. All five must be within 45 ms. On the resulting six frames let w be the five squared Euclidean increments computed in float64. Use population SD of coordinates −2 through 2 with weights w, multiplied by 768/44.1 ms. Set width zero for zero total weight and count occurrences. No normalization across events.
* U, a matched acoustic calibration at native peaks, is the population SD of four band energy centroids. Use S89 Hamming FIRs of 257 taps centered on 3, 4, 5, 6 kHz with width 1 kHz and ±640 native samples, inclusive. E uses the energy-weighted temporal SD of the unfiltered waveform in that window. Divide sample distances by 16. W and A use just the absolute distance from the corresponding WhAM and acoustic peaks to the nearest transition midpoint.
* Round all eight widths once to nearest millionth of a ms, ties to even. A zero difference yields half credit in ranking and no strict success.

## Evaluation frozen before extraction

After the blind lock, verify truth digest and regenerate schedule, roles and order. Require all P, B and S detections in chronological order to be within 35 ms of the check times. P has 14 inner and 16 outer events at smaller and larger absolute delay. B uses the larger magnitude throughout. S contains scrambled transients. Carry the same pseudo-roles through B and S. N has noise only in the interior. There is no feature-level N test because those frames were not retained.

For each draw, arm and panel compare every inner event with every outer event of matching sign (7 × 8 per sign, 112 pairs). Sign, identity and inner/outer labels are used for evaluation only. For each of 64 ordered view pairs use the smaller-delay event from the first view and the larger-delay event from the second. AUC is the fraction with smaller width for the former, including half ties. Require both

1. at least 75% AUC in **every** ordered view pair
2. at least 56 of 112 identity comparisons strictly correct in all 64, equivalent to max inner width below min outer width over their eight views.

Primary H support requires ≥20 of 24 draws passing both, one-sided 95% Clopper–Pearson lower bound above 0.5, at most one passing draw each in B and S, and at most one N draw with ≥30 detections in all eight views for its detector. Require U to meet the same criteria as a calibration gate. Both phase-only arms must fail to reach 20 P passes. If U or the phase safeguard fails, withhold a positive interpretation. Apply the same numerical gates to comparators for description only. A codec or native comparator success limits attribution to the model. Never promote a secondary arm or reverse the primary direction.

Report the two components, ties, average AUC in diagonal, same-context whole and fractional displacement, and different-context comparisons, mean diagonal AUC by shift, and mean reverse-direction AUC. Describe diagonal-only performance under the identical two cutoffs restricted to eight matched views, plus all-sign performance under both cutoffs with 224 pairs and 112 strict successes. Report draws with a single perfect separating threshold across all views. Treat repeated views and event pairs as dependent. Use draws as the only replication unit, no multiple looks or population inference from this reused panel.

## Budget and stop

Freeze plan and then implementation before extracting. One CPU extraction, one scoring, one alternate raw check and independent decision verification, toy fixtures, compact replay and packaging, 60 minutes compute, 250 MB additional disk. Allow reproducibility checks, no new seeds, offsets, window changes or second attempt at a positive outcome. Report missing or corrupt inputs as a stop. Keep compact sufficient statistics locally and publish only protocol, code, aggregate and draw summaries, checks and digest records in the assigned branch. No claims about held-out recordings or unverified overlap with training.
