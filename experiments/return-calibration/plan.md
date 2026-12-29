# Can changing the history probabilities put tempo ahead?

CAL29 · 29 December 2026 · @abarsegov with Codex. Diagnostic after [#4686](https://github.com/DenisSergeevitch/whales2human/pull/4686), [#3504](https://github.com/DenisSergeevitch/whales2human/pull/3504) and [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389). The published losses, calibration controls and 7/33 wins are known. Fix this protocol before calculating any new bounds from the grouped counts. No independent observations. No selection of a replacement forecast based on the extrema.

## 01 · Reproduce the corrected comparison

Use only counts.csv at 3852cab2d79b6a02740b44a7398bbfceabbef066. Preserve both history indicators, both binary cues, dates, labels and eligibility. Exclude all after-cut training rows. Check the original, cut and omit-106a probabilities and equal-date test losses against the report. A forecast within three seconds is scored conditional on the return still being ahead at one second. Compare squared error, **progress minus tempo**, so a positive number favours tempo. Primary set: the 33 disagreements on six contributing dates, each date equally weighted. Report the 82 cases on eight dates separately, preserving their own denominators. Stop on count or loss mismatch.

## 02 · Exact sensitivity to calibration

Hypothesis to challenge: the negative tempo margin on these disagreements might reverse solely because of the four fitted history probabilities. Keep the parent adjustment of ±0.10 clipped to [0,1]. Permit **any** underlying probability between zero and one in each of the four history cells, independently. The same probability and adjustment apply to both rules in a cell and to every date. Find the minimum and maximum difference by optimizing each exact piecewise quadratic, including the clipping regions and stationary points. No numerical optimizer or grid search for the primary result.

For an outer sensitivity limit also allow a separate low and high forecast per history cell with 0 ≤ low ≤ high ≤ 1, shared between rules. Ties are possible. Report signed outcome weights for high-tempo and high-progress predictions within each cell to distinguish the effect of calibration from what the cue labels already imply. If one cue has weakly fewer wins in every cell separately among early and late outcomes, state the implication for strictly proper binary losses under this same shared mapping. Otherwise make no such dominance claim.

Any exact maximum above zero permits a sign change, and a maximum of at least +0.01 allows a material change on this scale. A nonpositive maximum precludes a positive reversal within the specified set. Report both envelopes for both samples, equal-case weighting, and deleting each contributing date under equal-date weighting. These extrema condition on the given counts. They are not uncertainty intervals. They cannot establish effectiveness on new dates.

## 03 · Challenge and verification

Recheck the endpoints by directly scoring every row with the extremizing probabilities. Independently certify that each original interval and the larger triangle of permitted probabilities obey the bounds by a second method or exact analytic inequalities. Require the pre-cut, corrected and omitted-tag fits inside the envelopes. Include a synthetic contrast with both signs possible and one wholly dominated contrast. Check score reversal on exchanging the two cues. Stop on unexplained discrepancy. Do not change the cue definitions, add predictors, tune the thresholds or reinterpret an outcome-chosen mapping as a valid model.
