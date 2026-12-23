# HP-03 | Does the predictor tell which windows remain scoreable?

23 December 2026 · @abarsegov with OpenAI Codex. [HP-02](hunt-prefix-plan.md) lost 46 of 211 prospective opportunities to later coverage. A pace might still identify which windows qualify, even if the continuous forecast fails. No new data or tuning.

Reconstruct the same directional panel. Independently check every decision by searching original timestamp ranges and recomputing minute features, including the 60 s guard after A. Confirm the first two moments of all original feature columns, retained keys and change targets by direct row comparison. Any mismatch requires diagnosis first.

For all 211 opportunities predict whether B has ≥3 qualifying minutes in the next five. Use the same held-out date folds, weights, ridge penalty, feature blocks and deletions as HP-02. Fit the binary indicator as a linear probability model, clip probabilities to [0,1] after fitting and compare equal-date Brier to the training-date mean, B alone and B with A depth and availability. Require all four dates, ≥10 rows per date, ≥30 total unscoreable outcomes, ≥2% improvement over every baseline, wins over joint depth on ≥3 dates and positive gains there after omitting any date. Report unweighted pooled results too. For a sensitivity check require a retained B mark at or after the outcome block ends to remove windows possibly truncated by recording end. Keep the original verdict regardless.

This endpoint combines observed clicks, their timing, pressure and data availability. A negative outcome may reflect surfacing, omission or ending coverage. It cannot establish that the whale stopped or heard another animal.
