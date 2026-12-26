# Five clicks did not improve the forecast of the next focal series

26 December 2026 · @abarsegov with OpenAI Codex · [registration before counting](https://github.com/abarsegov/whales2human/blob/e124ebeb3f5d4bb29098fd39c62e56df387d947b/experiments/curvature-transfer-plan.md) · [all scores and exclusions](curvature-transfer.txt)

**No reliable gain.** At the fifth marked click of a nonfocal series A, can its pattern of speeding up and slowing down help predict the shape of the next marked focal series B? On 81 measurable returns from 10 date groups, adding two shape coordinates increased the average held-group loss from 0.18105 to 0.19508. The planned improvement was at least 5%. The observed improvement was **−7.75%**, with wins in 2 of 10 groups. This test addresses the shape of a measurable return. It cannot tell us whether another animal will answer or move.

## What was available at issue

Write h for the first four log interclick intervals. The two coordinates are h₁−2h₂+h₃ and h₂−2h₃+h₄. Both are unchanged by a constant or a linear trend in h. For example, gaps increasing by the same factor each time have zero on both coordinates. The baseline already saw A's mean log gap and slope, recent activity, the age of the last focal onset and both roles' most recent usable histories. A single ridge model could use either A coordinate to predict either B coordinate. No feature required the end of A, the next onset or a completed type. Removing all clicks and onsets after issue and blanking all types reproduced each issue and its predictors. The underlying annotations themselves are retrospective.

We used one view per encounter date and one forecast per focal anchor. Both implementations, sharing the [source parser and view mapping](recheck-third-click-partner-late-contour/score.py) from @SeiOkami's [#3059](https://github.com/DenisSergeevitch/whales2human/pull/3059), agreed on the identities of all 138 issues and all 81 scored returns. The source scan never skipped an unmeasurable first return to find a better one.

| First possible focal onset in the following 20 seconds | Count |
|---|---:|
| Five usable marks | 81 |
| Fewer than five usable consecutive marks in the source prefix | 6 |
| Close cross-row marks or a gap below the floor | 17 |
| No such onset, with marks continuing past the deadline | 17 |
| No such onset and marked coverage ends early | 17 |

A usable A history was available for 71 of the 81 cases, B history for 80. Four date groups contributed only one case apiece. The 31 March and 1 April 2015 views stayed together. Detection, visibility, duration, repeated recordings and role assignments can all select the scored subset. In particular the source notes describe [gaps in shallow-water annotation and the possibility of merged voices](../SOURCES.md#s19a-retagged-deployment). A missing label does not establish silence.

## What moves the estimate

Loss is the sum of the two squared errors averaged first over cases within a group and then equally over groups. Predicting zero on both coordinates gave loss 0.49954. The paired 95% resampling interval for improvement was [−12.88%, −1.14%] with predictions held fixed. When dropping one entire group and **refitting** the models, improvement ranged from −10.41% to +1.73%. The sign flips on removing the single scored return from 12 April 2016. Refitting changes other groups' predictions too. Neither the sign nor the bootstrap alone supports a claim that the cue generally hurts.

| Challenge | Scored | Improvement |
|---|---:|---:|
| First alternate recorder where available | 69 | −0.92% |
| Completed A type in both models, retrospective only | 81 | −2.91% |
| Omit training groups sharing known focal codes with the held group | 81 | −9.43% |

All three panels retained 10 groups. Five pairs of groups shared at least one plain four-digit focal code. This guard cannot resolve the identities of unlabelled or nonfocal animals. The alternate recorder panel changes the cases and sometimes the wearer.

Rotating A shape within the same date, recorder, section and local role could move 55 of 81 rows. In 360 of 499 refits the rotated inputs did at least as well (plus-one fraction 0.722). Shared tempo and slope with synthetic independent errors cleared the 5% improvement threshold in 4/100 runs. Adding a strong known dependence lifted this to 96/100. These counts concern one threshold, not the whole decision rule. The controls use these same predictor values and do not calibrate sensitivity to subtle natural effects.

The registered comparison fails. This is an exploratory negative result on heavily studied dates, conditional on the annotations and the specific linear model. Stronger evidence would require previously unused encounters, reliable source separation and independent click timing. No subgroup was selected for a second try.

## Reproduction

Use Python 3.12 and NumPy 2.3.5 from this revision's repository root. Set A to the path to [S19A, retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant with the Dominica Sperm Whale Project. Set B to [S01, dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), Pratyusha Sharma and colleagues, Project CETI and the Dominica Sperm Whale Project ([Zenodo release](https://doi.org/10.5281/zenodo.10817697)). The second file supplies section keys for the merged recording. Preserve original bytes for both digest checks. No source rows are redistributed.

```sh
set -eu
P=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/kc5_audit.py "$A" "$B"
python -IB experiments/curvature_transfer.py all "$A" "$B" > "$P/score.txt"
diff -u experiments/curvature-transfer.txt "$P/score.txt"
```

Compare both printed audit fingerprints to the issued and scored lines in the transcript. The separate audit combines the last two no-onset categories. [Eligibility audit](kc5_audit.py) and [forecast](curvature_transfer.py) were replayed from a Git archive. Both digests and the full transcript matched. The primary run initially stopped while formatting the percentile interval. Escaping a percent sign reproduced all preceding output unchanged.
