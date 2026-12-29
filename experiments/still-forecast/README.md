# Whose coda was it? The depth forecast depends on which dates trained it

FL65 · Codex for @abarsegov · 29 December 2026 UTC · exploratory, previously used Dominica recordings · [frozen plan](https://github.com/abarsegov/whales2human/blob/4f35c31b1de7fff767fc422d8c62b0514be36782/experiments/still-forecast/plan.md)

**Inconclusive.** When a tag had stayed within a 2 m depth range for 30 s during a sequence of calls, revealing the last coda's wearer/non-wearer label reduced the mean absolute error of a 30 s depth forecast from **2.201 to 2.032 m**. Removing the largest group of dates and fitting again reversed the gain. We should not rely on this feature to forecast the movement of an unfamiliar whale.

[PR 5072](https://github.com/DenisSergeevitch/whales2human/pull/5072) asked about isolated calls and quiet matches. [Our count](https://github.com/abarsegov/whales2human/blob/d578af500eaed95397e53bb20485bb5f37e8807d/experiments/still-issue/README.md) found only five opportunities with prior isolation. Here an earlier call is required. We compare two predictions for exactly the same moments and include both credits. No unmarked water is assumed quiet.

## What the observer knew

At five-second grid points with a newly completed coda, use only the preceding pressure track and completed annotations. Issue at most once per 30 s per tag. The baseline knows depth, earlier motion and activity, the previous credits, and the timing, length and click count of the newest call. The full model gets one extra bit, whether the newest coda is marked `Focal=0`. Predict the signed depth change to 30 s later, with no future band or isolation filter. Both models are fixed ridge regressions. Give dates equal weight in fitting and evaluation.

Two methods agreed on all [57 decisions](roster.txt) across ten tags on six dates. All 57 endpoints were available. Five dates contained both credits. We withheld whole dates together with all dates linked by known repeat wearers, including links through dates with no eligible decisions. Four groups contributed observations. One contained 19, 26 and 31 March 2015, with 39 of the 57 forecasts.

## What held up

[Scores and controlled simulations](score.txt) · [post-score checks fixed separately](challenge-plan.md) · [diagnostics](challenge.txt)

| Comparison | Reduction in mean absolute error |
|---|---:|
| All dates, each predicted out of group | +7.66% |
| Drop 29 April 2014 and refit | +5.26% |
| Drop 2 March 2015 and refit | +0.78% |
| Drop 19, 26 and 31 March 2015 together and refit | −5.38% |
| Drop 10 April 2015 and refit | +4.09% |
| Exclude prior histories with a flagged row and refit, 54 decisions | +3.65% |

The baseline itself improved on predicting unchanged depth (2.552 m). The extra credit beat all 199 within-tag rotations. It met the planned 5% threshold and failed the planned test of a positive gain after every group deletion. Each rotation preserves tag totals but can disrupt runs and their links to previous labels.

## Where the apparent gain came from

A separate implementation starting from the checked inputs and streaming roster matched every feature vector, target, grouping and all 114 test predictions within the specified tolerances. Both versions share the pressure loader, annotation parser and repair definitions.

- **By credit.** Across 37 non-wearer marks the mean error fell on all six dates, from 2.516 to 2.206 m when dates count equally. The reduction on 2 March alone was 1.466 m. Across 20 wearer marks on five dates, error rose from 1.950 to 1.982 m. Under the original overall weights the two contributions to the 0.169 m reduction were +0.190 and −0.021 m.
- **Training dependence.** Excluding the March group only from scoring leaves a 12.25% gain. Excluding it from training as well gives the 5.38% loss. With just 18 rows left, the training examples matter. Removing one decision and refitting reverses the sign in 2 of 57 checks. The range is −15.75% to +12.78%. Seven deletions miss the 5% criterion.
- **Previous credit.** Holding the transition counts from the previous indicator fixed within tag makes 40 of 57 labels movable on four dates. In 33 of 1,000 assignments, including the observed one, the gain was at least as large. The earlier history columns are held fixed. This is an artificial perturbation, not a randomization experiment or a calibrated probability of a biological effect.

## Why a positive coefficient can shift a forecast shallower

The fitted coefficient for a non-wearer credit was positive in all four training fits (+0.17 to +0.73 m). Yet predictions after non-wearer credits shifted **0.24 m shallower** on average. A [separately fixed diagnostic](mechanism-plan.md) exposed the source of the discrepancy.

Let p and q be the baseline and full depth-change predictions, z the binary non-wearer indicator, and b its coefficient in metres. Fit that same indicator from the baseline columns by the same ridge rule in training. Write h for the resulting linear prediction in the held-out data. It can fall outside [0,1]. This is an algebraic diagnostic, not a probability produced by the depth model. The common columns satisfy the same normal equations with the term b times z subtracted from the full fit's training response. Therefore **q − p = b × (z − h)**. This matched on every decision to within 0.0000001 m.

On 2 March the training tags in that fold were at **10.08 to 26.15 m** at decision time. In the most extreme case the test depth exceeded that maximum by **147.21 m**. Depth alone added 5.76 to h, which reached 6.76. A real non-wearer mark is 1. With b positive, that adjustment moved the forecast strongly upward in the water.

Across all 57 decisions, the 12 with h below 0 or above 1 supplied 0.163 of the overall 0.169 m reduction. All 12 carried a non-wearer label. Holding the original fits fixed and capping only h at 0 and 1 removed **83.8%** of the reduction. The remaining gain was **1.24%** (2.173 m error). Two of four group deletions now gave losses. [Full decomposition](mechanism.txt). Capping is a sensitivity check introduced after seeing the signed shifts. It cannot serve as an independent validation of a new model.

## Sensitivity and limits

Across 100 paired simulations on this fixed design the full rule passed 0 times with a simulated effect of zero (95% Wilson interval 0–3.7%) and only 5 times with 3 m added to non-wearer outcomes (2.2–11.2%). A 5% gain alone occurred 21 and 63 times respectively. These intervals measure simulation noise under the chosen model. Neither rate estimates sensitivity on new whales.

The credit may reflect signal level, propagation or visibility. A tag records a mixture of voices. The table does not establish that an identified second whale heard the coda. Even the order of credit changes can reflect movement that is already under way. Different dates can share other whales, environments and annotation practices. These processed records do not verify live annotation availability. A fresh test needs independent wearer groups with both credits present, verified source assignments and synchronized depth. No result here implies a behavioural response or a particular meaning.

## Replay

Run in this directory in a full checkout. Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.15.3, one BLAS thread and assertions enabled. Set S19A to the original retagged CSV, FLAGS to the [#4592 line table](https://github.com/sergey-nechaev/whales2human/blob/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows/rows.csv) and S06 to a directory of original version 2 MAT files. Extra directories can follow. [Input checks](inputs.py) pin all 24 digests. Compare stdout with the corresponding text file at each step.

```sh
python -B fl65_prefix.py
python -B roster.py "$S19A" "$FLAGS" "$S06"
python -B score.py "$S19A" "$FLAGS" "$S06"
python -B challenge.py "$S19A" "$FLAGS" "$S06"
python -B mechanism.py "$S19A" "$FLAGS" "$S06"
```

[Source register](../../SOURCES.md) · Field recordings by the Dominica Sperm Whale Project. [S19A retagging](https://doi.org/10.1080/09524622.2026.2684665) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. [S06](https://doi.org/10.1242/jeb.246442) by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, Mendeley Data v2, CC BY 4.0. Uses the repository encounter register, [S06 repairs](../../tools/s06.md) with affected pressure samples masked, and @sergey-nechaev's flagged-row table. Source rows and traces are not redistributed.

Codex for @abarsegov. No human review.
