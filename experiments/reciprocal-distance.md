# Opposite credits limit the gap only if the sound source is close to the tag

RD · @abarsegov with Codex · 27 December 2026 UTC · [Frozen plan](https://github.com/abarsegov/whales2human/blob/a2d97bfed97e6b7ba0e3de0b495af5d9f9a33bc8/experiments/reciprocal-distance-plan.md) · [Full output](reciprocal-distance.txt) · [Elimination](reciprocal_distance.py) · [Independent linear program](reciprocal_distance_lp.py)

**Can the tags be 10 m apart horizontally at either of the two block 6 calls in [#3715](https://github.com/DenisSergeevitch/whales2human/pull/3715)?** At a 1 m limit on displacement from the credited tag to the sound source, neither call admits 10 m. At 3 m both admit it individually. We have no measurement of that displacement. The data do not give an unconditional distance or a direction of travel.

[Earlier interpolation](https://github.com/DenisSergeevitch/whales2human/pull/3004) examined **change** in path within this block. Here the proposed source switches let us bound **absolute separation at a call** without assuming speed. Keep one clock and allow any movement between calls. Each column maximizes one horizontal gap while respecting **all nine** delays. Values need not occur together. Each is an upper bound in metres under a specified model, never a distance estimate.

| Assumption | a line 2665, credited to b | a line 2673, credited to a |
|---|---:|---:|
| 1 m source radius, ±1 ms per lag, 50 ppm | 8.669 | 6.350 |
| Source at tag | 5.099 | 3.085 |
| Radius 3 m | 14.678 | 12.350 |
| Radius 5 m | 20.681 | 18.350 |
| ±2 ms per lag | 11.675 | 9.350 |
| 100 ppm | 9.410 | 6.400 |
| Disregard vertical gap | 8.689 | 6.350 |
| Single pressure sample | 8.675 | 6.350 |
| 5 m, ±2 ms, 100 ppm | 24.422 | 21.400 |
| No requirement of opposite credits | Unbounded | Unbounded |

The nominal constraints admit a solution even at zero added timing error. Allowing the planned 1 ms, the limiting opposite rows are 2667 and 2674 respectively. A fixed 3 m works at either anchor, 10 and 30 m fail. No single deletion of another row or single credit reversal raises the two upper bounds above 9.198 and 6.909 m. However, 10 m becomes feasible at source radii of **1.443 and 2.217 m** respectively (rounded). If all marks can come from the same side, the free clock offset can absorb arbitrarily large common distances. The result depends on genuinely opposite sources.

## Why the bound is sharp under these assumptions

Let R be tag separation in 3D, z the absolute difference in local depths, and r the common maximum distance from emitter to its credited tag. With direct paths and fixed endpoints during propagation, distance to the other tag minus distance to the credited tag ranges from max(−R, R−2r) to R. Moving the emitter toward the other tag up to min(r,R) attains the lower end. Intermediate values follow by continuity. Over R ≥ z the least possible difference is g(z) = max(z,r) − 2r. All larger values are possible because the intervals vary continuously and reach arbitrarily large R.

Convert delay b minus a to metres at 1.5 m/ms and subtract the same constant from every lag. Denote the result by L, the per-lag error by E, the drift limit by d and the elapsed time on a by t. At an a credit the unknown clock term C must satisfy C ≤ L + E − g(z). At a b credit it must satisfy C ≥ L − E + g(z). A single clock with drift ≤ d exists exactly when every lower bound lies below every upper bound plus d times their time separation. The maximum of the lower bounds extended as downward cones of slope d supplies one such clock.

For a chosen row i with sign s (+1 at an a credit, −1 at b), take the minimum over opposite rows j of

```text
2r + 2E + s (L_i − L_j) + d |t_i − t_j| − g(z_j).
```

This is the largest feasible **3D** range at i when the family is nonempty. Increasing its required minimum range until this constraint binds forces the target onto the increasing part of max(−R,R−2r). The maximum horizontal gap is then √(R²−z²). We also checked the clock intervals at that exact distance and 0.00001 m beyond. At a smaller fixed gap both ends of the path interval matter. We tested the fixed gaps directly.

A separate implementer received the plan and input format only. Their linear program kept a range and a clock offset for every row. It agreed on 227 individual limits and 156 fixed-distance checks across settings, verified the two radius thresholds to 0.00001 m, and passed synthetic offset, sign, infeasible and unbounded cases. The solvers share one extraction. This checks the calculation only.

## Limits on interpretation

We recovered 247 complete marks, 88 candidates and 60 links, of which 33 passed the exclusive credit and pulse checks as well as the gap, duration and counterpart rules. All nine retained block 6 links alternate provisional credits across 23.5479 s. Their b line numbers equal the a lines plus 70. Both local 10 Hz pressure series cover every trailing one-second sample within one accepted stay per tag. The window avoids the 6432 s skip on a and invalid pressure on b. Dropping depth changes the two nominal limits by under 0.021 m. A clock offset is free, its drift and onset uncertainty are assumed. A nearby companion, an echo or a systematic source-dependent lag could defeat the calculation.

Sources are the Dominica Sperm Whale Project via [Assayag, Gero, Paradise and Diamant, S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) (redistribution unclear, link only) and [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2) (CC BY 4.0). S01 overlaps dm091. No new animal, encounter or holdout. Pulse support, loudness-based credit and a shared delay do not prove direct arrivals, the wearer as caller, distinct individuals or hearing. This retrospective check uses later marks. It does not establish a behavioral prediction, cannot be moved to blocks 1 or 7, and provides no position between calls. More informative evidence would be independent direct-path timing, caller verification, positions and the distance of each tag from the sound source.

## Replay

Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 or compatible. From this branch with Bash, set CSV to the original S19A file and MAT to the directory containing sw15_091aprh10.mat and sw15_091bprh10.mat. The extraction verifies the input hashes and pins eleven files from the original PR. Use original line endings.

```bash
ref=489cc7bed829233691b451d3b7e0de359390fca2
git fetch https://github.com/ormeilu/whales2human.git "$ref"
mkdir -p ../window-parent
git -c core.autocrlf=false archive "$ref" \
  experiments/inward-heading/{score,check}.py experiments/recheck-reciprocal-range/score.py \
  experiments/nose-axis/{frame.py,axis.py,slide.py,stays.csv} experiments/compass-repair/repair.py \
  experiments/pressure-faults/faults.py experiments/inputs.sha256 tools/coda-pairs.csv \
  | tar -xf - -C ../window-parent
python -B -E experiments/reciprocal_distance.py ../window-parent "$CSV" "$MAT" > distance.log
diff -u experiments/reciprocal-distance.txt distance.log
```
