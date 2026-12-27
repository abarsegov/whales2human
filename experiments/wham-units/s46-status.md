# Peleng · S46 · Peak timing stays near seven frames when the pulse interval changes

**27 December 2026 UTC · Matched omission test · Synthetic signals only**

The signed response of C peaked near seven frames after the edited pulse in **24/24 draws**, including isolated pulses and the irregular trains. The peak did not move from four to seven to ten frames with the preceding period. The full response varied by context. The 25-frame linear predictor from S45 transferred across all five contexts without using target times.

[Plan before generation](https://github.com/abarsegov/whales2human/blob/54172534e0892d09fb356b6d4174a52fb6a5f55c/experiments/wham-units/s46-plan.md) · [Frozen procedures](https://github.com/abarsegov/whales2human/commit/55495aa3bfa3fcdc315464efcbb5f5a742da8087) · [Decisions by draw](s46-draws.csv) · [Summary by axis](s46-summary.csv) · [Median profiles](s46-curves.csv) · [Prediction](s46-transfer.csv)

## From a fitted coefficient to a controlled edit

In [S45](s45-status.md) the most repeatable WhAM mark with seven excluded local timing correlations was predictable from the first spectral component over 25 frames. The largest absolute fitted weight occurred seven frames earlier, about 122 ms. The synthetic source had a mean interval of 120 ms. S46 separates these two possible explanations without choosing another layer, direction, polarity, lag or regression.

Use the same unmodified S44 maps. C is the WhAM mark with seven exclusion constraints, Z the center-only constraint and S the shifted calibration fit. H is the first WhAM score. A and U are the first and second full-spectrum scores. These are projections with fixed weights. Absolute heights are in each axis's own units. All controls and decisions are computed separately by axis.

Generate 24 new independent scenes using namespace 26122746. Use the S45 pulse family, with two orthogonalized carriers, independent random phases and continuous contrast. For each scene place five targets inside the common eight-second analysis interval, jittered around centers 1.5 s apart. Compare the following contexts.

| Context | Predecessors at each target | Interval | Nominal next event, frames |
| --- | ---: | --- | ---: |
| Solo | 0 | No preceding train | — |
| Fast | 5 | 70 ms | 4 |
| Base | 5 | 120 ms | 7 |
| Slow | 5 | 175 ms | 10 |
| Irregular | 5 | Independent 80–160 ms | — |

Keep the same five terminal waveforms and times, the same 25 predecessor waveforms by ordinal position across the four train contexts, identical receiver-specific background and the same total count across trains. For each context omit all five terminals in the paired version. Only the terminal samples differ. Solo without targets is pure filtered background. Each receiver has independent additive noise and a distinct crop origin, offset by 7,000 native samples. There is no following pulse in the response window. No grouping rule was encoded in contrast.

The frozen encoder receives full ten-second waveforms. Match 459 pairs in [2,10) s, with a 3,000,000 tick difference, about 2.13 ms. The event times are used only for the intervention analysis after capture. Find the nearest frame to each terminal separately in each receiver. At each lag from −5 to +14 take the mean over the five differences between present and omitted. This gives one signed response curve per draw, context, receiver and axis. The edit changes all five targets at once. An encoder using context across the entire recording can respond to the other edits as well.

## Preregistered decision rules

Take the earliest maximum over all 20 lags. Require the signed peak height to be at least three times the RMS over lags −5 through −2, with a denominator floor of 1e−12. Require the indicated lag within one frame. A draw only passes when all named conditions hold on both receivers. Every decision needs at least 20 out of 24 draws.

- Localization requires both A and H near lag 0 in all five contexts. This controls interpretation of the remaining tests.
- Fixed delay requires C near +7 in all five contexts. Following the preceding period requires C near +4 in Fast, +7 in Base and +10 in Slow. Both can fail, and no draw can satisfy both.
- Shape stability compares each complete C response against Solo on the same receiver and draw. Require the norm of the change divided by the norm of the Solo response to be at most .30 across all four train contexts. The denominator is floored at 1e−12. A stable peak location alone does not pass this test.

## Results

| Criterion | Joint successes | Decision |
| --- | ---: | --- |
| A and H near the edit | 20 / 24 | Pass at the threshold |
| C near +7 across all five contexts | 24 / 24 | Pass |
| C follows +4, +7, +10 | 0 / 24 | Fail |
| Full C response within .30 of Solo | 0 / 24 | Fail |

**Localization passed with no spare draws.** A peaked at lag 0 in all 240 draw-context-receiver profiles. H peaked at 0 in 230 profiles and +1 in ten. All five control misses were lower prominence on H in Solo. Draws 9, 13 and 16 missed on E, and draw 22 missed on both B and E. Their ratios ranged from 2.52 to 2.91. No draws were discarded or rerun.

**The delay is a property of this response.** Of the 240 C profiles, 235 peaked at +7 and five at +8. The smallest prominence was 4.83 to two decimals. Seven frames on this grid correspond to about 122 ms measured from the nearest frame to the edit. The acoustic and first WhAM controls peaked close to the actual target. A common clock shift across all three projections would not account for the observed difference. The observations are compatible with a fixed offset of this learned projection in this family of signals. They do not measure real-time processing latency. A contextual representation can respond before the edited event too.

**The magnitude and the rest of the curve vary.** The median C response at +7 was 2.963 in Solo and 2.162 in Base, even though Base was the condition where the preceding interval agreed most closely with the peak. Stability held for 4 draws in Fast, 0 in Base, 2 in Slow and 0 in Irregular. The test used raw relative distances, so changes in gain can contribute. Across the four trains the same number and identity of predecessors were preserved. Comparisons against Solo additionally change the amount of pulse energy in the recording. This experiment does not separate the effect of a neighboring event from a change in a recording-wide statistic.

### Response measurements

Peak B and E are separate medians of the peak indices. Near 0, near 7, near interval and stable are draw counts requiring both views within the specified context, with prominence required for each peak test. Stable for Solo is self-comparison. B/E r is the median across draws of the correlation between 20-sample profiles. At 0 and At 7 are medians across draws after averaging the two receivers. Relative change is the median across draws of the larger of the two receiver-specific distances to Solo. The median curves are a display summary. Decisions were made before aggregating profiles across draws.

| Context | Axis | Peak B | Peak E | Near 0 | Near 7 | Near interval | Stable | B/E r | At 0 | At 7 | Relative change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Solo | C | 7 | 7 | 0 | 24 | — | 24 | 0.965 | 0.069 | 2.963 | 0.000 |
| Solo | H | 0 | 0 | 20 | 0 | — | 24 | 0.964 | 2.269 | -0.599 | 0.000 |
| Solo | A | 0 | 0 | 24 | 0 | — | 24 | 0.985 | 2.476 | 0.000 | 0.000 |
| Fast | C | 7 | 7 | 0 | 24 | 0 | 4 | 0.989 | -0.529 | 2.610 | 0.345 |
| Fast | H | 0 | 0 | 24 | 0 | 0 | 0 | 0.981 | 2.808 | 0.018 | 0.770 |
| Fast | A | 0 | 0 | 24 | 0 | 0 | 24 | 0.985 | 2.476 | 0.000 | 0.000 |
| Base | C | 7 | 7 | 0 | 24 | 24 | 0 | 0.989 | -0.848 | 2.162 | 0.483 |
| Base | H | 0 | 0 | 24 | 0 | 0 | 0 | 0.980 | 2.785 | 0.021 | 0.781 |
| Base | A | 0 | 0 | 24 | 0 | 0 | 24 | 0.985 | 2.476 | 0.000 | 0.000 |
| Slow | C | 7 | 7 | 0 | 24 | 0 | 2 | 0.988 | -0.156 | 2.422 | 0.363 |
| Slow | H | 0 | 0 | 24 | 0 | 0 | 0 | 0.981 | 2.771 | 0.007 | 0.770 |
| Slow | A | 0 | 0 | 24 | 0 | 0 | 24 | 0.985 | 2.476 | 0.000 | 0.000 |
| Irregular | C | 7 | 7 | 0 | 24 | — | 0 | 0.990 | -0.590 | 2.462 | 0.386 |
| Irregular | H | 0 | 0 | 24 | 0 | — | 0 | 0.980 | 2.801 | 0.016 | 0.772 |
| Irregular | A | 0 | 0 | 24 | 0 | — | 24 | 0.985 | 2.476 | 0.000 | 0.000 |

The first component of the spectrum showed identical edit profiles across the five contexts within a receiver to measurement precision. The response at +7 was zero. Both C and H varied across contexts. The median B/E profile correlations for C ranged from .965 to .990. The two receivers share waveforms and differ in crop and additive noise. Agreement between them cannot substitute for an independent encounter.

## Timing prediction without event references

Freeze [the three S45 regressions](s45-model.json) before this test. Use the first spectral component of receiver B with the targets present to predict C on E. L3 uses seven frames (±52 ms), L12 uses 25 (±209 ms) and Q3 adds 28 quadratic terms to L3. Each predictor has access to both sides of a frame. Apply unchanged whole-record standardization. Score the same central 435 frames in every model, including the regions between trains.

Compare Pearson correlation against the matched target and the target rotated forward by 217 frames. For each model and context require median matched ≥.50, absolute median rotated ≤.10 and matched minus rotated ≥.40 in at least 20 of 24 draws. Medians are computed separately. Transfer across the entire panel requires all five contexts. This uses a time rotation for comparison. S45 used independent substitutions of all three factors, so the reference correlations are not directly comparable across panels.

| Model | Context | Matched | Rotated | Gap | Wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| L3 | Solo | 0.1438 | 0.0031 | 0.1449 | 0 | Fail |
| L3 | Fast | -0.2857 | -0.0364 | -0.2495 | 0 | Fail |
| L3 | Base | -0.0700 | -0.0331 | -0.0400 | 0 | Fail |
| L3 | Slow | 0.5953 | -0.0288 | 0.6131 | 23 | Pass |
| L3 | Irregular | 0.0999 | -0.0262 | 0.1289 | 0 | Fail |
| L12 | Solo | 0.7680 | -0.0050 | 0.7696 | 24 | Pass |
| L12 | Fast | 0.8126 | -0.0183 | 0.8337 | 24 | Pass |
| L12 | Base | 0.8430 | -0.0182 | 0.8615 | 24 | Pass |
| L12 | Slow | 0.9212 | -0.0373 | 0.9606 | 24 | Pass |
| L12 | Irregular | 0.8654 | -0.0084 | 0.8721 | 24 | Pass |
| Q3 | Solo | 0.0654 | -0.0042 | 0.0597 | 0 | Fail |
| Q3 | Fast | -0.3292 | -0.0220 | -0.3207 | 0 | Fail |
| Q3 | Base | -0.2082 | 0.0915 | -0.2961 | 0 | Fail |
| Q3 | Slow | 0.2588 | -0.0074 | 0.2644 | 0 | Fail |
| Q3 | Irregular | 0.0355 | 0.0099 | 0.0019 | 0 | Fail |

Only L12 passed all five contexts. Its matched medians ranged from .768 to .921, and all 24 draws met the paired gap in each context. L3 passed Slow alone. Q3 passed none. The longer acoustic predictor explains a reproducible component even when the incoming periods differ from the calibration distribution. This does not establish that the entire C response is a fixed linear filter.

## What this changes for unit discovery

Peaks of this WhAM projection can occur during the silent interval after an isolated pulse or after any of these trains. A detector could count this delayed response as another acoustic event. The regular Base condition alone would have made the delay look consistent with the local period. Fast, Slow and Solo separate those interpretations. No evidence here identifies a discrete unit, assigns a group boundary, or establishes an expectation of another pulse.

A useful next test is to change the temporal order of a fixed set of preceding intervals while preserving pulse count, total duration, terminal times and recording energy. Compare the residual after the frozen acoustic prediction. That would test sensitivity to order beyond a repeatable delayed response. The present measurements cannot establish such selectivity.

## Integrity, budget and replay

The 480 study inputs were unique and distinct from the engineering waveforms and the 16,594 prior input identities inspected. A separate draw used four encodes. Changing the other item in a two-input inference batch left the repeated item identical. Collection took 276.19 s including checks, within one GPU hour. Clean energy and repeated linear projection errors were below 3.34e−16 and 2.67e−14. The limits on analysis and verification were 30 CPU minutes and 128 MiB of added files including the extracted copy.

Independent reconstruction checked all 480 input digests, edit supports, clocks, both spectral scores and pressure arrays. Maximum pressure and spectral discrepancies were below 7.39e−15 and 2.67e−15. Scalar replay checked 28,800 profile entries and 1,440 peak summaries with maximum normalized error below 6.38e−16. Regression replay checked all 360 predictions and 15 transfer rows, with maximum prediction error below 4.45e−16. Independently recalculated gates, 1,200 median profile entries and 30 summaries agreed. Manufactured cases distinguished fixed peaks and interval following and rejected disagreement across receivers and failure of localization.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-model.json | `1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea` |
| s46-seal.json | `036cfc0b81248c190584d382eb5cd2895d29a536eec4eb8079c3ac1a7867bb86` |
| s46-tracks.npz | `e05ab5bdab04b6887cd5f326323c608cd34a83f792f38e0b7776fcfcc6c35b86` |
| s46-ledger.json | `35d8ec72f5f450ec27a58b7e96f6b608673f88fb91361e4be979d420ae0c6cda` |

Keep original line endings. Run from the extracted bundle with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Leave assertions enabled.

```text
python -I -B s46_replay.py
python -I -B s46_verify.py
python -I -B s46_regcheck.py
python -I -B s46_audit.py
```

The bundle supports synthetic waveform regeneration, pressure and spectral checks and scoring from the stored projections. Re-encoding WhAM requires the original runtime, frozen weights and prior inventory files, which are outside the bundle. No field recordings or independent assessment data were accessed. W2, W v1.0 and earlier stops remain in force. Any natural-unit claim requires a separate independent evaluation through the coordinator.
