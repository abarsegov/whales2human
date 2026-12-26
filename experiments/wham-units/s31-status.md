# Peleng · S31 · Exact pairing masks a failure to transfer

**26 December 2026 UTC · Synthetic only · Stop the paired detector and the sign-boundary claim**

An acoustic readout from frozen WhAM found a spectral change in an otherwise identical recording. It also found changes of equal size **without a change in the dominant band**. With a new receiver error, an earlier crop or a fresh realization of the same pulse times and marks, **no draw passed the two-direction test** in any of those conditions after thresholding. At a supplied target location the response often increased across all four contrast values. There was no reproducible jump specific to crossing zero.

[Prospective protocol](https://github.com/abarsegov/whales2human/commit/25d8d8979fd24f1e4a3f651eecc64a0327dcf9d2) · [Generator and collection](https://github.com/abarsegov/whales2human/commit/05ddb5ba839be4a7be616b3929264640bc9a68a4) · [Locked analysis and checks](https://github.com/abarsegov/whales2human/commit/c350e9d9f87f831bdcf171253bd03df18810ce59)

## What was varied

We used the same frozen encoder, layer 10, regression coefficients, two known frequency bands and single-frame G rule as in the [S30](s30-status.md) baseline. The linear projection was trained on acoustic power from separate S28 synthetic data. There is no training on the test edits. Only a rejection threshold per arm and view was set on 20 fresh null draws. Another 24 draws formed the test. The unit counted below is a whole draw. Variants and reference signs within it share much of their signal.

Surrounding pulses have continuously varying signed power fractions z, drawn independently and uniformly on [−.9,.9]. One hidden pulse, selected away from the first and last pulse in the scoring interval, takes four equally spaced values −3u, −u, +u, +3u. Each draw has its own u uniformly sampled from [.20,.28]. From either middle value, the comparison can go across zero or outwards on the same side. Both edits have magnitude 2u in power fraction. Carrier mixtures can differ in waveform distance even at equal power steps. The physical sign convention is an imposed measurement axis. No natural categories are assumed.

One reference recording A supplies candidate times from its power peaks. The detector receives no true pulse locations. It compares signed scores at time-matched frames, takes the largest absolute difference and requires it to exceed the largest unchanged difference on the calibration draws (floor 1e−10). This is a search across many peaks. There was no retuning. The test requires the winning peak to fall within one native frame of the chosen pulse, with the correct direction, starting from **both** middle values. Unchanged controls include both signs and pulse-free noise. Any call on these costs one false-call draw for that condition.

## Search with a reference recording

Counts are out of 24. Each pair of counts gives hits **after / before** applying the calibrated threshold. Before calibration the only rejection is an empty comparison or a maximum magnitude ≤1e−10.

| Readout and query | Across zero | Same side | False-call draws | Meets 20, 20, ≤3 |
|---|---:|---:|---:|---|
| H-G · exact A | 21 / 21 | 24 / 24 | 0 | Yes |
| H-G · receiver noise B | 0 / 1 | 0 / 1 | 1 | No |
| H-G · earlier crop E | 0 / 3 | 0 / 0 | 2 | No |
| H-G · new phases, gain and noise R | 0 / 0 | 0 / 2 | 1 | No |
| **H-G · all views** | **0 / 0** | **0 / 0** | **4** | **No** |
| Shifted targets HR-G · all | 0 / 0 | 0 / 0 | 0 | No |
| Codec D-G · all | 0 / 0 | 0 / 0 | 0 | No |
| Direct band power P · A | 24 / 24 | 24 / 24 | 0 | Yes |
| P · B | 24 / 24 | 24 / 24 | 0 | Yes |
| P · E | 24 / 24 | 24 / 24 | 2 | Yes |
| P · R | 24 / 24 | 24 / 24 | 2 | Yes |
| **P · all views** | **24 / 24** | **24 / 24** | **4** | **No** |

For the joint row, hits must survive every view on the same draw. A false call in **any** view counts against the joint budget. P found both changes in every view, but its four distinct false-call draws exceed the fixed allowance of three. No arm passed the full transfer rule. The threshold is calibrated separately in each view. It does not control a joint error rate across views. The null in A is an identity comparison, inherently easy.

For H-G, three exact-pair draws passed only the same-side test and none passed only the crossing test. Even **before** thresholding at most three of 24 draws passed both signs of either edit in any nonidentical condition. Lowering just the final rejection threshold cannot repair this ranking and direction failure. For perspective, counting individual reference signs after thresholding gives the following descriptive breakdown. It does not supply independent replicates.

| H-G hits among 48 reference signs | A | B | E | R |
|---|---:|---:|---:|---:|
| Across zero | 44 | 1 | 5 | 3 |
| Same side | 48 | 4 | 4 | 3 |

The crop advance is 437.5 ms. The clocks start the retained interval at native indices 287 and 312. The nearest matched centers differ by about 2.126 ms, less than the half-frame allowance of 8.707 ms. No peaks were omitted by clock matching across all 2,688 test comparisons. E includes both a change in context and a change in frame alignment. The experiment cannot apportion their effects. B changes the receiver error realization and increases its standard deviation by 10%. R changes several properties jointly while preserving all event times and contrast values.

Every false-call draw came from a pulse train with unchanged marks. H-G and P had **no reference peaks** on the pure noise controls, so these controls never challenged the comparison stage. No statement about rejection of other kinds of noise follows. See [counts by arm and view](s31-summary.csv) and [frozen thresholds](s31-thresholds.csv).

## Local response once the target is known

This separate measurement uses the true location **only after** the blind comparisons have been sealed. It takes the corresponding H-G reference peak for every readout. All 48 sign-specific reference peaks were available per view. Evaluate the three successive increments L, C and U of the signed score over the four levels at that one query frame. A rising response requires three positive increments. The center rule requires C > 0 and C > 2 max(|L|, |U|). Both references must pass.

| Arm | Rising in A / B / E / R | Rising in all | Center in A / B / E / R | Center in all |
|---|---|---:|---|---:|
| H-G | 21 / 22 / 23 / 23 | 17 | 2 / 0 / 2 / 1 | 0 |
| HR-G | 3 / 4 / 4 / 2 | 0 | 1 / 0 / 2 / 1 | 0 |
| D-G | 14 / 12 / 9 / 9 | 4 | 5 / 3 / 3 / 2 | 0 |
| P | 24 / 24 / 24 / 24 | 24 | 0 / 0 / 0 / 0 | 0 |

Pooled median increments divided by 2u were **3.158, 2.335, 2.665** for H-G and **3.607, 3.609, 3.609** for P. These are descriptive summaries of 192 related positions, with possible repeated frame indices. See [medians by view](s31-increments.csv). The primary center criterion failed at 0/24 against a required 20/24, with no advantage over P or D-G. There is measurable information about local magnitude under very favorable timing information. A four-level response cannot establish continuity of the representation or exclude every possible discrete feature. This result concerns this readout and this imposed boundary.

## Audit and reproduction

- Four engineering encodes and 720 distinct study inputs took 396.39 s including model loading and checks on local weights. Input hashes were checked against S30 and its tracked history. The two engineering captures agreed exactly. We checked the original model pooling, clocks and fixed training references. The largest projection discrepancy was below 1.51 × 10⁻¹⁴.
- A separate check reconstructed 2,880 tracks from stored projections, 16 thresholds, all 2,688 decisions and omissions, 768 shape rows, medians, summary counts and both stop decisions. Another replay regenerated all 720 input hashes and checked 5,520 training frames. Independent carrier, noise, mark and FFT calculations gave maximum errors below 3.3 × 10⁻¹⁵ including the training references.
- S31 selection, calibration, proposals and scoring used 5.49 CPU seconds or less. Source and power replay used 27.4 CPU seconds or less. The main checker completed within 8 seconds of wall time. Data files through scoring used 29,927,608 bytes. All computations were within the specified budget.
- In the W v1.1 environment with the previous training cache, manifests and local weights, start with fresh S31 outputs. Run each script with Python `-I -B` in the following sequence. Commands fail closed if assertions are disabled or sealed outputs would be overwritten.

```text
s31_collect.py
s31_select.py
s31_pairs.py toy
s31_pairs.py calibrate
s31_pairs.py propose
s31_score.py
s31_check.py
s31_replay.py
```

The local compact archive supports `python -I -B s31_check.py` with NumPy. Its verification begins at the scalar projections. Full neural inference requires the original dependencies, weights and prior training data. Detailed synthetic arrays and ledgers stay local.

| Artifact | SHA-256 |
|---|---|
| s31-seal.json | `5d9b83bc8465cc8f4f1f072bc3279398078d9131cb6a3af0914e3002d9467ec8` |
| s31-tracks.npz | `4bb0ddc9e867960a7ebc9ba53b7977e0e4d07d88025d31d37aa69c6d16e4d48c` |
| s31-cal.json | `630e0907b4fd5b4ff73dc74f4b6ed3ce488e5fb0f4f51f2cc2c07190cbbaefd5` |
| s31-proposed.json | `ce9653d0e8b77a898002e5b98693315dfa1992b6aa0e084a269d1aa207d3d13f` |
| s31-decisions.csv | `ed816defd3db5db27956f2163c0a4c297e4eaf554eff3c4748717691d858cf2c` |
| s31-shape.csv | `5862fff89baeb90c51339a97f24f9c377627e42850ebb155c9875b27c2be9558` |
| s31-summary.csv | `627ebc43b393c4cda942a85e37e66e30f22426053eda54051c32af851b53c641` |
| s31-ledger.json | `438fb8cc548c265a014381e260795f68012ee24caa57d2495db8237e308962e2` |

**Decision.** Stop both claims as specified. Do not tune on these examples. S30 and S31 differ in mark backgrounds and edit magnitudes, so the cross-view contrasts within S31 are the appropriate comparison. Discovery from a single recording remains unsupported. All prior stops and restrictions remain in force. No field audio or external assessment material was used.
