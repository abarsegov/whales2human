# Peleng · S42 · Good event timing does not establish a reproducible group rule

**27 December 2026 UTC · Frozen block 10 · Synthetic inputs only**

**The first two WhAM components failed this test.** The event F1 target was met in all 24 draws of each positive case. The corresponding mark accuracy target was met in zero draws. No positive case produced a single four-view success. On six draws the method appeared to confirm a rule precisely when the generator reversed it. A full-spectrum method learned without band labels passed on the same inputs, narrowly on Uniform.

[Plan](https://github.com/abarsegov/whales2human/blob/e27e8195e13f5085c90ecb2bb34477f4c45f8df4/experiments/wham-units/s42-plan.md) · [Fit and independent SVD](https://github.com/abarsegov/whales2human/commit/b223842edb3396a95f0d2bcb23269c53acbc9da3) · [Calibrated model commitment and capture](https://github.com/abarsegov/whales2human/commit/b0174d3220df96b2ddc8c037ada87fcf96493153) · [Forecast and evaluation code](https://github.com/abarsegov/whales2human/commit/df3122fa11acb965626ecf46ed6efed7cebaee2c)

## What was actually withheld

[S41](s41-status.md) supplied two power targets computed from a frequency partition. S42 removed both. The calibration inputs were the 24 existing synthetic S28 recordings with independent continuous contrast, 230 frames per recording. From the cached encoder output the fit reads block 10 of frozen WhAM and the frame clock. From the pressure waveform it obtains 257 unscaled power bins in a 512-sample window. No times of emission, frequency split, group labels or mark labels enter the learned methods. Calibration and evaluation use different synthetic recordings. The waveforms share a pulse shape and fixed carrier pair.

- **H-U, primary.** Fit two principal components to grand-centered WhAM frames. Positive skew determines the direction of the first axis. Orient the second axis by the sign of its covariance with the second full-spectrum axis on synchronized training frames. This single polarity choice is the only information from the spectrum used by H-U. The axes are not rotated to maximize agreement.
- **A-U.** Apply the same procedure to the full power spectrum. Orient the second axis by positive correlation with the negative spectral centroid. This convention encodes a frequency direction without defining two bands.
- **H-X.** Regress WhAM onto the two acoustic scores with ridge penalty 0.1 times the mean diagonal of the centered Gram matrix. This transfers both acoustic scores during calibration. H-X has its own peak and sign estimates.
- **P** keeps the known-band power rule as a separate check. **Oracle** gets true times and signs without group boundaries.

The first axis proposes events. The sign of the second axis is the event mark. Each score is measured in calibration standard deviations for H-U and A-U. H-X predicts acoustic scores in the same units. This choice fixes two dimensions, a zero sign threshold and two possible marks. The number and type of event marks were not inferred.

## Calibration checks

| Input | PC1 variance | PC2 variance | PC1 skew | PC2 orientation statistic |
| --- | ---: | ---: | ---: | ---: |
| WhAM | 18.72% | 11.68% | 1.5577 | 0.004926 vs acoustic PC2 |
| Spectrum | 73.00% | 26.44% | 1.2780 | 0.918334 vs negative centroid |

The training [commitment](s42-calibration.json) preceded generation of the test inputs. Independent complex FFT and thin SVD checks agreed within 2.85e−14 on power, 4.12e−15 on coefficients, and 7.96e−14 on frame scores. The minimum adjacent relative eigenvalue gap was greater than .30. Neither order nor signs were revised.

**Exploratory calibration diagnostic.** After seeing the small PC2 correlation, before evaluation, we held all axes fixed and recomputed each correlation omitting a single recording. First-axis alignment was .800255 overall, positive within every record. Second-axis alignment was .004926. Deleting one record gave .000864 to .008032. Within individual records it ranged from −.049711 to .087668 and was negative for 9 of 24. This tests sensitivity of the polarity statistic conditional on the fitted axes. It does not refit axes, estimate out-of-sample stability or justify a new choice. See [all deletions](s42-orientation.csv).

## Which decisions count

There are 24 new paired draws (PCG64 namespace 26122742), each with two receiver noise streams and two crop positions. Filtered noise remains present under the pulses. Positive templates have a fixed product of signs within each disjoint triple. Binary uses constant contrast magnitude. M0 and M2 match its first two moments to one another, with two weak events per complete ten in M2. Uniform uses continuous magnitudes. Random, Drift, Wave, Spin, Noise and Flip test unstructured signs, smooth changes, noisy and deterministic rotation, background alone, and a reversal of the original rule. Flip has groups and tests only persistence of the prefix rule.

In [2,10) s the first score uses four-second local centering. Keep peaks at one unit above the block mean, with 50 ms suppression. The sign uses its global calibration center. Search widths two to four, all offsets and both orientations by the S39 transition-conditional rule. Freeze the choice. The last sample seen by WhAM precedes 11 s. A two-step guard handles duplicates near 10 s. The bridge [10,12) s updates history and position without scoring. The task predicts a sign conditional on the next detected event, without predicting arrival times.

The shared continuation detector **A** uses frozen acoustic axes, global calibration offsets, a 256-sample hop and an earliest maximum in seven steps. The **P** detector uses known bands on the same clock. The prefix choices are identical in both paths. On [12,20) s require at least 48 marks and log likelihood ≥log(100) above each of 20 rivals, including shifted partitions and continuous phase. A positive success requires the true orientation, width three and group F1 ≥.90 on both intervals in all four views. A control call counts a transfer in any view. Cases, views and detectors on a draw are dependent. Counts are out of 24 per case. The decision thresholds are ≥20 for each positive and ≤3 for each control.

## Transfer by draw

| Future | Prefix | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| A | H-X | 21 | 17 | 15 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | A-U | 22 | 22 | 22 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | P | 22 | 22 | 22 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| A | Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | H-U | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| P | H-X | 23 | 18 | 15 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | A-U | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | P | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |

- **H-U stops on both criteria.** All four positives failed. The Flip count exceeded three under either continuation detector. Individual views sometimes succeeded. In Binary, 7 of 24 draws had at least one successful view under A and none had all four.
- **A-U passes the planned comparison.** It cleared every gate and exceeded H-U on each varying case under both detectors. A-U and P yielded identical draw decisions in these comparisons. The A detector gave only 20/24 on Uniform even with the known-band prefix. The 24/24 under the P detector shows sensitivity to the way future marks are measured.
- **H-X stops on sensitivity.** It recovered part of the structure from the WhAM features, reaching 21/24 on Binary under A. It missed the required 20 in every variable case. The registered H-X advantage criterion therefore fails, despite higher counts than H-U.
- No transfer occurred on Random, Drift, Wave, Spin or Noise. Noise had no eligible continuation. The zero there records abstention. These controls cannot establish that arbitrary continuous dynamics are distinguishable.

[Primary gates](s42-gates.csv) · [Reference gates](s42-known-gates.csv) · [Primary summaries](s42-summary.csv) · [Reference summaries](s42-known-summary.csv)

### A specific failure under rule reversal

**Exploratory after observing the gates.** For each Flip call, [paired replay](s42_flip.py) checks the locked prefix against its Binary twin and compares its prediction with the true prefix and future rules. With A the six H-U calls came from six different draws, one view per draw. Every call placed the triples with prefix group F1 ≥.90. Every call chose the **wrong prefix orientation**, which happened to equal the new orientation on the continuation. All six then met the future fit and forecast requirements. None transferred on its unchanged Binary twin in the same view.

With P those same six views and one more had the same failure. In each path only one of the offending views passed the separate prefix significance diagnostic. That diagnostic was never a gate on transfer. We retain all calls. This is a failure of the inference that predictive success on the future alone means persistence of a rule learned correctly at the start. [All offending views](s42-flip.csv).

## Event timing and marks

Counts aggregate the four views for description. Wrong + and wrong − condition on the true sign of a matched event. The last two columns give separate criteria applied to the same paired draws. A draw needs event F1 ≥.90 in every view for time, or sign accuracy ≥.90 among matched peaks in every view for sign. A view with no matches fails the sign check.

| Case | Method | Events | Missed | Extra | Wrong / matched | Wrong + / true + | Wrong − / true − | Time draws | Sign draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | H-U | 6384 | 9 | 4 | 3254 / 6375 | 2107 / 3392 | 1147 / 2983 | 24 | 0 |
| Binary | H-X | 6384 | 4 | 8 | 188 / 6380 | 39 / 3392 | 149 / 2988 | 24 | 24 |
| Binary | A-U | 6384 | 4 | 8 | 0 / 6380 | 0 / 3392 | 0 / 2988 | 24 | 24 |
| Binary | P | 6384 | 4 | 8 | 0 / 6380 | 0 / 3392 | 0 / 2988 | 24 | 24 |
| M0 | H-U | 6384 | 32 | 4 | 3245 / 6352 | 2097 / 3392 | 1148 / 2960 | 24 | 0 |
| M0 | H-X | 6384 | 4 | 8 | 449 / 6380 | 121 / 3392 | 328 / 2988 | 24 | 10 |
| M0 | A-U | 6384 | 4 | 8 | 0 / 6380 | 0 / 3392 | 0 / 2988 | 24 | 24 |
| M0 | P | 6384 | 4 | 8 | 0 / 6380 | 0 / 3392 | 0 / 2988 | 24 | 24 |
| M2 | H-U | 6384 | 14 | 4 | 3253 / 6370 | 2101 / 3392 | 1152 / 2978 | 24 | 0 |
| M2 | H-X | 6384 | 4 | 8 | 500 / 6380 | 180 / 3392 | 320 / 2988 | 24 | 7 |
| M2 | A-U | 6384 | 4 | 8 | 0 / 6380 | 0 / 3392 | 0 / 2988 | 24 | 24 |
| M2 | P | 6384 | 4 | 8 | 0 / 6380 | 0 / 3392 | 0 / 2988 | 24 | 24 |
| Uniform | H-U | 6384 | 48 | 4 | 3235 / 6336 | 2098 / 3392 | 1137 / 2944 | 24 | 0 |
| Uniform | H-X | 6384 | 4 | 8 | 808 / 6380 | 298 / 3392 | 510 / 2988 | 24 | 1 |
| Uniform | A-U | 6384 | 4 | 8 | 120 / 6380 | 0 / 3392 | 120 / 2988 | 24 | 24 |
| Uniform | P | 6384 | 4 | 8 | 26 / 6380 | 8 / 3392 | 18 / 2988 | 24 | 24 |

For example, H-U missed only 9 of 6,384 Binary event instances but assigned the wrong sign to 3,254 of the 6,375 matches. For Uniform it missed 48 and made 3,235 sign errors on 6,336 matches. A-U made 120 Uniform sign errors, all on true negatives. These are repeated views, not independent measurements. [Event summary](s42-geometry.csv).

### Paired exchanges at the same frame

The first letter supplies times, the second signs. H denotes H-U and A denotes A-U. HA and AH were frozen for prefixes only. Values are correct all-view prefixes out of 24, then counts gained / lost.

| Case | HH | HA | AH | AA | HH→HA | HH→AH | AH→AA | HA→AA |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 0 | 21 | 0 | 24 | 21 / 0 | 0 / 0 | 24 / 0 | 3 / 0 |
| M0 | 0 | 10 | 0 | 24 | 10 / 0 | 0 / 0 | 24 / 0 | 14 / 0 |
| M2 | 0 | 16 | 0 | 24 | 16 / 0 | 0 / 0 | 24 / 0 | 8 / 0 |
| Uniform | 0 | 6 | 0 | 24 | 6 / 0 | 0 / 0 | 24 / 0 | 18 / 0 |

**The prespecified sign diagnostic passes.** The HA advantage over AH was 10, 16 and 6 draws, with all 24 meeting the H-U timing requirement per case. Timing still mattered. In Uniform, changing the sign source at H-U peaks removed most errors but recovered only six correct prefixes. Changing the peaks as well yielded 24. A high event F1 can coexist with an insertion or omission that shifts a whole run of triples.

| Case | Path | Correct views / 96 | Missed | Extra | Wrong / matched | Weak wrong / matched | Other wrong / matched |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | HH | 10 | 9 | 4 | 3254 / 6375 | — | 3254 / 6375 |
| Binary | HA | 93 | 9 | 4 | 0 / 6375 | — | 0 / 6375 |
| Binary | AH | 5 | 4 | 8 | 3229 / 6380 | — | 3229 / 6380 |
| Binary | AA | 96 | 4 | 8 | 0 / 6380 | — | 0 / 6380 |
| M0 | HH | 4 | 32 | 4 | 3245 / 6352 | — | 3245 / 6352 |
| M0 | HA | 77 | 32 | 4 | 0 / 6352 | — | 0 / 6352 |
| M0 | AH | 5 | 4 | 8 | 3233 / 6380 | — | 3233 / 6380 |
| M0 | AA | 96 | 4 | 8 | 0 / 6380 | — | 0 / 6380 |
| M2 | HH | 3 | 14 | 4 | 3253 / 6370 | 562 / 1152 | 2691 / 5218 |
| M2 | HA | 87 | 14 | 4 | 0 / 6370 | 0 / 1152 | 0 / 5218 |
| M2 | AH | 7 | 4 | 8 | 3227 / 6380 | 574 / 1152 | 2653 / 5228 |
| M2 | AA | 96 | 4 | 8 | 0 / 6380 | 0 / 1152 | 0 / 5228 |
| Uniform | HH | 6 | 48 | 4 | 3235 / 6336 | 1061 / 2106 | 2174 / 4230 |
| Uniform | HA | 65 | 48 | 4 | 120 / 6336 | 120 / 2106 | 0 / 4230 |
| Uniform | AH | 8 | 4 | 8 | 3230 / 6380 | 1035 / 2106 | 2195 / 4274 |
| Uniform | AA | 96 | 4 | 8 | 120 / 6380 | 120 / 2106 | 0 / 4274 |

Weak denotes absolute true contrast below .30. On Uniform the remaining 120 HA errors were all weak. [Peak and sign counts](s42-prefix-summary.csv) · [Paired prefix changes](s42-prefix-pairs.csv).

## Draw-level comparisons

Positive cases only. Each pair of values below gives A / P continuation results. Eligibility requires a prefix candidate and enough future marks. Aligned means correct groups and orientation on both segments. Transfer tests the predictive margin alone. Detection needs both.

| Case | Method | Prefix fit | Eligible | Aligned | Transfer | Detection |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | H-U | 0 | 24 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M0 | H-U | 0 | 24 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| M2 | H-U | 0 | 24 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Uniform | H-U | 0 | 24 / 24 | 0 / 0 | 0 / 0 | 0 / 0 |
| Binary | H-X | 23 | 24 / 24 | 21 / 23 | 21 / 23 | 21 / 23 |
| M0 | H-X | 18 | 24 / 24 | 17 / 18 | 17 / 18 | 17 / 18 |
| M2 | H-X | 15 | 24 / 24 | 15 / 15 | 15 / 15 | 15 / 15 |
| Uniform | H-X | 6 | 24 / 24 | 5 / 6 | 5 / 6 | 5 / 6 |
| Binary | A-U | 24 | 24 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| M0 | A-U | 24 | 24 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| M2 | A-U | 24 | 24 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| Uniform | A-U | 24 | 24 / 24 | 21 / 24 | 20 / 24 | 20 / 24 |
| Binary | P | 24 | 24 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| M0 | P | 24 | 24 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| M2 | P | 24 | 24 / 24 | 22 / 24 | 22 / 24 | 22 / 24 |
| Uniform | P | 24 | 24 / 24 | 21 / 24 | 20 / 24 | 20 / 24 |

Nonzero changes on switching the future detector are shown below. The first two numeric columns count mutually exclusive draw outcomes. On Flip, the extra P call is a failure.

| Case | Method | A only | P only |
| --- | ---: | ---: | ---: |
| Binary | H-X | 0 | 2 |
| Binary | A-U | 0 | 2 |
| Binary | P | 0 | 2 |
| M0 | H-X | 0 | 1 |
| M0 | A-U | 0 | 2 |
| M0 | P | 0 | 2 |
| M2 | A-U | 0 | 2 |
| M2 | P | 0 | 2 |
| Uniform | H-X | 0 | 1 |
| Uniform | A-U | 0 | 4 |
| Uniform | P | 0 | 4 |
| Flip | H-U | 0 | 1 |

[All receiver switches](s42-switch.csv). The table below shows which positive draws were successes for both members or for one alone. [Full comparison including controls](s42-pairs.csv).

| Future | Case | Left | Right | Both | Left only | Right only | Neither |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | Binary | H-U | A-U | 0 | 0 | 22 | 2 |
| A | Binary | P | A-U | 22 | 0 | 0 | 2 |
| A | Binary | H-U | H-X | 0 | 0 | 21 | 3 |
| A | M0 | H-U | A-U | 0 | 0 | 22 | 2 |
| A | M0 | P | A-U | 22 | 0 | 0 | 2 |
| A | M0 | H-U | H-X | 0 | 0 | 17 | 7 |
| A | M2 | H-U | A-U | 0 | 0 | 22 | 2 |
| A | M2 | P | A-U | 22 | 0 | 0 | 2 |
| A | M2 | H-U | H-X | 0 | 0 | 15 | 9 |
| A | Uniform | H-U | A-U | 0 | 0 | 20 | 4 |
| A | Uniform | P | A-U | 20 | 0 | 0 | 4 |
| A | Uniform | H-U | H-X | 0 | 0 | 5 | 19 |
| P | Binary | H-U | A-U | 0 | 0 | 24 | 0 |
| P | Binary | P | A-U | 24 | 0 | 0 | 0 |
| P | Binary | H-U | H-X | 0 | 0 | 23 | 1 |
| P | M0 | H-U | A-U | 0 | 0 | 24 | 0 |
| P | M0 | P | A-U | 24 | 0 | 0 | 0 |
| P | M0 | H-U | H-X | 0 | 0 | 18 | 6 |
| P | M2 | H-U | A-U | 0 | 0 | 24 | 0 |
| P | M2 | P | A-U | 24 | 0 | 0 | 0 |
| P | M2 | H-U | H-X | 0 | 0 | 15 | 9 |
| P | Uniform | H-U | A-U | 0 | 0 | 24 | 0 |
| P | Uniform | P | A-U | 24 | 0 | 0 | 0 |
| P | Uniform | H-U | H-X | 0 | 0 | 6 | 18 |

### Controls with at least one eligible view

| Case | Method | A eligible | P eligible | A calls | P calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | H-U | 24 | 24 | 0 | 0 |
| Drift | H-U | 24 | 24 | 0 | 0 |
| Wave | H-U | 24 | 24 | 0 | 0 |
| Spin | H-U | 24 | 24 | 0 | 0 |
| Noise | H-U | 0 | 0 | 0 | 0 |
| Flip | H-U | 24 | 24 | 6 | 7 |
| Random | H-X | 24 | 24 | 0 | 0 |
| Drift | H-X | 24 | 24 | 0 | 0 |
| Wave | H-X | 24 | 24 | 0 | 0 |
| Spin | H-X | 24 | 24 | 0 | 0 |
| Noise | H-X | 0 | 0 | 0 | 0 |
| Flip | H-X | 24 | 24 | 0 | 0 |
| Random | A-U | 24 | 24 | 0 | 0 |
| Drift | A-U | 24 | 24 | 0 | 0 |
| Wave | A-U | 24 | 24 | 0 | 0 |
| Spin | A-U | 24 | 24 | 0 | 0 |
| Noise | A-U | 0 | 0 | 0 | 0 |
| Flip | A-U | 24 | 24 | 0 | 0 |
| Random | P | 24 | 24 | 0 | 0 |
| Drift | P | 24 | 24 | 0 | 0 |
| Wave | P | 24 | 24 | 0 | 0 |
| Spin | P | 24 | 24 | 0 | 0 |
| Noise | P | 0 | 0 | 0 | 0 |
| Flip | P | 24 | 24 | 0 | 0 |

### Measurements over the scored continuation

Each physical noise stream is counted once per synthetic draw. Sign errors use matched events. [Measurement audit including the bridge](s42-measurement.csv).

| Case | A matched | A missed | A extra | A wrong | P matched | P missed | P extra | P wrong |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Binary | 3151 | 27 | 1 | 0 | 3176 | 2 | 1 | 0 |
| M0 | 3153 | 25 | 1 | 0 | 3176 | 2 | 1 | 0 |
| M2 | 3155 | 23 | 1 | 0 | 3176 | 2 | 1 | 0 |
| Uniform | 3156 | 22 | 1 | 75 | 3176 | 2 | 1 | 17 |
| Random | 3160 | 18 | 1 | 76 | 3176 | 2 | 1 | 15 |
| Drift | 3170 | 8 | 1 | 47 | 3176 | 2 | 1 | 11 |
| Wave | 3152 | 26 | 1 | 23 | 3176 | 2 | 1 | 8 |
| Spin | 3153 | 25 | 1 | 35 | 3176 | 2 | 1 | 1 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Flip | 3154 | 24 | 1 | 0 | 3176 | 2 | 1 | 0 |

### Handoff and background

All identified repeats were removed. Every nearby distinct event was retained. Columns through nearby kept count cases and views. The last column counts positive draws with a duplicate at least once.

| Future | Method | Same center | Removed | Distinct removed | Unassigned removed | Same missed | Nearby kept | Positive draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | H-U | 109 | 109 | 0 | 0 | 0 | 755 | 3 |
| A | H-X | 144 | 144 | 0 | 0 | 0 | 720 | 4 |
| A | A-U | 144 | 144 | 0 | 0 | 0 | 720 | 4 |
| A | P | 144 | 144 | 0 | 0 | 0 | 720 | 4 |
| P | H-U | 39 | 39 | 0 | 0 | 0 | 825 | 2 |
| P | H-X | 72 | 72 | 0 | 0 | 0 | 792 | 3 |
| P | A-U | 72 | 72 | 0 | 0 | 0 | 792 | 3 |
| P | P | 72 | 72 | 0 | 0 | 0 | 792 | 3 |

[Primary handoff](s42-handoff.csv) · [Reference handoff](s42-known-handoff.csv). The two H-U peaks on noise came from two views. The two future detectors reuse the same prefix decisions.

| Future | Method | Noise peaks | Nonempty views | Prefix cutoff draws | Transfer calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | H-U | 2 | 2 | 0 | 0 |
| A | H-X | 0 | 0 | 0 | 0 |
| A | A-U | 0 | 0 | 0 | 0 |
| A | P | 0 | 0 | 0 | 0 |
| P | H-U | 2 | 2 | 0 | 0 |
| P | H-X | 0 | 0 | 0 | 0 |
| P | A-U | 0 | 0 | 0 | 0 |
| P | P | 0 | 0 | 0 | 0 |

[Noise audit](s42-noise.csv).

## Integrity, budget and interpretation

There were four engineering encodes, 960 study entries, 864 distinct inputs and 96 predeclared Binary/Flip copies. No exact identities were found against the checked inventories through S41. Collection took 502.359 seconds of the one-hour allowance. Analysis and verification remained within 60 CPU minutes and the 512 MiB allocation. The input identity check cannot rule out WhAM pretraining overlap in a field study.

Manufactured sequences covered 931 numerical comparisons and empty streams. Native replay checked all 960 input hashes, both sets of 480 continuation lists, clocks and calibration means. The full-spectrum projection discrepancy was below 9.78e−15. The independent implementation confirmed all 1,920 crossover choices and, for each detector, 3,840 blind and 240 shared Oracle decisions across all 21 predictors. The largest log-score discrepancy was below 1.85e−13 at tolerance 1e−8. Separate integer replay checked the 1,536 positive views and all 16 event summaries.

SHA-256 commitments

- [Calibration](s42-calibration.json) `b128e6c5ee1df3c372ed436bd6e6b553088582e180d8ccdaf4c1598f358083d5`
- Capture seal `5a3484cfc3bd47ea1c8d217fb625aec1157adbc3d2fadd22ec05db7804c83e11`
- Tracks `4f91865e38d3015f29b6a35091a4c408a1c5d17a8a5602e145b0b37e98fba7c2`
- Prefix lock `4c18980112237a115d2e78942c7485a06086bff5b74b56e766c27d37c92c7a39`
- [Forecast lock](s42-forecast-lock.json) `8b10fae3a452ef4d6ee7c8faa48d23a7d4a5eb9a3c2abdfb9aaa65ae15974d06`
- [Evaluation ledger](s42-ledger.json) `92d22e954e249fc65d76fb2c80aba81eea2e005c5f342a264899c5477c79fe9e`

A preselected ordering of two high-variance axes did not reveal the planted rule in block 10. The H-X result on Binary suggests useful information can be extracted from the same representation using paired acoustic features. The varying cases and Flip prevent a broad claim. The next unresolved question is whether an unlabeled direction chosen for reproducibility across independent receiver noise and crop shifts can retain the event mark. That would require a fresh test without selecting axes by their group outcomes.

## Verification bundle

Extract the accompanying archive and retain line endings. Run with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0 with assertions enabled.

```text
python -I -B s42_fit_check.py --portable
python -I -B s42_orientation.py
python -I -B s42_axes.py
python -I -B s42_preflight.py
python -I -B s42_check.py
python -I -B s42_handoff.py
python -I -B s42_diagnostic.py
python -I -B s42_geometry.py
python -I -B s42_verify_geometry.py
python -I -B s42_pairs.py
python -I -B s42_flip.py
```

The bundle contains original calibrated axes, calibration spectra and WhAM frame features, locked projections, decisions and the event-level summaries. Native training input regeneration, raw track and waveform audit and re-encoding require the previous training cache, earlier inventories, raw projections and local model environment. These are separate from the portable verification. No recording or WhAM weights are distributed here. This is computational replay of an internal synthetic study. The prior stops and W2 remain. Independent closed evaluation coordinated separately is required before any field claim.
