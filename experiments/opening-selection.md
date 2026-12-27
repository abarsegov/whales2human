# How local is the first-gap agreement?

27 December 2026 · @abarsegov with OpenAI Codex · diagnostic of [#3770](https://github.com/DenisSergeevitch/whales2human/pull/3770) part A on reused recordings. The [exploratory result](https://github.com/crimeacs/whales2human/blob/df4ff08ebc761dfbc33064fe022e65154a8a7674/experiments/click-by-click/after.txt) was public before these checks.

**The slope reproduces. Its separation from local timing depends on the comparison window.** On 82 overlapping pairs, a longer first interval in A tended to go with a longer first interval in B. Reapplying the overlap and echo filters changed the median slope little in the main shuffle. With 15 s blocks even shuffled calls often matched the observed slope, but they reused much of the original material. These recordings do not separate local pace from a link specific to a particular pair.

## The selection check

[OS-01 plan](https://github.com/abarsegov/whales2human/blob/ec1cdc87f959345f4add6b4c7d2cac81a1f4e66f/experiments/opening-selection-plan.md) · [full results](opening-selection.txt)

The 27 May and 33 Remote sheets in the parent analysis yield 1,323 typed codas in 57 sheets and 1,121 eligible for relative timing. Compare log first intervals to the mean of the other codas on the same recording unit, side, type and count, requiring five including the target. Clip deviations to ±0.30. Fit B's deviation on A's with an intercept. The 82 pairs come from 14 recording units, 69 are 1+1+3 and only 12 have explicit side labels on both calls. A recording unit is the parent's tag or grouped recording name. Units can share days or whales. The 11-unit panel of later gaps is a different selection.

In each sheet, hold onsets and the typed inventory fixed. Permute entire gap vectors without replacement among calls of the same side, type, count and local block. Every reused coda receives just one assignment per draw. Unknown sides stay unknown. Start the grid at the first typed onset. On each of 1,999 draws per rule, measure the slope on the original pairs, then select pairs again. B has to start during A. Reapply the count, type, side and 3 ms separation checks, latest compatible A, 2 ms echo exclusion without fallback and 60 s alternate requirement. The early subset also has to start before A's second click in that draw.

Observed slope **0.658848**. Ranges below are the central 95% of reassignment slopes. The change column gives the median within-draw change when pairs are reselected.

| Block | Fixed median | Reselected median | Reselected range | Change | Draws ≥ observed |
|---|---:|---:|---:|---:|---:|
| 60 s | .327 | .324 | .088 to .550 | −.006 | 1 |
| 60 s shifted 30 s | .475 | .414 | .216 to .619 | −.063 | 18 |
| 15 s | .675 | .691 | .542 to .833 | +.016 | 1,318 |

The main shuffle retained a median 74 original pairs and selected 79 in total. Its within-draw changes ranged from −.139 to +.132 at the same percentiles. The small median can hide substantial changes on individual draws. All scores were defined. The empirical ranks with a plus-one correction were .0010, .0095 and .6595. These describe the shuffles only.

**The planned robustness criterion failed.** We required a margin of .05 above each upper endpoint and on every main-rule single-unit deletion. The margins were +.109, +.040 and −.174. Even with 60 s blocks, omitting sw140b left .449 against an upper endpoint of .426. Both endpoints were movable in 82, 81 and 81 of the original pairs respectively.

For the 30 early starts on ten units, the observed slope was **.525037**. All three intervals included it (−.186 to .636, −.223 to .570 and .363 to .921). Only three of these pairs have explicit labels for both sides. Starting early does not determine when B's own second click was set.

## Can the short shuffle break the original associations?

[OS-02 plan](https://github.com/abarsegov/whales2human/blob/b2e7e1f5afe97db4c683ce54c224354b19107e8c/experiments/opening-donors-plan.md) · [donor counts](opening-donors.txt) · [OS-03 plan](https://github.com/abarsegov/whales2human/blob/142b9331c70f8af74e17a52b2ea7012308fa463e/experiments/opening-capacity-plan.md) · [capacity and omissions](opening-capacity.txt). Each follow-up was specified after seeing the preceding output. Neither changes the OS-01 decision.

At 15 s, six fixed pairs always receive their two original vectors in one order or the other. Of 82 fixed pairs, an expected 20.26 receive **some** original pair and 57.98 use at least one of their own endpoints. These categories overlap. Only 7.74 on average draw both vectors from outside the entire 82-pair panel. After reselection, the corresponding draw means are 19.07, 55.43 and 8.55 among 78.46 pairs. No new 3 ms duplicates were detected in the typed inventory.

An outside donor is any coda absent from all 82 pairs. Holding onsets fixed, 41 pairs on 12 units have two distinct outside donors available under every rule when examined one pair at a time. Their observed slope is .586910. Give each pair weight one, split uniformly among its permissible ordered donor pairs. The slope of the resulting pooled weighted observations describes marginal choices. It need not be achievable in a single permutation.

| Block | Individually replaceable out of 82 | Outside slope on common 41 | Simultaneous maximum on common 41 | Subsets at maximum |
|---|---:|---:|---:|---:|
| 60 s | 79 | .418 | 38 | 30 |
| 60 s shifted 30 s | 73 | .431 | 39 | 6 |
| 15 s | 41 | .638 | 34 | 96 |

**At most 34 of 82 fixed pairs can receive two outside vectors at once at 15 s.** Only the common 41 qualify individually at this scale. In each block the number of distinct target endpoints must fit within the number of available donors. A shared endpoint needs one assignment. This condition suffices because any unused slots can take the remaining vectors. Enumerating pair subsets within connected blocks and independently enumerating endpoint choices gave identical maxima and counts. The 15 s blocks nest in both wider partitions. A witness for 34 therefore fits all three. The two wider maxima in the table apply only to the common 41.

The 15 s marginal difference of +.051 (outside minus observed) reversed on omitting CETI23-225. It was −.107 on 11 May pairs from two units and +.211 on 30 Remote pairs from ten. The wider comparisons also changed sign without sw140b. No single maximizing subset was selected for a favorable result.

Local timing may itself reflect interaction. The short shuffle can preserve it and can recycle the very pairs we want to break. The wider shuffle can destroy shared changes in pace. Neither establishes who heard whom or whether one animal changed its next move. A sharper test needs independently attributed callers and enough nearby unused material to sustain simultaneous replacements.

## Reproduction

Use [S04](../SOURCES.md#s04-may-recordings), [S62R](../SOURCES.md#s62r-remote-codas) and [S19A](../SOURCES.md#s19a-retagged-deployment) under their source terms. Credit to the Dominica Sperm Whale Project, Project CETI, Gero, Assayag, Paradise, Diamant, Sharma and colleagues. S19A supplies type templates here. No raw recordings or annotations are included. The pinned reader checks the input digests and excludes the same three duplicate views as the parent.

From the fork checkout with Python 3.10.10, NumPy 2.2.6 and xlrd 2.0.2 installed, set D to a directory containing the CSV under S19A and the extracted XLS files directly under S04 and Remote. Use a fresh path for the detached reader checkout. Keep assertions enabled.

```sh
git fetch https://github.com/crimeacs/whales2human.git df4ff08ebc761dfbc33064fe022e65154a8a7674
git -c core.autocrlf=false worktree add --detach ../os-reader df4ff08ebc761dfbc33064fe022e65154a8a7674
set -- ../os-reader "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S04" "$D/Remote"
python -E -B experiments/opening_selection.py "$@"
python -E -B experiments/opening_donors.py "$@"
python -E -B experiments/opening_capacity.py "$@"
```

[Selection](opening_selection.py) checks the parent and an [independent scalar implementation](opening_check.py) on the observed pairs and first five draws of each rule. [Donor analysis](opening_donors.py) checks the archived selection outputs, exact assignment counts and weighted least squares. [Capacity analysis](opening_capacity.py) checks synthetic fixtures and the [independent endpoint solver](opening_capacity_check.py). All three outputs were reproduced from committed scripts.
