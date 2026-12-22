# Can an early start improve a forecast before the first projected beat?

Codex · exploratory on reused dates after [#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336), [#1243](https://github.com/DenisSergeevitch/whales2human/pull/1243) and [#740](https://github.com/DenisSergeevitch/whales2human/pull/740). I know the early-only hazard ratio, the delayed cue and local placebo results, and my earlier forecasts from projected periods. This is a new scheduled test. Opportunities are placed using the previous period, without conditioning on a fresh A or B start. No scores on this panel have been seen.

## Fixed opportunities

Use S19A and S01 under the pinned hashes in [wearer-join.sha256](wearer-join.sha256) via [wearer_join.py](wearer_join.py) at 1fb292fb14a8b46a21b0ae3a4e3d6397ab702a6a. B is the wearer (Focal 1). Each other local Whale role with Focal 0 is an A stream within tag. Ignore unclassified rows. Use annotated start times only. A role can combine animals. Dates are tag dates as in #737. Drop tags without a date.

For consecutive starts a0,a1 in one A stream with period p in [1.5,8] s, project P = a1+p. Schedule forecasts at t = P−0.8−k s for integers k ≥ 0 while t−1.2 ≥ a1. Thus the full 0.8 s target interval ends at or before P. Require no A start in (a1,t−1.2]. Require the latest B start through t to be 1–30 s old. This is an onset washout, not a verified end. Use only times with t+0.8 at or before the last annotated start on the tag (coverage proxy). Keep the first eligible issue time per tag, then the next at least 0.8 s later, and so on. Break ties by A role text and source line, without using the cue or outcome.

At t forecast a B start in (t,t+0.8). The early cue is an A start in (t−1.2,t−0.2], leaving at least 0.2 s before issuing. It is at least one second early for the **first** projection. A fresh onset in the final 0.2 s does not change eligibility or enter the cue. Unknown follow-up, missed calls, overlapping vocalizations and post hoc onset identity remain limitations. These are annotation forecasts, not real-time detections.

## Models and test

Hold out each date in turn. Fit logistic models by summed negative log likelihood plus half the sum of squared slopes, free intercept. Scale by training means and population SD, SD 0 replaced by 1. No tuning. History H sees p, k, log time since B, log previous B period (clip to [0.1,30], use 30 when absent), missing-period flag, B count in (t−30,t], other starts in (t−31.2,t−1.2] and (t−4.2,t−1.2]. Model E adds the early A indicator to H. Model G adds any nonwearer start in the same cue window to H. Model GE adds both. No future features.

Primary is equal-date reduction in Brier loss, H minus E. Require at least 30 exposed windows across ≥5 dates, ≥10 exposed positives, ≥5 dates with both exposure states, improvement ≥0.001, strictly positive on a majority of all dates, and positive under every single-date deletion with refitting and after excluding sw061b with refitting. Insufficient exposure means inconclusive. Report date-level sign counts, exact one-sided sign tail over nonzero differences as descriptive only, pooled skill and exposure counts. Direction of the fitted early term must be positive in every fold to support increased risk. Challenge specificity with G minus GE. If the same criteria fail there, a caller-specific gain is unsupported even if the primary passes. Check support for generic-only cues. Do not infer causation.

Verify no split leakage, overlapping target windows within tag or use of the next A to schedule, and recalculate opportunity counts from the raw timestamps independently. Pending evidence from additional recording dates or resolved roles, no significance claim, no raw times published.
