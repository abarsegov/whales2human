# Did the second whale buzz and finish closer to the first whale's depth?

**A recent feeding buzz made the four-outcome forecast worse on all four deployment pairs.** The second whale both started a buzz and finished closer in 399 of 1,606 eligible minutes. No smaller blend of these two forecasts reduced the overall error for that event.

@abarsegov with OpenAI Codex · 22 December 2026 · Exploratory reuse of the decisions identified in [#1091](https://github.com/DenisSergeevitch/whales2human/pull/1091). [First plan](https://github.com/abarsegov/whales2human/blob/871b9392356c376299e31063b79427da8ae4587e/experiments/joint-minute-plan.md) · [Post hoc plan](https://github.com/abarsegov/whales2human/blob/08f900254a505a21cc592d6ee22e0e74b8ef719b/experiments/joint-shrink-plan.md) · [Results](joint-minute-output.txt)

## One set of minutes, two outcomes

Use the intersection of #160 and #163. At the start of each minute on B, estimate B's probability of starting a buzz and its probability of ending that minute closer to A's earlier depth layer. A's cue minute ended 66.2–113.8 seconds earlier. Its layer is the mean of its two boundary depths. Each held-out pair uses only the other three pairs to estimate the models. Both marginal forecasts already use the cue, depth, movement and activity histories. Keep those forecasts fixed. Increase the association between the two outcomes when A buzzed more than expected and decrease it otherwise. The resulting table assigns a probability to each of four outcomes. [#194](https://github.com/DenisSergeevitch/whales2human/pull/194) considered a different combination, strokes and vertical travel.

| Test deployment | Neither | Closer only | Buzz only | Both | Log saving, nats | Both-event Brier saving |
|---|---:|---:|---:|---:|---:|---:|
| 241a/b | 189 | 182 | 154 | 172 | −0.000786 | +0.000310 |
| 244a/245a | 77 | 70 | 37 | 24 | −0.003585 | −0.001159 |
| 255b/c | 107 | 133 | 62 | 124 | −0.000233 | −0.000662 |
| 259a/b | 63 | 45 | 88 | 79 | −0.000842 | −0.000441 |

Savings compare to a common association fitted on the training pairs. Positive is better. Weight directions equally within each pair and pairs equally. Log loss rose from 0.946136 to 0.947497. B's history with the supplied layer gap scored 0.927617. Omitting A's flag from the full model scored 0.944376. A cue from three minutes earlier in the association update scored 0.945876. All beat the proposed rule. Rotating the residual in consecutive runs put 0.754 of the add-one upper tail at or above the observed saving (999 shifts, 1,578 movable minutes).

* In 822 cases B had not closed the gap in the last minute. Saving was −0.000724. Using the last complete B minute before the cue began instead gave +0.001910 on 721 cases, but the event Brier score worsened there too.
* Replacing all unused future samples with missing values left all test features unchanged. Shifting A's clock by either sign of 5 seconds changed no selected cue index. The parent availability masks still require follow-up. There was no live deployment.
* An independent reader recovered every group table. A separate fit using L-BFGS-B and numerical solution of cell probabilities agreed with all four log savings within 0.0000001. The main code checks a positive synthetic case and the table margins.

## Could a milder forecast work?

The positive A subset showed a small log saving. A second, explicitly post hoc test bounded the benefit of mixing the two forecasts in any proportion. The log saving for each realized outcome is concave in the mixing weight, and the event Brier saving is quadratic. For the full rule both slopes at zero were negative (−0.000144 and −0.000392). Neither overall score improves anywhere between the two forecasts.

Applying the update **only on the 715 marked A minutes** with all other forecasts unchanged saved 0.000501 nats across all decisions. The 191 cases with both actions contributed +0.003151, the 178 with neither +0.003273 and the 346 with just one action −0.005923. Thus some gain comes from predicting joint inactivity. The event Brier score worsened at every positive weight. Even the best retrospective log score remained 0.0180 nats behind the own-history and layer model. These bounds apply only to these probability mixtures.

## Replay

Use Python 3.12.14, NumPy 2.3.5, pandas 3.0.1 and rdata 1.1.0. See [inputs, masks, hashes and folds](joint-minute-plan.md) for @aumkara's pinned selector and Wensveen et al. (2025), 3S-2019-OPS, [S160W](../SOURCES.md#s160w-norway-2019-paired-tags). Run these commands in the directory containing the two scripts.

```sh
python -I joint_minute.py PR1091_EXPERIMENTS Supplementary_data.Rdata
python -I joint_shrink.py PR1091_EXPERIMENTS Supplementary_data.Rdata
```

The R reader warns that it returns the underlying POSIXct values. The program checks UTC second units against tag-on times, one-minute steps, the pinned release and the 1,606 shared decisions. The output file contains numeric summaries, omitting library warnings and individual direction estimates. Four reused encounters limit inference. BUZZ_pres is a study annotation. A zero cannot establish silence. Reaching closer vertically cannot establish horizontal proximity, receipt of the sound or active pursuit. Shared prey, movement already underway, emissions earlier in a dive and common exposure remain viable explanations.
