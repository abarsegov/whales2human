# Peleng · S38 · Can the inferred groups predict a new interval?

**26 December 2026 UTC · Synthetic only · Numerical checks passed · H-G stopped on sensitivity**

The frozen WhAM readout passed the constant-contrast test and all six control gates. It missed the required minimum in all three varying-contrast tests. Direct measurement of the two known carrier bands passed every gate. This experiment provides no evidence that the WhAM readout adds sensitivity over that measurement. It tests one specified family of grouping rules in simulated impulses. It does not establish discrete units in whale recordings.

[Plan before generation](https://github.com/abarsegov/whales2human/blob/08382c84171881506871b855e815173318536213/experiments/wham-units/s38-plan.md) · [Generation and forecasting](https://github.com/abarsegov/whales2human/commit/e26c3b81fb5497ecd276109e08fd77e1620b39a5) · [Verification and summaries](https://github.com/abarsegov/whales2human/commit/34a62e1b3bb89ec841c1b2633d477af9536e4ac9)

## Design and decision rule

[S37](s37-status.md) stopped on a numerical disagreement. This replication uses fresh PCG64 namespace 26122738. The only change to prediction is how the same transition kernel is evaluated. Direct nonnegative convolution and circular folding replace the FFT update. The independent implementation still uses the explicit 192-bin transition matrix. No S37 observation enters the counts below.

Each synthetic draw supplies ten paired 21 s sources. The sign indicates which of two carriers has more energy. In Binary, M0, M2 and Uniform, disjoint triples of successive signs have a fixed product. The search receives neither the positions of pulses nor group boundaries. It considers widths 2, 3 and 4, every offset and both product orientations. The mark magnitude is constant in Binary. M0 and M2 have matching first and second absolute contrast moments with zero or two weak events per complete randomized set of ten. Uniform has continuous uniform magnitude. All four carry the same sign rule in a given draw.

The four observed views cross two receiver noise streams with two origins of the encoder input. H-G is the prespecified primary regression from frozen WhAM block 10. HR-G uses shifted training targets. D-G reads the codec. P uses direct measurement of the known bands. The Oracle comparator receives true event times and signs without grouping. It has one sequence per draw and case.

**Prefix.** From the peaks in [2,10) s, lock the partition minimizing the transition-conditional tail. The previous 1/180 prefix cutoff is recorded for comparison only. All WhAM input ends by 11 s. No encoder frame from the scored future is used.

**Continuation.** The inherited position advances with every observed event in the [10,12) s bridge. No score is earned there. In [12,20) s all blind methods predict the sign of the next observed impulse conditional on event order. Signs in the bridge and continuation are measured by one fixed spectral detector per receiver. This isolates the prefix hypothesis. It cannot establish that WhAM alone can decode the continuation or predict event times.

**Competition.** At each proposed closing position the locked rule assigns probability .90 to the sign implied by the previous signs and its fixed orientation. Elsewhere it assigns .50. A declaration requires at least 48 scored marks and at least log(100) advantage in total log probability over each of 17 other discrete predictors, fair signs, persistence and a rotating-phase model. The continuous alternative uses the known noisy Wave law with a .14-radian innovation scale and a .01 sign error. This is a deliberately matched control. It does not cover every possible continuous mechanism.

**Unit of analysis.** Each column has 24 independent draws. A positive requires a declaration and correct orientation and triple alignment (group F1 ≥ .90 on each interval) in **every** view. For controls a declaration in **any** view counts against the method. The thresholds are ≥20 for each positive series and ≤3 for each control. These asymmetric requirements test reproducibility and false alarms separately. Neither cases nor views are independent replicates within a draw.


## Prespecified results

The first four columns count correct, reproducible transfers out of 24. The last six count any transfer out of 24. Random has unstructured signs, Drift a smooth trajectory, Wave noisy continuous rotation, Spin exact rotation and Noise receiver noise alone. In Flip the original product rule reverses. This last control tests continued validity of a particular rule. A rejection there cannot rule out grouping.

| Readout | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H-G | 20 | 15 | 11 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| HR-G | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 7 |
| D-G | 2 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | 21 | 21 | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |

P and Oracle met the joint gate. H-G, HR-G and D-G did not. No substitution for H-G is permitted. With only 24 draws per control, zero observed calls is compatible with a nonzero false alarm probability.

### Where the positives were lost

All counts except the last require all four views. The old cutoff column is descriptive and is not required for a continuation test. Correct both requires alignment in both intervals. A transfer is a likelihood decision before inspecting the true grouping. A correct transfer also requires agreement with the planted grouping. The last column counts dependent views.

| H-G case | Old prefix cutoff | Correct prefix | Correct both | Transfers | Correct transfers | Correct views /96 |
|---|---:|---:|---:|---:|---:|---:|
| Binary | 14 | 23 | 20 | 20 | 20 | 83 |
| M0 | 3 | 17 | 15 | 15 | 15 | 77 |
| M2 | 1 | 11 | 11 | 11 | 11 | 71 |
| Uniform | 0 | 5 | 5 | 5 | 5 | 54 |

The prefix itself imposes a ceiling. Even perfect continuation of every correct Uniform prefix could give at most five successes under the locked criterion. A boundary fix alone cannot bring this readout to threshold. In M2 two views and in Uniform one view cleared the forecast criterion despite a wrong prefix. None counted as a correct detection.

Paired successes use the same sources and continuation measurements.

| Case | H-G and P | H-G alone | P alone | Neither |
|---|---:|---:|---:|---:|
| Binary | 20 | 0 | 1 | 3 |
| M0 | 15 | 0 | 6 | 3 |
| M2 | 11 | 0 | 10 | 3 |
| Uniform | 5 | 0 | 16 | 3 |

### Why control calls disappear

These are any-view calls at the old prefix cutoff and at the new transfer criterion. The columns describe distinct decisions on the same draws. The initial interval in Flip is intentionally identical to Binary.

| Control | H-G prefix → transfer | P prefix → transfer | Oracle prefix → transfer |
|---|---:|---:|---:|
| Random | 6 → 0 | 0 → 0 | 0 → 0 |
| Drift | 1 → 0 | 0 → 0 | 0 → 0 |
| Wave | 2 → 0 | 3 → 0 | 3 → 0 |
| Spin | 14 → 0 | 24 → 0 | 24 → 0 |
| Noise | 0 → 0 | 0 → 0 | 0 → 0 |
| Flip | 24 → 0 | 24 → 0 | 24 → 0 |

A comparison only with independent fair signs would have credited 65 H-G views on Spin and six on Wave. Each of these views fell short against both an alternative offset of the same grouping and the continuous phase predictor. The two checks overlap here. Their separate necessity cannot be inferred. Drift also illustrates the role of the other competitors.

| Case | Eligible views | Beat fair | Failed shift | Failed Wave | Failed both | Failed other only | Transfers |
|---|---:|---:|---:|---:|---:|---:|---:|
| Binary | 96 | 83 | 0 | 0 | 0 | 0 | 83 |
| M0 | 96 | 77 | 0 | 0 | 0 | 0 | 77 |
| M2 | 96 | 73 | 0 | 0 | 0 | 0 | 73 |
| Uniform | 96 | 55 | 0 | 0 | 0 | 0 | 55 |
| Random | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| Drift | 96 | 15 | 11 | 0 | 0 | 4 | 0 |
| Wave | 96 | 6 | 6 | 6 | 6 | 0 | 0 |
| Spin | 96 | 65 | 65 | 65 | 65 | 0 | 0 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Flip | 96 | 0 | 0 | 0 | 0 | 0 | 0 |

All failures in this table are among views beating fair signs by the prescribed margin. Both single-rival columns include the intersection. Other only means that both of these comparisons passed and at least one other comparison failed.

[Stage counts and margins](s38-summary.csv) · [Gates](s38-gates.csv) · [Paired counts](s38-pairs.csv) · [Measurement audit](s38-measurement.csv)

## Post-lock diagnosis of the 10 s handoff

The bridge and future detector had excellent matched-sign accuracy on positives. For each positive case it matched 787 of 794 bridge events and 3,220 of 3,222 future events over the receiver lists. There were four extra bridge peaks and seven extra future peaks, with zero sign errors among matches. Region-by-region matching can miss an important problem at the seam.

[Tracing the sequences](s38_alignment.py) after scoring showed that the last prefix peak and first bridge peak can correspond to the same physical impulse. The separate searches each accept a peak at their edge. Counting it twice advances the inferred position by one for every later pulse. The continuation signs can be correct while every complete group is misplaced.

| Positive views with correct prefixes | Total | Correct transfers, no duplicate | Failed transfers, one duplicate |
|---|---:|---:|---:|
| H-G | 322 | 285 | 37 |
| P | 384 | 336 | 48 |

All these failures come from the same three draws across methods, cases and receiver views. Every matched later event in those failed views was shifted by one place modulo three and future group F1 was zero. The 37 and 48 counts are dependent observations of three timing configurations. Treat the draw as the independent trial.

[Examples from Binary, view A](s38-edges.csv) place the true centers at −2.000, −2.4375 and +0.750 ms relative to 10 s in draws 3, 12 and 19. In all three H-G places the last peak at −5.170 ms and the bridge detector places the first at 0 ms. No peak was removed and no score was recomputed with amended boundaries. A prospective handoff test needs fresh signals, one fixed decision for a pair of nearby peaks and a check that genuine nearby events survive. Prefix errors require separate investigation.

## Reproduction and stopping

- The [manufactured preflight](s38_preflight.py) checked 18 paths and 931 comparisons with maximum absolute discrepancy below 4.6e−13. Four engineering encodes preceded the study. The 960 input entries comprise 864 distinct waveforms and 96 planned Binary/Flip aliases. The prior input inventory was checked through S37. Every alias pair had exactly equal candidate fields. GPU collection took 501.782 s.
- [Independent replay](s38_replay.py) checked 5,520 training reference frames, all 960 input hashes and the 480 continuation receiver lists. The two phase implementations agreed in [independent verification](s38_check.py) for all 3,840 blind choices and 240 Oracle choices. The largest absolute discrepancy among 85,680 log scores was 1.279e−13, below the fixed 1e−8 tolerance. All decision and alignment checks passed. The analysis and file budgets were respected.
- Local verification used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. The verification bundle includes the projected tracks and sealed tables. Run `python -I -B s38_preflight.py`, `python -I -B s38_check.py` and `python -I -B s38_pairs.py` in the extracted directory. For the descriptive trace run `python -I -B s38_alignment.py` and repeat with `--examples`. Re-encoding and complete waveform replay also depend on earlier local inventories, training materials and raw projections. No weights or raw signals accompany this report.
- The failed sensitivity gate stops H-G here. S37 and earlier stops remain in effect. No post-hoc tuning, no field audio and no independent assessment data. W2 and the requirement for an independent, coordinator-held evaluation before any natural interpretation remain open.

### Sealed artifacts

| File | SHA-256 |
|---|---|
| s38-seal.json | `e1c5a57db8308fd25fcac7790ce139c3d963694f19502a2feebb658783cf7795` |
| s38-tracks.npz | `3ac06942ac68dd70d597c96254987cc07a298592b8421c4f4b7525ef30bfc0eb` |
| s38-proposed.json | `2a0821d3b7d462c3a5a6bfd29abf6fd4098917b98ed453687c449faf51024161` |
| s38-forecast-lock.json | `b7886f69c15df1347ac35441e5cf6fd74111aff0c8dfe6eb4a3b9417617c0f20` |
| s38-ledger.json | `f901fa384041d5cd7101552f1942ade8e73a05bfbcc372b9567b90875e0b40a5` |
| s38-truth.csv | `9d59d9a80b4cc7572bbf3f862cf3369105bdd7712a43c46b551660280172d8e1` |
| s38-results.csv | `252e6b14ac5bbc0eece0899857a80c259c164da2f6f1cdd92422bef58f16ae3b` |
| s38-quality.csv | `38f6432460c3e951354d737bd6b006d2180f13ac2d4b76779130503a6c6b7f62` |
| s38-summary.csv | `1b806dbac047be88bde4470237168274aeccc398fe485824d81e35d22755a6d6` |
| s38-gates.csv | `2fee7629c3f80988745bc095c28e1c7df8c23e64900e08266c2346c22de123b1` |
