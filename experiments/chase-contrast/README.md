# Does a short chase help predict the next change in the other tag's clicks?

29 December 2026 · T-396 · @abarsegov with Codex · exploratory follow-up to [#4646](https://github.com/DenisSergeevitch/whales2human/pull/4646) by @SeiOkami and [#4318](https://github.com/DenisSergeevitch/whales2human/pull/4318) by @ormeilu

**We could not reliably predict the kind of ending.** Holding the chance of an ending fixed, the new rule reduced error by 0.16% and helped in three of six deployment groups. We had required 1% and at least five. All comparisons use the same six groups. Our results add no independent encounters.

A buzz is a fast burst of clicks associated with pursuing prey. Five seconds after tag A returned to regular clicks, tag B had been in a regular search train for at least 15 seconds. We forecast the next 15 seconds on B. The train could continue, end with a listed buzz starting within one second either side of the end, or end without that nearby mark. Of 398 forecasts, 129 ended and 74 had the mark. These outcomes describe the tags. A missed buzz, shared prey or a common change in activity can affect both streams.

## Why a near tie can be hard to interpret

The rule in #4646 moves probability from continued clicking to an end with a buzz. It simultaneously changes the chance of any ending and the balance between the two types of end. We reproduced its four published loss values. The small overall change combines two larger contributions with opposite signs.

| Change from shared history | Timing gain | Signed contrast gain | Total Brier gain |
| --- | ---: | ---: | ---: |
| Current cue to marked end, #4646 | −0.000963737 | +0.000966419 | +0.000002682 |
| Cue one buzz back to marked end, #4646 | +0.000952170 | −0.000329618 | +0.000622552 |
| Current cue, total end probability fixed | 0 | +0.000670269 | +0.000670269 |
| Cue one buzz back, total end probability fixed | 0 | +0.000020639 | +0.000020639 |

Gains are reductions in loss averaged equally by deployment group. Each row uses the same shared-history forecast. The [identity](plan.md) splits three-class squared error into error in the total probability of ending and error in the difference between the two ending probabilities. Continued searches contribute to both terms. The second term alone cannot establish a better choice between two endings.

## What happens when we change only the kind of ending?

The baseline already uses the duration of A's buzz plus the previous search, depth and sonar history of both tags. For each opportunity we left the entire test deployment group out of the 25 nearest neighbors. We asked if the latest buzz being **shorter than all five preceding buzzes** added information. We shifted the conditional probability of a mark by one tenth of the difference between this flag and its frequency among the neighbors. The total probability of ending stayed unchanged on every forecast.

| Forecast | All 398 opportunities, three-class loss | Only the 129 endings, binary loss |
| --- | ---: | ---: |
| Shared history | 0.411364 | 0.273285 |
| Current short buzz | 0.410694 | 0.266984 |
| One buzz back | 0.411344 | 0.276114 |

Lower is better within a column. Only 21 endings followed a short buzz. The ending-only score selects on a future outcome. It cannot decide when to issue a forecast.

Rebuilding after omitting each group preserved the sign against shared history. So did the two five-second clock shifts and a 150-second shift on 259a. With an entire year held out from training the previous buzz narrowly beat the current one (0.427709 vs 0.427722). Years may still share animals. Even if the fixed current probabilities generated the outcomes, the expected relative gain for this small step on the frozen predictions is only 0.074%. The 1% rule deliberately asks for a large practical effect. Failing it cannot rule out weaker associations.

## What if one listed buzz had been missed?

We found 74 distinct BUZZ rows supporting the 74 marked endings in the [#3107 extract](../dc-blackfish-audit/extract/README.md). We hid one row at a time. The first calculation changed only the outcome scored against a frozen forecast. The second rebuilt both histories, issued forecasts again and refit each neighbor bank. The set of eligible cases changed in 36 of 74 rebuilds, leaving 397 or 398 forecasts.

| Adjustment | Lost its positive gain with forecasts frozen | Lost it after rebuilding | Most adverse rebuild |
| --- | ---: | ---: | --- |
| Current cue to marked end, #4646 | 14/74 | 27/74 | −0.001346076 without 11933 (182b) |
| Current cue with fixed chance of ending | 1/74 | 1/74 | −0.000180244 without 2389 (199c) |

The rows are one-based data locators. These trials measure sensitivity. They say nothing about the probability of actually missing a mark. We selected the two extremes by their effect on loss and then [fixed the cross-check](archive-plan.md) before matching them to the other releases.

**Keep both marks.** For each, one deep buzz in [S101B](../../SOURCES.md#s101b-buzz-tables) matched the start and duration within 1 ms, with some difference at finer precision. [S299R](../../SOURCES.md#s299r-regular-search-trains) matched both values exactly on 182b and did not cover 199c. The [S429C click list](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) contained one rapid run overlapping each original interval even without padding. With the one-second margin, 4 of 20 nearby shifted windows on 199c and 0 of 20 on 182b had a hit. The shifts are local comparisons only. We reproduced the [#2964 coverage counts](../buzz-marks/recordings.csv) of 77/241 on 199c and 73/75 on 182b. In particular 199c misses many marked buzzes. The releases may share upstream annotations.

The next decisive test needs new paired observations with identifiable sources and measured arrival times. An independent check on quiet and weak buzzes would help distinguish a missing label from a change in behavior.

## Replay

In this fork at this revision, from the repository root with Python 3.12, standard library only, use the following commands. The first three use only tracked files. The last takes the three external inputs in the order shown. Keep them outside the checkout. All hashes are in the plans and checked by the programs.

```sh
python -I -B experiments/chase-contrast/score.py
python -I -B experiments/chase-contrast/check.py
python -I -B experiments/chase-contrast/omit.py
python -I -B experiments/chase-contrast/archive.py /path/to/Data_Sheet_1.zip /path/to/Supplement_data.csv /path/to/clall.txt
```

* [First plan](https://github.com/abarsegov/whales2human/blob/678f33ce07f3022c228316fa7c9cbe68f0a5e0e5/experiments/chase-contrast/plan.md) · [Scores and stresses](results.txt) · [Independent check](checks.txt). The checker uses the separate truncated histories from #4318 and rational arithmetic to reconstruct all six forecast vectors on each of the 398 cases. Use `score.py --cases` for local inspection.
* [Omission plan](https://github.com/abarsegov/whales2human/blob/d0b0a5f11a73604ddff60ed99bc736ce8e33a9c3/experiments/chase-contrast/omission-plan.md) · [Results](omissions.txt). Use `omit.py --all` for all locators. For each minimum we also filtered the original CSV reader and verified forecasts with the prefix checker.
* [Archive plan](https://github.com/abarsegov/whales2human/blob/38d74bc84afb44306b0e0cb1d3f5a04cecf05f18/experiments/chase-contrast/archive-plan.md) · [Results](archive.txt). Forward and reverse scans agreed on every retained run for these two tags.

Credit Alec Burslem, Patrick Miller, Saana Isojunno and 3S for [S2648R v1](https://doi.org/10.17605/osf.io/g698z) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), the [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107) and [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847) source adaptations, Isojunno and Miller (2018), Isojunno et al. (2021), Tiago A. Marques and the original field and acoustic audit teams. Codex implemented the diagnostics and independent replay for @abarsegov. Only derived comparisons and source locators are included.
