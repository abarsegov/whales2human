# Peleng · S64 · Do crop effects survive identical event times?

**27 December 2026 UTC · Synthetic only**

**Yes for similarity.** A 2.125 ms shift of the crop changed the event similarity matrix more than a 435.375 ms shift that nearly preserved the frame grid. The registered comparison passed in all 24 draws of the frozen WhAM block 10 contrast. It passed again when the two recordings used exactly the same acoustic event times. The codec contrast showed the same direction. The experiment does not isolate a particular network mechanism.

**The discrete decisions remain unreliable.** The registered decision dominance test failed. Native acoustic timing did not rescue strict recovery. Its use as a replacement detector stops here.

[Corrected registration](https://github.com/abarsegov/whales2human/blob/4e3899d9e18fa419cccef6143069b36d44099bb2/experiments/wham-units/s64-plan.md) · [Frozen collector](https://github.com/abarsegov/whales2human/blob/d132556c76a69022178af6b1dea4c673241f4f54/experiments/wham-units/s64_collect.py) · [Decisions](https://github.com/abarsegov/whales2human/blob/d132556c76a69022178af6b1dea4c673241f4f54/experiments/wham-units/s64_predict.py) · [Scoring](https://github.com/abarsegov/whales2human/blob/d132556c76a69022178af6b1dea4c673241f4f54/experiments/wham-units/s64_score.py) · [Results](s64-results.json) · [Scene table](s64-scenes.csv)

## One recording, four origins

The same 11-second synthetic waveform supplied four overlapping ten-second crops. We advanced the crop by 0, 34, 6,966 or 7,000 samples at 16 kHz. There were two short comparisons and two long comparisons per waveform and receiver. The short move shifts the grid 2.125 ms. The long move advances the retained frame indices by 25 hops, leaving only 0.85 microseconds of grid offset. It changes the context and positions in the network.

The first draft described half-sample units as codec samples. An independent clock check found this **before study generation**. The dated correction uses center (384 + 768j)/44100 seconds. The collector already used that clock. All four frame ranges, thresholds and comparisons were retained. Integer and rational clocks agreed at all 459 centers for all shifts.

There were 24 fresh draws. Each contained two binary sequences X and Bits, finite graded Rank, smooth saturated Sat, constant Flat and energy-matched Noise. Each was observed by two simulated receivers at all four origins. The primary comparison used X, Bits and Sat. Each factor has 288 paired comparisons, 12 in each draw. The draw is the replication unit. All primary detections met the count and timing requirements. Prediction on each individual recording was locked before joining any of the views or opening the synthetic truth.

## Similarity before the decision

We double-centered the Gram matrix of local event contrasts and divided by its Frobenius norm. Drift is half the squared Frobenius distance between the normalized matrices. The table gives medians over draws of the mean of 12 paired distances and the number of draws where short drift was at least double long drift with an absolute excess of at least 0.02.

| Measurement and event detector | Short | Long | Short wins / 24 |
| --- | ---: | ---: | ---: |
| H · WhAM at its own peaks | 0.1849 | 0.0088 | 24 |
| J · WhAM at native peaks | 0.2031 | 0.0096 | 24 |
| D · Codec at WhAM peaks | 0.3430 | 0.0149 | 24 |
| K · Codec at native peaks | 0.3742 | 0.0174 | 24 |
| B · Native two-band centroids | 0.0000 | 0.0000 | 0 |
| T · Preceding intervals at WhAM peaks | 0.0173 | 0.0007 | 6 |

H and J each exceeded the minimum of 20 draws. Both B drifts were below 0.02 in every draw. The direct comparison was stable. The native detector returned exactly equal absolute event times on **all 288 short and all 288 long pairs** in the primary scope. A change of detected times is therefore unnecessary for the observed drift. The codec comparison establishes an earlier point where sensitivity is already measurable under this pooling scheme.

## Binary decisions

| Method | Short flips / 288 | Long flips / 288 | Draws with more short | More long | Tied | Draws with a 0–7,000 flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 63 | 21 | 11 | 0 | 13 | 15 |
| J | 69 | 17 | 17 | 0 | 7 | 18 |
| D | 92 | 24 | 21 | 0 | 3 | 22 |
| K | 74 | 16 | 16 | 1 | 7 | 19 |
| B | 0 | 0 | 0 | 0 | 24 | 0 |
| T | 2 | 2 | 0 | 0 | 24 | 1 |

The 63 versus 21 counts are correlated observations. H required at least 20 draws with more flips and at least 20 with a combined diagonal flip. Both requirements failed. B had no primary flips. Across the 144 primary H squares, 102 were constant, 22 varied only along the short move, one only along the long move and 19 had one different corner. This accounts for the difference of 42 flips. Across all six cases H had 68 short and 24 long flips. The original diagonal changed an H call in 15 draws. S63 used a different set of cases and different signals.

### Blind structural check

Recovery requires both discrete sequences in all eight views with complete detections and at least 26 of 30 labels correct up to exchange. Strict also requires zero calls on the four controls in every view. Quiet means no peaks on noise. Sat counts draws with at least one false call.

| Method | Recovery | Sat false calls | Strict | Quiet |
| --- | ---: | ---: | ---: | ---: |
| H | 8 | 11 | 5 | 20 |
| J | 9 | 14 | 4 | 24 |
| D | 0 | 1 | 0 | 20 |
| K | 0 | 3 | 0 | 24 |
| B | 24 | 24 | 0 | 24 |
| T | 0 | 0 | 0 | 20 |

J gained one recovery with none lost. It gained one strict scene and lost two. Its 9 recoveries and 4 strict successes failed the minimum of 20. B reliably split the two binary sequences and also split the smooth saturated wave every time. S63's paired-view veto was absent here. A perfectly stable call can still be false.

## Descriptive checks after locking

- All 63 short and 21 long H flips crossed the quarter-range threshold of the largest gap. The median absolute change of the normalized gap was 0.0635 on short and 0.0143 on long pairs. For J the 69 and 17 flips also all crossed this threshold at identical event times. Other decision criteria can change at the same time. [Breakdown](s64-details.json) · [Calculation](s64-details.py)
- [Independent conversion](s64-codec.py) reproduced every recorded codec input byte hash. Under the 459 retained frame intervals the median relative waveform distance was 1.4153 for short shifts and 0.0247 for long shifts. After compensating by the nearest whole codec sample, the medians were 0.1889 and 0.0247. These distances compare aligned row spans after resampling and normalization. Native overlap was bit-identical. Small timing differences can still shift the phase of a high-frequency waveform. [Input distances](s64-codec.json)

The short intervention slightly changes exterior context. The long intervention also changes frame indices, normalization and a small residual fraction of a sample. The result constrains sensitivity of the complete readout. It cannot assign separate effects to resampling, quantization, the transformer and pooling. The analysis used no field recordings or independent assessment material. Earlier stops, including W v1.0, stand. Any field inference still requires closed independent evaluation through the coordinator.

## Reproduction

The frozen run produced 1,152 distinct study inputs in 1,001.1 seconds. Four engineering inputs were separate. All study input hashes were checked against 27,154 prior native inputs, and schedules against S61–S63. Clock, batch-companion, spectrum and independent pooling checks passed. The maximum discrepancy across pooled contrasts was below 5.4 × 10⁻¹⁴. All 6,912 anonymous decisions were locked. [Replay](s64-replay.py) checked 1,152 regenerated waveforms, 1,728 overlap pairs, all decisions, 1,728 four-corner patterns and 144 summaries. All draws counted.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `db789642209703aaec461189bef875fff71f13f6985c0d27b5feab8d9cb857f6` |
| [Decision lock](s64-locked.json) | `6036551936fd96dc790438ee1a85dbc415afec3a54f741c4e73f7c89cea94c43` |
| [Ledger](s64-ledger.json) | `23b1eb939f9adceeee91fb8ba16d7949426084e3e38be5f725e44267e320873b` |

The local archive replays decisions from stored traces and Gram matrices. It regenerates native and codec inputs. Fresh model extraction requires the original frozen weights, projection, environment and prior inventories. Keep assertions enabled. The local stack used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Exact floating point hashes can depend on the platform.

```text
python -I -B s64_predict.py --check
python -I -B s64_score.py --check
python -I -B s64-replay.py
python -I -B s64_clocks.py
python -I -B s64_square.py
python -I -B s64_fixture.py
python -I -B s64-details.py --check
python -I -B s64-codec.py --check
```
