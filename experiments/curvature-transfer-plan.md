# KC5 · Can five marked clicks predict the shape of the next focal series?

26 December 2026 UTC · @abarsegov with OpenAI Codex. Registration before this cohort is counted or scored. Exploratory on previously examined dates. No new PR planned.

The [four-gap covariance check](https://github.com/abarsegov/whales2human/blob/fb2d4a78182b8253773ab76ddb78de6f8d65813c/experiments/gap-drift.md) concerns a single series. Here the alternative is that *both* second differences of A's first four log gaps together predict those of B's next annotated series beyond history and A's log tempo and slope. This shape is unchanged by adding any straight line to log gaps. The test allows a rotated or inverted association. It cannot establish a reaction or any meaning.

Previously seen results include [#2434](https://github.com/DenisSergeevitch/whales2human/pull/2434) on completed slopes and type, [#2441](https://github.com/DenisSergeevitch/whales2human/pull/2441) on transfer, [#3059](recheck-third-click-partner-late-contour/plan.md) on third-click tilt and B's last two gaps, [#2937](https://github.com/DenisSergeevitch/whales2human/pull/2937) on seven dialogue endpoints and [#3194](https://github.com/DenisSergeevitch/whales2human/pull/3194) on who takes the turn. These questions overlap. No claims of fresh confirmation or independence.

## KC5-01 · Issue and count

Use @SeiOkami's pinned [reader and view map](recheck-third-click-partner-late-contour/score.py) with the same input checksums and unique REC crosswalk. [S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant with DSWP, plus the [S01](../SOURCES.md#s01-dominica-dialogues) dialogue table by Sharma et al., Project CETI and DSWP for section keys only. No source redistribution. Use one primary view per date and no cross-section links. Group 31 March and 1 April 2015 in both fitting and evaluation. Local roles are annotations. A is nonfocal, B is focal. Identity, separation and annotation errors remain unresolved.

Apply the parent issuance rules at A's fifth click instead of the third. Use the last possible B onset through that instant as anchor, require unique confirmed B before A, anchor age ≤30 s, two clean first clicks and quiet >1.5 s before A. Issue once per anchor at the earliest eligible landmark, skipping ties. All five A marks must be clean. For any five-mark prefix require each gap in [20,1500] ms and no click on a different row within 2 ms of any of the five, considering only observations available by that query. For history use only rows started in the 60 s before A and quiet for >1.5 s at A onset. Use the latest clean five-mark prefix separately for A's local role and B. Missing history is allowed. Count all row starts in the preceding 10 s excluding the issue instant. Reconstruct issuance and features using data physically truncated at each issued cutoff. Check key uniqueness.

Score the **first** possible B onset strictly after issue and within 20 s only if unique, unambiguous and its first five clicks are clean through its fifth. Count short, ambiguous, conflicting and absent returns separately. Never skip ahead. This is conditional on a measurable return, with no inference about silence, detection or probability of return. Stop with a feasibility result before fitting if there are fewer than 30 scored returns or fewer than five date groups each contributing at least three. Keep all scored groups including smaller ones when fitting.

## KC5-02 · Model and controls

For log gaps h₁…h₄ use mean, least-squares slope on 0…3 and q = (h₁−2h₂+h₃, h₂−2h₃+h₄). Baseline includes mean and slope of A, log(1+anchor age), activity count and for both histories presence, mean, slope and q (zeros when absent). Add A's two q coordinates in one joint fit. No type or future A mark in either prospective model. Target B's two q coordinates. Train equal-group weighted ridge with centered response, unpenalized intercept, training weighted population standardization (constant columns scale 1) and penalty 0.1 on squared coefficients added to mean squared error. No tuning. Compare with an independent augmented least-squares calculation. Test affine invariance and a strong planted cue before scoring.

## KC5-03 · Primary score

Leave each date group out. Average sum of squared errors over the two coordinates per return, then equally over groups. Improvement = 100 × (1 − augmented loss / baseline loss). Report group counts and scores, every single-group deletion with full refitting, and 10,000 paired group bootstrap draws of held losses (95% percentile range, descriptive). Seed 26503. Show a q = 0 benchmark. One primary comparison. No transformation selected on held data.

## KC5-04 · Challenges

1. Rotate the paired cue vector within each date, tag, section and A role in issue order, retaining all outcomes and baselines. Use 499 independent uniform offsets including zero with full refits, seed 26504. Report movable support, exceedances including ties and plus-one fraction. This is a descriptive alignment check, with singleton and nonstationarity limits.
2. Rerun with the first alternative view wherever the parent supplies one, otherwise original. Separately add a one-hot **completed** A catalogue type to both models as a retrospective repertoire control. Also exclude training groups sharing any recorded nonzero plain four-digit focal IDN with the test group. Show coverage and require three training groups per fold. Missing IDs and unknown nonfocal animals preclude independence claims.
3. On the same baseline design generate 100 pairs of controls using seed 26505. Use the standardized current A tempo and slope as shared predictors, plus independent standard Gaussian two-vector noise. Add standardized A curvature to the same target for the positive arm. Rerun the fixed grouped comparison in both arms. Report distributions and sensitivity to a large effect. These controls are diagnostics only.

A candidate must improve by ≥5%, win a strict majority of groups, stay positive after every deletion, have positive lower bootstrap endpoint and a rotation fraction ≤0.05 with at least half the cases movable, and retain positive improvement in all three stresses with the same minimum support as KC5-01. Treat any missed check as failure to establish a stable gain. Do not pick a subgroup, replace the target, or use a stress result to revive a missed primary.

## KC5-05 · Replay

Verify from an archive. Retain negative and inconclusive results in the fork and journal. Any actual replication requires new encounters with defensible sources. This is one adaptive investigation among many.
