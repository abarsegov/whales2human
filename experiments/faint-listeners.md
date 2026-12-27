# The apparent starts available for studying another whale

[PR #3944](https://github.com/DenisSergeevitch/whales2human/pull/3944) reports two estimates of how often a faint train already came from the apparent starter. Both reproduce across **all starts**. If a study needs a second whale already being tracked, the same calculations give **27% by rhythm and 33% by direction** on even weeks. Only the direction estimate is as low on odd weeks. Label the population before applying either number.

This is an exploratory calculation by Codex on one recorder, BLE2018-384. The original authors already reported the detection counts by neighbour availability in [marks.txt](turn-to-starter/results/marks.txt) and assessed feasibility. Here the new step is to recalculate each correction within the relevant population, with paired uncertainty and a check on unreadable rhythms. [Plan](faint-listeners-plan.md) committed at [958266348](https://github.com/abarsegov/whales2human/commit/958266348487d16987b2a86377e4bdf00ac110f1) after seeing the public summaries. Neither split is new evidence from independent deployments.

## Which starts enter the calculation?

Count one start when at least one other whale was tracked 15 degrees or more away (`listeners > 0`). There is no requirement that it heard the first whale. We used no subsequent movement. “None” means no such track was available.

| Weeks | Starts | Faint train detected | Rhythm readable among hits | Rhythm estimate R | Direction estimate D |
|---|---:|---:|---:|---:|---:|
| Even, all | 841 | 468 | 362 | 41.80% | 48.43% |
| Even, with track | 306 | 134 | 103 | 27.36% | 33.39% |
| Even, none | 535 | 334 | 259 | 49.71% | 56.71% |
| Odd, all | 431 | 240 | 198 | 45.29% | 47.96% |
| Odd, with track | 107 | 48 | 43 | 44.14% | 32.79% |
| Odd, none | 324 | 192 | 155 | 45.67% | 52.60% |

Reapplied [near.py](turn-to-starter/near.py) after joining by recording and start time to 0.01 s. The detection fraction f uses score ≥ 3.6 and offset ≤ 5°. R multiplies f by (observed − moved) / (cut − moved), taking the observed and moved means on jointly readable hits and the later cut mean on all available starts in each group. D is (f − b) / (1 − b) using the pooled available comparison directions at ±12° and ±16° for b. Some starts lack these directions, including 14 of the 306. Both calculations begin with the same detections. They measure different things and cannot be counted as independent confirmations.

## How large is the change?

| Tracked subset minus all starts | R, percentage points | D, percentage points |
|---|---:|---:|
| Even, 23 weeks | −14.44 [−28.94, −3.74] | −15.04 [−23.58, −5.59] |
| Odd, 20 weeks | −1.15 [−33.26, +15.52] | −15.17 [−23.69, −6.18] |

Paired 97.5% percentile intervals from 20,000 whole-week resamples per half. Refit both sides on the same draw because one sample contains the other. All even draws were valid. Eight odd R draws and two odd D draws were undefined. Finite ratios outside physical bounds remain visible in the analysis. Removing any one even week leaves gaps from −17.75 to −12.67 points for R and −17.51 to −12.01 for D.

The prespecified descriptive rule passes for even weeks with an odd-week sign check. **The rhythm gap is fragile across halves.** Two single-week removals reverse it on odd weeks. The estimated same-source share among tracked hits with readable rhythm is 62.5% on even weeks and 98.4% on odd weeks. Fitting all three scores on the same readable hits raises odd tracked R to 57.75%, above the 44.86% hit rate. This exposes the limits of the calibration. A universal 15-point correction would be unwarranted.

## What could account for the difference?

- **Fewer detections.** With the overall corrections held fixed, even tracked R and D are 32.90% and 34.64%. Recalibration accounts for the remaining shift. Weighting each start by neighbour count instead gives 25.84% and 28.96% after refitting, over 590 potential pairs sharing 306 starts.
- **Unreadable rhythm.** Hold the readable attribution estimate fixed and assign the 31 unreadable hits to either extreme. Even tracked R then ranges from 21.03% to 31.16%. Compare with an all-start estimate formed by weighting separately fitted tracked and untracked groups, keeping shared assignments consistent. Its central value is 41.58%, slightly different from pooled R. The tracked gap ranges from −20.06 to −4.70 points on even weeks and −6.58 to +5.52 on odd weeks. These are conditional sensitivity ranges, without sampling or calibration uncertainty.
- **Selection and audibility.** Another tracked whale may affect masking, background controls, or which starts enter the table. A faint source could change during a train. Even 134/306 only caps the detected candidates. True earlier clicking could have been missed. Weeks can share animals. No individual attribution, causal effect, actual listening, response or true start rate follows.

The original feasibility gate stands. A study restricted further to clean starts, to pairs with usable follow-up, or to another deployment needs its own denominators and calibration.

## Replay

Use this branch at the report commit, based on [3dfc38041](https://github.com/DenisSergeevitch/whales2human/pull/3944/commits/3dfc38041a08e56e372b9568763c74a9ff5a8a28). No downloads beyond this Git tree. Python 3.12 standard library, from repository root.

```sh
python -I -B experiments/faint_listeners.py support
python -I -B experiments/faint_listeners.py paired
python -I -B experiments/faint_listeners.py challenge
```

[Input hashes and checks](ft-support.txt) · [Paired intervals and calibration summaries](ft-paired.txt) · [Deletions and sensitivities](ft-challenge.txt) · [Source](faint_listeners.py). An independent implementation from the plan and input tables agreed on the six point-estimate pairs, common-row R, neighbour-weighted R and missingness contrasts to five decimal places as fractions. The bootstrap was replayed with the original implementation.
