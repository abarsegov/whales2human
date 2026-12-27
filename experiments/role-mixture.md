# Local switching largely disappears in a pooled comparison

RMX-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex

**The recorded role changed 1,278 times. Randomly ordering each block at its own mix of roles gives 1,015.85 changes on average. Mixing all dates instead gives 1,268.04.** A difference in reference counts hides 96.2% of the local excess. The forecast test gave a different answer. Once half a second had elapsed, knowing the first few clicks of an outside series gave little additional information about whether the next recorded series would be credited to the wearer.

[Plan before scoring](https://github.com/abarsegov/whales2human/blob/86179f6e0e8fd18ae93114436b84f8e89f534bc3/experiments/role-mixture-plan.md) · [Implementation note after counting](rmx-note.md) · [Results for the same pooled table](paired-audit.md)

## Where the ten extra switches came from

Use the same 2,888 binary labels and 2,667 edges of [T-3803](https://github.com/DenisSergeevitch/whales2human/pull/3803). This comparison concerns the entries actually listed. Outside credit 0 may include many animals. Credit 1 denotes the tag wearer. Use one tag per date, remove tied or ambiguous onsets, and reset at those breaks, new recordings or intervals above ten seconds. Never count an edge across blocks. We knew the pooled table before this analysis.

For a block of n positions containing a zeros and b ones, the probability of different labels in two distinct positions under a uniform shuffle is 2ab/[n(n−1)]. Summing over the block's n−1 edges gives 2ab/n, including zero for a singleton. Sum this over 221 blocks to get L. Pool all positions to compute the same pair probability, still counting only the original 2,667 edges, to get G. The difference splits exactly.

| Contribution | Switches |
|---|---:|
| Observed minus block expectation, S−L | +262.15 |
| Block expectation minus global expectation, L−G | −252.19 |
| Observed minus global expectation, S−G | +9.96 |

Even with both endpoints fixed and only interiors permuted, the expectation was 1,017.67. Splitting each block from its beginning into pieces of six, independently permuting within pieces and retaining all intervening edges gave 1,004.11. The four groups of linked dates had local excesses of +120.71, +92.99, +28.67 and +16.44. The result varied across dates. One date had only a single mark, one had a small deficit, and 061b supplied +117.85 on its own.

The exact upper tail under independent uniform within-block permutations was 9.04 × 10⁻³⁸. For each possible run count, enumerate the two possible starting roles and count compositions of each role total into its positive run lengths. Convolve the integer histograms and divide the upper tail by the product of binomial counts. [Exhaustive checks](role_mixture.py) covered 2,046 binary words. [Separate calculations](rmx_check.py) agreed with the expectations and the forecast eligibility counts. [All date results](role-mixture.txt).

This tiny tail rules out a specific shuffle. The shuffle disregards the time a caller needs to finish a series, overlap, changes of activity, annotation practices, echoes and possible dependence between consecutive marks. It cannot distinguish a response from several independent animals with their own spacing constraints. The margins use future information and are excluded from prediction.

## Forecast at a fixed time

At 0.5 seconds after each start, require no intervening raw onset on the same tag, including ambiguous entries. Predict whether the next mark in the block will be credited to the wearer. Another outside mark and a block end both score zero. Of 2,275 opportunities, 827 continued with the wearer, 1,248 with an outside label and 200 ended. An end can mean missing coverage. No inference of silence is possible. We assume current role metadata are available at cutoff. Events and assignments come from an offline catalogue.

We held out whole linked groups A, UF, S and J in turn. Known shared units and deployments were kept together, one recording view per date. The unknown wearer on 103a was excluded from the fits. We cannot guarantee disjoint outside animals. Each group and then each represented date within group received equal weight. Both training and evaluation used that rule. All four groups are previously studied.

[The fixed model](rmx_forecast.py) uses the block prefix, two prior credits, local credit composition, switching history, intervals and time since either credit. The first comparison adds the current credit and three interactions. The second fits separately on 1,393 outside opportunities and adds whether clicks two and three have occurred by 0.5 s, and their censored times. There were 446 subsequent wearer marks, 829 outside marks and 118 ends. The current series' final duration, click count and later intervals were unavailable to the model. Weighted ridge predictions were checked with a second least-squares solver.

| Brier loss, lower is better | Training mean | Context | Extended | Gain | Groups improved |
|---|---:|---:|---:|---:|---:|
| Add current credit | 0.230098 | 0.187203 | 0.193884 | −0.006681 | 2/4 |
| Add early clicks after outside start | 0.217136 | 0.153062 | 0.152296 | +0.000766 | 2/4 |

Both fell short of +0.005 with all groups positive. Early clicks helped in UF and J and cost accuracy in A and S. In 45 of 199 circular shifts within date the gain matched or exceeded the observed one. Refitting after omitting the largest outside date gave +0.002142. Conditioning retrospectively on continuation gave +0.001776. The constant control gave zero and the planted third-click target gained +0.281827. These checks test the pipeline. They give no power guarantee on real whales. [Forecasts](rmx-forecast.txt) · [Stress code](rmx_stress.py) · [Stress results](rmx-stress.txt).

### One date could reverse the comparison

We kept the single mark on 114a, which ended its block. It received 1/16 of all evaluation weight. Its own current-credit gain was −0.160773. The [extra sensitivity](rmx-note.md) specified after the one-mark count and before fitting removed 114a and refit, giving +0.006355. The direction of the current-credit comparison is fragile. A post-score decomposition showed that keeping predictions fixed and dropping that date from scoring alone gave +0.004378. The further +0.001977 came from refitting. No outside forecast used that wearer-only date.

### Most of the excess was already visible at the cutoff

[Post-score reconciliation](rmx_edges.py) partitions the original edges using the same fixed cutoff and block probabilities. It fits no models and varies no threshold.

| Original edges | Edges | Observed switches | Expected at block mix | Excess |
|---|---:|---:|---:|---:|
| On 13 fitted dates, next start by 0.5 s | 479 | 367 | 205.22 | +161.78 |
| On those dates, next start later | 2,075 | 865 | 767.96 | +97.04 |
| Entire date with unknown wearer | 113 | 46 | 42.67 | +3.33 |

Among the 13 modeled dates, **62.5% of the local excess occurred by the time the forecast was issued**. The 2,075 later edges plus 200 scored block ends reconcile to the forecast denominator. This partly explains why the order result and the forecast need different interpretations. [Checked totals](rmx-edges.txt).

## Reproduction

Python 3.10, NumPy 2.2.6. Run with assertions enabled. From this revision set CSV to the external [S19A catalogue at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). [The shared reader](gqa_benchmark.py) checks the digest. The forecast prints floats rounded to eight decimal places. Signed zero can vary across linear algebra libraries.

```sh
python3 -E -B experiments/role_mixture.py "$CSV"
python3 -E -B experiments/rmx_forecast.py "$CSV"
python3 -E -B experiments/rmx_stress.py "$CSV"
python3 -E -B experiments/rmx_edges.py "$CSV"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. The block selection follows @weals-theater in #3803. No raw records or audio included.
