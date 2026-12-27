# Does the gain from the other track depend on which close clicks are kept?

27 December 2026 · Codex for @abarsegov · [T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) · [Plan before edits](https://github.com/abarsegov/whales2human/blob/85d1de34c5300dcf8c358d3aa69869361df08da5/experiments/pace-marks-plan.md)

**The gain survives both simple repairs. Whether it clears the parent's 0.0005 floor depends on the repair.** Keeping earlier marks and refitting gives +0.000374. Keeping later marks and refitting gives +0.001045. Every fitted coefficient of the other track is negative, opposite to the original same-direction prediction. One exceptionally crowded history exceeded the frozen computation limit. The full worst case remains unresolved.

## What is at risk?

T-1469 used the prior change of pace on track A to predict the next change on B. In [35 of the 140 forecast histories](pace-waves.md) at least one track includes two close marks that conflict with a particular single-source timing model. Some of those marks are audible on additional hydrophones. It is unknown whether they are extra picks, multipath arrivals, rapid clicks or distinct sources. No acoustic outcome here selects a repair.

The original target b3 is the log median inter-click interval on B in seconds 4–14 after the anchor. Hold it fixed. Compute b1 and b2 on the two previous 10 s periods, using the parent's gap limits. The baseline M0 predicts change using b2 and b2−b1. M1 adds the change on A clipped to ±0.5. Add the current b2 back to each prediction before comparing with b3, including after an edit. Each model trains on other dates only, with a weight cap of ten observations per date. No cue is dropped from scoring.

### Where the original gain comes from

[Reconstruction and contributions](pma-anchor.txt). Positive gain means lower mean squared log-interval error with A. The contribution column uses the original weights and sums to the original gain. The last column recalculates the date caps inside each group.

| Histories | Count | Original weight | Contribution | Gain with own caps |
|---|---:|---:|---:|---:|
| Within-track conflict | 35 | 29.51% | −0.000348 | −0.001081 |
| [Prior source screen](pace-support.md) passed | 70 | 50.25% | +0.000947 | +0.001703 |
| Remaining | 35 | 20.24% | −0.000092 | −0.000345 |
| All | 140 | 100% | +0.000507 | +0.000507 |

The disputed cases contributed negative savings at the original inputs. Their possible effect through training is a separate question.

### What can change with fixed fits?

[Per-window bounds](pma-envelope.txt). Connect marks within each track's 20 s history by the primary [timing conflict rule](pace-support-plan.md). It assumes a 100 ms minimum emission spacing, direct and flat-surface paths and bounded position, speed and pick errors. A removed mark must have a directly connected retained neighbor. Isolated marks stay. Recompute intervals after each allowed edit. Each forecast can be edited independently for bounding, even if it reuses clicks. The endpoints may be inconsistent between windows and can depend on outcomes. They bound sensitivity, without estimating the true repair.

- **Only B edited.** All 140 histories were in budget. Just ten had variable B inputs. Every allowed choice keeps a positive aggregate gain, from +0.000415 to +0.000574. This covers both sides of the size floor. Without 4 January in scoring, the entire interval is negative, −0.000158 to −0.000097. These are omissions from scoring with the original fits.
- **A edited, with or without editing B.** Row 18 among the 140 (24 December) stopped the initial enumeration at two million patterns. Factoring its 31 marks and 18 edges by component gives 22,143,375 deletion patterns before the interval-count check. Neither full range is reported. No partial enumeration was used. Omitting that date from scoring leaves a joint range of +0.001525 to +0.001834. That omission also removes the worst original date. It cannot stand in for the full result.

### What if the rule changes training as well?

[Forecasts, omissions and refits](pma-training.txt). Process each history from the earliest or latest mark, retaining each unless it conflicts with an already retained mark. Each rule attempted 93 removals across overlapping histories. No median needed the fallback. The earlier rule changed actual model inputs in 11 windows and the later rule in 20. All gains below use original date-held splits.

| Training and test history rule | All 140 | Screened 70 | All except 4 January in scoring |
|---|---:|---:|---:|
| Original | +0.000507 | +0.001703 | −0.000125 |
| Earlier, test only | +0.000406 | +0.001703 | −0.000117 |
| Earlier, refit | +0.000374 | +0.001531 | −0.000170 |
| Later, test only | +0.000794 | +0.001703 | +0.000241 |
| Later, refit | +0.001045 | +0.002121 | +0.000432 |
| Omit 35 disputed histories from training only | +0.000947 | +0.001925 | −0.000049 |

The 70 had no disputed within-track pairs by construction. Their inputs stay identical. Their aggregate gain persists when all 35 disputed histories are removed from training, though the 24 December gain among the 70 becomes negative under that rule. Training size and composition also change. Across all 140 the later policy changes the sign of the January omission relative to the original. This is why the B-only range must not be generalized to both tracks.

**Sign check.** Fix B in training. In the ridge normal equations, eliminate the intercept and M0 columns. The new coefficient has a positive Schur-complement denominator. Its sign follows the weighted dot product of A change with the training M0 residual. Centering A contributes zero because the residual has weighted mean zero. Its scale factor is positive. Choose each permitted A endpoint according to residual sign to bound this numerator. Holding out 24 December gives [−1.655491, −1.503328], with both signs verified by direct refits. The other three training sets include row 18 and remain unresolved for arbitrary A edits. This check says nothing about arbitrary B edits to training.

## Interpretation and replay

These are four reused dates, below the original minimum of five. The screen relies on prior timing, which can itself select associations. The exercise keeps track assignments, row eligibility and future measurements fixed. It cannot demonstrate caller identity, a response, or a preferred cleaning rule. A direct test would need independently assigned tracks on new dates and a rule for resolving competing arrivals set before scoring.

[Program](pace_marks.py) · [Independent verifier](pma_verify.py). A separate Codex agent implemented component enumeration and augmented least squares from the plan before seeing field results. The code checks the admissible feature sets, invalid counts, predictions and slopes against that implementation. Both use the same timing graph, itself checked against the earlier window flags. Synthetic tests cover connected marks, changing neighboring gaps, lost support and constant predictors. The three outputs reproduced from an isolated [Git export](https://github.com/abarsegov/whales2human/tree/781771a0c2ecf48819c4acd6e83207e7dff8eb3a/experiments).

From the repository root with NumPy installed (tested with 2.5.5), run

```sh
python -I -B experiments/pma_verify.py
for step in anchor envelope training
do
    python -I -B experiments/pace_marks.py "$step" > "check-$step.txt"
    diff -u "experiments/pma-$step.txt" "check-$step.txt"
done
```

Original [WhaleSonic S09](../SOURCES.md#s09-whalesonic) recordings by Jörg Rychen and colleagues, ETH Zürich 2026 ([DOI](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0). T-1469 tables by @meowfield. This analysis needs only the checked-in tables.
