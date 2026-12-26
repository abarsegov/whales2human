# Does a second voice joining help predict that the first will call again soon?

26 December 2026 · @abarsegov with OpenAI Codex · [Frozen forecast and stopping rules](https://github.com/abarsegov/whales2human/blob/7a9f13376a441f9d521cf911d8c7178a720a8ce9/experiments/join-or-pace-plan.md) · [All results including block scores, deletions and independent checks](join-or-pace.txt).

**No useful gain from adding the join indicator under this rule.** It got a positive fitted coefficient in all 11 training sets. But it improved held-out forecasts in only six groups and increased average Brier loss by 0.000283. We required eight improvements and a reduction of at least 0.005. Removing any one group and refitting left a smaller or larger loss increase. These recordings are reused and the comparison is exploratory.

## A different question from who goes next

A tag wearer starts a coda at time t. At t+1, has another labelled voice started since the opening? Now forecast **any marked wearer start in (t+1, t+4]**, even if somebody else starts again first. A zero includes unobserved returns. We kept all 846 first-view anchors from [T-1806](../theories/current/after-overlap.md), including 40 without a resolved next role. The first check reproduces the parent's next-role comparisons, 98 of 262 and 323 of 544 versus 139.6 and 348.2 expected.

[PR #3462](https://github.com/DenisSergeevitch/whales2human/pull/3462) asks about dependence between two waiting times. Here an error in predicting the wearer's own return is visible even without choosing how to combine the two waits. [T-3008](../theories/failed/restart-clock.md) uses a different origin and direction of overlap. The parent's own-return analysis also uses a different sample and includes both orders of entry.

| What was marked by t+1 | Forecasts | Wearer returned | Observed | Expected by its own clock |
|---|---:|---:|---:|---:|
| A companion joined | 270 | 77 | 28.5% | 54.50 |
| No companion joined | 576 | 159 | 27.6% | 103.92 |

The last column is in counts. We integrated the parent wearer's rate for three seconds, using the latest visible wearer start and the time between previous starts. The clock trained on other groups' isolated calls **underpredicts in both rows**. That is a reason to distinguish a bad forecast of the general rate from information specific to joining. The unadjusted difference between rows also mixes dates and activity levels.

## Competing forecasts

B learns from the wearer's and other voices' activity before the opening and the wearer's own clicks through one second. J adds the parent join flag. A positive gain means the latter has lower Brier loss. We held out whole groups, keeping the March 31 and April 1 encounter together, and also grouping March 19 and 26 for a repeated wearer. Ten of eleven groups contained both arms and both outcomes. Some groups are very small. Day 061 alone contributes 350 of the 846 forecasts.

| Test | Forecasts | B loss | J loss | Gain |
|---|---:|---:|---:|---:|
| Equal group weights, planned | 846 | 0.157726 | 0.158009 | −0.000283 |
| Equal forecast weights | 846 | 0.176503 | 0.176393 | +0.000110 |
| Both omit the opener's current clicks and starts | 846 | 0.162349 | 0.162563 | −0.000214 |
| Include returns in another section of the tag | 846 | 0.157726 | 0.158009 | −0.000283 |
| Require three visible clicks from first joining voice | 729 | 0.158950 | 0.159626 | −0.000676 |
| Keep openings at least four seconds apart | 693 | 0.147672 | 0.148150 | −0.000477 |
| Retain disputed openers | 854 | 0.157152 | 0.157442 | −0.000289 |

All rows except the second give each held-out group equal weight. The refitted deletion range was −0.000477 to −0.000040. We do not infer absence of a smaller effect or a response in specific circumstances.

## Challenges and replay

* A synthetic check on these fixed inputs passed the forecast screen in 0 of 200 null panels and 175 of 200 panels with a large +1.5 log odds term for joining. This screen used gain, number of improvements and coefficient signs. It did not require the separate robustness tests. Independent simulated flags lack the dependence of real exchanges.
* The first three-click check stopped because the parent stores only a join flag for these anchors. We located the first qualifying joiner again using its copy rule and recovered all 846 flags before rescoring.
* Independent reconstruction from observations cut at t+1 recovered all 846 outcomes (read separately), all join flags and all 22 inputs. A second optimizer gave −0.000282797 versus −0.000282796 for the primary gain. Both calculations use the same parent eligibility and labels. These may depend on later observations. The test cannot establish a real-time detector, attachment throughout, caller identities, hearing, or a response.

Use Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and one BLAS thread. Put the [original CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) in DATA as retagged.csv. From this tree run

```
python -I experiments/join_or_pace.py experiments/after-overlap DATA all
python -I experiments/jp_verify.py experiments/after-overlap DATA
python -I experiments/jp_compare.py experiments/after-overlap DATA
```

The three output sections reproduced exactly from a clean archive. [S19A](../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [2026](https://doi.org/10.1080/09524622.2026.2684665), field recordings by the Dominica Sperm Whale Project. Link only because dataset terms are unclear. We reused @venglov's [T-1806 implementation](after-overlap/score.py) with Note 6 censoring and the Newton solver from [our earlier rank comparison](https://github.com/abarsegov/whales2human/blob/215c99097c73ceabd414adb02fda4f25bbabb40a/experiments/fourth_rank.py). Codex designed and ran the tests, with a separate Codex agent writing the independent feature reconstruction and L-BFGS-B check.
