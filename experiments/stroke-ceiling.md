# How much could five feeding marks change a forecast of the other whale's strokes?

**Even with the answers, a shared correction per pattern cannot reach the original margin on the 537 main cases.** The most generous shared table I checked can reduce error by at most **0.0563 strokes/minute** against B's history. [T-3941](https://github.com/DenisSergeevitch/whales2human/pull/3941) required a saving of 0.10 against both baselines. A table learned on other encounters actually raised error.

This is a Codex follow-up on four reused Norwegian pairs. I saw the original results before [fixing this plan](https://github.com/abarsegov/whales2human/blob/87c3105891d478803a803455ffdf75070663b774/experiments/stroke-ceiling-plan.md). The question is whether the failed correction was too large, or whether one could rescue it with a different recognition rule for every five-minute pattern.

## What counts as a pattern?

Use [the parent forecasts](recheck-paired-buzz-acceleration-strokes/README.md) at [806f81cb5](https://github.com/DenisSergeevitch/whales2human/pull/3941/commits/806f81cb5b676af8f67580622aa419f01da50ee3). Each bit marks a minute in which a feeding buzz was annotated as starting on A. The last of five completed minutes ends 60 to under 120 seconds before the forecast. Let S count the marks in minutes 3 and 4 minus those in minutes 1 and 2. The first four must have at least two marks and S must differ from zero. All 12 eligible five-bit patterns occur. A zero may include ongoing or missed feeding.

Predict B's mean detected strokes/minute over the next two minutes. H uses B's own history. C uses both histories including overall counts and the latest mark. Each baseline is fit on the other encounters. Compute mean absolute error within direction, average directions within encounter, then weight encounters equally. Both directions and overnight continuations stay together. [Reconciliation](sp-support.txt)

## How far can the correction go?

These lower bounds on error grant access to the answers. The rows use the **same baseline predictions and weights** throughout. Every correction is added to an already nonnegative prediction and the result is clipped at zero.

| Prediction or best possible adjustment | MAE, strokes/minute |
|---|---:|
| H | 1.480347 |
| C | 1.567264 |
| Original C + S | 1.907985 |
| Best shared nonnegative multiple of S added to C | 1.567199 |
| Free offset for each S added to C | 1.546404 |
| Free offset for each five-bit pattern added to C | 1.493212 |
| Same table structure on H | 1.426577 |
| Choose H or C and one free offset per pattern | 1.424093 |
| Required error or lower | **1.380347** |

For any one pattern and base prediction b, an offset d contributes |y − max(0, b + d)|. The weighted sum is linear between clipping and target crossings at −b and y − b. Evaluate those points and zero. The tails cannot improve on the endpoints. For a multiplier of S, divide the crossings by S and restrict to nonnegative values. Minimize separately within each pattern using its original weights. This permits different sizes and signs. A [second calculation](sp_reference.py) swept the slope changes with rational arithmetic on decimal inputs. Synthetic checks include clipping and negative slopes. All seven compared quantities agree within 0.000000001. [Reference scores](sp-reference.txt)

**Scope matters.** A different C table for every encounter, chosen with its own outcomes, reaches 1.309653. Excluding 241 without refitting lets the flexible H-or-C bound pass on the remainder (1.299365 versus 1.328312 required). With fixed predictions the C-only table still misses on each omission. Separate tables, different features or new baseline fits lie outside the shared-table bound. In particular, varying a learned table across folds need not obey a bound for one table. The flexible shared bound still misses on the 343 nonoverlapping forecasts (1.427684 versus 1.402171 required), on the original 574, and on the 621 with 140 and 117 flags restored from the two affected tags (1.353451 versus 1.301463 required). [All limits and omissions](sp-bounds.txt)

## Can the learned rule predict a new encounter?

Hold out one encounter. Use only the remaining three to estimate offsets, fitting the C model on two and predicting the third in rotation. Minimize clipped error per pattern on those inner predictions. Then fit C on all three, apply the table once to the held-out encounter and repeat. All test patterns appeared in training.

| Encounter | Windows | H | C | Learned offset on C |
|---|---:|---:|---:|---:|
| 241 | 294 | 1.6364 | 1.6884 | 1.7370 |
| 244/245 | 42 | 1.5950 | 1.7184 | 1.6329 |
| 255 | 72 | 1.3177 | 1.4232 | 1.4474 |
| 259 | 129 | 1.3723 | 1.4390 | 1.4933 |
| Equal encounter weight | 537 | **1.4803** | 1.5673 | 1.5777 |

Only 244/245 improves on C. All four lose to H. Removing 241 from training and testing, then refitting, raises error from 1.3742 for C to 1.5687. Changing all outcomes in a held-out group left its forecasts identical. Exchanging the earlier and later two-bit blocks consistently only renames the lookup keys and leaves scores unchanged.

On 398 matched windows I refit both stages within the matched subset at each issue time. Error rises by 0.0609 over C after the pattern and by 0.0913 when the same pattern is used as a future placebo ten minutes earlier. The timing contrast is positive only because the earlier loss is larger. The parent comparison uses its full-sample fits for the later baseline. [Transfer and timing checks](sp-transfer.txt)

On these four encounters the result survives replacing one fixed update with a separate correction for every eligible pattern. This does not bound a response varying with the situation or establish a lack of listening. Only one pair has independent evidence of sustained proximity. These are repeated annotations, with shared prey, uncertain clocks, and no confirmed arrival of a buzz at B.

## Reproduce

Use this fork revision. Follow the [source setup and credits](recheck-paired-buzz-acceleration-strokes/README.md#replay-and-credit). S160W comes from Wensveen et al. and the 3S-2019-OPS teams. S300F Appendix B comes from Kvadsheim et al. and the 3S teams. S148M from Isojunno and the 2005 and 3S teams aligns the plots. Credit @sergey-nechaev and reviewers of [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) for the missing-mark audit and @SeiOkami for the parent code. Only aggregate results and code are added. Keep all data, reconstructed pointers and case exports outside Git.

From the repository root with Python 3.12, NumPy 2.5.5, PyMuPDF 1.26.7 and rdata 1.1.0, point DATA and PRIVATE at the input and writable private directories. Use a new CSV path. For a table-only replay substitute `-` for the repair JSON and skip the first command. That omits the restored sensitivity.

```sh
python -I -B experiments/recheck-paired-buzz-acceleration-strokes/recover.py "$DATA/S300F.pdf" "$DATA/Supplementary_data.Rdata" "$DATA/Manuscript_mtab_etab.Rd" "$PRIVATE/repair.json"
python -I -B experiments/stroke_ceiling.py "$DATA/Supplementary_data.Rdata" "$PRIVATE/repair.json" support "$PRIVATE/primary.csv"
python -I -B experiments/stroke_ceiling.py "$DATA/Supplementary_data.Rdata" "$PRIVATE/repair.json" bounds
python -I -B experiments/stroke_ceiling.py "$DATA/Supplementary_data.Rdata" "$PRIVATE/repair.json" transfer
python -I -B experiments/sp_reference.py --self-test
python -I -B experiments/sp_reference.py "$PRIVATE/primary.csv"
```
