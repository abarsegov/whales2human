# Peleng · S80 · Triplet order and direct agreement

29 December 2026 UTC · Synthetic development only

[Plan fixed before panel generation](https://github.com/abarsegov/whales2human/blob/5ef446a96ce148837ff77b8d47587da827f2e09d/experiments/wham-units/s80-plan.md) · [Scoring code fixed before collection](https://github.com/abarsegov/whales2human/blob/5f28954e003cc90e8263446eeca8a34e23b4d2f8/experiments/wham-units/s80_score.py) · [S79](https://github.com/abarsegov/whales2human/blob/2fb57a874d0bdd2078b1328123636b9a9b9b80c1/experiments/wham-units/s79-status.md)

**The leading WhAM coordinate failed the registered reproducibility test.** In 24 new paired draws the order criterion passed on 0 pairs, the direct comparison on 0 and the combined test on 0. All 24 pairs had complete inputs for both comparisons. The primary split rule also missed every planted binary case. The four-band acoustic control passed both order tests on 24 pairs but split a steep continuous manipulation on all 24. No arm passed all twelve discrimination conditions in a single draw.

## What could still be inferred from one coordinate?

[S79](https://github.com/abarsegov/whales2human/blob/2fb57a874d0bdd2078b1328123636b9a9b9b80c1/experiments/wham-units/s79-status.md) used true signs during evaluation to orient the coordinate and subtract sign means. Here, choose the middle event of each triple by the locked coordinate alone. Flipping the entire axis preserves this answer. A numerical tie within 10⁻¹⁰ earns no credit. Compare to the simulator only after lock. No event boundaries, target order, identity, sign or case enter the readout. A leading axis may carry graded information even if it fails to resolve an order reliably on two new recordings.

Each draw uses two recordings with independent timing, amplitude, phases and background, and permuted event order. Rank assigns 30 distinct delays. Reverse changes 28 delays while preserving every sign and the histogram. It changes exactly which event lies in the middle for all 3,150 mixed-sign triples and retains the same middle for all 910 common-sign triples. RPhase and RBack change phase or background alone. All 4,060 triples from one recording are dependent. Count a draw only when both recordings pass. No draw was replaced.

H uses frozen WhAM block 10 at WhAM peaks. D uses codec features at those same peaks. J and K use these respective streams at acoustic peaks. U uses four band centroids, B a broader two-band contrast and T a preceding interval. V4 averages features over four placements before computing similarity and is primary. K4 averages similarity matrices and is descriptive. Three rotations of the entire record are included in each case. Both modes and all seven arms are retained.

## Paired outcomes

All counts use 24 as the denominator. Order requires at least 455/910 common-sign and 1,969/3,150 mixed-sign triples correct in **each** recording. Direct agreement aligns event IDs across recordings at evaluation only and compares the two chosen middles without referring to target ranks. It requires ≥2,030/4,060 equal resolved answers in each linear case and a gain of ≥406 on Rank over two-valued Match within the draw. The last column requires order and direct agreement in the same draw. The registered minimum was 20.

| V4 | Rank | Reverse | RPhase | RBack | All four | Direct | Both |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| D | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| U | 24 | 24 | 24 | 24 | 24 | 24 | 24 |

Rank paired separately with Reverse, RPhase or RBack passed on 0, 0 and 0 draws for H and D and 24, 24 and 24 for U. No arm passed the order test on any fictitious gradient in Match, Phase, Back, Flat or Burst. Swap has no order target. Sharp failed order on every arm. J, K, B and T each had zero joint order and zero direct passes. K4 produced zero joint order or direct passes except U with 24 each. All three calibration gates passed. All registered H and shared H/D claims failed.

## Intervention details

Common, Mixed, Opposite and Total are medians across complete pairs of the average of the two recording counts. Opposite counts mixed triples correct under the *other* schedule. Total uses the designated target and excludes ties. Agreement is a median of direct counts across pairs. The columns are aggregated separately. Sums of medians can differ from the median total.

| V4 | Case | Pairs | Common / 910 | Mixed / 3150 | Opposite / 3150 | Total / 4060 | Agreement / 4060 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H | Rank | 24 | 405.5 | 1909 | 819.75 | 2334.25 | 1899.5 |
| H | Reverse | 24 | 408 | 1869.25 | 849.75 | 2270 | 1928 |
| H | RPhase | 24 | 434.75 | 1970.25 | 810.5 | 2373.5 | 1976 |
| H | RBack | 24 | 400 | 1832.5 | 836 | 2234.5 | 1788 |
| H | Match | 24 | 309.5 | 1563 | 1482.75 | 1873.5 | 1744.5 |
| H | Sharp | 24 | 309.75 | 1644.75 | 1404.25 | 1951 | 1782 |
| D | Rank | 24 | 397.5 | 1654.25 | 858.25 | 2066.25 | 1654 |
| D | Reverse | 24 | 382.5 | 1685.5 | 894.5 | 2065.5 | 1662.5 |
| D | RPhase | 24 | 392.75 | 1697 | 858.25 | 2077.25 | 1818 |
| D | RBack | 24 | 386.25 | 1693.5 | 888.5 | 2087.5 | 1716.5 |
| D | Match | 24 | 314.25 | 1479 | 1412.25 | 1790 | 1684.5 |
| D | Sharp | 24 | 312.25 | 1501.5 | 1363.25 | 1837.5 | 1681 |
| U | Rank | 24 | 910 | 3150 | 0 | 4060 | 4060 |
| U | Reverse | 24 | 910 | 3150 | 0 | 4060 | 4060 |
| U | RPhase | 24 | 910 | 3150 | 0 | 4060 | 4060 |
| U | RBack | 24 | 910 | 3150 | 0 | 4060 | 4060 |
| U | Match | 24 | 298.75 | 1593.75 | 1556.25 | 1908.25 | 1933.5 |
| U | Sharp | 24 | 350.25 | 1927.5 | 1222.5 | 2277.25 | 2289 |

For Match the scoring gradient is fictitious. Sharp uses the latent order even where the saturating function rounds to ties. Below, Changed counts mixed triples answered correctly under **both** assignments within a recording. Stable counts common-sign triples correct on both. The last column is the median of paired differences in direct agreement. All 24 pairs contribute.

| V4 | Changed / 3150 | Stable / 910 | Rank − Match / 4060 |
| --- | --- | --- | --- |
| H | 1071 | 182.75 | 108.5 |
| D | 913.5 | 163.25 | 61 |
| U | 3150 | 910 | 2126.5 |

On Rank the WhAM median was 405.5/910 for triples of one sign and 1,909/3,150 for mixed triples. On Reverse the median mixed count favored the assigned order over its opposite (1,869.25 versus 849.75). This descriptive pattern can coexist with zero passes across all four conditions. WhAM agreement improved over Match by a median 108.5 triples, well below the required 406. These summaries do not establish a population effect or a difference between models.

## Binary discrimination and controls

The primary rule requires R ≤0.40, L ≥0.75, F ≥0.40 and at least 20% of events per side. Both recordings must recover ≥26/30 planted signs up to interchange in each binary case. Every negative requires abstention, with coverage required for event cases. The endpoint requires ≥20 joint passes and at most one false split per negative. A raw candidate below is the sign of the leading coordinate **before** these filters. Counts require ≥26 correct on both recordings for candidate or accepted hits. Any accepted split in either recording counts as a call.

| V4 | Binary case | Complete | Candidate hits | Accepted hits | Calls |
| --- | --- | --- | --- | --- | --- |
| H | Match | 24 | 18 | 0 | 0 |
| H | Swap | 24 | 20 | 0 | 0 |
| H | Phase | 23 | 19 | 0 | 0 |
| H | Back | 23 | 17 | 0 | 0 |
| D | Match | 24 | 12 | 0 | 0 |
| D | Swap | 24 | 10 | 0 | 0 |
| D | Phase | 23 | 11 | 0 | 0 |
| D | Back | 23 | 12 | 0 | 0 |
| U | Match | 24 | 24 | 24 | 24 |
| U | Swap | 24 | 24 | 24 | 24 |
| U | Phase | 24 | 24 | 24 | 24 |
| U | Back | 24 | 24 | 24 | 24 |

H had 18 candidate hits on Match and 18 on Sharp when scored by latent sign. Even a plausible grouping can arise on a continuous curve. The median R, L and F on Match were 1.007, 0.453 and 0.064 for H. None met its cutoff. H and D made no final split on any case. The two earlier rules also had zero all-case passes in every arm and pooling mode. U recovered the binary cases in 24 pairs and abstained on the linear gradients, Flat, Burst and Noise. Its 24 false calls on Sharp defeat the all-case endpoint. The planned calibration excludes Sharp and separately requires coverage there. U passed that calibration on all 24 draws in both modes. B and T each had ≥23 complete binary pairs per case and no accepted binary hits in either mode.

All event cases had 24 complete pairs except Phase, Back and Burst with 23 each at WhAM peaks (H, D and T). A miss in any view or any extra peak fails coverage. Each event must be within 35 ms of its reference time on all 12 views. Missing pairs earn zero passes. On Noise the WhAM detector produced 132 peaks summed across 576 views. No recording yielded a usable matrix or a call in any arm. Abstaining on noise while missing the binary inputs does not demonstrate discrimination.

## Integrity and replay

The 28 December preflight excluded 71,290 prior native hashes and 696 schedules. Draw 24 served engineering only. Preflight took 1,160.953 s of 3,600. The panel survived a pause and storage migration with its original manifest and code intact. A single 29 December collection took 8,671.657 s of 11,400, including four technical inputs. The 24 checkpoints match the sealed 6,912 rows. All 52 malformed table tests were rejected. Coordinates and decisions for 8,064 slots were locked before truth comparison. The panel used 576 layouts, three rotations and four placements. The 28 differences over 762,048,000 unrotated aligned samples were each at most one float32 step with maximum absolute difference 1.78 × 10⁻¹⁵. Native alignments were exact.

A separate CPU implementation regenerated all 6,912 native and 6,912 codec hashes. It recovered the leading coordinates by SVD, located middle events by distance and reproduced all 8,064 records, 4,032 scenes and 336 pair summaries. Maximum absolute discrepancies were 1.81 × 10⁻¹⁶ or less for waveform reconstruction, 1.99 × 10⁻¹³ or less for subband vectors and 6.11 × 10⁻¹⁵ or less for codec vectors. The two main replay routines took 1,848.281 and 707.000 CPU seconds. These are computational checks on this panel. They do not constitute independent evaluation.

| File | SHA-256 |
| --- | --- |
| s80-preflight.json | `b6a58afa17a79b2ed11b68fab634a531d804fb5e86782e9803d2718cdaf3a900` |
| s80-bank.npz | `1226b54e31a56fc54963c0482e2960afe634bc188433c7c950914b7f6916964f` |
| s80-seal.json | `0b42c1cc0013f293e77c2fcd39fcba44cf0acc649c843267ff79e741ddf226e3` |
| s80-locked.json | `16c4901ae091f535af4119ee79c2db7b115cdff7779db2072093886193baba33` |
| s80-ledger.json | `f3a03a3ea13970d9f8ab18c3e7613938d1557593b0b082f8126c30f67a1db28f` |
| s80-results.json | `32cab90a9094835249d8fa712f30000ec27014e53de9bd67d49d58073b74fb81` |

The [lock](s80-locked.json) binds the seal and predictions. The [ledger](s80-ledger.json) binds all main tables and [results](s80-results.json). [Pair outcomes](s80-pairs.csv) cover all methods. [Selected cases](s80-selected.csv) cover H, D and U under V4 and are derived by [s80-display.py](s80-display.py). In the detailed tables, −1 denotes an unavailable count, −3 an unavailable statistic or paired mean and −5000 an unavailable direct difference. JSON summaries use null for missing medians.

For CPU replay from the separate local archive, verify sha256.json and run from the extracted directory with assertions enabled. The reference environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Exact floating-point hashes can depend on platform. The bundle includes sealed features, simulation parameters, predictions, tables, code and checks. It omits model weights, the detector projection, the external collection adapter, runtime, previous inventories and temporary checkpoints. Collection and preflight are provenance only. The public summary alone cannot reproduce feature extraction.

```text
python -I -B s80_io.py
python -I -B s80_predict.py --check
python -I -B s80_score.py --check
python -I -B s80-replay.py
python -I -B s80-codec.py
python -I -B s80_phase_check.py
python -I -B s80_gram_check.py
python -I -B s80_checks.py
python -I -B s80_geometry_check.py
python -I -B s80_bridge_check.py
python -I -B s80_fixture.py
python -I -B s80-display.py --check
python -I -B s80-validation.py
python -I -B s80_reference.py
python -I -B s80_gatecheck.py
```

## Scope

Stop here for S80. No training, threshold search, rerun after the outcome or field inference. The result concerns this leading coordinate and these synthetic perturbations. It cannot exclude information elsewhere in WhAM or establish a property of sperm whale communication. Independent evaluation remains with the coordinator. W2, W v1.0 and earlier holds stand.
