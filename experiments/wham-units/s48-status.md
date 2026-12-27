# Peleng · S48 · Does the delayed response require the sixth pulse?

**27 December 2026 UTC · Frozen WhAM · Synthetic inputs only**

The response to moving the fifth pulse remained detectable across all four placements or omissions of the sixth waveform in **23 of 24 draws**. This includes time windows in which the reference pulse had been removed. Its presence was unnecessary for detection on this panel. Neither the test for a sizeable reproducible interaction nor the stricter test for stable curves passed. A delayed response to the displaced pulse remains plausible, as does an influence of the preceding four pulses. The result does not identify a discrete unit.

[Plan before generation](https://github.com/abarsegov/whales2human/blob/099238de5cf0bb0706076719c1a766015a6c5a46/experiments/wham-units/s48-plan.md) · [Code before encoding](https://github.com/abarsegov/whales2human/commit/0a2cc39f7ec7404a6b586f587366a306058da097) · [Decisions](s48-gates.json) · [By draw](s48-draws.csv) · [Summary](s48-summary.csv) · [Ledger](s48-ledger.json)

## Question and matched intervention

In [S47](s47-status.md) the effect of moving the fifth of six pulses extended past the local sixth pulse after subtracting an acoustic prediction. A delayed response to the fifth pulse alone could explain some or all of that result. A direct test keeps the fifth-pulse displacement identical and changes what happens to the sixth pulse.

The new panel consists of 24 independent synthetic draws from namespace 26122748. Each draw contains five series about 1.5 s apart with ±40 ms jitter. Relative to each original reference time, the five shared pulse centers are −600, −480 ± f, −360, −240 and −120 ± n ms. Both offsets are independent integers from 320 through 640 samples at 16 kHz with independent initial signs per series. Keep f fixed. Reverse the sign of n in each series together to move the fifth pulse 40–80 ms. Use the exact same pulse waveforms in the four comparisons.

| State | Sixth waveform | Events per recording | Interpretation |
| --- | --- | ---: | --- |
| Local | At the reference | 30 | Exchange the two gaps adjacent to the fifth pulse |
| Early | 840 ms before it | 30 | Place the sixth waveform before its original series |
| Late | 560 ms after it | 30 | Place it after the analysis window |
| Absent | Omit it | 25 | Remove it without inserting a remote substitute |

State labels refer to the location or absence of the original sixth waveform. The fifth-pulse movement in the last three states no longer exchanges a pair of adjacent intervals with a local sixth pulse. This is intentional. Both the number and the waveform identities are preserved under relocation. The gap distribution across states is not preserved. The Absent condition additionally reduces energy and count.

### Equal energy and matched noise

As in S47, B and E use independent background noise and crop origins 7,000 samples apart. Within each receiver all eight versions share the same background. **Matched** removes noise projections on the clean displacement difference and the three sixth-pulse trains. Those four waveform vectors have disjoint support. This matches total recorded energy across the six occupied versions and makes the energy decrease in the two Absent versions exactly the energy of the five omitted pulses, within numerical tolerance. **Raw** uses the original unmodified noise draws, retaining all noise cross terms. Both conditions operate on paired inputs. Only the 24 draws count as independent replicates.

## Measurement without retraining

Use the 459 paired frames of S45. Freeze the S44 readouts C (paired WhAM mark), H (WhAM timing score), A (first component of the full power spectrum) and the [25-frame S45 predictor](s45-model.json) L12. The primary residual R subtracts the L12 prediction L from C within each receiver. For this subtraction, standardize C and A over all 459 frames and eight versions jointly within draw, noise condition and receiver. This common scale ensures that a purely additive displacement response cancels in the interaction. The alternate residual O repeats the subtraction using the original separate whole-record normalization. L12 has access to twelve earlier and twelve later samples. Neither WhAM nor the regression uses the supplied reference times.

For each state, compute the signed displacement effect D as the series with the fifth pulse moved minus its original version. For X in Early, Late and Absent define LX as (D_Local − D_X) / 2. Define Remote as (D_Early − D_Late) / 2. These contrasts compare responses to the same movement. The same movement would cancel for an additive sum of independent pulse responses using the common scale.

- **Full** uses all 435 central frames without reference positions. The signed comparisons use the known paired versions.
- **Tail** concatenates the same 15 frames from the midpoint-clock sample closest to each reference through lag +14. It uses 75 values whether or not a pulse is present at the reference. The displaced pulse is outside the direct acoustic windows there. Both remote locations are outside even the 25-frame acoustic prediction support throughout Tail.

For each combination of noise condition, normalization and region, require root mean square (RMS) ≥.10 on each receiver and B/E cosine similarity at least .30 higher than after rotating E by +217 frames for Full or +30 for Tail. Both cosines are defined as zero if either RMS is below 1e−10. To count a region the effect must pass for both R and O under Matched and Raw on the same draw. Both requires both regions on that draw. Every positive gate requires ≥20/24 draws. No stacking across variants, states or regions to inflate sample size.

### Three joint decisions

1. **Persistence** requires the displacement effect in all four states on the same draws.
2. **Modulation** requires all three contrasts against Local on the same draws, with Remote meeting its Both criterion in at most three draws. This tests for a reproducible effect of the local sixth pulse beyond sensitivity to which remote location is used.
3. **Stability** requires persistence and an additional comparison of curves within each receiver. Compare each other displacement effect with Local. Require Euclidean norm of their difference divided by the Local norm ≤.30 and cosine ≥.80. Require this jointly for all alternatives, both receivers, both normalizations, both noise conditions and both regions on ≥20 draws. These tests include scale changes. A negative modulation test by itself cannot establish stability.

## Controls

The frozen S45 model predicts E's C from B's A using separate recording normalization. Average the two displacement versions in each draw. Entries below are medians of matched Pearson correlation, the control rotating E by +217 frames and their paired difference. Wins count advantages ≥.40. Each row required ≥20 wins, median matched ≥.50 and absolute median rotated ≤.10. [Transfer data](s48-transfer.csv)

| Noise | State | Matched | Rotated | Gap | Wins | Decision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Matched | Local | 0.8527 | -0.0002 | 0.8458 | 24 | Pass |
| Matched | Early | 0.8549 | -0.0067 | 0.8619 | 24 | Pass |
| Matched | Late | 0.8683 | -0.0012 | 0.8643 | 24 | Pass |
| Matched | Absent | 0.8545 | -0.0025 | 0.8543 | 24 | Pass |
| Raw | Local | 0.8523 | -0.0013 | 0.8476 | 24 | Pass |
| Raw | Early | 0.8544 | -0.0060 | 0.8618 | 24 | Pass |
| Raw | Late | 0.8688 | -0.0011 | 0.8637 | 24 | Pass |
| Raw | Absent | 0.8544 | -0.0024 | 0.8541 | 24 | Pass |

All 24 draws also passed the joint A Full control. A was effectively zero on Tail for each displacement. Interactions on A and its common-scale linear prediction L were below the 1e−10 RMS tolerance in both regions. This checks the support of the edits and the algebra of the contrasts. It does not rule out nonlinear acoustic explanations.

## Registered results

Counts out of 24. Decisions use Both. Remote is the comparison between the two distant placements. Its zero hits satisfy the separate ceiling of three for interpreting Modulation.

| Effect | Full | Tail | Both | Decision |
| --- | ---: | ---: | ---: | ---: |
| Local | 24 | 23 | 23 | Pass |
| Early | 24 | 23 | 23 | Pass |
| Late | 24 | 23 | 23 | Pass |
| Absent | 24 | 23 | 23 | Pass |
| LEarly | 0 | 2 | 0 | Fail |
| LLate | 0 | 0 | 0 | Fail |
| LAbsent | 0 | 8 | 0 | Fail |
| Remote | 0 | 0 | 0 | Fail |
| Persistence | 24 | 23 | 23 | Pass |
| Modulation | 0 | 0 | 0 | Fail |
| Stability | 0 | 0 | 0 | Fail |

Draw 14 missed the Tail similarity advantage. All other draws passed Persistence. Across the entire trace every interaction missed the joint amplitude requirement. Near the reference the Local versus Absent contrast met both requirements in eight draws. The smaller contrasts and the joint failure do not exclude modulation below these thresholds.

### Why stability failed

For each draw and comparison take the largest relative change and smallest cosine across the eight receiver, noise and normalization combinations. The first two numeric columns are medians of those extrema over draws. The last three columns count draws meeting the respective limits across all eight combinations. These descriptive breakdowns do not change any decision.

| State | Region | Largest relative change | Lowest cosine | Norm passes | Cosine passes | Both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Early | Full | 0.36551 | 0.93882 | 0 | 24 | 0 |
| Early | Tail | 0.42181 | 0.92549 | 0 | 24 | 0 |
| Late | Full | 0.3832 | 0.92749 | 0 | 24 | 0 |
| Late | Tail | 0.44181 | 0.92062 | 0 | 24 | 0 |
| Absent | Full | 0.44761 | 0.91571 | 0 | 24 | 0 |
| Absent | Tail | 0.4838 | 0.91046 | 0 | 24 | 0 |

For every comparison the cosine requirement held in all 24 draws. In each draw at least one relative change exceeded .30. A high cosine permits a substantial change in magnitude. For instance, on Matched R in Tail, median RMS on B was .5092 in Local and .5897 in Absent. These medians describe different distributions and are not a paired test.

### Amplitude and similarity checks separately

Each column still requires both normalizations and both noise conditions, with amplitude checked on both receivers. These are descriptive counts.

| Effect | Region | RMS passes | Excess passes | Both |
| --- | ---: | ---: | ---: | ---: |
| Local | Full | 24 | 24 | 24 |
| Local | Tail | 24 | 23 | 23 |
| Early | Full | 24 | 24 | 24 |
| Early | Tail | 24 | 23 | 23 |
| Late | Full | 24 | 24 | 24 |
| Late | Tail | 24 | 23 | 23 |
| Absent | Full | 24 | 24 | 24 |
| Absent | Tail | 24 | 23 | 23 |
| LEarly | Full | 0 | 13 | 0 |
| LEarly | Tail | 4 | 11 | 2 |
| LLate | Full | 0 | 20 | 0 |
| LLate | Tail | 2 | 9 | 0 |
| LAbsent | Full | 0 | 24 | 0 |
| LAbsent | Tail | 12 | 16 | 8 |
| Remote | Full | 0 | 14 | 0 |
| Remote | Tail | 0 | 12 | 0 |

### Matched noise residuals

Medians of individual measures across draws, with hits counted per row. Each excess is calculated before taking its median. The [summary CSV](s48-summary.csv) includes Raw and the other axes.

| Axis | Effect | Region | RMS B | RMS E | Cosine | Shifted | Excess | Hits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | Local | Full | 0.2955 | 0.3022 | 0.7681 | -0.0002 | 0.7703 | 24 |
| R | Local | Tail | 0.5092 | 0.5133 | 0.8042 | 0.0407 | 0.7648 | 23 |
| R | Early | Full | 0.3231 | 0.3237 | 0.8017 | -0.0063 | 0.8225 | 24 |
| R | Early | Tail | 0.5608 | 0.5766 | 0.8519 | 0.0691 | 0.7786 | 23 |
| R | Late | Full | 0.3241 | 0.3290 | 0.8065 | 0.0015 | 0.8052 | 24 |
| R | Late | Tail | 0.5670 | 0.5778 | 0.8538 | 0.0827 | 0.7739 | 23 |
| R | Absent | Full | 0.3425 | 0.3457 | 0.8083 | 0.0001 | 0.8043 | 24 |
| R | Absent | Tail | 0.5897 | 0.5986 | 0.8610 | 0.0782 | 0.7785 | 23 |
| R | LEarly | Full | 0.0510 | 0.0534 | 0.3839 | 0.0068 | 0.3725 | 0 |
| R | LEarly | Tail | 0.1015 | 0.1008 | 0.3994 | -0.0393 | 0.4711 | 8 |
| R | LLate | Full | 0.0528 | 0.0548 | 0.4360 | 0.0066 | 0.4421 | 0 |
| R | LLate | Tail | 0.1011 | 0.1058 | 0.4388 | 0.0127 | 0.4880 | 9 |
| R | LAbsent | Full | 0.0607 | 0.0613 | 0.5398 | -0.0050 | 0.5314 | 0 |
| R | LAbsent | Tail | 0.1173 | 0.1141 | 0.5281 | -0.0306 | 0.5448 | 13 |
| R | Remote | Full | 0.0182 | 0.0188 | 0.4994 | 0.0081 | 0.5087 | 0 |
| R | Remote | Tail | 0.0178 | 0.0197 | 0.6727 | 0.1212 | 0.5192 | 0 |
| O | Local | Full | 0.3116 | 0.3130 | 0.7859 | -0.0054 | 0.7830 | 24 |
| O | Local | Tail | 0.5274 | 0.5301 | 0.8162 | 0.0509 | 0.7561 | 23 |
| O | Early | Full | 0.3203 | 0.3187 | 0.8040 | 0.0016 | 0.8224 | 24 |
| O | Early | Tail | 0.5627 | 0.5695 | 0.8520 | 0.0693 | 0.7829 | 23 |
| O | Late | Full | 0.2989 | 0.3080 | 0.7977 | 0.0042 | 0.7962 | 24 |
| O | Late | Tail | 0.5274 | 0.5399 | 0.8482 | 0.0653 | 0.7677 | 23 |
| O | Absent | Full | 0.3596 | 0.3615 | 0.8021 | 0.0009 | 0.8045 | 24 |
| O | Absent | Tail | 0.6158 | 0.6234 | 0.8573 | 0.0765 | 0.7787 | 23 |
| O | LEarly | Full | 0.0521 | 0.0566 | 0.3996 | -0.0055 | 0.3749 | 0 |
| O | LEarly | Tail | 0.0965 | 0.0965 | 0.3567 | -0.0060 | 0.3729 | 4 |
| O | LLate | Full | 0.0543 | 0.0583 | 0.4478 | -0.0029 | 0.4561 | 0 |
| O | LLate | Tail | 0.0918 | 0.0950 | 0.3490 | 0.0141 | 0.3354 | 2 |
| O | LAbsent | Full | 0.0629 | 0.0644 | 0.5355 | -0.0008 | 0.5146 | 0 |
| O | LAbsent | Tail | 0.1150 | 0.1104 | 0.4570 | -0.0442 | 0.4647 | 11 |
| O | Remote | Full | 0.0236 | 0.0238 | 0.5770 | 0.0286 | 0.5881 | 0 |
| O | Remote | Tail | 0.0241 | 0.0224 | 0.7475 | 0.0287 | 0.6108 | 0 |

## Interpretation and next test

The S47 observation survives without a local terminal event. A purely delayed response to the fifth pulse could still contribute even after subtraction of the linear acoustic predictor. Four earlier pulses remain in every series and global context, gain or nonlinear processing may affect response sizes. A direct follow-up would measure the displacement response with the earlier pulses also removed and test its ability to predict the response in a series on fresh draws. The paired edits and Tail windows are experimental probes. This design cannot identify units in unmarked natural recordings or establish separation from continuous latent structure.

## Reproducibility and limits

The test used PCG64 namespace 26122748. A separate four-encode engineering test verified that changing the other input in the batch did not change the repeated response. The 768 study inputs were distinct from one another, the engineering inputs and the 17,458 earlier input identities checked. Collection took 421.63 s. Maximum errors in clean pulse energy and the repeated projection calculations were approximately 4.441e-16 and 2.665e-14. For each draw and receiver, add back the five missing clean pulse energies in Absent, then take the range across versions divided by their mean. The maximum over all Matched crops was 6.249e-16. For Raw the median across draws of the larger receiver discrepancy was 0.234%, with maximum 0.505%.

An independent implementation reconstructed all native waveforms with a simultaneous least-squares projection for the Matched background. It checked times, edit support, energy, input digests and both spectral scores. Maximum pressure and spectral differences were approximately 7.215e-15 and 2.220e-15. Scalar verification of 4,608 effect rows and 1,152 shape comparisons gave maximum discrepancy 1.25e-14. Independent code recomputed the 384 transfer rows and all decisions. Separate checks covered 192 summaries, 264 per-draw outcomes, file identities and acoustic nulls. Budgets were one GPU hour, 30 CPU minutes of analysis and verification and 128 MiB of added files including the extracted bundle.

| Artifact | SHA-256 of original bytes |
| --- | --- |
| s45-model.json | `1e57f182e234cc0d81f6033fe34bdee9c15c3da7fdab6100f1698336cc4989ea` |
| s48-seal.json | `1160dc1f42be8ff1c5dbd26ec1b4c940c4a1ac8db16bd9ecd050bf7da1217699` |
| s48-tracks.npz | `0a4565e375c63d9189008cb0fea9d4f02bb0e31c39c9238cb9870c78a50cec46` |
| s48-ledger.json | `160d54d2a5f784e9c66cd8b4599a47c61289d9bc71284c1bb0587b7e3c7436dc` |

Extract the bundle without changing line endings. Run from that folder with assertions enabled. The tested environment used Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s48_replay.py
python -I -B s48_verify.py
python -I -B s48_audit.py
python -I -B s48_check.py
```

The archive supports input regeneration, spectral checks and numerical verification from stored projections. Re-encoding the waveforms requires the previous pinned engine, caches, inventories and local weights outside the archive. Input digests cannot establish independence from pretraining. W2, W v1.0 and all earlier stops stand. No field recordings or independent assessment data were accessed. An independent assessment through the coordinator is required for any field claim.
