# Peleng · S78 · Recovering a delay sign does not establish two types

28 December 2026 UTC · Synthetic development only · [Registered plan](https://github.com/abarsegov/whales2human/blob/56b534ca2ff896045ad5b30acbcd0233a82b785c/experiments/wham-units/s78-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/tree/5b2bed8085f971b8b802c87830e3972c754d8b7d/experiments/wham-units)

**The primary test failed in all 24 draws.** The leading direction of frozen WhAM block 10 tracked the sign of a four-band delay in both discrete conditions. The same direction tracked signs on a steep, smoothly saturating curve almost as often. The full rule abstained even on the two planted types. A matched acoustic measurement found both types but split the steep continuum every time. In that control the extra gap requirement removed false splits on the gentler curve.

## What counted

Each draw supplied two recordings with different timing, order, phase, amplitude and background. Each recording supplied nine paired conditions, four placements and three phase rotations. The readout had neither source times nor type labels. It detected events and locked decisions before evaluation. The 5,184 inputs yield **24** comparisons. Views, events, conditions and receivers do not supply additional independent replicates.

X uses two signed delays of magnitude 5 ms. Match uses two of magnitude about 2.885 ms. Rank is linear. Smooth and Sharp apply tanh(πu) and tanh(8πu) to the same 30 midpoints. The latter three have the same sign assignment and mean squared delay as Match. Ring varies direction at fixed radius. Flat has one delay, Burst has random-phase transients and Noise has energy-matched background alone. Sharp comes from a continuous function on a finite grid. Its tails round to ties, leaving 24 distinct values in float64, compared with 30 for Smooth. A gap can be large simply because the central part of the curve is sparsely sampled.

A candidate recovers signs when at least 26 of 30 positions agree after label exchange **in each recording**. This measures sensitivity to the sign of the imposed parameter. Only X and Match have true binary labels. A successful draw requires correct final decisions on both of these and no splits on the other seven. A single split in either recording counts against specificity. The target was at least 20 successful draws and at most one false-split draw for each negative condition.

## Candidate and decision

The primary H V4 uses WhAM peaks and averages event vectors across placements before forming a similarity matrix. D uses codec vectors at the same peaks. J and K use the corresponding features at acoustic peaks. U measures relative time centroids in the four planted bands, B uses a two-band delay and T uses the preceding interval. K4 averages similarity matrices instead of vectors. Each mode pools over the three rotations.

| V4 feature stream | X sign | Match sign | Rank sign | Smooth sign | Sharp sign | Joint, eight¹ | Joint, nine |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H · WhAM | 24 | 20 | 4 | 9 | 19 | 0 | 0 |
| D · Codec | 24 | 9 | 0 | 4 | 10 | 0 | 0 |
| J · WhAM at acoustic peaks | 24 | 15 | 1 | 6 | 13 | 0 | 0 |
| K · Codec at acoustic peaks | 24 | 5 | 0 | 2 | 6 | 0 | 0 |
| U · Four bands | 24 | 24 | 24 | 24 | 24 | 24 | 0 |
| B · Two bands | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T · Previous interval | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

¹ Excluding Sharp was prespecified for calibration and diagnosis only. Every entry counts paired draws out of 24. With K4, H, D, J and K reached the sign threshold in zero pairs for every signed condition. U, B and T had the same counts as in the table. H and U met the two-condition sign criterion with V4. The H vs D difference is descriptive. No formal superiority test was registered.

Coverage was complete for all event conditions in every arm and mode. Across the 576 Noise inputs, the WhAM detector returned 110 peaks in total, the acoustic detector zero. No Noise matrix was usable and no rule called two types on Noise. Abstention there provides little evidence of selectivity given the missed positives. All nine-condition joint counts were zero for the primary rule, geometry alone and the S76 largest-gap rule. Primary wins and losses against geometry were both zero. Calibration passed in both pooling modes under the registered definition. U passed all eight calibration conditions in every draw with full Sharp coverage. Neither B nor T recovered either planted split.

## Where the rule stopped

The geometric rule requires a small radial statistic R ≤ 0.40, a dominant direction L ≥ 0.75 and at least 20% of events on each side. The extra criterion requires a gap across zero occupying F ≥ 0.40 of the coordinate range. Statistics below are medians of within-draw means. Thresholds apply to recordings separately.

| Condition | H R | H L | H F | U F | H split before → after F | U split before → after F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| X | 0.515 | 0.767 | 0.238 | 0.983 | 8 → 0 | 24 → 24 |
| Match | 1.101 | 0.481 | 0.060 | 0.971 | 0 → 0 | 24 → 24 |
| Rank | 2.063 | 0.417 | 0.037 | 0.035 | 0 → 0 | 0 → 0 |
| Smooth | 1.195 | 0.451 | 0.064 | 0.105 | 0 → 0 | 24 → 0 |
| Sharp | 1.120 | 0.480 | 0.060 | 0.678 | 0 → 0 | 24 → 24 |
| Ring | 1.030 | 0.529 | 0.048 | 0.054 | 0 → 0 | 0 → 0 |
| Flat | 1.044 | 0.279 | 0.033 | 0.030 | 0 → 0 | 0 → 0 |
| Burst | 1.578 | 0.271 | 0.037 | 0.040 | 0 → 0 | 0 → 0 |

Counts in the last columns record any split in the pair. H and D V4 had no geometry false splits to remove or retain on Smooth or Sharp. For U the added requirement removed all 24 on Smooth and retained all 24 on Sharp in each pooling mode. U was designed for these exact bands. Even its sensitivity and the larger gap under Match than Sharp did not protect the fixed absolute cutoff.

At the level of individual recordings, H recovered all 30 signs on 46 of 48 X recordings. Nine passed geometry. Just one passed F separately, with no overlap. On Match, 44 of 48 reached the sign threshold. On Sharp, 43 did. Neither condition had a single H recording passing R, L or F individually. The difficulty with Match therefore precedes the new interval test. U passed geometry in all 48 recordings for each saturation curve, with zero passing F on Smooth and 48 on Sharp.

| Paired diagnostic | H median | H passes | D median | D passes | U median | U passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R(Rank) − R(Match) ≥ 0.20 | 0.938 | 22 | 0.598 | 12 | 0.797 | 24 |
| L(Match) − L(Ring) ≥ 0.125 | −0.068 | 0 | −0.056 | 0 | 0.514 | 24 |
| F(Match) − F(Smooth) ≥ 0.20 | −0.002 | 0 | 0.015 | 0 | 0.867 | 24 |
| F(Match) − F(Sharp) ≥ 0.20 | −0.006 | 0 | 0.006 | 0 | 0.295 | 24 |

All four V4 contrasts had 24 complete pairs in each listed arm. Differences were taken within recordings before averaging by draw. Both recordings had to pass. H separated the radial spread of a linear gradient from Match. No diagnostic crossed its reporting threshold in both H and D.

## Additional comparison after scoring

For each recording, compare candidate signs directly between two conditions, allowing a label exchange. Counts require agreement at the specified level in **both** recordings. This comparison uses the same events, nuisance variables and sign order in each condition. It cannot establish transfer to other backgrounds.

| H V4 comparison | At least 26 agree | All 30 agree | Median mean count agreeing | Both recover the planted sign |
| --- | ---: | ---: | ---: | ---: |
| Match and Rank | 6 | 0 | 24.5 | 4 |
| Match and Smooth | 12 | 0 | 26.5 | 9 |
| Match and Sharp | 23 | 4 | 29 | 17 |

The distinction matters. In 23 draws the two candidate partitions for Match and Sharp agreed closely. In 17 they both reached the planted-sign threshold. Three passed for Match alone, two for Sharp alone and two for neither. Agreement includes shared errors. The [full comparison](s78-overlap.json) covers all ten pairs among the five signed conditions. It changed no decisions. A future test could independently randomize the sign order and the nuisance variables to measure which one the candidate follows.

## Integrity and replay

S77 remains stopped. The new panel excluded 59,194 prior native hashes and 600 prior schedules. The full preflight took 856.5 seconds before model loading. All 432 unrotated placement comparisons had identical native samples after alignment. Across 571,536,000 aligned translated samples after WC-01 conversion, 18 differed by one float32 step. The largest difference was 5.69 × 10⁻¹⁴ or less. The original two-part tolerance held. The maximum absolute difference in the product compression check was 1.64 × 10⁻¹¹ or less. Independently rotated inputs had separate hashes. Collection took 5,650.5 seconds including four engineering inputs in addition to the 5,184 study inputs. There was no repeat or tuning.

All 24 checkpoints matched the sealed features. [Native replay](s78-replay.py) and [codec replay](s78-codec.py) checked both input hash sets, clocks, layouts, phases, peak extraction from the stored detector output, cross-products, matrices, candidate signs, gap fractions and calls. The independent readout reproduced 6,048 slots, 6,048 recording rows, 3,024 condition pairs, 336 cross-condition rows and the final decisions. These are checks within the same experiment. W2, W v1.0 and earlier holds remain. No field recordings or external assessment material were used. Field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Preflight | `394dd920a13cd2fb6b0f8343a0ea81da32050bb384e20033473125d2de581c33` |
| Input seal | `b9f5ed7a11bfdb907f7811d16a9f32c909618abf1b1f5745307d0d56773f0998` |
| [Decision lock](s78-locked.json) | `99b033b0cfb478b9ec8bc396a51366717871c43a6d2031b7c9679a66f20090cb` |
| [Score ledger](s78-ledger.json) | `2e10177e5a5e1052044fe692054ec77f4c8816cd4e9c4f56b84f28e1e4c590da` |

[All summaries and gates](s78-results.json) · [V4 pairs for H, D and U](s78-selected.csv) · [All contrasts by draw](s78-pairs.csv) · [Overlapping checks by recording](s78-stops.json)

The local bundle includes sealed features and CPU replay. Model weights, the detector projection, the adapter environment, prior exclusion inventories and temporary checkpoints are omitted. Collection and checkpoint verification depend on those separate resources. Use an extracted copy with assertions enabled, Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Exact floating-point hashes may be platform specific. Missing statistics are coded −3, unavailable correct counts −1 and missing contrasts −100.

```text
python -I -B s78_predict.py --check
python -I -B s78_score.py --check
python -I -B s78-replay.py
python -I -B s78-codec.py
python -I -B s78_phase_check.py
python -I -B s78_gram_check.py
python -I -B s78_checks.py
python -I -B s78_geometry_check.py
python -I -B s78_bridge_check.py
python -I -B s78_fixture.py
python -I -B s78-display.py --check
python -I -B s78-stops.py --check
python -I -B s78-validation.py
python -I -B s78-overlap.py --check
```
