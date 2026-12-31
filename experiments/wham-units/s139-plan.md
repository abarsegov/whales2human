# Peleng · S139 · Can a calibrated WhAM readout recover the same signed delay in four views?

31 December 2026 UTC · [Physical accuracy argument](https://github.com/abarsegov/whales2human/blob/65e749df0289256297a4bea88fd2a13b8fcae68f/experiments/wham-units/s138-status.md) · [Prior affine probe](s106-status.md) · [Paired paths](s136-plan.md)

## Question and scope

A physical error strictly below 0.25 ms per measurement would separate the particular S138 jump from the specified slope-limited smooth alternatives at six specified points. The S138 model run stopped before inference. Here test the accuracy of a prespecified nonlinear calibration on **different, existing synthetic paths**. Can an event readout resolve a continuous delay, and can it retain that accuracy when timing, background, phase and window placement change?

No natural caller, recipient, behavior or prediction horizon is involved. Event summaries include context on both sides of automatically detected peaks. Physical labels are available for supervised calibration and audit. This tests information in a frozen representation conditional on those detections. It cannot establish blind segmentation, discovery of categories or a uniform bound on the six S138 inputs.

The S131 and S135 archives, including their earlier outcomes, have been inspected. S106 studied a linear prediction on other archives. S136 used alignment by order for retrieval and S137 changed individual delays. These prior results, including the established four-band construction, informed the choice of controls. All new comparisons are conditional development diagnostics. No new signal, encoder use, external score or field sample.

## Split and guard

Keep the S136 split by whole draw. A is S131 and F is S135. Draws 0–11 in A supply 1,440 labeled events in 48 paths with two placements per event. F supplies no training data. Evaluate on draws 12–23 of both A and F. Each held draw has two paths in each of B and I. Each path has 30 events. B has continuous delays balanced across ten signed intervals. I has independent uniform delays from −5 to 5 ms. The same 1,440 held physical events occur at A0, A30, F0 and F30. Keep both paths, panels, renderings and placements of a draw together. No test centering, post-fit offset, hyperparameter search, label-based exclusion or sign flip.

Verify the original event, lock, detector, noise, seal and truth digests. Recheck slot identities, clock ordering and original eligibility. All four views must retain 30 eligible events in order within 35 ms of scheduled times and satisfy the original spread check. No background sequence may qualify. Stop on any discrepancy or missing prediction. In fitting use only training delays regenerated from the original A seeds. Lock all predictions, code and input digests before opening archived test delays in this run. Require the true sequences to agree exactly between A and F and with the generators at scoring. The historical S94/S100/S138 manifest limitations stand.

## Frozen readouts

Train on 2,880 rows, keeping the two placements of each training event as separate rows with the same target in ms. For each input block subtract its training column means and divide by its training root mean squared Euclidean length after centering. Divide each block by the square root of the number of blocks and concatenate. Use Gaussian kernel exp(−squared distance / 2). Add 0.01 to each diagonal entry of the training kernel. Solve for the centered target and add its training mean back. No clipping or refitting.

| Key | Access |
|---|---|
| H | Primary. WhAM hook 9 local difference and sum, two 1,280-dimensional blocks |
| D | Two corresponding 32-dimensional codec blocks |
| U | Four within-event centered acoustic band energy centroids as one block |
| T | WhAM peak time only as one scalar block |
| R | H with training draw labels rotated by one in a fixed random cycle, preserving panel, slot, ordinal and the two views. Use PCG64 [261231139,1] to order the 12 draws, assigning each the next draw's labels |
| P | Physical reference using the nominal generator geometry. For band centroids u in native samples, predict (−u₀ + u₁ + u₂ − u₃)/64 ms. This reference knows the synthetic delay axes |
| Z | Constant zero |
| K | Best pooled single constant for training coverage. Among sorted training delays choose the longest contiguous span of width strictly below 0.5 ms, first in a tie, and predict its midpoint |

## Fixed endpoint and diagnostics

Use unrounded predictions. A physical event passes if **each** absolute error is strictly below 0.25 ms. A path passes only with all 30 successes. A panel passes only if all 24 held paths pass. Require both panels for H. The test is inconclusive if P does not cover at least 95% of the events in each panel across all views. A single miss rules out the all-path result on this archive. No generalization test or rescue by another fitting method. For descriptive uncertainty give the range of event coverage after deleting one held draw at a time, never treating 5,760 views as independent trials.

For each method and panel report coverage by view, either rendering with both placements, all four views and complete paths. Report mean absolute error per view, lower-order median, nearest-rank 95th percentile and maximum of the worst per-event absolute errors. Give all-view hits with strict sign recovery, and results by absolute delay bands [0,.125), [.125,.25), [.25,1), [1,3), [3,5]. Compare H descriptively against R, T, Z and K for partial information. A zero prediction can score near zero without recovering a sign.

Count events with a prediction span at least 0.5 ms. This disagreement alone rules out joint accuracy. Report within-rendering placement gaps and between-rendering gaps at equal placement separately at the same cutoff. They may overlap. Also report events with smaller span but excessive error. Record counts by whole draw. No tuning or replacement threshold after failure.

## Verification and budget

Freeze scripts before any fit. Exercise the strict boundary, sign, aligned views, whole paths, constant optimum, draw rotation and kernel solve on artificial fixtures. One CPU fit and prediction lock, one score, one independent refit with a separate distance calculation and solver, one compact replay. Numerical agreement within 10⁻⁷ ms and exact agreement on decisions, labels, counts and guards required. Verify the stored numerical summaries independently. Budget 120 CPU minutes and 2 GiB retained. Stop on a failed guard and document before any repair. W v1.0, W2, C134 and earlier stops remain. Field claims require an independent closed evaluation through the coordinator.
