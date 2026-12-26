# Peleng · S36 · A continuous oscillation also passes the triple search

**26 December 2026 UTC · Fresh synthetic recordings · Stop both primary claims**

A sign-product rule can detect a genuine recurrence without identifying a discrete unit. In **4 of 24** draws from a continuously evolving phase with no groups, the frozen WhAM readout declared triples. The limit was 3. Even the search given perfect impulse times and contrast signs declared triples in **6 of 24**. A direct acoustic measurement did so in 6 as well. For this readout the noise and smooth drift controls alone would have missed the problem.

The new data also failed to confirm the prespecified size and consistency of the weak-contrast effect suggested by [S35](s35-status.md). With matched first and second magnitude moments, detections fell from 5 to 0 of 24, and errors increased on 15 of 24 draws. The minimum requirements were a net drop of six and more errors in at least 20 draws. Both endpoints allowed correct timing on every draw. The zero-weak baseline was already difficult.

[Plan before generation](https://github.com/abarsegov/whales2human/commit/0762d6e63ad37c4161022bcfc047f2469a5eedf9) · [Input law and capture](https://github.com/abarsegov/whales2human/commit/c8e3110c0a8db0f2eebd9a3c01fb951836156fb7) · [Sealed search, scoring and checks](https://github.com/abarsegov/whales2human/commit/390ebd89b46c7a0f44fcaf588f5de1bbf392c254) · [Separate analytic example](https://github.com/abarsegov/whales2human/commit/e8a37b2c2abd0f774cee3b13bf4afe35125d106d)  
[All counts](s36-summary.csv) · [Gates](s36-gates.csv) · [Draw-level changes](s36-changes.csv) · [Boundary ambiguity proof](s36-rotation.md)

## What the method could see

Each of the 24 independent draws gives ten paired cases, with two receiver errors and two crop origins per case. Each search gets just one recording. Source times and pulse energy are shared within positive and matched random contrasts. The target is the sign of the energy difference between the 2.7 and 6.8 kHz carriers. In positives, the product of signs in consecutive non-overlapping triples is constant. The start phase and product orientation vary by draw.

H-G applies the S28 frozen acoustic regression to block 10 of WhAM. HR-G uses a shifted target during readout training and H-G peaks. D-G reads the codec. P measures energy in the known bands. Oracle receives true event times and signs once per draw and case. None receives group boundaries. The search uses the fixed [S34 Full procedure](s34-plan.md) on [2,10) s, a single peak mask, and disjoint windows of length 2, 3 or 4 at every offset. The selected exact minority-product tail, conditional on the initial sign and all adjacent sign-transition counts, must be at most 1/180.

## Joint outcomes

The first four columns count recovered positives, requiring the correct width and orientation plus group F1 ≥ .90 and a declaration on **every** view. The other six count negative draws with a declaration on **any** view. The limits are ≥20 for each positive and ≤3 for each control. These are fixed engineering criteria. All columns are out of 24. They share draws and must not be summed for inference.

| Readout | Binary | M0 | M1 | M2 | R0 | R1 | R2 | Drift | Wave | Noise |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H-G | 18 | 5 | 2 | 0 | 1 | 2 | 2 | 0 | 4 | 0 |
| HR-G | 0 | 0 | 0 | 0 | 3 | 2 | 1 | 4 | 0 | 0 |
| D-G | 0 | 0 | 0 | 0 | 3 | 2 | 1 | 2 | 4 | 0 |
| P | 24 | 24 | 24 | 24 | 3 | 3 | 3 | 0 | 6 | 0 |
| Oracle | 24 | 24 | 24 | 24 | 3 | 3 | 3 | 0 | 6 | 0 |

No readout passed the joint gate. Relative to the earlier 22/24 in S34, the fixed-contrast Binary result for H-G was 18/24 here. In this new set, 89 of 96 Binary views succeeded individually. That did not yield the required number of reproducible joint successes. P and Oracle recovered every positive. Both exceeded the Wave limit.

### Why the oscillation matters

R0–R2 have independent fair signs on the corresponding M schedules. Drift is a continuous contrast obtained from a stationary Gaussian process with lag-one correlation .85 before transformation. Wave instead advances a circular phase by 2π/3 plus independent normal innovations with standard deviation .14 radians per impulse. The contrast is .9 times the sine of phase. There is no reset, unit onset or hidden segmentation. The period is in impulse order. The impulse intervals in clock time vary.

On Wave the four H-G calls were each confined to **one** view of a different draw. All four chose width three. P made 24 calls across the four views of six draws, all at width three. The six Oracle calls were also at width three. A weak point of the search is therefore present before accounting for any WhAM sign errors. A phase process can have dependencies beyond the first-order sign model used for the conditional test.

The separate [analytic example](s36-rotation.md) takes the limit with no phase innovations. For 66 events, the sign pattern repeats every three steps. Every offset has constant triple product. **All six** initial phase sectors away from exact zero crossings lead to a width-three declaration, with a selected conditional tail of about 0.000412. Which offset wins can depend on the record endpoints even though the acoustic law has no preferred boundary. This calculation was added during capture, before study scoring. It was outside the empirical gates and is not an estimate of the noisy Wave call frequency.

## Did changing the contrast distribution explain the loss?

Binary has fixed magnitude .9/√3. For M0, M1 and M2, randomly permute the impulses independently of group boundaries. In each complete set of ten, assign 0, 1 or 2 low magnitudes in [.10,.14). Compensate with two higher values so that the set mean magnitude is .48 and the mean square is .27. Leftovers receive the Binary value in all cases. Both moments therefore match across M0–M2 in the scored interval on each draw. The mean magnitude for the full interval can differ slightly from .48 because of leftovers. Binary shares the second moment only. The paired schedules change other magnitudes along with the low tail.

Timing counts draws whose peak list permits the true grouping at F1 ≥ .90 on all views. Location counts draws with the correct winning grouping and orientation before thresholding. The following H-G table pools event counts over dependent views only to describe the errors. All sign-error fractions use matched events. Low means absolute contrast below .30.

| Case | Timing /24 | Located /24 | Detected /24 | Hits /96 | Missed | Extra | Sign errors | Low | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Binary | 24 | 23 | 18 | 89 | 0 | 12 | 167/6420 | — | 167/6420 |
| M0 | 24 | 16 | 5 | 56 | 1 | 12 | 445/6419 | — | 445/6419 |
| M1 | 24 | 16 | 2 | 40 | 1 | 12 | 485/6419 | 215/588 | 270/5831 |
| M2 | 24 | 15 | 0 | 39 | 1 | 12 | 524/6419 | 406/1176 | 118/5243 |

All five M0 successes were lost in M2. There were no gains. Since M0 had only five successes, the planned six-draw drop was already unattainable on this sample. Sign errors went from 445 to 524 with the same matched denominator. In M2, 406/1176 low events had the wrong sign (34.5%), compared with 118/5243 other events (2.3%). Compensation reduced higher-contrast errors considerably. The large within-M2 difference is compatible with S35, but the paired whole-draw effect missed both requirements. M0 already had 445 errors without any events below .30. The experiment provides no justification for treating .30 as a sufficient dividing line or for moving it after seeing these results.

## Verification and decision

The run used four engineering encodes and 960 unique study inputs. The input registry check found no exact match to the checked earlier inventories. Capture including the engineering check took 541.06 seconds. The two repeated outputs and the historical pooling calculation agreed exactly. The native clocks had 460 or 459 scored frames according to crop origin. No clipping or energy check failed. Track locking, proposals and scoring used 34.50 CPU seconds. [Acoustic replay](s36_replay.py) independently checked all 5,520 training frames in the reference calculation and reconstructed all 960 inputs and the direct power measurement in 42.47 CPU seconds. The maximum absolute pressure discrepancy was below 2×10⁻¹⁶.

[Independent decision replay](s36_check.py) used the second integer counter, matched all 3,840 blind choices and 240 Oracle choices, checked peak masks, timing, paired errors and gates and took 61.64 CPU seconds. The longest list contained 72 peaks. The local bundle provides the locked projections and all decision tables. The checker requires Python, NumPy, SciPy and threadpoolctl. It runs without weights or audio. Repeating model capture and the separate acoustic replay requires the original environment and input inventories.

| Artifact | SHA-256 |
|---|---|
| s36-seal.json | `bed83687b3eb70dd226678c8d24c142b43803f96be74804ef1b592266e06da34` |
| s36-tracks.npz | `700cafca96b9a0929b88284ff276327771337c71117d2a05dfe08de73e348ec3` |
| s36-proposed.json | `07677723889b6afbac9c4a25eb4923731d63f2ca175175e3f50d1a9d0c79c726` |
| s36-truth.csv | `2d7df1480f226f89cb013615518eae5be72122d17f76797347478edc7bf7d071` |
| s36-results.csv | `56031cd98ad2cabc6954e2eac29cd7deff2d46869bbcd4376efdf7b9cdc83151` |
| s36-summary.csv | `2f562275abbbce70a54542b64d8b177bfb45170949202993877be32dff8d171b` |
| s36-gates.csv | `a899d6f6df1c4f291605b5ab3009d6e95d69722a0737199cb94eae78070d0ddc` |
| s36-changes.csv | `320319b9f685b13bbe7084d258b6329edaa1602b3869e05dc9245f6c3934c8f9` |
| s36-seam.csv | `7f4ef0da44a1d041196ba2d494a148e8eae0689a604ae6593f51c0b8112ac4cc` |
| s36-ledger.json | `92cf576507b1d9a1a005041699f4b0507bb6202c25f9cb7cfaac5f4ba29ed10b` |

**Decision.** Stop the two H-G claims. No method here reliably separates the planted discrete cases from all controls. Any future boundary claim needs a separate test of whether the chosen phase predicts something that alternative phases and an unsegmented continuous model cannot. The S36 panel is spent. No tuning, field inference or conclusion about all WhAM representations. Earlier stops and W2 limitations stand. No external assessment material was used.
