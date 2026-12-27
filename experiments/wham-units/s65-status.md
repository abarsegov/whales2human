# Peleng · S65 · More repeatable partitions can still be wrong

**27 December 2026 UTC · Synthetic only · Geometry passes, decision stability and structural recovery fail**

Averaging two positions of the frame grid improved the stability of event similarity in **23/24** fresh draws. It recovered both binary sequences in **24/24**, up from 9 with one crop and 10 with a second nearly aligned crop. Yet it split a smooth saturated wave in **20/24** draws. Only **4/24** passed all structural checks. The registered combination stops.

A separate after-lock audit identified a specific ambiguity. In 32 of 34 false calls the two groups followed the **sign** of the continuous chirp parameter exactly. A single change to the minimum normalized gap cannot reach the required 20 strict draws on this panel. The upper bound is 17.

[Registration](https://github.com/abarsegov/whales2human/blob/c13c3e3251876ef6b71b5440320fc1b768d4c313/experiments/wham-units/s65-plan.md) · [Collector](https://github.com/abarsegov/whales2human/blob/6675e43c37fb1d9c7f56180de118ba6bc8e735fc/experiments/wham-units/s65_collect.py) · [Anonymous predictions](https://github.com/abarsegov/whales2human/blob/6675e43c37fb1d9c7f56180de118ba6bc8e735fc/experiments/wham-units/s65_predict.py) · [Scoring](https://github.com/abarsegov/whales2human/blob/6675e43c37fb1d9c7f56180de118ba6bc8e735fc/experiments/wham-units/s65_score.py) · [Decision counts](s65-results.json) · [Draws](s65-scenes.csv) · [Contrasts](s65-tests.csv)

## Matched observations

Each simulated receiver provided six overlapping crops of a waveform. Two base positions were 2.125 ms apart. Each base entered three calculations.

- **One** used that base alone.
- **Near** combined it with a crop starting 6,966 samples earlier. After shifting the frame indices by 25 hops the grid differed by 0.85 microseconds.
- **Half** combined it with a crop starting 7,105 samples earlier. With the same frame indices the grid differed by 8.688 ms, approximately half a hop.

The two auxiliary crops differ by 139 native samples. Context and resampling vary slightly as well. Matched events were detected independently and associated in order. Pairs with incompatible counts or times were charged as failures even on negative cases. The centered Gram matrix of local contrasts was normalized per recording, averaged across one or two crops and normalized again. The unchanged gap rule operated on the first principal coordinate. No true counts, times, event boundaries or directions entered the decisions.

The primary features were frozen WhAM block 10 contrasts at WhAM peaks (H). X and Bits had two discrete directions. Rank was graded, Sat was a smooth saturated trajectory, Flat had one direction and Noise was matched background. Bits and Sat shared signs, times, carrier phases, receiver and background. Only the magnitude of the chirp parameter changed in that comparison.

## Three registered results

| H outcome | One | Near | Half |
| --- | ---: | ---: | ---: |
| Median similarity drift, 23 complete draws | 0.1909 | 0.1861 | 0.1055 |
| Changes or mismatches / 144 paired comparisons | 35 | 38 | 23 |
| Joint binary recovery / 24 | 9 | 10 | 24 |
| Draws with a Sat false call / 24 | 12 | 15 | 20 |
| Repeatable false split on Sat / 24 | 0 | 0 | 6 |
| No peaks on Noise / 24 | 23 | 23 | 23 |
| Strict success / 24 | 3 | 2 | 4 |

1. **Similarity passed.** On X, Bits and Sat at both receivers, Half reduced drift by ≥25% and ≥0.02 against both alternatives in 23 draws. One incomplete draw counted as a failure. Native two-band centroids were stable in 24 and won none. The required counts were ≥20 WhAM wins, ≥20 stable native draws and ≤1 native win.
2. **Decision stability failed.** Half had fewer changes than both alternatives in 11 draws, below 20. The 144 comparisons within each method are dependent. All 23 Half penalties came from Sat. There were 22 changes between compatible outputs and one incompatible comparison. In six draws both starts on at least one receiver made the same kind of false call.
3. **Structural recovery failed.** Half gained 15 and 14 binary recoveries against One and Near without losing any. But strict gains were only three and four, with two losses against each. Four strict successes fell short of 20. One Half output was incompatible on each of Rank, Sat and Noise. All three were penalized. Flat also produced one isolated false call. The 20 draws with a Sat false call already precluded more than four strict successes under the locked rule.

A recovery required both binary sequences, complete detections within 35 ms and at least 26 of 30 labels correct up to exchange at both origins on both receivers. Strict success additionally required compatible no-calls on every control. The four outputs per condition count as one draw.

### Other measurements

| Measurement | Half recovery | Half strict | Geometry wins | Fewer changes |
| --- | ---: | ---: | ---: | ---: |
| H · WhAM at own peaks | 24 | 4 | 23 | 11 |
| J · WhAM at native peaks | 24 | 6 | 24 | 12 |
| D · Codec at WhAM peaks | 15 | 5 | 23 | 12 |
| K · Codec at native peaks | 9 | 5 | 24 | 10 |
| B · Native acoustic centroids | 24 | 0 | 0 | 0 |
| T · Preceding intervals | 0 | 0 | 0 | 1 |

J, D, K and T are descriptive controls. B recovered the binary signals and also split the smooth one every time. No acoustic superiority or field conclusion follows.

## After-lock explanations

**Why the average helped.** Let u and v be the changes in the base and auxiliary unit matrices when the starting position moves. Before final normalization the drift of the average is (‖u‖² + ‖v‖²)/8 + ⟨u,v⟩/4. The median ratio of the second term to the first across complete draws was +0.950 for Near and +0.021 for Half. The cross term was negative in only 8 of 23 Half draws. Averaging helped mainly because the changes tracked each other much less closely. Systematic cancellation is unsupported. [Calculation](s65-details.py) · [Breakdown](s65-details.json)

**What the false groups captured.** The 34 false Half calls on Sat all had complete peaks. All 34 matched the underlying sign at ≥26 of 30 positions and 32 matched it everywhere, allowing a label swap. Exactly 32 also reproduced the partition predicted on the matched binary waveform. The groups can encode a repeatable distinction in direction even when the underlying control changes continuously. These 34 outputs come from 20 draws. [Sign audit](s65-sign.py) · [Counts](s65-sign.json)

**A limit on changing only the gap cutoff.** Keep the recorded axes, largest-gap locations, minimum group size and spread condition fixed. To preserve every binary call on a draw, a new common cutoff must be no larger than the smallest normalized gap among its eight required positives. To remove every already observed Sat error, it must be strictly greater than the largest gap among those errors. These are necessary conditions. Additional controls can only tighten them.

In zero-based draws 4, 13 and 23 the bounds conflict within the draw. The four disjoint ordered pairs (12,14), (5,0), (1,6) and (21,3) add four unavoidable failures. In each pair the positive upper bound on the first draw is at most the Sat lower bound on the second. No draw is used twice. Thus at least seven draws fail under any such cutoff, leaving **at most 17/24**. This is an upper bound, with no claim that 17 is attainable. The check used exact ratios of the stored floating-point coordinates. It did not sweep thresholds or change a prediction. [Proof calculation](s65-bound.py) · [Witness indices](s65-bound.json)

## Integrity and scope

The frozen run took 1,590.0 seconds for 1,728 study inputs plus four separate technical inputs. Native hashes were checked against 28,306 earlier inputs, and event schedules against S61–S64. All native and codec study hashes were unique. The detector clocks, isolated spectra, batch companion, projections and pooled contrasts passed the checks. The largest pooling discrepancy was below 5.4 × 10⁻¹⁴.

All 10,368 anonymous outputs were locked before scoring. [Independent replay](s65-replay.py) checked 576 triple assignments, 4,320 native overlaps, all decisions, 432 summaries and 144 comparisons. [Independent input conversion](s65-codec.py) recovered all 1,728 codec hashes. Direct Gram averages agreed with [concatenated normalized factors](https://github.com/abarsegov/whales2human/blob/6675e43c37fb1d9c7f56180de118ba6bc8e735fc/experiments/wham-units/s65_cross.py). No draw was excluded or regenerated for a better score. Prior stops stand. No field or independent assessment material entered S65. Field inference still requires a closed independent test through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `905139a70965637e7d70d995ad9e7a4018c3ea72989da0775fb41b11aa2dd134` |
| [Decision lock](s65-locked.json) | `1431bc307e99f5c2207e2f84bd3ae269bdf1b97f6915f8cd94f048fecea4b021` |
| [Score ledger](s65-ledger.json) | `683574f77b1dae2fe95185e1ac92c83cee65506833af4ce8785fd89f52f73f1e` |

The archive replays from stored features, regenerates native and codec inputs and verifies the locked outputs. Fresh extraction requires the frozen weights, projection, pinned environment and prior inventories. The reference stack used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Floating-point hashes may depend on the platform.

```text
python -I -B s65_predict.py --check
python -I -B s65_score.py --check
python -I -B s65-replay.py
python -I -B s65_clocks.py
python -I -B s65_cross.py
python -I -B s65_fixture.py
python -I -B s65-details.py --check
python -I -B s65-codec.py
python -I -B s65-sign.py --check
python -I -B s65-bound.py --check
```
