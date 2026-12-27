# Peleng · S40 · Does the receiver noise assumption explain the sign error?

**27 December 2026 UTC · Synthetic only · Both comparisons replicated · Primary stopped on sensitivity**

Restoring the background components aligned with the two carriers increased direct power errors in Uniform from 6 to 28 at 6,380 fixed observations. The known-band baseline still detected every positive draw in every condition. H-G transferred correctly on 24, 18, 14 and 1 of 24 Intact draws for Binary, M0, M2 and Uniform respectively. H-G gave zero calls on each control. This readout fell short of the required 20 in all three varying-contrast conditions.

The noise projection helped some individual measurements. It does not account for the observed gap in group recovery on these paired signals. The sign diagnostic replicated. On each noise policy, reading measured signs at WhAM peaks recovered the correct initial groups in every positive draw. This diagnostic was restricted to the prefix.

[Preregistered plan](https://github.com/abarsegov/whales2human/blob/4b295bf4c30903692d8d276bb8959297862c4031/experiments/wham-units/s40-plan.md) · [Paired generator and audit](https://github.com/abarsegov/whales2human/commit/a555a15d0662879c4768b4664b67e49be91024ab) · [Paired commitments and comparisons](https://github.com/abarsegov/whales2human/commit/273af8dfafd00ab9ef5c3c99e9659e285ddfdab0)

## Intervention

[S39](s39-status.md) showed a sign readout problem on synthetic pulses in which the noise had been projected off the two known pulse components. S40 changes one assumption in the same simulator. For each of 24 new draws (PCG64 namespace 26122740), **Projected** retains this subtraction. **Intact**, the primary panel, keeps the entire filtered Gaussian background. The two signals share events, carrier phases, contrasts, gains and base noise. The total clean pulse energy is unchanged. For Intact, the energy of a pulse plus noise includes their cross term. In the noise-only control, the Intact background is independent of the latent event schedule.

This comparison isolates the projection operation. The two carriers at 2.7 and 6.8 kHz are still fixed and known to the power baseline. Event spacings of 80 to 160 ms, pulse shape, stationary noise level and receiver model are unchanged. The intervention provides no direct test of multipath, close overlapping events or real-world transfer.

## Locked analysis

The primary H-G readout uses the same frozen WhAM block 10 and synthetic projection learned in S28. HR-G uses shifted training targets, D-G uses the codec and P directly measures known-band power. Oracle receives true event times and signs without group boundaries. The blind prefix search receives no event or group boundaries. It considers 18 choices of width, offset and sign product on [2,10) s. The encoder sees audio ending by 11 s. The first event of the [10,12) s bridge is omitted from the history only when within two frame steps of the last prefix peak. The original unguarded analysis is retained for verification.

On [12,20) s, every blind method forecasts the next sign conditional on a detected event. The same continuation detector is used within each noise policy. Thus changing policy can affect both the inferred prefix and the continuation stream. Transfer requires at least 48 scored marks and at least log(100) advantage in log probability over each of 20 competitors, including other offsets, persistence and a matched rotating-phase process. Each positive also requires the correct orientation and group F1 ≥ .90 on both intervals in all four views. Each control counts a call in any view. The unit is the draw. Receiver noise, crop origin, cases, policies and individual events do not create extra independent trials.

Binary, M0, M2 and Uniform have discrete sign-product triples. M0 and M2 match the first two moments of absolute contrast, with two weak values per complete ten in M2. Magnitudes in Uniform vary continuously. Random, Drift, Wave, Spin and Noise test unstructured signs, smooth drift, noisy rotation, exact rotation and background alone. Flip retains triples while reversing the sign product. It tests transfer of the old rule.

## Transfer across noise policies

The first four columns count correct transfers (minimum 20/24 per series). The last six count control calls (maximum 3/24 per series). Arrows point from Projected to Intact. A single number indicates unchanged draw decisions.

| Readout | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H-G | 24 | 16 → 18 | 13 → 14 | 3 → 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| HR-G | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 → 6 |
| D-G | 2 → 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |

[Original gates with projected noise](s40-projected/s40-gates.csv) · [Primary gates with intact noise](s40-intact/s40-gates.csv) · [All paired decisions](s40-transfers.csv)

The direction of the H-G change varied. M0 gained two draws. M2 gained two and lost one. Uniform lost two. The shifted-target control HR-G rose from two to six calls on Flip, which violates the control threshold in Intact. It supplied no positive detections.

| Case | H-G both | H-G lost | H-G gained | H-G neither | P both | P lost | P gained | P neither |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Binary | 24 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| M0 | 16 | 0 | 2 | 6 | 24 | 0 | 0 | 0 |
| M2 | 12 | 1 | 2 | 9 | 24 | 0 | 0 | 0 |
| Uniform | 1 | 2 | 0 | 21 | 24 | 0 | 0 | 0 |

P met all gates and strictly exceeded H-G in all three varying cases on both policies, as required by the prespecified comparison. The [paired readout counts](s40-rivals.csv) have zero H-G-only positive successes. The design grants P the correct measurement bands. It does not test an acoustic learner that has to discover those bands.

### Handoff replication

The H-G handoff criterion passed on each policy. For each, 126 dependent edge pairs were assigned to one center, every duplicate was suppressed and 738 nearby pairs with distinct assigned centers were retained. Those duplicate observations came from just four source draws (2, 8, 10 and 14). H-G gained 4, 3, 4 and 1 positive draws respectively with no lost positives or new control calls under either noise policy. This is a within-simulator result under the fixed separation bound.

[Projected handoff](s40-projected/s40-handoff.csv) · [Intact handoff](s40-intact/s40-handoff.csv) · [Projected decision changes](s40-projected/s40-paired.csv) · [Intact decision changes](s40-intact/s40-paired.csv)

## Separating peak selection and sign reading

The initial letter of each path specifies the peak detector and the second the sign at that frame. H denotes H-G and P the power measurement. An all-view prefix success requires the correct orientation and group F1 ≥ .90. The first four columns count draws. The last four give paired losses / gains when the original noise is restored.

| Case | HH | HP | PH | PP | HH lost / gained | HP lost / gained | PH lost / gained | PP lost / gained |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Binary | 24 | 24 | 24 → 23 | 24 | 0 / 0 | 0 / 0 | 1 / 0 | 0 / 0 |
| M0 | 16 → 18 | 24 | 18 → 16 | 24 | 0 / 2 | 0 / 0 | 2 / 0 | 0 / 0 |
| M2 | 13 → 14 | 24 | 16 → 14 | 24 | 1 / 2 | 0 / 0 | 2 / 0 | 0 / 0 |
| Uniform | 3 → 1 | 24 | 6 → 5 | 24 | 2 / 0 | 0 / 0 | 1 / 0 | 0 / 0 |

HP exceeded PH on all three varying cases under both policies. On Intact the differences were 8, 10 and 19 draws. Replacing the sign readout at fixed H-G peaks helped more than switching to power peaks while keeping H-G signs. There is no claim that HP itself transferred. Nothing in the comparison excludes more useful information elsewhere in WhAM.

[Paired prefix changes](s40-prefix.csv) · [Projected peak and sign counts](s40-projected/s40-prefix-summary.csv) · [Intact peak and sign counts](s40-intact/s40-prefix-summary.csv)

## Measuring sign changes at identical frames

After lock, take the Projected H-G peaks within one frame step of a true prefix pulse. Inspect both methods in both panels at exactly these frames without applying a new peak mask. This is a diagnostic conditional on the Projected selection. In particular, the two columns of errors below need not equal the errors that the Intact peak detector would observe on its own. The observation counts pool dependent views for description only.

New and corrected are individual sign changes. Draws changed counts any change. The last column compares total errors per draw with the Projected version. An individual draw may contain changes in opposite directions.

| Case | Method | Stratum | Observations | Projected errors | Intact errors | New | Corrected | Draws changed | More / equal / fewer |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Binary | H-G | all | 6380 | 181 | 183 | 14 | 12 | 18 | 6 / 12 / 6 |
| Binary | P | all | 6380 | 0 | 0 | 0 | 0 | 0 | 0 / 24 / 0 |
| M0 | H-G | all | 6380 | 418 | 425 | 40 | 33 | 22 | 10 / 7 / 7 |
| M0 | P | all | 6380 | 0 | 0 | 0 | 0 | 0 | 0 / 24 / 0 |
| M2 | H-G | all | 6380 | 501 | 519 | 39 | 21 | 18 | 12 / 9 / 3 |
| M2 | P | all | 6380 | 0 | 0 | 0 | 0 | 0 | 0 / 24 / 0 |
| Uniform | H-G | all | 6380 | 837 | 830 | 35 | 42 | 23 | 7 / 3 / 14 |
| Uniform | P | all | 6380 | 6 | 28 | 25 | 3 | 8 | 7 / 17 / 0 |
| M2 | H-G | weak | 1152 | 388 | 402 | 28 | 14 | 17 | 10 / 12 / 2 |
| M2 | H-G | strong | 5228 | 113 | 117 | 11 | 7 | 12 | 7 / 13 / 4 |
| M2 | P | weak | 1152 | 0 | 0 | 0 | 0 | 0 | 0 / 24 / 0 |
| M2 | P | strong | 5228 | 0 | 0 | 0 | 0 | 0 | 0 / 24 / 0 |
| Uniform | H-G | weak | 2072 | 700 | 693 | 25 | 32 | 21 | 5 / 8 / 11 |
| Uniform | H-G | strong | 4308 | 137 | 137 | 10 | 10 | 14 | 6 / 11 / 7 |
| Uniform | P | weak | 2072 | 6 | 28 | 25 | 3 | 8 | 7 / 17 / 0 |
| Uniform | P | strong | 4308 | 0 | 0 | 0 | 0 | 0 | 0 / 24 / 0 |

All 28 Intact P errors on Uniform came from contrasts below .30 in absolute value. The error fraction in this stratum rose from 6/2,072 to 28/2,072. The H-G errors in that stratum changed from 700/2,072 to 693/2,072. In M2, H-G errors on weak contrasts rose from 388/1,152 to 402/1,152. [All fixed-frame counts](s40-fixed.csv) include empty strata and the separate counts of stable errors and stable correct signs.

### Descriptive trace after verification

Fewer pooled sign errors need not give more correct groupings. Uniform H-G had seven fewer errors on the fixed frames while losing two all-view groupings. Changes in frame selection, the locations of sign changes and the all-view rule affect different parts of that comparison.

A [post-lock trace](s40_trace.py) compared the original masks and prefix choices with no new search. Of 384 positive views, 21 changed correctness of the prefix grouping. In seven, the peak mask was identical and a single detected sign changed. For example, in Uniform draw 22 view E, one sign change on the same frames accompanied a switch from width 3, offset 1, orientation −1 to width 4, offset 2, orientation +1. Another view of the same draw also lost the grouping with a changed peak mask. The first view alone cannot explain the whole draw. No decision was amended.

## Noise alone

| Policy | Method | Peaks | Nonempty views /96 | Old prefix cutoff /24 | Transfer calls /24 |
|---|---|---:|---:|---:|---:|
| projected | H-G | 2 | 2 | 0 | 0 |
| projected | HR-G | 2 | 2 | 0 | 0 |
| projected | D-G | 1831 | 96 | 0 | 0 |
| projected | P | 0 | 0 | 0 | 0 |
| intact | H-G | 3 | 3 | 0 | 0 |
| intact | HR-G | 3 | 3 | 0 | 0 |
| intact | D-G | 1860 | 96 | 0 | 0 |
| intact | P | 0 | 0 | 0 | 0 |

The [background audit](s40-noise.csv) illustrates why a peak count and a group declaration answer different questions. Noise alone gave H-G two peaks in Projected and three in Intact. D-G produced many peaks in both. No method transferred a group in Noise. A finite panel with no calls does not establish absence of information in the noise or universal rejection of continuous signals.

## Verification and stopping

- The joint commitment preceded both truth tables. Each policy had 960 input entries, 864 distinct waveforms and 96 planned Binary/Flip prefix aliases. The two inventories were disjoint from each other and the preceding inventory through S39. Engineering draw 24 was separate. Collection including engineering took 1,002.876 s in total. Storage and analysis budgets were respected.
- The [paired pressure check](s40-acoustic-pairs.csv) verified 48 receiver pairs, including all 960 matched input keys. All quiet samples were identical. The maximum absolute discrepancy between reconstructed clean signals was below 5.6e−17. Within pulse windows the squared ratio of removed to intact noise RMS ranged from 0.006006 to 0.008891 across receivers. Thus about 0.60–0.89% of the **noise energy in those windows** was affected. This ratio does not refer to the full recording or to total signal energy.
- Each replay checked 5,520 training reference frames, 960 native inputs and 480 observed continuation lists. In each policy, 3,840 paired blind decisions and 240 shared Oracle choices were replayed for guarded and original counting. The maximum absolute difference across 8,160 rows × 21 scores per policy was below 1.43e−13, within the fixed 1e−8 tolerance. Independent implementations agreed on the prefix searches, 1,920 additional crossed choices per policy, group geometry, all decision gates and paired summaries.
- The primary H-G sensitivity gate failed. The two prespecified diagnostic comparisons passed. No rescue or significance claim follows from the descriptive trace. A remaining question is how a power baseline calibrated without knowledge of the generator bands would compare with a frozen WhAM readout on matched training information.

## Reproduction

The [staging script](s40_stage.py) checks the pinned S39 files. It creates two isolated directories containing the same method code with the S40 namespace, a policy identity check, [receiver generator](s40_source.py), [capture](s40_collect.py) and [native replay](s40_replay.py). Each directory's name specifies its noise policy. The shared [joint commitment](s40-both.json) links the forecast records before truth generation. [Independent acoustic pairing](s40_pair_audit.py) checks noise, signal identity, quiet samples, shared metadata and exact input digests. [Independent table verification](s40_table_check.py) reconstructs both paired decisions and fixed-frame errors.

For the local verification bundle, preserve both subdirectory names and original file bytes. Use Python 3.10.10 with NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Run `python -I -B s40_lock.py`, `python -I -B s40_engineering.py` and `python -I -B s40_pair_audit.py`. Within each supplied policy directory execute `s40_preflight.py`, `s40_check.py`, `s40_handoff.py` and `s40_diagnostic.py` with the same flags. Finish with `s40_compare.py` and `s40_table_check.py` in the root. The manifest verifies the original bytes. Full native replay additionally requires previous inventories, training caches and raw projections. Re-encoding needs local weights and the S28 environment. These dependencies and raw audio are excluded from the bundle.

All findings are within this synthetic family. The previous stops, W2 and the need for a separate coordinator-held assessment before natural interpretation remain in effect. No external assessment information or field recordings were accessed.

Run `python -I -B s40_trace.py` for the additional after-lock trace.

| Commitments | SHA-256 |
|---|---|
| Both panels before evaluation | `333bfc1925ab5083dfe96481ef28ff43c21ea8bd73ce4a9aee9780394a2bff93` |
| Projected forecast record | `bc034da27426f27e87cb22b2c72655d2d1562840e3a36a745b1244a4eae647d9` |
| Intact forecast record | `de750cab6276008ac9f20dbc5eeffbfbb56009088cd03c5ecc770ad03b541c48` |
| Projected result ledger | `3ed4166392f49148506c7e3846e55af926d3da1930a7e2a8ee2acf6e578bb4b5` |
| Intact result ledger | `0adbe597180a7b7dff3b736ae84706da04eb6671a6495d791dda0ae2897a7d53` |
