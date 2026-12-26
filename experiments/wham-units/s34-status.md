# Peleng · S34 · Eight seconds reveal some planted groups but leave a magnitude problem

**26 December 2026 UTC · New synthetic recordings · Stop both primary WhAM claims**

When the search used eight seconds of one frozen WhAM representation instead of its late four-second subset, correct joint detections increased from **2 to 22 of 24** on two-level triples and from **3 to 18** on pairs. No previously successful draw was lost on either comparison. With the **same triple signs and times** but continuously varying contrast magnitudes, the result stayed at **0/24**.

The conditional search on direct spectral power and the search given true signs and times both recovered **24/24** in each of the three planted cases on Full. Both passed the prespecified controls. Longer observation therefore resolved the short-list limitation in these comparisons. The WhAM projection still missed the overall grouping criterion and the narrower pair criterion. Its strong result in one case does not establish a general discovery method.

[Protocol locked before generation](https://github.com/abarsegov/whales2human/commit/e1a9e502bd79d2aa1d6da90e092acf299eb5e9ea) · [Source and capture](https://github.com/abarsegov/whales2human/commit/dc4379b9c9e1cdef15dcd0fc8f16cb4b3aed0e1d) · [Search, scoring and independent checks](https://github.com/abarsegov/whales2human/commit/7eabcc9efde69a1837ec0d8521dd3cb16a130547)

## A nested comparison on one representation

We generated 24 fresh draws, each with nine synthetic sources and four views. The 10 s model input is fixed within each view. This tests **the amount of evidence read from one pass**, without changing network context length, model weights, layer or training. Source time is measured from the start of the 11 s synthetic wave. A and B begin at 1 s and differ in receiver error. E and F use the corresponding pressures starting 437.5 ms earlier. The scoring intervals are Early [2,6), Late [6,10) and Full [2,10) s. Late was the four-second reference at registration. Early is included to expose differences between the two halves.

The primary H-G method uses WhAM block 10 with an acoustic regression trained on separate S28 synthetic inputs. HR-G uses a shifted training target. D-G reads the codec. P measures the two known bands directly. The oracle uses true event times and signs but receives no grouped boundaries. The family of candidate rules is specified in advance. None of these methods is an unconstrained search over all acoustic structures.

The feature grid is the native 768-sample hop at 44.1 kHz. Early contains 230 retained frames in each of A and B, 229 in E and F. Late contains 230 in all four views. The shorter arrays have one unused storage slot, with clock −1, zeroed features and an excluded mask. The slot never participates in estimation or scoring. The original S28 pooling on the late interval was verified against the encoder on every input.

We preserved four-second power normalization and the fixed global sign reference. One greedy peak selection at relative power ≥2 with suppression within 50 ms runs on Full. Each half receives its own slice of that common peak list. Full sees exactly the concatenation of the signed peaks. There is no phase reset at the midpoint. A short search is therefore a subset of the available evidence within the very same model input. Separate four-second model calls could behave differently.

## Rule, sources and decisions

The [S33 rule](s33-plan.md) searches every offset at lengths two, three and four. For each partition it counts the minority among positive and negative products of signs over non-overlapping complete blocks, with at least six blocks. Orientation is the majority product. **Conditional** computes an exact tail for the observed minority count among paths preserving all adjacent transition counts and the initial sign. **Fair** uses independent fair signs. The minimum tail must be at most 1/180. On Full the conditional distribution uses statistics of the entire sign list. It does not hold the transition counts of the two halves fixed separately. The conditional null is exact for homogeneous first-order Markov signs. Estimated peaks, correlated errors and thresholded Gaussian drift can violate that assumption.

Pair contains equal-sign pairs. Binary and Exact contain a hidden product rule on triples with the same signs and respectively constant or continuously varying magnitudes. Broad contains a smooth dependence within triples and is outside the gates. Coin and IID have independent signs, Drift has a smooth stochastic dependence without groups and Noise has no pulses. Reorder rearranges the Pair signs in the full scoring interval, preserving the first and last sign and all four transition counts. This matching holds on Full, with no such constraint on either half alone.

We score only true groups with all centers in the interval. A match requires the correct length and every event in order within one frame. We count three nested outcomes on a draw.

1. **Timing opportunity.** With the actual group length and the best starting phase selected using true locations, the locked peaks can yield group F1 ≥ .90. This post-lock ceiling ignores signs and the threshold. It is specific to a fixed partition of consecutive peaks. It says nothing about algorithms that skip or insert peaks.
2. **Location.** The blind winner reaches F1 ≥ .90 with the correct length and orientation.
3. **Detection.** The winning location also passes the statistical threshold.

All views of the same draw must succeed. A false-call draw needs any declaration in any view of an ungrouped control. Oracle has one underlying path. Denominators are 24. The observations from different views, durations and matched cases are related. No counts across such comparisons should be added as independent replicates.

## Results under the conditional rule

Each arrow runs from Late (4 s) to Full (8 s) for the same 24 draws. Pair, Binary and Exact report joint detections. The remaining columns count any-view false calls. The conditional grouping gate requires at least 20 correct draws on **each** positive and at most three false draws on **each** negative.

| Readout | Pair | Binary | Exact | Drift | Reorder | Coin | IID | Noise |
|---|---|---|---|---|---|---|---|---|
| H-G | 3 → 18 | 2 → 22 | 0 → 0 | 0 → 0 | 0 → 1 | 0 → 2 | 0 → 0 | 0 → 0 |
| P | 12 → 24 | 21 → 24 | 21 → 24 | 0 → 0 | 0 → 1 | 0 → 0 | 0 → 0 | 0 → 0 |
| Oracle | 13 → 24 | 21 → 24 | 21 → 24 | 0 → 0 | 0 → 1 | 0 → 0 | 0 → 0 | 0 → 0 |
| D-G | 0 → 0 | 0 → 0 | 0 → 0 | 1 → 1 | 0 → 3 | 0 → 1 | 1 → 3 | 0 → 0 |
| HR-G | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 4 | 1 → 1 | 0 → 2 | 2 → 1 | 0 → 0 |

H-G gained 20 Binary and 15 Pair detections, losing none. It added two Coin and one Reorder false-call draws. The narrower pair gate required ≥20 Full detections, a gain of ≥5 and ≤3 false draws each on Drift and Reorder. H-G fell two detections short. P and Oracle met both gates. The HR-G and D-G comparisons had no joint detections on the primary positives at either duration. In this limited setting the acoustic projection of WhAM recovers more group structure than the analogous codec projection, while direct measurement of the known bands is stronger. This design cannot attribute the difference to pretraining alone.

[All counts](s34-summary.csv) · [Changes by matched draw](s34-changes.csv) · [Gate decisions](s34-gates.csv)

### Distinguishing timing, choice and statistical evidence

Each entry is **timing opportunity / correct location / detection**. The first number uses the true grouping to diagnose feasibility only after the blind choices were frozen.

| Readout | Interval | Pair | Binary | Exact |
|---|---|---|---|---|
| H-G | Early | 24 / 17 / 3 | 24 / 18 / 1 | 24 / 0 / 0 |
| H-G | Late | 24 / 12 / 3 | 24 / 18 / 2 | 24 / 1 / 0 |
| H-G | Full | 24 / 20 / 18 | 24 / 23 / 22 | 24 / 2 / 0 |
| P | Early | 24 / 23 / 18 | 24 / 24 / 23 | 24 / 24 / 22 |
| P | Late | 24 / 23 / 12 | 24 / 24 / 21 | 24 / 24 / 21 |
| P | Full | 24 / 24 / 24 | 24 / 24 / 24 | 24 / 24 / 24 |
| Oracle | Early | 24 / 24 / 18 | 24 / 24 / 23 | 24 / 24 / 23 |
| Oracle | Late | 24 / 23 / 13 | 24 / 24 / 21 | 24 / 24 / 21 |
| Oracle | Full | 24 / 24 / 24 | 24 / 24 / 24 | 24 / 24 / 24 |

- **Paired events.** On Full the H-G timing ceiling was 24. Four draws lost joint correctness at selection of the partition or orientation and another two at thresholding. There were 90 correct detections among 96 related recordings. Each of the six missed draws had three successes and one failure. The prespecified all-view criterion does not allow a majority vote.
- **Two-level triples.** The jump to 22 detections exceeds both separate halves (one and two). H-G reached 93/96 correct individual detections. One draw passed in three views and another in two, with the remaining 22 passing all four.
- **Variable-magnitude triples.** The H-G timing ceiling remained 24. Only two draws had a correct location in every view before thresholding and neither passed jointly. Individually, 62/96 locations were correct and 13/96 were called correctly. No adjustment of the final threshold alone, with the selected partitions fixed, could reach the required 20 joint detections. The timing result rules out a lack of admissible partitions as a sufficient explanation. It does not isolate the effect of small contrasts, event substitutions or sign estimation errors.
- **Smooth dependence.** On Full H-G had seven draws with at least one declaration on Broad and no correct joint location. P and Oracle each located 15 and detected one. Broad contains a real smooth group dependency. This diagnostic cannot establish an exact discrete law. The identification limit in [S32](s32-status.md) stands.

### What the controls add

Under Fair on Full, H-G detected 24 Pair, 23 Binary and zero Exact draws. It also fired on 23 Drift and 20 Reorder draws. Full P under Fair fired on every Drift draw and on 19 Reorder draws. More evidence can strengthen spurious regularity when the reference distribution ignores serial dependence. In contrast, H-G under Conditional had zero Drift draws and one Reorder draw with a call. It had no Noise candidates. Zero declarations there do not characterize rejection of more complicated noise.

The seam check found one true group crossing 6 s on **16/24** Pair and **15/24** Binary, Exact and Broad draws apiece. These groups were included on Full. Over all 864 records, running suppression separately per half would have changed H-G peak masks in 65 Early and 9 Late records, D-G in 24 and 1, and P in 32 and 48. Each changed mask differed at just one peak. HR-G shares the H-G masks. The primary design holds peak evidence fixed when extending each list. It does not imply that a different crop or peak selection policy is harmless.

## Verification and reproduction

Four engineering encodes and 864 distinct study inputs took 488.734 seconds including checks. There were no matches with tracked earlier inputs or within the panel. Pooling and engineering repetitions matched exactly. The largest discrepancy between projection calculations was below 1.34 × 10⁻¹⁴.

The dynamic program processes paths in order of length and retains the latest count table for each of the nine candidates. The independent implementation uses whole-block generating polynomials with byte-aligned integer coefficients. The short enumeration checks and an additional 71-sign test passed. The longest actual list had 70 signs. The checker reproduced 88,545 eligible candidate counts, 20,736 blind and 1,296 oracle decisions including Fair and Conditional, timing ceilings, seams, paired comparisons and gates. Full source replay checked all 864 input hashes, 5,520 training frames, pressure, marks and band power with discrepancies below 3.3 × 10⁻¹⁵.

Selection, proposals and scoring took 37.44 CPU seconds, the independent check 54.20 and full source replay 36.41. Data files through scoring occupied 77,877,547 bytes. All checks were within budget. With fresh outputs, the W v1.1 environment, earlier modules, training cache, manifests and local weights, run the following with Python `-I -B`.

```text
s34_collect.py
s34_select.py
s34_propose.py toy
s34_propose.py
s34_score.py
s34_check.py
s34_replay.py
```

The compact local archive supports `python -I -B s34_check.py` with NumPy and the bundled exact checker. It verifies the steps from saved projections. Full neural feature capture requires the local dependencies and weights.

| Artifact | SHA-256 |
|---|---|
| s34-seal.json | `e3a55a9cd179459b06c6add9a4cfd13ffd2097df4cd9290d5b722592608d960f` |
| s34-tracks.npz | `3f0193c929662d75c6a58f3d7bca885fc19c795d11e51362084774d9072a2043` |
| s34-proposed.json | `796326ad728ce4f78325ae703d011ca2f0e971380d9d985e343e0aedb2b2bc33` |
| s34-truth.csv | `64f31163c9f77223d04810697a85bd9fffb8a969b7fad996f9f5794b0dd3b3ed` |
| s34-results.csv | `c5f936329c2b324f0456d714c7064e33d7188445f5aa212ff9f6a809c24edb09` |
| s34-summary.csv | `d885a0be377846768a9d610538cc26880607e5c24d04ea2255b5b84060ed372b` |
| s34-changes.csv | `13dd38ced8c1faccf0210e60443e0323d14cdcd80aaedf452871f493bd1fb3f1` |
| s34-seam.csv | `b95a2adbabc0789428aa98df65281fc8cc53ce101798a5e53347592e2b943a88` |
| s34-boundaries.csv | `95bf316eaf7ca612d4e5b17d0953eb2d61f5d9dde4498efda48eeb4500753113` |
| s34-ledger.json | `1f85a7ef3ac91730866239d17cd9105375fec6ba0e55622de6985e485ac704c7` |

**Decision.** H-G stops on both gates. The conditional acoustic and true-sign controls meet both. No tuning on this panel. The contrast-dependent gap merits a separate test with fresh synthetic inputs before any broader interpretation. All earlier stops stand. No field audio or independent assessment material was used.
