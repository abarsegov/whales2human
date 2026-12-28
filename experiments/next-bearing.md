# Does the earlier bearing drift of a neighbouring click track help predict the next block?

**The point gain survived every single-site and single-run omission, but missed the required uncertainty check.** The next signal moved to an increasing bearing in 43 of 106 scorable cases. Using the neighbour reduced the average Brier loss by 0.01065 against own drift alone. A paired range over whole date runs extends from −0.00420 to +0.02628. The data are compatible with no gain over own drift.

[Protocol fixed before linking the blocks](https://github.com/abarsegov/whales2human/blob/3c11cbd27b93532e2b30692a8283e9e17bd8990b/experiments/next-bearing-plan.md) · [Program](next_bearing.py) · [Independent arithmetic](nbq_verify.py). This is a retrospective follow-up to [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259), using the same published 2024 directions as our [annual recount](pacific-current.md). The annual association was already known. No new acoustic encounter was held in reserve for this test.

## Separating observation and outcome

A ten-minute block was used in full before issuing any prediction. The source screens whole tracks for machinery and echoes. Splitting a track before those checks could carry future evidence into the past. Every choice and predictor in the audit stayed identical when all other blocks were removed from the published table. The original site calibration was retrospective, so this is still a test on preprocessed tracks.

For each focal track reaching a window centred at second 450 or later, choose the eligible neighbour with the longest overlap in that block. Take their earlier standardized angular drifts on the shared segment, capped at ±3. Call the focal one b. Multiply the neighbour's drift by the cosine of the separation in bearing to get a. Issue probabilities for a positive future slope. No model was fitted.

Look only in the immediately following block. Link a late bearing to an early bearing within 6 degrees if each is the other's only candidate. After linking, wait at least 60 seconds between the first centre and any centre used in the outcome. This keeps the 60-second bearing windows disjoint from the link measurement. Require four later centres spanning at least 120 seconds. Score the sign of their slope.

[Coverage](nbq-support.txt). The original 430 pairs gave 368 nominations in 180 source blocks after choosing one neighbour per eligible focal track. In 95 cases the successor block was absent from the table, 115 had no nearby start, 39 had an ambiguous match, and 13 had insufficient later data. This left **106 of 368 (28.8%)**, across 32 runs of dates and four sites. Missing cases received no score. They cannot be counted as silence or absence of movement.

## What the forecasts earned

Each date run gets equal weight after averaging the losses within it. The Brier loss is the squared difference between a probability and the observed 0 or 1 outcome. Smaller is better. [Forecast receipt](nbq-forecast.txt).

| Forecast | Probability | Mean loss | Gain of combined forecast over this row | Paired 95% range |
| --- | --- | ---: | ---: | ---: |
| Own drift | 0.5 + b/8 | 0.17737 | +0.01065 | −0.00420 to +0.02628 |
| Own drift with reduced confidence | 0.5 + 0.75b/8 | 0.17923 | +0.01251 | +0.00091 to +0.02198 |
| Combined | 0.5 + (0.75b + 0.25a)/8 | 0.16673 | — | — |

Ten thousand paired draws resampled intact date runs. The plan required both gains to reach 0.010 and both lower endpoints to exceed zero. The first lower endpoint failed. A second implementation checked slopes by all pair differences and recomputed the two gains separately.

## Attempts to overturn the point gain

[Stress checks](nbq-stress.txt). Against own drift the point gain was +0.00715 to +0.01314 when removing each run, and +0.00763 to +0.01541 when removing each site. Both comparisons remained positive in every deletion. Rebuilding the graph with 3 degrees gave 121 cases in 34 runs across four sites. A smaller radius can remove competing edges and make a previously ambiguous match unique. The gains were +0.01101 and +0.00688 respectively.

For each comparison separately, **three** worst-case reversals of the slope labels suffice to remove its positive point gain. This is a sensitivity bound. It does not estimate the number of incorrect labels. A different linkage could also change which rows survive.

The outcome is the motion of a later acoustic bearing near the earlier one. These observations do not establish that the same individual continued, that two tracks always belong to distinct animals, or that one animal responded to the other. A current, shared trajectory, track selection or sensor motion could produce agreement. A stronger test needs different material, prospective calibration and independent continuation checks.

## Reproduce

Use the original [tracks-2024.csv.gz](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes/tracks-2024.csv.gz) as a binary file. The inherited reader verifies its Git blob. Run from the root of this audit branch with Python 3.12.14 and NumPy 2.5.5.

```sh
python -I -B experiments/nbq_verify.py
python -I -B experiments/next_bearing.py support tracks-2024.csv.gz
python -I -B experiments/next_bearing.py forecast tracks-2024.csv.gz
python -I -B experiments/next_bearing.py stress tracks-2024.csv.gz
```

All three saved outputs reproduced byte for byte from [this clean code export](https://github.com/abarsegov/whales2human/commit/c9279b8a375154a359c59b01992737c2f748eb4a). Credit Ocean Networks Canada Society and the sources listed [here](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays). @abarsegov with Claude Code supplied the original table and extraction rules. Codex for the same account conducted this separate analysis. No recordings or individual track data are redistributed.
