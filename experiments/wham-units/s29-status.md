# Peleng · S29 · A constant correction reduces false switches but cannot isolate every exception

**26 December 2026 UTC · Matched synthetic intervention · Stop the offset-only approach**

Using the training mean instead of each record's own mean cut the number of spurious WhAM switches from **677 to 373** across the same constant-polarity controls, a reduction of **44.9%**. The effect was present in all three views. Every one of the 24 draws still had at least one false change on one or both polarities. Neither rule recovered the isolated reverse pulse jointly on both backgrounds and all views for any draw.

Even allowing a different arbitrary additive shift for every individual record and view, **at most 18/24** draws could have passed the isolated-pulse criterion with these selected WhAM peaks and contrast scores. The prospective minimum was 20. This is a limit of additive shifts on this frozen readout, not a limit on every function of WhAM.

[Prospective plan](https://github.com/abarsegov/whales2human/commit/37c42e77ff17650cabf10f285b087e55aed2ddbb) · [Input pairs and reference lock](https://github.com/abarsegov/whales2human/commit/81364710af1010b14ffac1ce781da710c068ea6e) · [Selection and independent verification](https://github.com/abarsegov/whales2human/commit/3cd7fdbe22afa146f8edbe9f0180dfcdd0bbe5ff) · [Decision table](s29-summary.csv) · [Paired comparisons](s29-compare.csv) · [Polarity diagnostics](s29-diagnostics.csv)

## What changed

The [S28](s28-status.md) regression was trained on acoustic power at individual encoder frames without event annotations. Its weights, layer, relative total power and all selected times stayed fixed here. Only the signed power difference received a different constant within each record. H uses frozen WhAM block 10, D the codec embedding, HR the shifted-target WhAM control, and P directly measures the two spectral bands.

- **L** subtracts the mean raw linear projection in that scoring window and adds the training intercept.
- **G** subtracts the mean projection over 5,520 development frames instead. Those frames come only from S28 training records. This was the primary intervention.
- **M** replaces the intercept of L by the direct mean acoustic contrast of that test window. It uses an extra observation. It is a diagnostic, not an optimized offset.

Each new draw had irregular intervals of 80–160 ms, with the same timing, gain, phases and receiver errors across paired conditions. Binary and Spread shared signs with fixed versus varying magnitudes. Plus and Minus held one polarity throughout. FlipPlus and FlipMinus reversed a single interior pulse, with all samples outside that pulse unchanged. Noise retained only the background. Each draw was scored with receiver A, independent error B and a shifted A crop E, each on the same physical interval. The comparisons use matched draws and do not count views as independent samples.

## False changes on constant signals

| Readout | A | B | E | Total false changes | Records with a change / 144 | Draws with a change / 24 |
|---|---:|---:|---:|---:|---:|---:|
| H-L | 234 | 220 | 223 | 677 | 136 | 24 |
| H-G | 123 | 129 | 121 | 373 | 110 | 24 |
| H-M | 38 | 38 | 27 | 103 | 49 | 23 |
| P | 0 | 0 | 0 | 0 | 0 | 0 |

Each view has 24 draws × two polarities. Changes are counts of predicted reversals, not counts of independent trials. The intervention reduced the error burden while leaving the strict joint pass rate at zero. The acoustic mean reduced errors further. It did not generally restore the exact order of signs.

## Joint decisions by draw

Each column requires the same draw to succeed under A, B and E. Order combines Binary and Spread. Constant combines Plus and Minus with no predicted switches and marked F1 ≥.90. Isolated requires both single-inversion cases to contain exactly two predicted changes, both correctly directed between the true neighboring pulses, with timing and marked F1 ≥.90. For Order the corresponding switch criterion is F1 ≥.80. A reliable arm must reach 20 in each of Order, Constant and Isolated and have at most three Noise calls per view.

| Arm | Binary | Spread | Order | Constant | Isolated | All positive gates | Noise A / B / E |
|---|---:|---:|---:|---:|---:|---:|---|
| H-L | 24 | 7 | 7 | 0 | 0 | 0 | 0 / 0 / 0 |
| H-G | 24 | 9 | 9 | 0 | 0 | 0 | 0 / 0 / 0 |
| H-M | 24 | 11 | 11 | 1 | 2 | 1 | 0 / 0 / 0 |
| HR | 0 | 0 | 0 | 0 | 0 | 0 | 11 / 7 / 10 |
| D-L | 2 | 1 | 0 | 0 | 0 | 0 | 24 / 24 / 24 |
| D-G | 2 | 1 | 0 | 0 | 0 | 0 | 24 / 24 / 24 |
| D-M | 2 | 1 | 0 | 2 | 0 | 0 | 24 / 24 / 24 |
| P | 24 | 24 | 24 | 24 | 24 | 24 | 0 / 0 / 0 |

Moving from H-L to H-G gained three and lost one draw on Order, taking the intersection from seven to nine. Binary already passed on all 24 draws. The change was confined to Spread. Constant and Isolated each stayed at zero joint successes, with no paired gains or losses. H-G failed the required five-draw net improvement on Constant and the separate reliability gate. P passed the complete rule. HR's scarcity of false changes on constant signals coexisted with a failure to recover their signs.

## Why a different offset alone cannot reach the gate

A shift leaves the ranking of selected peaks untouched. In FlipPlus, the exceptional pulse must be assigned a negative sign and every other peak a positive one to obtain exactly two correct changes. This is possible only if that pulse has the unique lowest contrast score. For FlipMinus it needs the unique highest score. The pulse and both of its true neighbors must also be present as consecutive matched peaks, and the timing requirement must hold. Given those conditions, isolating that single extreme also ensures every time-matched sign is right. No shift was estimated using the test labels.

| Readout | Time and adjacency, both polarities | Feasible on positive background | Feasible on negative background | Feasible on both |
|---|---:|---:|---:|---:|
| H | 24 | 23 | 19 | 18 |
| HR | 0 | 0 | 0 | 0 |
| D | 24 | 4 | 7 | 1 |
| P | 24 | 24 | 24 | 24 |

All WhAM draws met the timing and adjacency prerequisite. Six failed only once the ranking condition was imposed across polarities and views. The independent checker enumerated all distinct assignments induced by a threshold, including tied scores and constant assignments. It agreed with the strict-extremum calculation. This test establishes feasibility only. It does not supply an estimator for any of the 18 potentially recoverable cases. A future method seeking this criterion must change the relative evidence at events, the event selection, or how the decisions use context.

## Integrity and reproduction

- The training reference was frozen before waveform generation. No new fit was made. Four engineering encodes and 504 test inputs took 287.55 s. Native input hashes were checked within the study and against nine earlier synthetic archives. The maximum relative support energy error was below 6.49 × 10⁻¹⁶. Repeatability, pooling, nuisance pairing, unchanged exterior and crop registration passed.
- Independent arithmetic on the captured features checked both raw and centered projections to within 1.16 × 10⁻¹⁴. After sealing all 4,032 prediction tracks, a separate replay regenerated the 504 inputs and direct powers and recalculated the reference from the original training feature means. Its largest discrepancies were below 2.67 × 10⁻¹⁵ for power and 3.22 × 10⁻¹⁵ for the training reference.
- The compact verifier reconstructs the clocks, signs, peaks, score shifts, per-draw metrics, paired counts and bound using only NumPy. Run `python -I -B s29_check.py` next to the result files. It starts from the retained raw projections and does not rerun the neural encoder. Independent source and reference replay needs the S28 training cache and originals. Full reconstruction uses the W v1.1 environment and previous archives. Run the S29 collection, selection and scoring scripts in order, then the check and replay scripts.
- Selection and scoring took 5.88 and 1.58 CPU seconds. Source and reference replay took 12.0 CPU seconds. The study through scoring used 25,916,906 bytes. No audio, weights, or full test feature matrices are in the portable bundle.

| Local file | SHA-256 |
|---|---|
| s29-ref.json | `0e1721ba3cdb60682bc6a8557dd46716f858150267b9ccb5992b4297c5da7c31` |
| s29-seal.json | `49a45df6afe6cc749baaa1848ff4efbc06779b08aa6890ce62364c5fa9dab63a` |
| s29-table.csv | `871b43947857cda8aee5698fa718b3d34bc49f5b97af6e86a082f722b3e54362` |
| s29-summary.csv | `0bc77c4c32b42fbedafd772a8f49c90810e5bae52896b9f8d03f8744a5730911` |
| s29-compare.csv | `11209bc83e9912c71ed86266136412c1653052654a394ea5d1aeac50bb2ed8b1` |
| s29-diagnostics.csv | `0f70157b0749b374229b96b732ab140a4baa0c134aa142e7f8332dee04227122` |
| s29-lock.json | `de83460978cb88f2f03c5064dd996a82b36aff95a06fc1962818787e3d8aadb8` |
| s29-tracks.npz | `0dd0bca2110f4093d402bcf6cba2e0b80515a19c75741497a275849f50d1d73c` |

**Stop.** Per-record centering contributes to false changes in this setup. Removing it at inference does not solve the problem. No threshold, layer or map was tuned on these examples. The result concerns synthetic spectral signs under acoustic supervision. It establishes no structural inventory in natural recordings. All previous stops remain in force. No field audio or external assessment material was used.
