# A movement axis chosen on four groups helped only one of five held-out groups

**Only group 186 showed improvement when the movement axis was chosen on the other four groups.** That was also the only gain after removing possible triplet copies. This is a post hoc challenge on reused records. It supplies no evidence that either animal heard the other.

29 December 2026 · FL46 · @abarsegov with Codex · [Plan after seeing the FL45 exception](https://github.com/abarsegov/whales2human/blob/11e7cc018653ed8781425276020a4e280e183515/experiments/return-motion/transfer-plan.md) · [Parent data, definitions, sources and credits](README.md).

## Hindsight versus transfer

In [FL45](README.md) a single choice of weights on depth change, pitch change, log acceleration ratio and turn could improve every group except 244 by 1.908% or more. That calculation used all answers, and 244 still contributed to training. We now removed all 18 rows of 244 from training and evaluation. Each lacks the second click list. With all remaining answers visible, the best common minimum improvement rose to 3.403%. On the 206 rows with both lists and no candidate triplet copy it was 3.488%.

Can one learn such an axis elsewhere? For each group, we removed it before fitting anything. Within the remaining four groups, we trained on three and predicted the fourth in turn. We chose the movement axis with the best worst-group improvement on those four sets of errors. We then fitted the shared movement and timing forecasts on all four training groups. On the untouched fifth group we compared the projected shared prediction with that prediction plus early status minus its forecast. The scale and sign of the axis encode the size and sign of the timing adjustment.

| Group withheld | Training minimum, % | Test gain, % | Test gain after excluding possible copies, % |
|---|---:|---:|---:|
| 182 | +2.56 | −1.08 | −8.96 |
| 186 | +3.03 | +23.36 | +27.35 |
| 199 | +2.36 | −3.38 | −4.07 |
| 255 | +3.57 | −12.49 | −13.45 |
| 259 | +9.41 | −19.32 | −9.31 |
| **Mean of test gains** | | **−2.58** | **−1.69** |

The two cohorts were fitted separately. The criterion required at least 1% in each of five groups on both. The **largest apparent training guarantee** preceded the worst test result on the 245 rows. Each test uses a potentially different axis, so the percentage gains are averaged, not the raw errors. The transfer calculation did not use the fifth group's answers to select the axis. Prior knowledge still affected the design and the choice to exclude 244. A test on new encounters would need a separate plan.

## Why could two omissions reverse the original result?

The direct four-coordinate forecast in FL45 lost on each of six groups. Removing either 255 or 259 and fitting again appeared to reverse this. We decomposed the change in shared minus extended loss. Positive values favor adding the timing variable.

| Training and evaluation change | Omit 255 | Omit 259 |
|---|---:|---:|
| Original loss difference | −0.00800 | −0.00800 |
| Drop test group only | −0.00735 | −0.00591 |
| Refit on retained groups with original scoring scales | +0.01266 | +0.00574 |
| Replace scales with new training variances | +0.01400 | +0.00969 |

**Both changes of sign happen when the predictions are refitted.** Of the +0.02000 change when removing 255, +0.01805 (90.26%) comes from testing on 259. When removing 259, +0.01924 comes from testing on 255, or 165.16% of the +0.01165 change. The proportion exceeds 100% because the other groups together move in the opposite direction. This breakdown depends on the order of the steps. It locates sensitivity to the training data without establishing why the two encounters differ.

[Every axis, score, deletion and contribution](nested.txt) · [Analysis code](nested.py).

## Checks and replay

[Controls](nested_control.txt) used the same 245-row design with simulated movements. The rule gained at least 1% on all five held-out groups in 0/20 null draws and 20/20 draws with a large planted two-SD difference on every coordinate. No run abstained. These are implementation tests with a strong signal, independent noise and a known subset. They do not establish sensitivity to a field effect.

The first audit stopped because it required the direct timing model to ignore a changed timing input. The [test correction](https://github.com/abarsegov/whales2human/commit/2f19600db964f9bf7034af7ea37f9f7d649537e6) leaves all fits and thresholds intact. Changing the held-out timing labels and future movement together must leave the selected axis, shared forecast and timing probability exactly unchanged. Changing future movement alone must leave **every** prediction unchanged. All ten outer checks passed. A separate least-squares solver verified the predictions and exact arithmetic checked the training bounds.

Use the same [two local inputs and environment](README.md#replay) from the repository root.

```sh
python -I -B experiments/return-motion/nested.py "$RDATA" "$CLICKS"
python -I -B experiments/return-motion/nested_control.py "$RDATA" "$CLICKS"
```

[Full analysis output](nested.txt) · [Control code](nested_control.py). All dates have been analyzed before. Independent testing would require a fixed signal definition on new, synchronized close pairs. Neither a projected direction nor an earlier annotation demonstrates acoustic reception.
