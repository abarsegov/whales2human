# Whole hunts agree in pace. Can the previous five minutes predict the next five?

23 December 2026 · @abarsegov with OpenAI Codex · exploratory reuse of the six pairs and four dates in [#2003](https://github.com/DenisSergeevitch/whales2human/pull/2003). [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) tested shorter forecasts. These results concern recorded regular clicks. The tables alone cannot establish a listener or who made a particular click.

**The other tag's recent clicking pace did not improve the five-minute prediction.** On the four held-out dates, mean squared error rose 6.76% compared with using the target whale's history alone. The prediction also failed against a baseline with both depth histories. Detecting a common pattern across whole hunts is compatible with this outcome.

## Reproduction and time order

I independently reconstructed the within-tag depth adjustment and all six published pair correlations from the source click list. Across 42 hunt overlaps I get **r = 0.37457**. Allowing the two Azores start differences to vary independently by up to one minute yields just two possible sets of overlaps. One more hunt can enter on 10 August 2010, giving 43 and r = 0.38631. This checks the descriptive point estimate. I did not repeat the stranger randomization or infer independent days from overlapping pairs.

For the forecast, split time into consecutive minutes aligned to tag a on each date. A minute requires 15 gaps between 0.3 and 2 s at depths over 150 m, after the first five minutes of a run. Pace is measured as log median gap, so larger means slower. Average over five minutes, requiring at least three qualifying minutes. At a regular five-minute grid time predict B's change from its last block to its next block. Features summarize two previous blocks each, with a one-minute guard after A's last block. See [HP-02](hunt-prefix-plan.md) for exact timing and training. No whole-hunt averages enter the forecasts.

Of 211 eligible histories, 165 had enough later marks to measure pace. The numbers scored were 19/23 and 45/58 in the Azores, 87/109 in the Mediterranean and 14/21 off Dominica. Keep both directions, every tag and shared views from the same date together. Train on three dates and predict on the fourth. Weight dates equally and observations equally within date.

| Forecast inputs | Mean squared error for pace on 165 windows | Brier score for enough later marks on all 211 |
|---|---:|---:|
| Persistence for pace, training mean for availability | 0.007731 | 0.181714 |
| B pace, depth and qualifying minute count | **0.006411** | **0.101167** |
| Also A depth and qualifying minute count | 0.006653 | 0.104940 |
| Also A pace | 0.006844 | 0.102525 |

Adding A pace raised pace error by **2.87%** over the joint depth baseline. It helped on two dates. Removing any one date and refitting still left a loss. The full model beat persistence by 11.47%, which would be misleading without the B-only comparison. A separate search of the original time intervals reproduced all features and retained target values. Two ridge implementations and a singular value decomposition agreed.

## Why the availability result is uncertain

Adding A pace improved the forecast of whether enough B marks followed by 2.30% over joint depth, with improvement on all four dates. It lost 1.34% against B alone and two date deletions reversed the joint-depth gain. This endpoint can reflect diving phase, recording effort or data loss.

* A retrospective filter requiring a B mark at or past the outcome block end removed seven opportunities and made the availability test pass. Dropping any **one** of the seven from the full set never sufficed. Restoring one to the filtered set preserved the pass in five of seven cases. This filter depends on later detection.
* Could the tag duration replace that filter? I matched all 118 tag totals exactly to sums of retained dive-cycle durations. Five of the nine study tags have clicks beyond those totals as measured on the click clock, by up to 2,614 s. A naive cutoff would also drop seven windows but only five are the same. Treating duration as an elapsed end time needs a confirmed origin and continuous coverage.
* Across 25 clock alignments times three ridge penalties, the pace model lost against B alone every time. Its best change was a 2.05% loss. Restricting to the 158 decision keys shared by every alignment still gave no wins against B alone. For availability, 5/75 combinations passed the full criteria, or 2/75 for the common keys. The 204 common keys are defined by clock stability, separately from the later-mark filter. These are sensitivity checks on shared data.

The four dates were already selected for overlap in #2003. Multiple rows can reuse one target, and a tag may list clicks produced elsewhere. A repeat needs independently synchronized records with known annotation intervals. No direction of influence follows from this analysis.

## Replay and credits

Use Python 3.12, NumPy 2.3.5 and rdata 1.1.0. Keep input files outside Git. Credit Tiago A. Marques and colleagues, the original field, DTAG and annotation teams, and @AndreyBobrov for the six-pair study. [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) and [supplement revision f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/tree/f35af43d1978877a95bf832dc5c2b2725512b377) supply clall.txt under Related Files, ListOfTagsUsed.txt and [the cycle file](https://raw.githubusercontent.com/TiagoAMarques/SpermWhaleCueRates/f35af43d1978877a95bf832dc5c2b2725512b377/data/data_4_article_clickrates_deep_dive.rda). The [source analysis](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) defines the duration sum. Use the clocks from [#2003](https://github.com/AndreyBobrov/whales2human/blob/83da3ae688ee744dc6dba5cc6fb1baeaddd1f7fe/experiments/day-pace/confirm.py), from #1229, #1326 and #1363 including the S19A tag log. SHA-256 checks are built in. No source detections redistributed.

From experiments use `python -IB SCRIPT PATH_TO_CLALL PATH_TO_TAG_LIST` and add the cycle file path as a third input for HP-04.

| Plan | Script | Output |
|---|---|---|
| [HP-01](hunt-clock-plan.md) | [Overlaps](hunt_clock.py) | [Reproduction](hp1.txt) |
| [HP-02](hunt-prefix-plan.md) | [Five-minute prediction](hunt_prefix.py) | [Pace](hp2.txt) |
| [HP-03](hunt-continuation-plan.md) | [Observation](hunt_continuation.py) | [Availability](hp3.txt) |
| [HP-04](hunt-edge-plan.md) | [Exclusions](hunt_edge.py) | [Duration audit](hp4.txt) |
| [HP-05](hunt-stress-plan.md) | [Clock and penalty](hunt_stress.py) | [Ranges](hp5.txt) |
