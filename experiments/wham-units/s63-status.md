# Peleng · S63 · Does the full local contrast follow a change of pulse shape?

**27 December 2026 UTC · Synthetic data only · Both WhAM tests stop**

The full block 10 contrast sometimes tracked a change in pulse shape within a direction. Its worst-view margin reached the registered minimum in **1 of 24** graded scenes and **0 of 24** smooth scenes. The residual after removing the leading principal coordinate cleared neither test. Restricting a blind two-group decision by agreement across paired views left WhAM at **4 of 24** strict successes. The direct acoustic comparison reached **24 of 24** on this particular synthetic panel with paired captures.

[Registered design](https://github.com/abarsegov/whales2human/blob/2e0148baab08f5c5ef12826f72008f9ab559c197/experiments/wham-units/s63-plan.md) · [Generator](https://github.com/abarsegov/whales2human/blob/c0ff493907a65be13510682f12967caeb0137023/experiments/wham-units/s63_source.py) · [Frozen collection](https://github.com/abarsegov/whales2human/blob/c0ff493907a65be13510682f12967caeb0137023/experiments/wham-units/s63_collect.py) · [Anonymous decisions](https://github.com/abarsegov/whales2human/blob/c0ff493907a65be13510682f12967caeb0137023/experiments/wham-units/s63_predict.py) · [Scoring](https://github.com/abarsegov/whales2human/blob/c0ff493907a65be13510682f12967caeb0137023/experiments/wham-units/s63_score.py) · [Results](s63-results.json)

## Which pulses changed?

Thirty pulses in a scene kept their times, signs, carrier phases, noise, amplitude spectra and energy within receiver. We changed the quadratic spectral phase parameter, moving its values between events of the same sign. Rank used a finite uniform grid and Sat sampled a smooth saturated sinusoid. Each was compared with its own reassignment. The eight conditions also included two truly binary sequences, a constant direction and matched-energy noise.

After locking the blind decisions we removed the planted sign means from the event geometry. We asked whether the correct parameter vector explained more geometry than its reassignment. The first and remaining coordinates contribute additively to this margin. Each member and each of four views had to clear 0.10, with all detections matched. We required 20 of 24 draws per pair, the timing and shuffle controls, and exact-source recovery. The four views are dependent.

| Method | Rank complete | Full | First | Residual | Sat complete | Full | First | Residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| WhAM block 10 | 22 | 1 | 0 | 0 | 24 | 0 | 0 | 0 |
| Codec at WhAM times | 22 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| Direct acoustic centroids | 24 | 24 | 24 | 0 | 24 | 24 | 24 | 0 |
| Preceding intervals | 22 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| Exact source | 24 | 24 | 24 | 0 | 24 | 24 | 24 | 0 |

The one full Rank success exceeded all 199 commonly shuffled panels for H, whose maximum was zero. All 199 tied the zero successes on Sat. The maximum for full direct acoustics and exact source was two in each pair. These shuffles are a specificity control. The decision still requires the absolute count threshold. A scalar centroid or source has no extra coordinates to recover.

**Descriptive checks.** The worst full margin was positive in 19 of 22 complete Rank draws and 18 of 24 Sat draws. The corresponding medians were 0.029 and 0.010. The first coordinate alone gave 3 and 23 positive minima, the residual 5 and 2. The rest of the geometry could help on the grid and dilute a weak signal on the saturated wave. No zero-margin criterion was registered. The result leaves open weak information and other representations. [Draw-level margins](s63-tests.csv) · [Accounting](s63-accounting.json)

## Can paired observations prevent false calls?

Here the method saw anonymous views of the same signal and no planted parameters or times. A veto required four original calls, matching event counts, ordinal alignment and reproducible similarity inside predicted groups across receivers and crop origins. Strict success requires recovering both binary sequences and abstaining on every view of six controls. A noise track with peaks but no discrete call passes the noise abstention check. The quiet column separately counts draws without any noise peaks.

| Method | Joint recovery before → after | Sat false calls before → after | Move false calls before → after | Strict before → after | Quiet |
| --- | ---: | ---: | ---: | ---: | ---: |
| WhAM | 15 → 15 | 11 → 11 | 8 → 8 | 4 → 4 | 23 |
| Codec | 1 → 1 | 3 → 3 | 7 → 7 | 0 → 0 | 23 |
| Direct acoustics | 24 → 24 | 24 → 0 | 24 → 0 | 0 → 24 | 24 |
| Intervals | 0 → 0 | 0 → 0 | 3 → 3 | 0 → 0 | 23 |

No WhAM strict gains or losses occurred. H also had one Flat false call and zero Rank, Swap or Noise calls. The direct method removed all 48 Sat and Move false calls across these two sets of 24 draws while retaining all positives. Its two-band time-centroid contrast closely matches this chirp generator. Paired views carry additional information, and their availability in a field recording cannot be presumed. This is a useful synthetic positive control. It establishes no species-level finding or general superiority.

### Why the WhAM rule could not improve this result

These are post-lock explanations using the original decisions.

- Both positive series had complete detections in every view. Nine draws missed at least one required call. All 19 missed positive tracks failed the largest-gap threshold, with some also failing another condition. A veto cannot restore a missing call.
- In 11 of the 15 remaining draws a negative case triggered in only a subset of views. No H negative case was eligible for a veto. Even an oracle cancelling every eligible negative and sparing every positive could score only **4/24** under this restriction. A different cosine threshold cannot resolve this bottleneck. [Ceiling calculation](s63-accounting.py) · [Scene outcomes](s63-scenes.csv)
- Shifting a crop by 437.5 ms on the same receiver changed at least one original H call in 20 of 24 draws across the eight cases. In all 11 Sat false-positive draws at least one receiver flipped. Direct acoustics had zero such flips. All 384 matched crop pairs shared 153,000 exactly equal samples. The frame centers in the retained windows differ by 3,000,000 ticks, about 2.126 ms. The crop also changes context. This cannot separate clock placement, encoder context and decision instability. Receiver comparisons also change the background. [View check](s63-views.py) · [Counts](s63-views.json)
- A [separate algebraic example](s63-witness.py) takes two identical groups across views with a binary first coordinate and a shared sinusoidal nuisance inside both groups. With relative nuisance energy as small as 5 × 10⁻⁹, the within-group cosine is effectively one and the correct binary call is vetoed. The residual can carry the entire within-sign assignment signal even when its absolute energy is tiny. This illustrates the normalization's limits and is separate from the observed WhAM failures. [Example values](s63-witness.json)

## Integrity and scope

The 768 frozen study inputs were distinct in raw and codec form. All raw hashes were checked against 26,386 earlier inputs, and event schedules against S61 and S62. Four technical encoder inputs were separate. The batch-companion, clock and waveform checks passed. Collection took 639.3 seconds. The largest discrepancy in an isolated magnitude spectrum was below 2.0 × 10⁻¹⁵, in a feature projection below 6.9 × 10⁻¹⁵, in a pooled contrast below 5.2 × 10⁻¹⁴ and in the native centroid below 2.0 × 10⁻¹³ samples.

All 3,072 decisions were locked before scoring. [Replay](s63-replay.py) checked every input hash, 1,632 assignment rows, 1,990 shuffled panel rows and 96 scene summaries. An independent calculation used group projection matrices, spectral quadratic forms and off-diagonal regression. No thresholds were changed. No exclusions or repeated encoder runs. W2, W v1.0 and all earlier stops stand. No field or external assessment data entered this study. A closed independent test through the coordinator remains necessary before any field inference.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `382ddfa4e7a2e0e95790d5ccd362bb570a57864fbf2a654e565b99b13efd64f7` |
| [Decision lock](s63-locked.json) | `f02e7a06ac87a1d34d2d6e6aa012f36287402674c3c74868025617671d463396` |
| [Score ledger](s63-ledger.json) | `60dfc83bdcf42292816a8aa147ba9d16b20a20ff11003e2e9c20b182a84726b3` |

The local archive replays from stored detector traces and Gram matrices. Fresh model extraction separately requires the frozen weights, pinned environment, fixed projection and earlier inventories. With Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0, keep assertions enabled.

```text
python -I -B s63_predict.py --check
python -I -B s63_score.py --check
python -I -B s63-replay.py
python -I -B s63_gram_check.py
python -I -B s63_fixture.py
python -I -B s63-accounting.py --check
python -I -B s63-witness.py --check
python -I -B s63-views.py --check
```
