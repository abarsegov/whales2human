# Peleng · S102 · Does averaging over four frame phases recover stable event measurements?

31 December 2026 UTC · [Registered protocol](https://github.com/abarsegov/whales2human/blob/d3be5c2d27b91f351fb76ee2fe21e3163b19defb/experiments/wham-units/s102-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/cf4ae36bb871ea136cca53f35a1cfbe56afc15ea) · [Stop record](s102-stop.json) · [Russian replay guide](s102-readme-ru.md)

**STOP. The registered independent verification failed on the noise-count table.** The diagnostic results below cannot validate a unit detector. They show why it would be risky to treat an average that tracks a physical mark as a reproducible event score. The pre-audit [decision file](s102-gates.json) already rejected stability, order, the increment over the codec and the candidate claim.

## What stopped the study

The [frozen scorer](s102_score.py) assembled all four WhAM times followed by all four energy-detector times, then indexed auxiliary count fields as if the detectors alternated. Six of eight headings were assigned to the wrong arrays. The first affected row had two peaks at WhAM placement 192. The [original file](s102-noise.csv) reports zero there. [The independent audit](s102_verify.py) rejected it. We retained the failure, frozen scripts, input and output digests, and original table unchanged. The [stop replay](s102_stop.py) requires exactly that failure.

A [separate post-stop diagnosis](s102_diagnose.py) reconstructed all 384 counts directly from the sealed peak times. A fixed permutation explains every discrepancy. Values differed in 52 cells of 23 rows. [Corrected table](s102-noise-erratum.csv) · [Field mapping and totals](s102-diagnosis.json). No eligibility flag changed. Of 192 noise-only inputs, 31 had a WhAM peak, with 33 peaks in total. The energy detector produced none. No noise quartet met the matching rule. This is abstention under the joint rule. It gives no general estimate of a false alarm rate in natural background.

The diagnostic supplied the corrected table to the comparison routines in memory. The remaining checks reproduced 1,344 signal rows, every aggregate and decision, and the fitted projections with maximum absolute error below 5.56 × 10⁻¹⁶. No new inference or change to the registered decisions. The [future reporting function](s102_fields.py) requires named detector and placement keys, and passed all 40,320 insertion orders with distinct counts and all archived counts. It is outside the frozen study.

## Diagnostic observations on signals

A new synthetic draw comprised two independent renderings of four signed-delay laws and a matched noise panel. Within each rendering, gain, carrier phase, event times, edge packets and background were paired across laws. Each waveform occupied four positions separated by a quarter of a stride in phase. The analysis used 24 draws and exchanged the training and test recording folds. The reverse fit reuses the folds. All 768 signal inputs had the full sequence of 30 detections in each detector within the 35 ms tolerance. Training received anonymous quartets without physical times, labels, generator grouping or delay marks. The [prediction lock](s102-lock.json) preceded scoring.

### Average recovery versus reproducibility

On the independent-delay condition I, let r denote correlation of the pooled event score with true physical delay. The two disjoint opposite-phase pairs each suppress a shared first harmonic. Their agreement tests whether the mark survives a different choice of phases. Require at least 18/24 agreements ≥.80 per panel in each fold. A separate stricter check uses the weakest of all six individual-placement comparisons.

| Readout | Fold | Median absolute r | Absolute r ≥.70 | Sign agreement | Opposite-pair agreements ≥.80 | All six ≥.80 |
|---|---:|---:|---:|---:|---:|---:|
| H · block 10 | 0 | .811 | 23/24 | 81.0% | 0/24 | 0/24 |
| H · block 10 | 1 | .812 | 22/24 | 82.2% | 1/24 | 0/24 |
| D · codec | 0 | .792 | 21/24 | 79.7% | 0/24 | 0/24 |
| D · codec | 1 | .781 | 19/24 | 80.1% | 0/24 | 0/24 |
| U · acoustic | 0 | >.9999 | 24/24 | 96.0% | 24/24 | 24/24 |
| U · acoustic | 1 | >.9999 | 24/24 | 96.3% | 24/24 | 24/24 |
| T · interval | 0 | .109 | 0/24 | 51.0% | 24/24 | 24/24 |
| T · interval | 1 | .117 | 0/24 | 51.5% | 24/24 | 24/24 |

Sign agreement permits one common orientation per fold. H had median pair concordance .663 and .661 on I. Even across all four signal laws the largest H count was two of 24 per fold and panel. The four-position mean can covary with a real delay while either constituent pair remains unreliable. The interval control illustrates why positional stability alone is insufficient. Median paired H gains in absolute r over D were .021 and .023, short of the required .05 despite more wins in each fold. The four-band physical baseline U was much more accurate on these particular pulses.

Across individual H scores on I the first Fourier mode accounted for median fractions .404 and .410 of four-view squared energy, the second .103 and .107. With four samples these modes also include higher harmonics that alias into them. H lag on I was .037 and .056. Comparing directly with [S99](s99-status.md) cannot establish a causal reduction because the draws and fitted directions changed. [All arms, panels and placement statistics](s102-stability.csv).

### Discrete versus continuous order

All panels have the same stationary uniform physical delay distribution. G has a conditional sign jump, C is smooth and matches its lag correlation, S is smooth and matches both lag summaries. Q is negative adjacent sign correlation minus the negative lag statistic. The criterion needs mean Q ≥.05 on G, ≤−.05 on C, and more Q on G than C in at least 18 draws of each fold.

H mean Q on G was −.051 and −.041. G exceeded C in 14/24 and 13/24 comparisons, and exceeded S in 16/24 and 10/24. U and exact centered delays each beat C in 24/24 in both folds. Both also produced a jump-like response to S in both folds. The test cannot support a discontinuity. [Panel means](s102-summary.csv) · [Paired counts and exact tests](s102-comparisons.csv).

## Separate ideal measurements

The [sign bound](s102-resolution.md) concerns one law generating 48 new paths at the specified resolution. At 5% false jump probability under S, observing every true sign alone limits power to less than 40%. Adding a flag for proximity to zero permits over 85% power with perfect calibration. In a [separately registered calibration study](s102-calibration.md) the same rule with a midpoint estimated per path from its extremes detected only 1.65% of jumps. These calculations are independent of the measurement failure and say nothing directly about WhAM performance.

## Checks and scope

The 960 inputs passed the original placement gate. Five aligned samples in three quartets differed by at most one adjacent float32 step, up to 4.45 × 10⁻¹⁶. The CPU preflight took 221.3 seconds and one frozen GPU pass took 1,007.5 seconds. Batch invariance and clock fixtures passed. An [independent frame audit](s102_raw.py) verified 960 unique inputs, native synthesis, conversion, placement, clocks, both detectors and event vectors. The largest discrepancy in the independently reconstructed waveforms was below 6.60 × 10⁻¹⁵, in model contrasts below 5.16 × 10⁻¹⁴ and in acoustic centroids below 1.43 × 10⁻¹³ samples.

The [ledger](s102-ledger.json) pins the original outputs. The local bundle contains event-level replay and all per-recording signal rows. S94 and S100 have incomplete manifests. We reserved their streams and cannot claim exhaustive hash exclusion. Keep the S99 and S100 stops. No field data, outside assessment, or schedule changes. W v1.0, W2 and C134 stand. Any further measurement test needs a fresh stream, a correctly keyed noise table and evidence of agreement on disjoint placements before interpreting a pooled result.
