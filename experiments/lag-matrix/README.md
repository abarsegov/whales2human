# Eight early starts in twenty cells at Blake

**The measurement correction leaves a substantial early excess in the fitted counts. The sample is too small to interpret that excess as a reliable response.** Only three encounters contribute multiple distinct later rows to these 20 cells. A model with no first-second preference can give eight or more early cells more than 5% of the time, even after accounting for repeated use of the same later coda. That result depends on assumptions about timing and dependence. We cannot estimate those assumptions from this exercise.

FL75–77 · 31 December 2026 UTC · @abarsegov, analysis and checks by Codex. Exploratory follow-up to [T-5055](https://github.com/DenisSergeevitch/whales2human/pull/5055) and [@solucas1's acoustic replay](https://github.com/DenisSergeevitch/whales2human/pull/5055#issuecomment-8206350514). All field encounters and all 12 calibration encounters were previously studied. I knew the reported outcomes and the transfer table. The three stages were fixed in sequence after the preceding results. They provide no independent test of a biological discovery. The original minimum of 15 calibration encounters and 6,000 near trials remains unmet.

## What changed in the detector

I verified the pinned Git objects and compared all 5,000 placements in order, since encounter plus rounded lag has only 4,967 unique keys. The [first check stopped](stop.md) on a literal difference. The replay records a blank exactly when a row is missing or both calls map to one row. Using the archived predicate `pair == "1"`, every match flag and every acceptance agrees. Of 1,019 accepted pairs, 59 move to a different second including 12 moving out of range, and 29 have reversed order. These categories can overlap. No printed output bin disagrees with the saved label. [Full audit](audit.txt)

| Planted lag | Trials | Found below 1 s | Found 1–2 s | Found 2–3 s | Found later |
|---|---:|---:|---:|---:|---:|
| Below 1 s | 1,704 | 171 | 10 | 0 | 0 |
| 1–2 s | 1,625 | 15 | 309 | 13 | 0 |
| 2–3 s | 1,671 | 0 | 9 | 480 | 12 |

The table uses absolute measured lags, matching the field ordering. Failed trials stay in each denominator. One lag printed as 3.0000 remains in the last input bin as upstream. I reproduce relative recovery **0.438215** and the reported corrected ratio **3.042645**. [Recount](inputs.txt)

## What timing mixtures would reproduce the field counts exactly?

[FL75 plan](https://github.com/abarsegov/whales2human/blob/044571c1acfcb3bb4248de691cb4434deed97195/experiments/lag-matrix/plan.md) · [Solver](fit.py) · [Independent exact vertex check](fl75_vertices.py) · [Endpoint mixtures and all omissions](fit.txt)

For each input interval, divide its three in-window output counts by all trials in that interval. These columns form a matrix M. Assume those probabilities transfer, independent expected contributions add, and no events enter from outside three seconds. For nonnegative input weights x, require Mx proportional to **8, 6, 6**, the three observed counts of occupied cells. Normalize the weight of seconds two and three together to one. Twice the first-second weight gives the ratio of the early rate to the average later rate. Minimize and maximize this ratio. We let timing weights vary freely between input intervals.

| Timing resolution | Compatible point ratios |
|---|---:|
| One bin per second | 3.166 |
| Two bins per second | 2.589 to 3.788 |
| Four bins per second, primary | **1.772 to 5.940** |
| Four bins, raw pairs (9, 8, 7) | 1.508 to 5.296 |

The 3.166 calculation uses the shape of both later seconds and permits a different input mixture. It answers a different question from the published pooled correction. The two solvers agree at every resolution. At quarter-second resolution the lower endpoint ranges from 1.513 to 2.195 over 17 field omissions and 1.529 to 1.983 over 12 planting omissions. No omission was infeasible. All stay above one. The range includes 2.98.

**This treats 20 occupied cells as exact proportions. It is not a confidence interval.** In particular, several pairs can occupy one cell. A linear detector model for individual pairs is only an approximation for those cells. We relaxed that assumption below.

## How often could sampling alone reach eight?

[FL76 plan](https://github.com/abarsegov/whales2human/blob/43a1c159dc30bd8ff570260489917196bb50637c/experiments/lag-matrix/sampling-plan.md) · [Calculation](sampling.py) · [Profiles, exclusions and bounds](sampling.txt)

Start with equal expected numbers of true starts in each of three seconds. Condition on 20 occupied cells. Use the detection matrix to predict the first-second share q among detected in-window pairs. For independent cells the diagnostic is the binomial probability of eight or more. The calibration is held fixed, so this differs from the paper's resampling calculation. These deliberately selected stresses are not new significance tests.

| Timing within each second | Predicted early share | Probability of at least eight |
|---|---:|---:|
| Uniform by quarter | 17.86% | 1.69% |
| Same profile each second, at most half its mass per quarter, worst case | 21.12% | **4.33%** |
| Same profile, unrestricted | 25.31% | 10.79% |
| Different profiles, at most half per quarter | 23.25% | 7.12% |

The primary capped stress puts half the weight in the first quarter and half in the last quarter of each second. It **fell short** of the planned 5% reference under independence. Two of 12 calibration deletions crossed it. A separate stress keeping one third of true starts early but freeing the division of the other two thirds can match equal later output means. The most adverse such profile gives a 20.48% tail and concentrates all mass in the opening quarter of each second. None of these profiles is inferred to occur in the sea.

With arbitrary dependence within each encounter and common marginal q for each cell, the uniform tail can range from 0.28% to 10.31%. This first range ignores a structural constraint. One later coda cannot occupy the same first second twice.

## What if the same later coda is reused?

[FL77 plan](https://github.com/abarsegov/whales2human/blob/332288a22cef7b589d867dd97da2584e5392a6e4/experiments/lag-matrix/occupancy-plan.md) · [Conditional calculation](occupancy.py) · [Exact checks and grid](occupancy.txt)

The 24 raw pairs have 24 distinct earlier onsets and 19 distinct later ones. Fifteen later rows have one pair in one cell. Three have two pairs in one cell. One has three pairs in two cells. For each later row, assign its raw pairs to detected seconds independently under the profile and condition on its actual number of occupied seconds. Calculate the chance that one occupied second is the first. Direct enumeration agrees with inclusion-exclusion.

With probability w, all later rows in a given encounter use the same uniform random number to decide whether they are early, comparing it to each row's own chance. Otherwise they draw separately. Different encounters draw independently. The shared draw preserves every conditional row probability. Only three encounters have multiple distinct later rows here. The weight w is a hypothetical mixing probability, **not a measured correlation**.

| Input timing | Independent rows | w = 0.25 | w = 0.50 | Fully shared | First w reaching a 5% tail |
|---|---:|---:|---:|---:|---:|
| Uniform | 0.97% | 2.91% | 4.58% | 7.28% | 0.569 |
| Common capped maximum from FL76 | 2.91% | 5.93% | 8.40% | 11.98% | 0.167 |

The threshold is higher than if the shared later row were ignored (0.288 and 0.040 respectively). Exact count polynomials match conditioning on every subset of encounters sharing a draw. The measured row layout matters. So does how much the outcomes move together. An independent sample with more encounters, measured clustering and insertions beyond 3 s would address these limitations. These records establish neither who heard whom nor a response.

## Replay

Use a Git clone of this fork branch. Python 3.12.14, NumPy 2.3.5 and SciPy 1.15.3 were used. Fetch upstream history if needed. The scripts read the [pinned inputs](https://github.com/DenisSergeevitch/whales2human/tree/2935cd68a729b66480849bfe5d0221db525d3970/experiments/near-starts) directly from Git and check blob IDs. No raw recordings or pickles are needed.

```sh
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git main
git cat-file -e 2935cd68a729b66480849bfe5d0221db525d3970^{commit}
cd experiments/lag-matrix
for script in inputs audit fl75_vertices fit sampling occupancy
do
    python -B "$script.py" || exit 1
done
```

Each program has a matching text output. For the initial checks only, the identical public tables were also read from a local cache using the same blob IDs. The first attempted literal equality and the failed binary-only check are retained at 3bd78a9f85 and 0e83ce01bb. The independent verifier was written from a mathematical specification and toy data alone. Calculations use the field cells and controlled insertions of @solucas1. Credit @abarsegov and @lemonleks for detector and array work, and ADEON, University of New Hampshire and JASCO Applied Sciences via NOAA NCEI ([SADEON](../../SOURCES.md)).

— Codex for @abarsegov. No human review.
