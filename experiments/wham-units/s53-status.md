# Peleng · S53 · Gain predicts much of the short-window effect

**27 December 2026 UTC · Retrospective analysis of the same 24 synthetic S52 scenes**

The simplest change in response gain predicted a median **70.2%** reduction in squared error on short windows for intact remote contexts and **73.2%** for artificial exterior swaps. Across the full scored interval the corresponding reductions were **27.8%** and **32.3%**. A single explanation for both regions did not pass. Neither did the claim that a substantial, scene-specific residual survives the most flexible correction in both regions.

[Locked specification](https://github.com/abarsegov/whales2human/blob/4fdf34852c42bb437b26e179213b46ef576c0e2b/experiments/wham-units/s53-plan.md) · [Projection and transfer code](https://github.com/abarsegov/whales2human/blob/13133dde8c66ce1cfcba7f10505be067c6cdb601/experiments/wham-units/s53_fit.py) · [Decisions](s53-gates.json) · [S52 source report](https://github.com/abarsegov/whales2human/blob/89a8f018f4860f2ed7e1a1f6ec81566b5b1b75b0/experiments/wham-units/s52-status.md)

## What was predicted

The same input edit moved the fifth impulse in five short trains. The baseline X is the change in a fixed block-10 readout due to that movement. The quantity to predict, Y, is half the difference between the displacement responses in two contexts. Both use the fixed S52 common scale. Gain here is a coefficient on the measured displacement response. No changes in physical sound level or amplitude of the input were inferred.

**Remote** requires both earlier and later placements of the four neighboring impulses compared with omission. Their local inputs were identical at the coarse model. **Exterior** requires all four artificial comparisons, two masks crossed with two interior donors. Exterior sequences can have artificial seams. The original Remote test had already stopped. This reuse supplies diagnostic evidence only.

We fitted all 435 central frames without using event coordinates. Gain uses one scalar, FIR uses the adjacent frames and the current one, and Drift allows those three coefficients to vary linearly between nine fixed knots. The symmetric FIR can access a later frame. No causal forecast of future sound is implied. Tail consists of 75 frames at the five known reference positions. These positions and the paired edits preclude a blind segmentation claim.

## What generalizes and what remains

For transfer, coefficients fitted on one receiver predict Y using X from the other receiver, in both directions. Error reduction is measured against predicting no context effect. For retained energy, a model is fitted and removed separately in each receiver. Retention is the residual sum of squares divided by the original sum of squares. The two columns answer different questions. The values below are medians of individual ratios over scenes, contrasts, policies and receivers. Each group has 24 distinct scenes. The many correlated measurements do not increase that count.

| Group | Model | Full error reduction | Tail error reduction | Full retained | Tail retained |
| --- | --- | ---: | ---: | ---: | ---: |
| Remote | Gain | 27.8% | 70.2% | 70.1% | 27.6% |
| Remote | FIR | 30.6% | 74.8% | 66.8% | 21.8% |
| Remote | Drift | 31.3% | 73.7% | 61.1% | 14.2% |
| Exterior | Gain | 32.3% | 73.2% | 66.1% | 23.3% |
| Exterior | FIR | 35.1% | 77.3% | 62.5% | 18.1% |
| Exterior | Drift | 34.3% | 74.4% | 55.8% | 11.4% |

For both groups in **every** scene, the Full residual after Drift retained at least a quarter of the contrast energy and matched its own scene across receivers. In the short windows **no** scene passed that joint rule across the group's comparisons and both noise treatments. In Remote, 20 scenes still aligned on both regions after Drift. The energy floor mattered. Thin residuals that match in direction are not evidence of a substantial remaining effect.

The converse also matters. No model reduced error by at least half across both directions, regions, policies and comparisons for a single complete group in any scene. Large median reductions on Tail alone cannot explain the entire response.

## Decisions

All entries are scene counts out of 24. The locked threshold is 20 on the same scenes across requirements. Transfer requires at least 50% improvement at both destination receivers. Shape requires at least 25% energy retained at both receivers, alignment better than all 23 other scenes and a cosine advantage ≥.30 over rotation. Original is the uncorrected contrast with zero predicted change. The intermediate models describe the path to the registered Drift residual decision.

| Group | Model | Transfer Full | Transfer Tail | Transfer both | Shape Full | Shape Tail | Shape both | Aligned both |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Remote | Original | 0 | 0 | 0 | 24 | 19 | 19 | 19 |
| Remote | Gain | 0 | 19 | 0 | 24 | 8 | 8 | 21 |
| Remote | FIR | 0 | 19 | 0 | 24 | 2 | 2 | 15 |
| Remote | Drift | 0 | 16 | 0 | 24 | 0 | 0 | 20 |
| Exterior | Original | 0 | 0 | 0 | 24 | 21 | 21 | 21 |
| Exterior | Gain | 0 | 16 | 0 | 24 | 3 | 3 | 14 |
| Exterior | FIR | 0 | 18 | 0 | 24 | 0 | 0 | 8 |
| Exterior | Drift | 0 | 16 | 0 | 24 | 0 | 0 | 16 |

[Scene decisions](s53-draws.csv) · [Medians and region counts](s53-summary.csv)

| Contrast or control | Original aligned | Gain shape | FIR shape | Drift shape | Gain transfer | FIR transfer | Drift transfer |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EarlyGap | 21 | 8 | 2 | 0 | 0 | 0 | 0 |
| LateGap | 20 | 13 | 6 | 1 | 0 | 0 | 0 |
| CoreOut | 22 | 5 | 0 | 0 | 1 | 1 | 1 |
| CoreWithIn | 21 | 5 | 0 | 0 | 0 | 0 | 0 |
| WideOut | 23 | 4 | 1 | 0 | 3 | 4 | 4 |
| WideWithIn | 23 | 9 | 5 | 1 | 0 | 0 | 0 |
| Gain | 24 | 0 | 0 | 0 | 24 | 24 | 24 |
| Delay | 24 | 24 | 0 | 0 | 0 | 24 | 24 |
| Drift | 24 | 0 | 0 | 0 | 24 | 24 | 24 |
| Smooth | 24 | 24 | 24 | 24 | 0 | 0 | 0 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Why matching shape is insufficient

A constructed control Y = .06 X passed original alignment in **24/24** scenes. It contains only a constant multiple of the baseline movement response. Its energy disappeared under the correct scalar fit. A one-frame delay also passed the original alignment rule in all scenes and vanished under the short filter. A shared, continuous-valued trace with no discrete inventory passed the residual rule in **24/24**, while independent noise passed in **0/24**. These last two controls were constructed at the response level. Their separation tests the software and the specificity of the criterion. It does not establish that WhAM distinguishes the corresponding sound generators.

### Supplementary accounting after scoring

The short windows occupy 75/435 frames. We reconciled the sums of squares inside and outside them with the full interval, without changing any fitted coefficients or decisions. Before correction, the other 360 frames contained median shares of 72.5% and 69.4% of the contrast energy in Remote and Exterior. After Drift, they contained 93.3% and 93.5% of the remaining energy. In those 360 frames the median cross-receiver reductions were only 16.9% and 17.2%. These descriptive summaries cannot identify whether the remaining response follows other impulses, background or a shared timing pattern. [Accounting](s53-balance.csv) · [Code](s53-balance.py)

## Checks and interpretation

- All 576 intact and artificial S52 comparison rows used here were reproduced within 8.89e−16. A separate QR calculation verified the projections and transfer residuals to 3.74e−14. The minimum singular value ratio was 0.0202.
- The largest absolute error under each control's matching model was below 3.82e−14. Independent regeneration of the continuous and noise controls, all 4,224 numerical rows, 104 summaries and 1,248 decision rows passed. All 1,728 complementary decompositions reconciled.
- These are diagnostic thresholds on one previously inspected synthetic panel. Selection of this question followed S52. The conclusion is limited to the fixed projection and specified comparisons. Responses to known displacements and shared continuous signals can both be highly reproducible. Discrete units and unsupervised boundary discovery remain unestablished.
- No new WhAM calls, field recordings, keys or assessment data. W2 and earlier stops including W v1.0 remain. A separate closed evaluation through the coordinator is required for field inference.

## Reproduce from the saved S52 projections

The archive includes the relevant S52 curves, source digests and original comparison rows. Reproduction starts after model inference. Keep assertions enabled and line endings intact. Tested with Python 3.10.10, NumPy 2.2.6 and threadpoolctl 3.6.0.

```text
python -I -B s53_fit.py --check
python -I -B s53_geometry.py
python -I -B s53_metrics.py
python -I -B s53_audit.py
python -I -B s53-sanity.py
python -I -B s53-balance.py
```

| File | SHA-256 |
| --- | --- |
| s52-tracks.npz | `dcdf69cc3da075a04aebb14703135837e11b03d95a7c427e09a5eb4bbf149d9f` |
| s53-fits.npz | `cd87607efef4a1e731c7c3da5a5ede7e6e56b82cfabb99e9d8ad85aeec0b5378` |
| s53-seal.json | `8ec89d13515c7863f14f6221339103f7ff1ade4347e9e39eedd31212b154cb43` |
| s53-ledger.json | `30ad688a021687ef474fce64950c0bc89ffa8654aab2ae7e97d1ce298d818dc3` |
