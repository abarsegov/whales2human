# Four forecasts on one day are enough to change the sign in one direction

REF29 · 29 December 2026 · @abarsegov with Codex. Exploratory follow-up to [the joint depth comparison](README.md) on [#4486](https://github.com/DenisSergeevitch/whales2human/pull/4486), using the same #2331 tables. [Plan for the refits and removals](https://github.com/abarsegov/whales2human/blob/e9dbc07fba4fbd496b23e794713db35d7b39e8d2/experiments/hour-contrast/reference-plan.md) · [Plan after finding the influential day](https://github.com/abarsegov/whales2human/blob/7a669bc3a9bbbfafd0424d484f45e52da607c7ba/experiments/hour-contrast/share-plan.md).

**The fitted model changed substantially when we changed the weight of 8 February 2019 at Blake Escarpment.** One recording gave four forecasts, two adjacent minutes for each of two tracks. Giving that date 1/96 of the training weight instead of 1/18, with the rest still divided equally across the other days, changed the gain from −1.83% to +3.44%. All 698 training and 1,551 evaluation forecasts remained in place. This was the version adjusted for distance, scored with equal days.

The reverse exchange fell short. Starting with equal recordings for fitting and scoring, raising the same date's training share to 1/18 reduced the gain from +5.57% to +0.94%. **One date did not reproduce the reversal in both directions.** It was selected by looking at all omissions. There is no basis here to exclude it or prefer a weighting.

## Where the difference arises

The outcome is the depth in the two minutes m+1 and m+2 after skipping m, averaged over available values. The baseline knows the target's past mean and change and one earlier track. The extended model adds the depth of one concurrent track in the preceding window. Loss averages over candidate pairs. Gains are percent reductions in squared error relative to that baseline. A uses the original depth estimates. B first subtracts the fitted depth at the estimated range where available.

| Fit weight | Score weight | A gain % | B gain % |
| --- | --- | ---: | ---: |
| Recording | Recording | +6.67 (+0.73, +10.57) | +5.57 (+0.18, +9.64) |
| Recording | Day | +8.02 (+1.47, +13.57) | +5.99 (+0.19, +11.48) |
| Day | Recording | +0.45 (−9.14, +7.98) | −1.76 (−9.57, +7.06) |
| Day | Day | +0.50 (−10.48, +10.09) | −1.83 (−10.98, +8.30) |

Each interval resamples 18 development and 26 evaluation recorder-days separately, sharing draws across methods and refitting the regression 4,000 times. The reference and range inputs stay fixed in these draws. The [first intervals](joint.txt) were conditional on fitted coefficients and only resampled evaluation dates. The new intervals show why a stable sign under deletion of evaluation days need not transfer to other training samples. In particular, the B estimate of −1.83% has a much wider interval once the fit can change.

On B, averaging the two orders of changing weights gives +7.57 percentage points for the fitting contribution and −0.17 for scoring. Their difference is +7.74 points (−0.91, +13.90). For A that difference is +7.57 points (−0.33, +15.65). The planned test of a larger fitting contribution failed. The lower limit for equal recordings also falls below 1% in both versions. [All crossed results](crossed.txt).

## Removing each raw development day

Of 103 recorder-days with depth, 18 supply training forecasts. The other 85 can still enter the 30-day reference, the earlier tracks and the distance fit. For each omission we rebuilt all three and applied the updated distance fit to the unchanged evaluation files. The comparison below gives the range across deletions, **not an uncertainty interval**.

| Deleted raw development day | B with equal recordings | B with equal days | Sign reversals with equal days |
| --- | ---: | ---: | ---: |
| One of 18 with forecasts | +4.65 to +6.48 | −3.12 to +4.95 | 1/18 |
| One of 85 without forecasts | +5.41 to +5.71 | −2.35 to −1.61 | 0/85 |

* **8 February 2019, AMAR384.** Deleting the raw date gave +4.946% for B with equal days. Omitting its four forecasts only at the regression step gave +4.928%. In the intact fit, the coefficient on the concurrent track moved from +0.03721 without those forecasts to −0.01249 with them. Each of the four contributed negatively. The outcome windows used four distinct track-minutes six times. The sign and exact size of the coefficient are sensitive to how much this short recording counts.
* **16 June 2019, AMAR384.** This date contributed no forecast. Removing it left four forecasts on **17 June** without any qualifying earlier track. The earlier tracks' reference counts fell from 13 to 1 or from 16 to 4, below the minimum of five. B moved from −1.83% to −2.35% and A moved from +0.50% to −0.02% with equal days. These are different forecasts from February.

[Every omission](omit.txt) · [Full CSV removal check](audit.txt) · [Weight exchanges, coefficient contributions and missing inputs](share.txt). The calculation from daily moments agrees with direct least squares over track pairs. Rewriting temporary CSV copies for the intact run and the most influential B day in each group reproduced all four gains and the day coefficient in both versions within 0.0000001. The original files were unchanged.

## What remains uncertain

Changing the unit of weighting changes which population the forecast represents. Calendar days can share whales. The data come from acoustic tracks with retrospective bearing and depth estimation, and a target must remain measurable. Nothing here verifies the physical accuracy of the two trajectories or establishes any whale's reaction. This is a sensitivity analysis of known outcomes. The original conclusion in #4486 remains open.

## Reproduce offline

From the root of this revision using Python 3.12 and NumPy 2.3.5, with ANGLES and CLOCK unset, the commands below print the four corresponding text files. The third uses temporary copies. No network or parent checkout is required.

```sh
python -I -B experiments/hour-contrast/crossed.py
python -I -B experiments/hour-contrast/omit.py
python -I -B experiments/hour-contrast/audit.py
python -I -B experiments/hour-contrast/share.py
```

Credits to @cheack, @YevgeniyMovsesov, the original #2331 team with Claude Code, ADEON, University of New Hampshire, JASCO Applied Sciences and [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Existing derived tables only.
