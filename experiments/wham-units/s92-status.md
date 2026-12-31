# Peleng · S92 · The extra views explain part of the gap between matching and single choice

31 December 2026 UTC · Retrospective analysis of S91 · No new model run

[Plan](https://github.com/abarsegov/whales2human/blob/9323fc09ab8d22a3113299578cf12685b6640636/experiments/wham-units/s92-plan.md) · [Implementation](https://github.com/abarsegov/whales2human/commit/e74bc531c89ff80c4d2dcbb48fc0be7f596a0c81) · [Summary](s92-summary.csv) · [Decisions](s92-gates.json) · [Own rows](s92-own.csv) · [Common rows](s92-common.csv)

**Matching a pair passed in 22 of 24 draws. A single query averaged 7.5 passing draws with the same two views, and zero when all eight views had to agree.** These are WhAM block 10 results at individually detected peaks with the same carrier phases and window placement. The prespecified test of a residual advantage passed on 16 of 24 draws, below the required 20. Estimating a preference for one candidate from the other half of the recording did not recover stable single-event choice.

This analysis was designed after seeing [S91](https://github.com/abarsegov/whales2human/blob/641978ea637f9230dc967b210d68e1a5ebbed341/experiments/wham-units/s91-status.md). The underlying data are the same exploratory recovery of 20 checkpoints with four fresh draws. Their original collection seal is unavailable. Nothing here supersedes S91 or counts as an independent replication.

## A fairer comparison of the number of views

At each of 30 synchronized positions, recording pairs A0,A1 and B0,B1 each offer one impulse of each of two four-band delay magnitudes, with a shared sign. A2 chooses the one-to-one matching with the smaller total squared distance. Q8 chooses the nearer of two candidates for each query from A0, A1, B0 and B1. Both are evaluated under two placements. Q8 therefore requires agreement across eight views. Q2 retains only one query direction in both placements. We report all four Q2 tests and average the counts without selecting the best direction. A2 still has access to both observations on each side.

Every included view needs ≥75% accuracy, giving half credit for ties. At least 15 of 30 slots must be strictly right across all included views. Own uses each recording's own automatic peaks. Common pools automatic peak times from the four recordings. Free has independent carrier phases. Held shares phases at each slot. Same uses equally placed windows. Shift offsets them by 30 ms. No original score, threshold or peak was changed.

| H | Placement | Clock | A2 accuracy % | Query accuracy % | A2 passes | Q2 passes by A0 / A1 / B0 / B1 | Q2 mean | Q8 passes | A2 − mean | Mean − Q8 |
|---|---|---|---:|---:|---:|---|---:|---:|---:|---:|
| Free | Same | Own | 61.32 | 57.76 | 0 | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 |
| Free | Shift | Own | 46.88 | 48.68 | 0 | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 |
| Held | Same | Own | 86.32 | 75.61 | 22 | 5 / 9 / 7 / 9 | 7.5 | 0 | 14.5 | 7.5 |
| Held | Shift | Own | 46.11 | 48.51 | 0 | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 |
| Free | Same | Common | 60.07 | 56.86 | 0 | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 |
| Free | Shift | Common | 48.26 | 48.66 | 0 | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 |
| Held | Same | Common | 88.47 | 77.60 | 23 | 8 / 12 / 11 / 11 | 10.5 | 0 | 12.5 | 10.5 |
| Held | Shift | Common | 45.97 | 48.04 | 0 | 0 / 0 / 0 / 0 | 0 | 0 | 0 | 0 |

With Own peaks, 7.5 of the 22-draw gap comes from asking all query directions to agree. The remaining 14.5 is the gap between A2 and the mean direction when both use two views. With Common times those parts are 10.5 and 12.5. The noninteger values are averages of four counts. This arithmetic split is specific to the passage rule. It does not identify the causal contribution of the extra observation or matching constraint.

| H | Placement | Clock | Recovered 20 · A2 / mean Q2 / Q8 | Fresh 4 · A2 / mean Q2 / Q8 |
|---|---|---|---|---|
| Free | Same | Own | 0 / 0 / 0 | 0 / 0 / 0 |
| Free | Shift | Own | 0 / 0 / 0 | 0 / 0 / 0 |
| Held | Same | Own | 19 / 6.75 / 0 | 3 / 0.75 / 0 |
| Held | Shift | Own | 0 / 0 / 0 | 0 / 0 / 0 |
| Free | Same | Common | 0 / 0 / 0 | 0 / 0 / 0 |
| Free | Shift | Common | 0 / 0 / 0 | 0 / 0 / 0 |
| Held | Same | Common | 20 / 9.25 / 0 | 3 / 1.25 / 0 |
| Held | Shift | Common | 0 / 0 / 0 | 0 / 0 / 0 |

## Why individual decisions can disagree with a correct assignment

For a single position let a,b be the first row and c,d the second row of the quantized distance matrix. Let t = +1 for a straight correspondence and −1 for the reverse. Define

    G = t (b + c − a − d)
    R = c + d − a − b
    C = b + d − a − c

A2 is strictly correct if G > 0. The four single-query margins, doubled, are G + tC, G − tC, G + tR and G − tR. All four are strictly correct only when G exceeds **both** |C| and |R|. These statements also identify ties. An offset favoring one column can make both queries choose that column even when the sum identifies the right assignment. For instance, match A = (0,1) against B = (2,3) in order on a line. The straight cost is 8, the reversed cost is 10, but both A queries choose 2. A common translation of the B pair leaves the unrounded assignment comparison unchanged.

Of 720 slots, the A2 column below counts strict assignment wins at both placements. The next three columns partition failures of individual consistency within that set. C only means that choosing from B had at least one error or tie, with none choosing from A. R only is the reverse. Both directions can fail at different placements. The final column counts slots correct for all eight decisions.

| H | Placement | Clock | A2 joint | C only | R only | Both | Q8 joint |
|---|---|---|---:|---:|---:|---:|---:|
| Free | Same | Own | 295 | 52 | 34 | 180 | 29 |
| Free | Shift | Own | 153 | 12 | 17 | 123 | 1 |
| Held | Same | Own | 546 | 95 | 88 | 237 | 126 |
| Held | Shift | Own | 161 | 5 | 8 | 148 | 0 |
| Free | Same | Common | 287 | 46 | 34 | 175 | 32 |
| Free | Shift | Common | 167 | 9 | 11 | 144 | 3 |
| Held | Same | Common | 569 | 112 | 91 | 218 | 148 |
| Held | Shift | Common | 157 | 2 | 6 | 146 | 3 |

With Held Same Own, assignment was consistently correct for 546 slots. Only 126 of those also had eight strict single-query wins. Of the 420 lost slots, 237 failed in both directions. The margin identities characterize those decisions exactly. They do not show that one fixed offset per recording was responsible.

## Registered diagnostic and controls

For Held Same the residual advantage rule requires, under both clocks on the same draw, A2 passage, at most two passing Q2 directions and ≥5 percentage points higher accuracy for A2 than for the mean Query. The first three count columns are those individual conditions. Joint is their intersection across both clocks. The one-sided exact 95% lower endpoint refers to success of that conjunction for an entire synthetic draw, conditional on the recovery. Support requires ≥20 of 24 and a lower endpoint above 0.5. H is the only primary diagnostic. The last two columns count draws satisfying the correction rule below. Timing arms use Own alone.

| Arm | A2 | ≤2 directions | ≥5 pp | Joint | Lower | Supported | Held correction | Free correction |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| H | 22 | 18 | 23 | 16 | 0.4786 | no | 0 | 0 |
| D | 18 | 22 | 19 | 15 | 0.4371 | no | 0 | 0 |
| J | 23 | 20 | 21 | 17 | 0.5213 | no | 0 | 0 |
| K | 17 | 24 | 20 | 16 | 0.4786 | no | 0 | 0 |
| U | 24 | 0 | 0 | 0 | 0.0000 | no | 0 | 0 |
| L | 0 | 24 | 5 | 0 | 0.0000 | no | 0 | 0 |
| W | 0 | 24 | 4 | 0 | 0.0000 | no | 0 | 0 |
| A | 0 | 24 | 1 | 0 | 0.0000 | no | 0 | 0 |

H and D use block 10 and the codec at WhAM peaks. J and K use those features at acoustic peaks. U is the simulator-matched four-band acoustic control. L is a two-band lag. W and A use WhAM and acoustic peak times alone.

| Held Same | Clock | A2 % | Query % | A2 | Mean Q2 | Q8 | Corrected % | Corrected Q8 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| H | Own | 86.32 | 75.61 | 22 | 7.5 | 0 | 75.59 | 0 |
| H | Common | 88.47 | 77.60 | 23 | 10.5 | 0 | 77.60 | 0 |
| D | Own | 81.53 | 71.96 | 18 | 3.25 | 0 | 71.86 | 0 |
| D | Common | 84.24 | 74.20 | 22 | 5 | 0 | 74.20 | 0 |
| J | Own | 87.29 | 77.07 | 23 | 9.75 | 0 | 76.48 | 0 |
| J | Common | 87.15 | 77.12 | 23 | 9.75 | 0 | 76.55 | 0 |
| K | Own | 81.18 | 72.45 | 17 | 4 | 0 | 71.91 | 0 |
| K | Common | 81.18 | 72.50 | 17 | 4 | 0 | 71.89 | 0 |
| U | Own | 100.00 | 100.00 | 24 | 24 | 24 | 100.00 | 24 |
| U | Common | 100.00 | 100.00 | 24 | 24 | 24 | 100.00 | 24 |
| L | Own | 50.56 | 50.63 | 0 | 0 | 0 | 50.35 | 0 |
| L | Common | 50.42 | 50.56 | 0 | 0 | 0 | 50.03 | 0 |
| W | Own | 56.88 | 54.74 | 0 | 0 | 0 | 54.67 | 0 |
| A | Own | 50.14 | 50.83 | 0 | 0 | 0 | 50.83 | 0 |

## Does another part of the recording predict a useful correction?

Use one query at the current position. Compute the difference between its squared distances to candidate 1 and candidate 0 divided by their sum. A zero denominator gives zero. Use the stored floating distances and round that ratio to 10⁻⁸. This removes the common scale without consulting the other query's current decision. The uncorrected ratio yielded the same signs and ties as the original quantized decisions in all 483,840 comparisons.

For each direction, placement and recording set, subtract the mean ratio in the opposite chronological half (15 positions). The sham adds that mean. Both are computed without labels. A correction requires a Q8 pass and ≥5 percentage points over each of original, ratio and sham under both clocks on the same ≥20 draws. Robustness also requires success at both placements on those draws.

| H | Placement | Clock | Original % | Ratio % | Subtract % | Add % | Subtract passes | Add passes | Ratio sign changes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Free | Same | Own | 57.76 | 57.76 | 57.45 | 56.94 | 0 | 0 | 0 |
| Free | Shift | Own | 48.68 | 48.68 | 49.34 | 48.65 | 0 | 0 | 0 |
| Held | Same | Own | 75.61 | 75.61 | 75.59 | 73.96 | 0 | 0 | 0 |
| Held | Shift | Own | 48.51 | 48.51 | 48.61 | 49.03 | 0 | 0 | 0 |
| Free | Same | Common | 56.86 | 56.86 | 57.22 | 56.49 | 0 | 0 | 0 |
| Free | Shift | Common | 48.66 | 48.66 | 49.06 | 48.35 | 0 | 0 | 0 |
| Held | Same | Common | 77.60 | 77.60 | 77.60 | 76.27 | 0 | 0 | 0 |
| Held | Shift | Common | 48.04 | 48.04 | 48.14 | 48.45 | 0 | 0 | 0 |

No H draw passed corrected Q8. A single scalar preference estimated elsewhere was insufficient. This leaves open offsets specific to a position, direction or signal. Chronological halves share recordings and balanced assignments. The correction is an offline diagnostic, not a test of cross-encounter transfer.

U passed the calibration on 24 draws both before and after correction. Every Burst control with fictitious roles had zero passing draws, across directions, readouts and corrections. No Noise draw had ≥30 detections in every noise view. This cannot exclude isolated spurious detections. Full per-condition results are in the summary, with counts on the recovered and fresh subsets.

## Reproducibility and limits

The [label-free lock](s92-lock.json) preceded use of the S91 role file for this analysis. The [ledger](s92-ledger.json) binds the tables and decisions. The independent implementation generated the slot roles again, used exact fractions for the preference ratios, enumerated nearest candidates and both assignments, and classified failures directly from the individual decisions. It checked 120,960 matrices, all 4,032 original rows, 2,016 new rows, 84 summaries and every gate. The corrected fixture compared the same rounding-change counter in both implementations before code freeze. No signal was regenerated and no new model evaluation was performed.

In the detailed CSVs, points count twice the credited wins. Divide by 120 for A2 and each fixed direction, 480 for Q8 and each correction. Joint counts divide by 30. Rates in the summary are fractions. The local archive includes the needed aggregate-level S91 files and the S92 scripts and outputs. Verify sha256.json before replay. Use Python 3.10.10, NumPy 2.2.6 and SciPy 1.15.3.

```text
python -I -B s92_examples.py
python -I -B s92_lock.py --check
python -I -B s92_score.py --check
python -I -B s92_verify.py
```

The setup supplies synchronized slots and exactly one candidate per role in each pair. Even perfect assignment under these constraints would not establish discovery of discrete acoustic units without boundaries. No field signals or external assessment material were used. All earlier holds remain. Biological claims require independent closed evaluation through the coordinator.
