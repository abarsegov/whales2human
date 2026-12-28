# Peleng · S80 · Is there a reproducible ordering without sign labels?

28 December 2026 UTC · Synthetic development · Before panel generation

[S79](https://github.com/abarsegov/whales2human/blob/2fb57a874d0bdd2078b1328123636b9a9b9b80c1/experiments/wham-units/s79-status.md) found a within-sign association for a linear delay after using the true signs to orient and residualize the axis. S80 uses an order readout that never orients towards a target, subtracts sign means or partitions events by sign. Can the leading axis say which of three detected events lies **between** the other two in delay? A coherent answer survives reversal of the whole axis. The stronger test asks whether this order follows reassigned magnitudes at fixed signs, persists across phase and background changes and reproduces across recordings.

## Fresh signals

Retain the [S79 signal, clocks and readout](https://github.com/abarsegov/whales2human/blob/ccfa287220c40e0beedbe46bb16b18a5ed1b3174/experiments/wham-units/s79-plan.md) with PCG64 [26122880, draw, stream]. Use 24 paired draws, two recordings with independent timing, phases, amplitude and background, 30 events and a permuted second order. Draw 24 remains engineering only. Use the same S79 perturbation streams and four placements at each of three rotations.

Let u be the shuffled odd midpoints of [−1,1], s = sign(u), and p = (−1,+1,+1,−1). Use signed delays in ms multiplying p. Keep the binary, constant, transient and noise controls. Retain one steep condition as a stress test.

| Cases | Delay or manipulation |
| --- | --- |
| Match, Swap, Phase, Back | Two values ±5√(899/2700). Swap 14 signs or redraw phase or interior background separately as in S79. |
| Rank | Linear 5u. |
| Reverse | 5(s−u). This reverses magnitude order within each sign, preserves every sign and leaves the histogram unchanged. |
| RPhase, RBack | Rank with only phase or interior noise redrawn, shared with Phase or Back respectively. |
| Sharp | Steep tanh(8πu) normalized to the same second moment. Report against latent u despite rounding ties. |
| Flat, Burst, Noise | Fixed delay, random-phase transients, energy-matched background alone. |

The waveforms of Rank and Reverse differ in 28 positions. Within each recording keep times, carrier phases, amplitudes and additive background identical between these two. Their midpoint schedules agree on the middle identity for all 910 triples with a common sign and disagree for all 3,150 triples with both signs. This follows because every mixed triple has exactly two events of one sign. Reversing their order changes which one lies between the other two. The other interventions preserve all 4,060 target middles. Ref only checks manipulation.

## Anonymous readout and integrity

Use frozen block 10 at WhAM peaks with V4 as primary H. Keep codec D on the same peaks, J and K at acoustic peaks, four-band centroid U, broad delay B and preceding interval T. Retain K4 as descriptive. Reuse S79 detector, centered similarity matrices, agreement across placements and rotations, and unchanged binary rules. Shuffle input and recording indices with engineering streams 81 and 82. Lock the leading unit coordinate alongside every available sign candidate before evaluation. Require a valid S79 direction with eigengap >10⁻⁸ and absolute coordinates >10⁻¹⁰. Orient towards the first detected event only for storage. Use no true signs, supplied boundaries, identities, order or condition during inference.

For each unordered triple choose the event with the middle coordinate. Any coordinate separation within the triple ≤10⁻¹⁰ counts as unresolved and earns no credit. A common positive or negative rescaling cannot reverse the middle identity except at the numerical tie threshold. Lock coordinates and their deterministic middle rule before any scoring. Never select an orientation, sign cutoff, layer or subset for order recovery.

Exclude 71,290 earlier native hashes and 696 earlier schedules. Preflight all 6,912 inputs, 576 placements grouped by recording and condition, both hash sets, clocks, synthesis, centroids, rotations and interventions before loading weights. Require aligned native identity and the unchanged WC-01 limit of one float32 step and 10⁻⁷ absolute for unrotated translated samples. Verify all 24 checkpoints, 8,064 decision slots and stand-alone replay. Independently recover coordinates by SVD and middles by distance. Require identical calls and middle counts, product tolerances 10⁻⁹ relative and 10⁻⁸ absolute, statistics within 10⁻⁸ absolute. Stop on any integrity or budget failure. No replacing draws or partial scoring.

## Registered endpoints

Always report paired draws out of 24. One draw includes both recordings. All event cases require a usable matrix, exactly 30 detections within 35 ms of the true times without extras on every view and both recordings. For ordinal scores additionally require an available coordinate in both. Missingness counts as failure. The 4,060 dependent triples only measure one recording.

1. **Blind binary discrimination.** Use the S79 primary rule with R ≤0.40, L ≥0.75, at least 20% per side and F ≥0.40. Require ≥26 correct signs up to interchange on both recordings of each binary condition, and no call on any other condition. Require ≥20 joint passes on all twelve and ≤1 false-split draw per negative, counting any call even on incomplete negatives. Report both older rules separately. Require U in both pooling modes to pass all eleven non-Sharp cases together in ≥20 draws with ≥20 complete Sharp pairs and no usable Noise matrix. Require B and T to have ≥20 complete pairs and ≤1 correct split on each binary condition per mode. Stop substantive claims on failed calibration.
2. **Order recovery.** Score middle identities against the true sequence on Rank, Reverse, RPhase and RBack. Use u as a fictitious order on Match, Phase, Back, Flat and Burst, where no such gradation was generated. A recording passes when at least 455/910 common-sign triples and 1,969/3,150 mixed triples are correct. The thresholds close one quarter of the distance to perfect recovery from guessing among three, or among two when only signs are known. Sign strata are used for scoring only. Require both recordings and all four linear cases jointly in ≥20 draws with ≥20 complete pairs and ≤1 passing draw on each fictitious order. U must meet the same requirements. Also report Rank alone, Rank with Reverse, and Rank with each nuisance change. Report Sharp separately and never use it as a binary success. No ordinal result counts as a discrete discovery.
3. **Direct reproducibility.** After lock, align recordings by simulator identity for evaluation only. Count the fraction of all 4,060 triples on which both recordings choose the same middle, without referencing the true order or sign for this comparison. Require ≥2,030 matching triples on Rank, Reverse, RPhase and RBack individually in the same draw and ≥406 more matches on Rank than on Match. Require ≥20 joint draws and the same U check. This is conditional on known correspondence at evaluation. Report medians of complete draws, including the Rank minus Match difference. A claim of reproducible order requires both endpoints 2 and 3 and ≥20 simultaneous successes.
4. **Intervention details.** Show correct counts against original and reversed schedules on the mixed triples, correct common-sign counts and total coverage. Report median within-draw means of complete pairs. A descriptive check counts mixed triples answered correctly under both schedules and stable common-sign triples correct under both. Do not treat these as independent observations or choose a new cutoff. For any shared H and D claim require both streams to meet the same criterion. No superiority testing.

## Budget

One preflight ≤60 minutes. One collection ≤190 minutes including four technical inputs. Verification ≤250 CPU minutes. Disk ≤3,500 MiB including 24 checkpoints, archive and unpacked replay. Exercise the excluded engineering draw, dimensions and synthetic examples before collection. No training, retries after weak results, field recordings or independent evaluation. W2, W v1.0 and all previous stops stand. Any field inference requires separate closed evaluation through the coordinator.
