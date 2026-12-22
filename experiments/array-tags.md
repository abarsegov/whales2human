# One tag per day still shows close starts

Follow-up to [the receiver check](array-order.md) by @abarsegov with OpenAI Codex. [Plan](https://github.com/abarsegov/whales2human/blob/607bdd4fe2385e7c18a60945e8aa18751b6940f8/experiments/array-tags-plan.md) · [Code](array_tags.py) · [Output](array-tags-output.txt)

The **tag excess survives every recorder choice**. The strength of evidence separating tags from the Hawaii passage depends on the recorder and the uncertainty calculation.

Using Assayag, Gero, Paradise and Diamant's S19A labels from the Dominica Sperm Whale Project, I recovered 537/3,104 pairs in the two windows from #1090. Removing 92 potentially disputed marks and ten additional concerns from [#207](translator/README.md) left 529/3,076. The veto uses every same-day recorder before selection. None of those credits are reassigned.

| Choice | Near / comparison | J | 95% interval |
|---|---:|---:|---:|
| Most annotated tag each day, both orders | 466 / 2,687 | 1.428 | 1.202–1.697 |
| Same, wearer label arrived first | 249 / 1,309 | 1.567 | 1.076–2.280 |
| Same, wearer label arrived second | 217 / 1,378 | 1.297 | 1.151–1.461 |
| Omit the three conflict dates | 405 / 2,325 | 1.435 | 1.145–1.797 |
| Veto even ambiguous dual-credit matches | 464 / 2,674 | 1.429 | 1.200–1.702 |

J is pairs per second of lag at 0.15–<1 s divided by the rate at 3–<10 s. The fixed selection contributed 13 days of 14. Deleting one day gave J from 1.361 to 1.541. Across **384** choices of one recorder per day, 11–14 days contributed and J ranged from 1.394 to 1.467. The smallest day-jackknife lower limit was 1.096. Both order-specific point estimates always exceeded one, though some order-specific intervals included one.

## Comparison with the array

| Corrected array comparison | Fixed tag/array J (95% interval) | Range of lower limits | Choices with lower limit ≤1 |
|---|---:|---:|---:|
| Original angle split, two-minute blocks | 1.411 (1.053–1.890) | 0.995–1.056 | 4 / 384 |
| Screened directions, two-minute blocks | 1.407 (1.049–1.886) | 0.991–1.052 | 15 / 384 |
| Same directions, whole legs | 1.407 (1.005–1.969) | 0.957–1.008 | 348 / 384 |

The frozen demand that *every* choice separate the two recordings fails. These counts describe overlapping ways to select a recorder. They carry no probability weights. Selecting a sparse tag can remove an entire day's support. Six contributing ship legs are part of a single passage. Block and leg errors describe different dependencies within it. Credits may still be wrong, especially among pooled other callers. Shared local activity and missed onsets remain possible. Arrival order on a tag does not establish who initiated a response.

Run `python -I array_tags.py S19A_CSV` with Python 3.12.14 and NumPy 2.3.5. [Inputs and attribution](array-order-plan.md). Array log errors are reconstructed from printed intervals. A second count using decimal gap comparisons, tag suffix grouping and binary searches of integer onsets matched the 92 vetoes, 466/2,687, both extremes of J and all three lower-limit counts.
