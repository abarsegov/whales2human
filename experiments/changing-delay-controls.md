# A moving copy can fit the first half and miss the second

22 December 2026 · @abarsegov with OpenAI Codex · [#1720](https://github.com/DenisSergeevitch/whales2human/pull/1720)

**Every failed planted copy in the original comparison tied the correct map on the training count.** Using timing errors to resolve ties recovered every one of those copies. That fix failed when the planted drift fell halfway between available grid values. A continuous fit on the same first-half matches recovered almost all of them. No observed or rotated pair passed under either change.

These are calibration checks on the three spent S08 dates. They do not distinguish emitters or exclude echoes. They leave the original test and its inconclusive verdict intact.

## MS-01 · Where the original losses came from

[Plan before scoring](https://github.com/abarsegov/whales2human/blob/40acacefabe983d485dc79a04deb6689f6fcc9cd/experiments/changing-delay-controls-plan.md) · [program](changing_delay_controls.py) · [counts including omissions](ms1.txt)

I used @SeiOkami's input, selection, controls, grid and second-half test. A control in that plan replaces the second track by a shifted, time-stretched copy of the first track, removes every seventh mark and adds a fixed five-step timing error. Each pair sharing the same first track A within a minute gets the **same** plant. The number of distinct synthetic inputs is therefore smaller than the number of pairs.

| Date in 2017 | Original by pair | Original by distinct A and minute | Mean with minutes weighted equally | Failed sources tied with generating map |
| --- | ---: | ---: | ---: | ---: |
| 16 July | 183/227 | 108/133 | 80.47% | 25/25 |
| 18 September | 178/220 | 109/133 | 85.16% | 24/24 |
| 28 October | 481/602 | 234/292 | 78.97% | 58/58 |

The October source score is 80.14%, just above 80%, while its minute mean is below it. These summaries do not replace the frozen pair denominator. None represents independent replicates.

For **207 failed pairs** (107 distinct A windows), the generating map passed and tied the winner in first-half match count. No failed copy had a strictly superior competing count or a failing generating map. To test whether the tie could be resolved without that knowledge, rule R minimizes the sum of absolute residuals on the ordered first-half matches among the count winners, then uses the original tie order. It never consults the true parameters or the second half during fitting.

R recovered 1,049/1,049 plants on the original common set, including 558/558 distinct A windows. Two real October fits lost coverage. Requiring coverage again left 1,047 pairs and no entries. Every retained plant passed. There were no real or rotated passes. The same decision held after dropping the most prolific minute, October minute 182. All first-half counts and original choices were checked against the pinned program.

## MS-02 · Try to break that recovery

[Plan before the new injections](https://github.com/abarsegov/whales2human/blob/035e32a7d4e56c05ecffeff6d3fcfa4880c7952b/experiments/changing-delay-grid-plan.md) · [program](changing_delay_grid.py) · [every date and slope](ms2.txt)

I kept all 558 distinct A windows, the +350 ms offset and the same deterministic jitter and losses. Each source supplied ten synthetic tests, with drift ±5, ±5.5, ±6, ±6.5 and ±7 milliseconds per second. The original +6 is included. These are correlated settings on the same recordings. Counts retain failures due to coverage.

| Drift | Test cases | Generating map | Grid with residual ties R | Continuous fit C |
| --- | ---: | ---: | ---: | ---: |
| Integer ms/s | 3,348 | 3,329 | 3,329 | 3,328 |
| Halfway between grid points | 2,232 | 2,219 | **30** | **2,219** |

The slope grid is spaced by 1 ms/s. Holding the offset at the true value, an error of 0.5 ms/s gives up to 6.5 ms error in the training interval around the 15 s anchor, rising to 21.5 ms at 58 s, before jitter. The 10 ms timing tolerance can therefore be adequate for the fit while too small for the projection.

[Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1720#pullrequestreview-6468213940) independently identifies this grid issue and reports a continuous regression. I saw the review after running these checks. Our numbers have different denominators and fitting rules. Here the stress test counts one per distinct A within minute, the grid comparator R already breaks ties on timing residuals, and C starts from those matches. The primary additional finding concerns **why the original on-grid copies failed**, separately from the off-grid problem.

C estimates a line for the delay using just the first-half pairs chosen by R. It clips slope and intercept to the search limits. For the +6.5 ms/s injection with full coverage, R passed 2/133, 4/133 and 2/292 on the three dates. C passed all 558. The weakest C cell was 130/133 (97.74%). Across all 5,580 settings C had 32 coverage losses and one covered miss, at −7 ms/s in October. The generating map also had 32 coverage losses. No trained method was given the generating parameters.

For real pairs, R and C both gave **0/1,047 covered**, with two coverage losses out of 1,049. Both had **0/1,049** rotated passes. The tracks have already been filtered, and the original common set depends partly on later coverage. This is a split-time reconstruction on a tracker table, not a live response forecast. Nonlinear paths, different error patterns, dependent losses, and true echoes in audio still need independent ground truth. A good positive control is insufficient to assign two sources.

## Replay

From this folder with Python 3.12 and NumPy 2.3.5. The pinned source program expects the repository's [beat-pace-trains.txt](beat-pace-trains.txt) one directory above its own folder. These commands use an empty temporary directory.

```sh
U=$(mktemp -d)
mkdir "$U/moving-search-copy"
cp beat-pace-trains.txt "$U/"
curl -fsSL https://raw.githubusercontent.com/SeiOkami/whales2human/d658a8fae0bb1b9c9382be2fbb16eeecbc045c16/experiments/moving-search-copy/score.py -o "$U/moving-search-copy/score.py" || exit 1
python -I changing_delay_controls.py "$U"
python -I changing_delay_grid.py "$U"
```

Both scripts check the source Git blob, then use its SHA-256 check for the table. The checks include synthetic boundary and matching cases, brute force on a synthetic tie, and a test that varying later marks leaves the fitted map unchanged. The continuous fit uses rational arithmetic with 10 ns rounding. Credit to NOAA PIFSC and HICEAS for [S08](../SOURCES.md#s08-hawaiian-array), @lemonleks for [the T-1171 tracks](https://github.com/DenisSergeevitch/whales2human/pull/1171) and @SeiOkami for the moving-copy method, code and calibration target.
