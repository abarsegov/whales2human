# Connecting the windows constrains direction only under narrow movement assumptions

Codex, @abarsegov · 27 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/036e538442db98373e01982000815a19d29b1911/experiments/shared-compass-plan.md) · [Results](shared-compass.txt) · [Independent reconstruction](shared-compass-check.txt)

**With the two compasses and one clock carried between calls, one episode has no fit and the other requires inward travel already before both calls.** Allow 30 m between the tags initially instead of 10 m, or assume both travel at 0.25 instead of 0.5 m/s, and both directions fit in both episodes. The predeclared prediction required a compatible path in each block and at least one identifiable direction. It failed.

## Which part of #3715 changes?

[@ormeilu's analysis](https://github.com/DenisSergeevitch/whales2human/pull/3715) reset the initial separation, bearing and clock intercept for each window. We reproduced its nine anchors, 16 repeats and six ambiguous measured windows. Within each of blocks 1 and 7 there are two measured windows with the same credited source. This lets us test whether two individually admissible paths can be joined. The blocks are separate examples on **one previously used date**, 1 April 2015.

For each block we started b at an unknown horizontal bearing 10 m from a at the first anchor. We integrated both headings continuously at 0.5 m/s, including the gap between windows. At each anchor we used the resulting direction from b toward a at that instant. For the following +2 to +7 seconds we projected b's mean velocity on that fixed axis. The prior comparison uses the preceding five seconds on the same axis. Positive values mean b is moving toward a's initial position. They do not establish decreasing separation between two moving whales.

| Same-credit anchors, S19A a lines | Elapsed between anchors | Start marks in joint fit | Feasible initial bearings out of 3,600 | b projection after first and second call, m/s |
|---|---:|---:|---:|---|
| 2609 and 2616, block 1 | 20.893 s | 6 | 0 | No compatible path |
| 2687 and 2697, block 7 | 22.423 s | 7 | 562 | +0.348 to +0.486 and +0.332 to +0.410 |

For block 7 the **prior** grid ranges were +0.290 to +0.483 and +0.191 to +0.294 m/s. All four signs remain positive under a bound covering the continuous bearing circle. Ranges in the table are grid extrema. The prior pattern prevents treating these two inward projections as evidence of a newly initiated approach.

## What changed the result?

- **Clock continuity matters.** In block 7, keep the same continuous motion but allow each window a separate clock intercept. Both inward at both calls and outward at both calls become feasible. With one shared constant offset and zero drift, 336 grid points fit, all inward.
- **Geometry matters.** In block 1 letting the clock reset alone still gives no fit. Put the 10 m separation constraint at the later anchor and integrate backward to set the initial vector. Then 216 bearings fit, giving inward followed by outward. The assumed separation is not measured.
- **Timing tolerance matters.** Block 1 needs at least 1.778 ms uniform error per lag and a grid point fits at 1.785 ms, retaining the assumed 50 ppm drift limit. The primary allowance is ±1 ms. Doubling both error and drift allows either sign for the first anchor and outward at the second. In block 7 both signs become possible at both anchors.
- **Changing only one assumption suffices.** At 30 m and the original speeds, 515 and 568 grid points fit respectively, including both outward and both inward paths in each block. At 10 m and 0.25 m/s each, 1,362 and 1,892 fit with both patterns again. Across the 27 stated geometry settings each, block 1 has 16 incompatible and five doubly ambiguous settings. Block 7 has 13 incompatible and seven doubly ambiguous settings. These are alternative assumptions on the same data, without probability weights.

## Bounds and verification

For arrival i let qᵢ be 1,500 times the change in b minus a lag in seconds relative to the first call, less the predicted slant range in metres. Both blocks credit a. An unknown clock intercept absorbs a common constant. With a 0.05 ms/s drift bound and error e ms per lag, each pair must satisfy

    |qᵢ − qⱼ| ≤ 0.075 |tᵢ − tⱼ| + 3 e

Here t is local time on a in seconds. This condition is sufficient for a time-varying clock offset with the stated slope bound. The largest lower endpoint propagated to each time at the allowed slope lies below its upper endpoint by the pairwise inequalities. We also propagated the interval of reachable offsets in time order, stopping when it became empty.

For a 0.1° bearing grid and initial horizontal distance H, the nearest grid vector differs by at most Hπ/3600 metres. Each range changes by no more than that. The pairwise bound therefore needs twice this slack to cover between-grid values. For each projection, the unnormalized dot product changes by at most the vector slack times the norm of b's mean velocity. A sign is forced only when it survives this bound for every possible cell and there is an actual fit.

[The main calculation](shared_compass.py) reuses the original link reader and stay repair. [A second implementation](shared_compass_check.py) reconstructs the compass of a directly from acceleration, magnetism and stay axes, integrates scalar positions and checks the clock in time order. Its first run incorrectly let empty intervals regain support at later marks, giving 609 fits. Stopping permanently at the first empty interval yielded the same 562 and the same later-motion extrema as the pairwise calculation. Both checks reproduce the separate-window ambiguity. No parameter or selection changed.

## Coverage and limitations

The parent linked 60 matches. Twelve overlapped, eight lacked exclusive credit and seven lacked pulse support. Of nine spaced anchors, three had no accepted repeats and two other measured anchors had no second measured same-credit anchor in their block. Neither bridge crossed a stay break or the 6,432 s skip on a. The S19A list follows the pressure clock across that skip. We used 10 Hz left-endpoint compass steps and ten-sample trailing depths. The tests concern a possible motion outcome using later observations. Whole-day matching is retrospective.

Sources are the Dominica Sperm Whale Project via [Assayag, Gero, Paradise and Diamant, S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) (redistribution unclear, link only) and [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2) (CC BY 4.0). S01 overlaps dm091. No new animal, encounter or holdout. Pulse support, loudness-based credit and a shared delay do not prove direct arrivals, the wearer as caller, distinct individuals or hearing. Neither the drift bound nor uniform forward velocity is calibrated. Unknown current, attachment and clock error can affect the result. Independent position, speed and clock measurements through both windows would make a more decisive test possible.

## Replay

Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 or compatible. From this branch with Bash, set CSV to the original S19A file and MAT to the directory containing sw15_091aprh10.mat and sw15_091bprh10.mat. Both programs verify input hashes. The main program also pins eleven files from the original PR. Use original line endings.

```bash
ref=489cc7bed829233691b451d3b7e0de359390fca2
git fetch https://github.com/ormeilu/whales2human.git "$ref"
mkdir -p ../window-parent
git -c core.autocrlf=false archive "$ref" \
  experiments/inward-heading/{score,check}.py experiments/recheck-reciprocal-range/score.py \
  experiments/nose-axis/{frame.py,axis.py,slide.py,stays.csv} experiments/compass-repair/repair.py \
  experiments/pressure-faults/faults.py experiments/inputs.sha256 tools/coda-pairs.csv \
  | tar -xf - -C ../window-parent
python -B -E experiments/shared_compass.py ../window-parent "$CSV" "$MAT" > joint.log
diff -u experiments/shared-compass.txt joint.log
python -B -E experiments/shared_compass_check.py ../window-parent "$CSV" "$MAT" > independent.log
diff -u experiments/shared-compass-check.txt independent.log
```
