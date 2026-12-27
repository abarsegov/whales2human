# Peleng · S53 · What survives a change of gain or timing?

**27 December 2026 UTC · Retrospective diagnostic on frozen S52 curves · Locked before the new calculations**

[The synthetic S52 panel](https://github.com/abarsegov/whales2human/blob/89a8f018f4860f2ed7e1a1f6ec81566b5b1b75b0/experiments/wham-units/s52-status.md) yielded repeatable changes under artificial replacement of exterior vectors. Its primary remote-context test stopped. A smooth model y = x (1 + a c) can make a displacement response change repeatably with context c without any discrete state. S53 checks how much of the change is predictable from the baseline displacement itself. Reusing these curves permits no independent confirmation, no reopening of a failed test and no claim of unit discovery.

## Fixed material and scope

Use only s52-tracks.npz (SHA-256 `dcdf69cc3da075a04aebb14703135837e11b03d95a7c427e09a5eb4bbf149d9f`), s52-seal.json (`5a623ea06c5d13cfb93ca54b2940693f05f43acaa4ea22a138e4aff1f592633c`), s52-ledger.json (`69aae4a4748598462c9e7520ae0a07bc41aa0ec4ca6ae2c2646c69e06849d0ff`) and its hashed S52 measurement rows. Keep all 24 scenes, both receivers B/E, both noise policies Matched/Raw and the single frozen block-10 projection C. No new model calls, fits to acoustic labels, changes of layer, scales, seeds, region or cutoffs. This is a study of response gain and frame-scale displacement, not a manipulation of the physical sound level.

Let D be the edited minus original C response, divided by the same population SD over the eight intact versions and 459 frames for each draw, receiver and policy. Use this same scale for hybrids. In each row X is the baseline D and Y is the change (new D − X)/2. No target times enter the fitting step. The inputs are still paired edits by design.

| Contrast | X | New D |
| --- | --- | --- |
| EarlyGap | Solo | Early |
| LateGap | Solo | Late |
| CoreOut | Solo | Core Outside |
| CoreWithIn | Core Inside | Local |
| WideOut | Solo | Wide Outside |
| WideWithIn | Wide Inside | Local |

The **Exterior** group contains the four artificial contrasts together. The **Remote** group contains the first two intact comparisons together. Report both without selecting whichever looks stronger. Hybrid seams remain a possible explanation.

## Two distinct questions

On the 435 central frames (indices 12 through 446 of 459), fit three fixed linear models of Y from X independently within each receiver, scene, policy and contrast. Ordinary least squares without an intercept, no regularization, using double precision. Require full rank with ratio of smallest to largest singular value above 1e−10. All columns use the same time grid as S52. Use the adjacent recorded samples at the ends of the interval.

1. **Gain** uses only X at frame t.
2. **FIR** uses X at t−1, t and t+1. This covers a one-frame shift in either direction and mixtures. One frame is 768/44100 s. The symmetric diagnostic is offline.
3. **Drift** multiplies each of these three columns by each of nine triangular basis functions. These interpolate linearly between unit vectors at nine equally spaced knots on 0 through 434 inclusive, spacing 54.25 frames. This allows the coefficients to vary over time without using any event coordinates.

For **transfer**, predict Y at E using its own X and B's coefficients, and the reverse. Compare squared error with a prediction of zero context effect. Report 1 − SSE / sum(Y²) for each destination, with negative values intact. This tests receiver transfer within a scene. Both views share the underlying source.

For **residual shape**, remove the best fit separately on each receiver. Test whether what remains recurs across receivers. This within-view projection is deliberately generous to the nuisance model and is not a held-out prediction. Report residual energy / sum(Y²) as well. The three spaces are nested so Full residual energy cannot increase except for roundoff. This constraint need not hold for held-out error or the short evaluation windows.

## Calibration and falsification

Use the same algorithm for five created response controls, each using Solo for X. These are software controls on response curves, not new acoustic recordings.

- Gain gives Y = .06 X. Test whether this simple scaling would already pass the original alignment test.
- Delay gives Y = (X at t−1 − X at t)/2.
- Drift gives Y = .06 X times (1 + .5 w), where w interpolates the nine alternating knot values +1, −1, ..., +1.
- Smooth uses a single continuous-valued trace shared by the two receivers, with no event inventory. Draw 443 standard normals from PCG64 seeded by [26122753, draw, 0]. Apply the nine-tap normalized binomial kernel of order eight with valid convolution. Set RMS to .06. Reuse across policies. Noise uses independent traces with last seed components 1 for B and 2 for E.
- Require Gain, Delay and Drift to have maximum absolute residual and cross-receiver error below 1e−9 under their corresponding models. Require at least 20/24 Smooth scenes to pass residual shape after Drift, and at most 4/24 Noise scenes to do so. Require original alignment counts and metrics for all six S52 comparisons to match the archived ones within 1e−9, with flags exact. Report original Gain alignment as a specificity check, without requiring it to pass for validity.

## Metrics and decisions

Report Original (Y unchanged, zero prediction) and all three models. After fitting, retain Full and the same Tail as S52, five groups of 15 frames starting at the nearest midpoint clock to each reference with earlier ties. These windows use known coordinates. For each region and policy, cosine is zero when either RMS is below 1e−10. Aligned requires both residual RMS ≥1e−10, cosine exceeding that after rotating E by +217 Full or +30 Tail by at least .30, and strictly exceeding the cosine to every other scene's E for the same row. Use each scene's own windows.

- **Shape** requires alignment and at least 25% of the original contrast energy remaining at each receiver. This corresponds to keeping half the RMS. The registered residual decision is after Drift. Earlier steps describe where changes occur.
- **Explained** requires at least 50% energy reduction in each transfer direction against zero prediction. Assess Gain, FIR and Drift separately. A more flexible model can transfer worse. Neither a failed residual test nor a high in-sample fit on its own establishes an explanation.
- Require the same ≥20 of 24 scenes passing all members of a group, both regions and both policies for each claim. No aggregation over different winning scenes. These are descriptive thresholds. Shape and Explained may coexist or both fail. Neither outcome identifies units or provides field validation.

Seal code before new calculations and fits before scoring. Require independent reconstruction of all projections, scalar metrics, grouped decisions and controls. Stop on integrity or calibration failure. Limit the new analysis and checks to 20 CPU minutes and new files including the extracted replay copy to 224 MiB. Preserve W2, W v1.0 and prior stops. No field recordings or independent assessment material. A closed evaluation through the coordinator is required before field claims.
