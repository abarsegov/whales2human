# Peleng · S47 · The effect of a nearby interval swap survives a frozen acoustic prediction

**27 December 2026 UTC · Synthetic results · Two crossed order changes**

Changing the order of the last two gaps left a repeatable residual near the terminal pulse in **22/24** scenes. Swapping the first two gaps met the same joint criterion in **3/24**. The non-additive contrast passed in **0/24**. Across the entire time series, each swap was easy to detect separately even after subtracting the linear model.

This is sensitivity to moving a pulse while keeping interval inventory, duration and energy fixed. The near edit moves a pulse into or out of the roughly 122 ms delay found in S46. A delayed response to the moved pulse can therefore account for a terminal difference without a representation of the pair of gaps as a discrete unit.

[Plan before generation](https://github.com/abarsegov/whales2human/blob/8e44fd95ddd60c890bede759472a5ff17b15ebb5/experiments/wham-units/s47-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/8d49d40eefe6fd2dc5a5e173fc2b917d26fcd3a5) · [Gates](s47-gates.json) · [Per-draw decisions](s47-draws.csv) · [Complete summaries](s47-summary.csv)

## Six pulses and two independent order changes

In [S46](s46-status.md) an edit to the last pulse led to a peak seven frames later even in isolation. Changing the preceding train also changed the signed response, but the comparison to an isolated pulse changed total energy and pulse count. Here every train has six identical-by-position pulse waveforms across four versions. Split the five gaps into two pairs separated by a fixed middle gap.

| Center relative to the terminal (ms) | Intervention |
| ---: | --- |
| −600 | Fixed |
| −480 ± f | Far. Exchange the first two gaps |
| −360 | Fixed |
| −240 | Fixed |
| −120 ± n | Near. Exchange the last two gaps |
| 0 | Fixed |

The magnitudes f and n are independent integer sample offsets from 320 to 640 samples at 16 kHz, or 20–40 ms. The initial direction of each displacement is randomized per train and factor. Changing one bit reverses all five corresponding displacements in the draw. Use the same packet times and pulse shape family as S46, with fresh random draws in namespace 26122747. Every version preserves the exact multiset of gaps per train, endpoints, clean pulse energy, total event count and duration. No dependence was planted in the spectral signs. The construction changes event times at known positions. It does not test whether an algorithm could infer such a partition.

### Background and input identity

Use two receivers with independent additive noise and crop origins differing by 7,000 samples. Within each receiver the background is unchanged across all four orders. The raw noise adds different energy cross terms when the pulses move. For **Matched**, project the noise off the two full-record clean difference vectors. The two supports are disjoint. Their inner products with the remaining noise vanish, so energy including the noise is equal across the four inputs. For **Raw**, leave the noise unmodified. This second condition checks sensitivity to the matching operation using the same recordings. It does not double the number of replicates.

## What is measured

Use the fixed S44 projections C (paired WhAM mark), H (WhAM timing score) and A (acoustic first component) on the S45/S46 common frame grid. Each recording contributes 459 B/E frame pairs differing by about 2.13 ms. Preserve the [S45 L12 model](s45-model.json) with its 25 time samples, training column scales, coefficients and intercept.

1. Verify its original cross-receiver use on these inputs. For each order use A from B to predict C on E. Standardize each time series separately. Score the central 435 frames, then rotate the target by +217 for comparison. Average over the four orders within each draw. Require median matched correlation ≥.50, absolute median rotated correlation ≤.10 and a matched advantage ≥.40 on ≥20 draws in each noise condition.
2. For the intervention, perform the subtraction **within each receiver**. Use a common center and population scale across all four orders and 459 frames per axis, receiver and noise condition. Let L be the L12 prediction on this A. Compute **R = C − L** on the central 435 frames. This common normalization preserves the exact additivity of the acoustic comparison. Compute **O** by the same within-receiver subtraction but with separate normalization of each recording for both A and C. O uses the original single-record normalization and can introduce global changes absent from R.
3. For version x indexed by 2 × far bit + near bit, compute Far = (x2 + x3 − x0 − x1) / 2, Near = (x1 + x3 − x0 − x2) / 2 and Joint = (x3 − x2 − x1 + x0) / 2. Joint measures departure from additivity. It is half the difference between two simple effects.
4. **Full** uses all 435 frames without event references. **Tail** uses the frame nearest to each terminal on the midpoint clock through lag +14 inclusive, concatenated across all five terminals for 75 values. This second diagnostic uses known times. The direct acoustic frames in Tail are identical across all versions. The far change is outside even the 25-frame acoustic predictor's support throughout Tail.

### Decision rule

For an effect in a draw compute the RMS separately on B and E, then the cosine between the signed changes. Subtract the cosine after rotating E by +217 frames for Full or +30 for Tail, with both cosines defined as zero if either RMS is below 1e−10. A hit needs RMS ≥.10 on **each** receiver and excess cosine ≥.30. The cosine comparison is independent of scale but can be unstable for tiny differences. Both conditions are required.

Each region must pass on the same draw in all four combinations of residual normalization (R and O) and noise (Matched and Raw). For each effect, require both regions together on at least 20 of 24 draws. The acoustic detection and prediction controls must also pass. No pooling of frames, anchors, effects or earlier studies as replicates.

## Controls and decisions

| Noise | Matched | Rotated | Gap | Wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: |
| Matched | 0.8533 | -0.0036 | 0.8570 | 24 | Pass |
| Raw | 0.8534 | -0.0039 | 0.8571 | 24 | Pass |

The original cross-receiver prediction passed in both conditions. A detected both swaps over Full in both noise conditions on all 24 draws. All required acoustic nulls were below 1e−10 RMS on both receivers, including the entire A Tail, L Tail Far, and both A and L Joint contrasts in both regions. The zero cosine entries for those rows are the predefined convention for vanishing energy.

| Effect | Full | Tail | Both | Decision |
| --- | ---: | ---: | ---: | ---: |
| Far | 24 | 3 | 3 | Fail |
| Near | 24 | 22 | 22 | Pass |
| Joint | 0 | 0 | 0 | Fail |

Each count requires the same draws to pass across normalizations and backgrounds. Both is the intersection of Full and Tail. No anchor times were needed to obtain the Full traces, but the factorial contrasts use the known edit versions. The Tail result also uses the known terminal locations. Neither is a blind search for units.

### Magnitude and repeatability give different answers

Below, the extra columns break down Tail outcomes using the same frozen cutoffs. Each column requires its criterion in all four combinations of noise and normalization in a draw. This is a descriptive decomposition of the registered test.

| Tail effect | Both RMS ≥.10 | Excess ≥.30 | Both requirements |
| --- | ---: | ---: | ---: |
| Far | 3 | 22 | 3 |
| Near | 24 | 22 | 22 |
| Joint | 0 | 16 | 0 |

- **Far** caused a repeatable but usually small terminal change. The median Matched R excess was .8032 with RMS .0950 and .0928. The scale threshold was .10 for each receiver. A conclusion of zero influence would miss the repeatable component.
- **Near** always passed the amplitude requirement. In draws 4 and 22 the shifted comparison was also similar. For Matched R, matched versus rotated cosines were .876 versus .619 and .720 versus .634 respectively. Both missed the required .30 advantage. No threshold was lowered. The raw C and the acoustic prediction L separately also responded to the near edit. The frozen linear predictor left a substantial difference. Several timing mechanisms could produce this effect.
- **Joint** remained small even when its direction repeated. Across all regions and both residuals and backgrounds the greatest smaller-receiver RMS was .0387 or less. This rules out the specified large interaction on this test. It cannot establish exact linearity or rule out shorter-range interactions. The two edits are separated by several hundred milliseconds.

## Per-condition measurements

All continuous columns are separate medians across 24 draws. Hits require both magnitude and similarity within the listed condition. Comparing medians alone does not give the paired count. RMS is in units of the corresponding standardized series. For the residuals the reference scale is that of C.

| Noise | Axis | Effect | Region | RMS B | RMS E | Cosine | Shifted | Excess | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | R | Far | Full | 0.3102 | 0.3118 | 0.8045 | -0.0048 | 0.8076 | 24 |
| Matched | R | Far | Tail | 0.0950 | 0.0928 | 0.8559 | 0.0548 | 0.8032 | 4 |
| Matched | R | Near | Full | 0.3147 | 0.3092 | 0.7772 | 0.0061 | 0.7704 | 24 |
| Matched | R | Near | Tail | 0.5321 | 0.5297 | 0.7941 | 0.0188 | 0.8018 | 22 |
| Matched | R | Joint | Full | 0.0164 | 0.0162 | 0.3804 | -0.0049 | 0.3923 | 0 |
| Matched | R | Joint | Tail | 0.0188 | 0.0175 | 0.4663 | -0.0241 | 0.5144 | 0 |
| Matched | O | Far | Full | 0.3098 | 0.3117 | 0.8026 | -0.0074 | 0.8115 | 24 |
| Matched | O | Far | Tail | 0.0957 | 0.0960 | 0.8461 | 0.0687 | 0.7634 | 4 |
| Matched | O | Near | Full | 0.3146 | 0.3080 | 0.7761 | 0.0060 | 0.7721 | 24 |
| Matched | O | Near | Tail | 0.5334 | 0.5309 | 0.7974 | 0.0227 | 0.7938 | 22 |
| Matched | O | Joint | Full | 0.0187 | 0.0205 | 0.4276 | -0.0063 | 0.4526 | 0 |
| Matched | O | Joint | Tail | 0.0226 | 0.0220 | 0.4999 | 0.0013 | 0.5509 | 0 |
| Raw | R | Far | Full | 0.3099 | 0.3124 | 0.8003 | -0.0044 | 0.8067 | 24 |
| Raw | R | Far | Tail | 0.0958 | 0.0943 | 0.8455 | 0.0581 | 0.7964 | 4 |
| Raw | R | Near | Full | 0.3148 | 0.3086 | 0.7746 | 0.0067 | 0.7643 | 24 |
| Raw | R | Near | Tail | 0.5336 | 0.5306 | 0.7944 | 0.0252 | 0.7845 | 22 |
| Raw | R | Joint | Full | 0.0175 | 0.0156 | 0.4152 | -0.0034 | 0.4133 | 0 |
| Raw | R | Joint | Tail | 0.0191 | 0.0174 | 0.4585 | 0.0142 | 0.5266 | 0 |
| Raw | O | Far | Full | 0.3093 | 0.3123 | 0.8005 | -0.0075 | 0.8099 | 24 |
| Raw | O | Far | Tail | 0.0965 | 0.0964 | 0.8356 | 0.0625 | 0.7705 | 5 |
| Raw | O | Near | Full | 0.3147 | 0.3074 | 0.7730 | 0.0062 | 0.7686 | 24 |
| Raw | O | Near | Tail | 0.5345 | 0.5319 | 0.7964 | 0.0292 | 0.7893 | 22 |
| Raw | O | Joint | Full | 0.0187 | 0.0201 | 0.4544 | 0.0025 | 0.4458 | 0 |
| Raw | O | Joint | Tail | 0.0229 | 0.0219 | 0.5469 | -0.0044 | 0.4928 | 0 |

### Reference axes with energy matching

| Noise | Axis | Effect | Region | RMS B | RMS E | Cosine | Shifted | Excess | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | C | Far | Full | 0.7663 | 0.7857 | 0.9712 | -0.0015 | 0.9736 | 24 |
| Matched | C | Far | Tail | 0.0950 | 0.0928 | 0.8559 | 0.0548 | 0.8032 | 4 |
| Matched | C | Near | Full | 0.7711 | 0.7633 | 0.9684 | 0.0020 | 0.9667 | 24 |
| Matched | C | Near | Tail | 1.3452 | 1.3414 | 0.9727 | 0.1165 | 0.8522 | 22 |
| Matched | C | Joint | Full | 0.0164 | 0.0162 | 0.3804 | -0.0049 | 0.3923 | 0 |
| Matched | C | Joint | Tail | 0.0188 | 0.0175 | 0.4663 | -0.0241 | 0.5144 | 0 |
| Matched | A | Far | Full | 0.6387 | 0.6385 | 0.9705 | 0.0000 | 0.9705 | 24 |
| Matched | A | Far | Tail | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |
| Matched | A | Near | Full | 0.6258 | 0.6161 | 0.9628 | 0.0000 | 0.9628 | 24 |
| Matched | A | Near | Tail | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |
| Matched | A | Joint | Full | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |
| Matched | A | Joint | Tail | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |
| Matched | H | Far | Full | 0.6122 | 0.6226 | 0.9574 | 0.0002 | 0.9595 | 24 |
| Matched | H | Far | Tail | 0.0056 | 0.0056 | 0.2551 | -0.0519 | 0.3382 | 0 |
| Matched | H | Near | Full | 0.6109 | 0.6130 | 0.9599 | -0.0001 | 0.9599 | 24 |
| Matched | H | Near | Tail | 0.0531 | 0.0498 | 0.2420 | -0.1249 | 0.2727 | 0 |
| Matched | H | Joint | Full | 0.0023 | 0.0020 | 0.1699 | 0.0006 | 0.1653 | 0 |
| Matched | H | Joint | Tail | 0.0010 | 0.0010 | 0.3404 | -0.0196 | 0.2849 | 0 |
| Matched | L | Far | Full | 0.6257 | 0.6250 | 0.9759 | 0.0000 | 0.9759 | 24 |
| Matched | L | Far | Tail | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |
| Matched | L | Near | Full | 0.6141 | 0.6002 | 0.9717 | 0.0000 | 0.9717 | 24 |
| Matched | L | Near | Tail | 1.1288 | 1.1201 | 0.9734 | 0.0955 | 0.8813 | 22 |
| Matched | L | Joint | Full | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |
| Matched | L | Joint | Tail | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0 |

[The machine-readable table](s47-summary.csv) also includes the corresponding unmodified backgrounds. The first WhAM component H had a much smaller near Tail response than C. Large changes in C after the terminal can arise from its temporal offset. The linear predictor uses up to 12 earlier frames and can also respond in Tail to a pulse moved 80–160 ms before the terminal. Its input window cannot reach the far pulse.

## Implications and next falsification

The result leaves a simpler explanation than an interval-order unit. The residual could be the difference between two responses to the displaced pulse, one in WhAM and one in the acoustic model. Compare the exact same displacement with the terminal present and absent, keeping event count and total energy matched by relocating an otherwise identical pulse outside the analysis region. Lock the comparison before testing it. A similar response without a local terminal would argue against assigning a special role to the adjacent pair itself. This study makes no claim about a discrete category, semantic content or natural whale sequences.

## Integrity and reproducibility

The panel used namespace 26122747. Four engineering encodes included a check that changing the other member of an inference batch preserved the repeated result. All 384 experimental inputs were distinct from one another, the engineering inputs and the 17,074 historical identities inspected. Acquisition took 232.69 s. Clean pulse energy error was below 3.34e−16. For each scene compute the maximum relative energy range across edits over the two receiver crops. The Matched median was 2.12e−16 with maximum below 3.80e−16. Under Raw the median was .225% and maximum .389%. The same underlying noise draws were used. This protects the interpretation from an effect confined to the energy-matching operation.

Two projection calculations agreed within 2.67e−14. Independent synthesis checked the timing swaps, disjoint support and full waveform identities, using least squares for the noise constraints. Pressure and full-spectrum discrepancies were below 7.42e−15 and 2.67e−15. Scalar replay verified 1,728 rows within 5.66e−14. Independent code checked the 192 cross-receiver predictions and all decisions. The 72 summaries, 72 draw rows, acoustic nulls and ledger were verified separately. Limits were one GPU hour, 30 CPU minutes of analysis and verification and 128 MiB of added files including an extracted copy.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-model.json | `1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea` |
| s47-seal.json | `585b0767892002facdd362a5b13d961fcdecfe1cbbea3d1afab59a5c0ae94d15` |
| s47-tracks.npz | `7fd26e8822afe81c29d586fded642af7dc53ce6c414d67792d7edba013d95a8f` |
| s47-ledger.json | `fbc93ff299b9d53dd4361fa1d2f2c960338c7be5bea2e3bb0be745cdebdab68a` |

Keep original line endings. From the extracted bundle run the following commands with assertions enabled. The tested environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s47_replay.py
python -I -B s47_verify.py
python -I -B s47_audit.py
python -I -B s47_check.py
```

The bundle supports waveform reconstruction, spectral and pressure checks and evaluation from six stored projections per input. Re-encoding the waveforms requires the prior pinned engine, inventory files and local WhAM weights outside the bundle. No field recordings, independent test material or evaluation keys were used. W2 and all prior stops, including W v1.0, stand. An independent evaluation through the coordinator is still required before any field claim.
