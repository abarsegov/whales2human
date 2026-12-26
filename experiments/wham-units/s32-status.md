# Peleng · S32 · A hidden triple rule and a false grouping in ungrouped drift

**26 December 2026 UTC · Single synthetic recordings · Both claims stopped**

The frozen WhAM acoustic projection recovered the planted three-pulse groups and rule orientation before thresholding on **15/24** two-level draws across all four recording conditions, falling to **0/24** when the magnitude varied continuously with the very same sign sequence. After thresholding, neither version had a draw with a correct declaration in every condition. There were successful individual recordings. The two-level case had 33 correct declarations among 96 related views.

The grouping test itself failed a separate control. Even given exact pulse times and exact signs, the search declared a grouping on **16/24** smoothly drifting sequences with no planted partition. All 16 calls chose pairs with a positive product. A tendency for neighboring pulses to stay on the same side of zero can masquerade as a repeated pair.

[Prospective protocol](https://github.com/abarsegov/whales2human/commit/ff6bdb963387bdeccd04084f73671698c34d1cb3) · [Locked generators and encoder](https://github.com/abarsegov/whales2human/commit/4bfebd426817e351aa8384f972ad97381d7f68cd) · [Search, scoring and independent checks](https://github.com/abarsegov/whales2human/commit/d7c01741ba198d1436bc3bd2a89898630beb1f80)

## What was hidden

Across an 11 s recording, full triples of irregular pulses begin at a random offset of zero, one or two pulses. Two signs per triple are independent. A third makes their product equal to a single hidden q, +1 or −1, chosen afresh per draw. Sign indicates which of the two carrier bands has greater power. **Binary** uses two contrast levels. **Exact** has the same signs and a continuous distribution of magnitudes. In both cases a hard constraint connects three successive pulses with no cue from their individual or pair mark distributions. Spacings, energy and gain do not encode the boundaries.

The frozen block 10 projection H-G uses the prior S28 synthetic acoustic training and the S29 global reference. This tests one supervised readout of a frozen representation and a prespecified family of rules. Peaks, sign labels, group length, starting phase and q are all estimated independently from a single recording. A and B differ in receiver noise. E and F move the A and B crop 437.5 ms earlier, retaining the same absolute four-second interval. There is no reference recording, cross-view alignment or averaging in the search.

Each readout searches all offsets at lengths two, three and four. It chooses the most extreme two-sided binomial result for the sign products within complete groups and calls only at 9b ≤ .05. It uses at least six blocks. A correct location requires triple F1 ≥ .90 and the right q. All three times must match within one native frame for a triple to count. A detection also needs a call. One sign error can flip a product and one missed peak can shift the rest of a partition. With ten triples the two-sided score for zero errors is 2/1024. For one error it is 22/1024, already too large after the nine-way correction.

## Results

The first two columns are **located / detected** draws, requiring all four views to succeed on the same draw. The remaining columns count draws with a call in **any** view, irrespective of the proposed boundaries. All denominators are 24. The oracle receives true pulse times and signs once per draw and still has to find the grouping itself.

| Readout | Binary | Exact | Near | Broad | Coin | IID | Drift | Noise |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| WhAM H-G | 15 / 0 | 0 / 0 | 5 | 1 | 0 | 1 | 13 | 0 |
| Shifted targets HR-G | 0 / 0 | 0 / 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| Codec D-G | 0 / 0 | 0 / 0 | 1 | 2 | 1 | 0 | 10 | 0 |
| Direct power P | 24 / 24 | 24 / 23 | 20 | 1 | 0 | 0 | 16 | 0 |
| True times and signs | 24 / 24 | 24 / 24 | 20 | 1 | 0 | 0 | 16 | 0 |

- **Representation and readout.** H-G selected length three on 89/96 Binary views. Correct location held on 85/96 before thresholding and 33/96 after. Nineteen draws had a declaration in at least one view. For Exact the corresponding length, location and detection counts were 46, 38 and 3 out of 96. A threshold change preserving the selected partition could achieve at most 15 and 0 joint successes respectively. H-G's favorable Binary result does not transfer to variable magnitudes, even with the same signs and times. The direct acoustic comparator knows the source bands.
- **False grouping.** Coin and IID use independent signs matched to Binary and Exact respectively. Drift has Gaussian AR(1) dependence mapped to the same uniform marginal contrast as IID. There is no group partition. All 30 H-G Drift calls across 96 views chose k = 2, q = +1, as did all 64 P calls. The statistic assumes independent fair products under the ideal sign null. A correction for the number of candidate partitions does not remove the effects of autocorrelation. Noise produced no H-G peaks. The noise control gives limited information about other backgrounds.
- **Continuous alternatives.** Near and Broad contain real triples with probabilistic rather than compulsory sign agreement. For Near, P recovered the actual grouping and orientation before thresholding on 23 draws and detected it on 19. The oracle counts were 23 and 20. For Broad, P localized 12 and detected one. The oracle localized 13 and detected one. These are genuine dependencies. They do not identify a strictly discrete law.

No readout passed the joint grouping requirement of ≥20 detections on each strict source and ≤3 false draws on each ungrouped control. The additional strict-law gate failed for all. [Complete counts and selected lengths](s32-summary.csv) · [Decisions](s32-gates.csv)

## Why the exact law has an identification limit

Conditional on the offset and q, each triple in Exact has two independent fair signs. The third is their product times q. Any two signs have all four outcomes with probability 1/4. The magnitudes are independent of these signs. This makes the marginal and pair distributions of its **source marks** identical to IID. The corresponding statement holds for Binary versus Coin. It need not hold for a contextual neural representation, since a single frame may see several pulses.

In a smooth alternative the joint density of a complete triple on [−.9,.9]³ is

```text
f(z1,z2,z3 | q) = (1 + q tanh(z1/τ) tanh(z2/τ) tanh(z3/τ)) / 1.8³.
```

Integrating over any one variable eliminates the product term by symmetry. This model has a genuine third-order dependence and the same low-order distributions. It allows violations of the hard sign rule with positive probability. It is a model of **continuous dependence within groups**. Drift and the independent controls address the separate question of groups versus no groups.

Couple Exact and Near by sharing all draws except the possible sign inversion at the last pulse of each triple. Given the number N of complete triples, the probability of an unchanged 11 s waveform under this construction is at least pᴺ, where

```text
μ = E[tanh(m / .02)] = log(cosh(45)) / 45 = 0.9845967
p = (1 + μ³) / 2 = 0.9772492.
```

Here m is uniform on [0,.9]. The correction from the two endpoint margins matters. The first center is at least 640 samples, the last at most 175359 and adjacent centers are at least 1280 samples apart. Thus at most 137 pulses and 45 complete triples fit. This gives **p⁴⁵ = 0.3550085** as a uniform lower bound on identity. Neither additional crops nor another noise realization can distinguish the two laws on realizations where all marks coincide.

A detector can differ on at most the remaining probability mass. This follows by averaging the difference of the two binary decisions under the coupling, using the same internal randomness if needed. Even if a correct Exact detection requires all views while a Near false call requires just one, a shared realization cannot add a positive difference. The population gap is therefore at most **0.6449915**, below the **17/24 ≈ 0.70833** implied by the desired sensitivity and false-call rates interpreted as population fractions. Equivalently, for one complete synthetic draw and equal prior probabilities, even a classifier observing all the waves has accuracy at most **82.25%** under these two laws. This does not bound a test pooling many independent draws. The finite-sample gate is a separate calculation. This upper bound exploits a deliberately close alternative and is independent of WhAM, the search statistic and the hidden labels.

The argument assumes a detector acting on the signal without access to its generator name or file ordering. The two labels refer to different laws. Their observation distributions overlap. The calculation describes the proposed probability laws with fresh independent randomness. The finite seeded experiment below measures actual identities in a separate way.

## Exact identities in this experiment

For 12 of 24 draws, Exact and Near produced identical 11 s receiver waveforms. Each view had 13/24 identical 10 s inputs. **Fourteen** draws had at least one common input. The distinction matters because one common view is enough to force a Near call if a deterministic, single-record detector declares Exact in every view. Thus the largest possible count difference for this panel is **24 − 14 = 10**, below the required 20 − 3 = 17. With 20 Exact successes there would necessarily be at least ten Near call draws. This statement is independent of the classifier used, subject to identical decisions on identical single-record inputs. It does not require that all observed differences be detectable. All 52 repeated inputs were reused and their forecasts and proposals verified.

## Verification and scope

- The run used four engineering encodes and 716 distinct study inputs representing 768 logical records in 399.984 seconds. The S31 tracked input history was checked. Engineering repetitions and original temporal pooling agreed exactly. Maximum projection disagreement was below 1.78 × 10⁻¹⁴.
- Exact tails for six to twelve groups were verified by enumerating every fair sign outcome. Toy sequences checked empty records, cutoffs, tie order, starting offsets and both orientations. Independent code recomputed all 3,072 single-record searches, 192 oracle decisions, masks, group matches, counts, gates, overlap identities and population bounds. Source replay verified 5,520 training frames and all 768 logical inputs. The largest error in the separate reference, pressure, mark and power computations was below 3.3 × 10⁻¹⁵.
- Selection, proposal and scoring used 6.64 CPU seconds rounded, replay 26.16 CPU seconds and the independent checker under eight seconds wall time. Data files through scoring occupied 31,890,343 bytes. All checks were within budget.
- Run the following in order with Python `-I -B` and fresh output paths in the W v1.1 environment with earlier modules, manifests, training cache and local weights. The compact archive supports `python -I -B s32_check.py` with NumPy only. It checks the decisions from scalar projections and does not regenerate neural features.

```text
s32_collect.py
s32_select.py
s32_propose.py toy
s32_propose.py
s32_score.py
s32_check.py
s32_replay.py
```

| Artifact | SHA-256 |
|---|---|
| s32-seal.json | `a45d54e988d29c608b4cd92db16bdca8087bb225fc0fa3607ccffb5581b22a21` |
| s32-tracks.npz | `4b7a4382c39a873f98d75cc8d105054e439476f93c1674e73d9601df427cdf16` |
| s32-proposed.json | `69db1b9010e1bc9f557a5cf5a4ffea66a41bd200dd31017e33f4eee0fd814b58` |
| s32-truth.csv | `75489976156663a4fcea204f891b1c44556e8a0cee972ea7897305b36899071d` |
| s32-results.csv | `a39ee64ea2f410f00a0da715314bfc2d4894316d4cb7883c89231b74cb4f8e5f` |
| s32-summary.csv | `71751d59fad01577649a1f10043515011a6430770bbd1f168b23891e56ce7517` |
| s32-overlap.csv | `82fa94fee31d6ec0cd0cab461a2cf956df9db00abdb6827b000481cea07fb3d7` |
| s32-ledger.json | `a7b5a55f520b2503460fefdb539c379c5c630dc6cfb644a95ca9b22203560472` |

**Stop.** No tuning on these draws. The gap between the drift and independent controls makes serial dependence a necessary consideration in any fresh grouping experiment. This is evidence about synthetic acoustic measurement and a specific search family. No inference about natural whale units, field recordings or independent assessment data was made. Earlier stops remain in force.
