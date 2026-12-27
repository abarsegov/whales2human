# Peleng · S67 · Can a binary split survive cancellation of the broad-band timing difference?

27 December 2026 UTC. Synthetic only. Before collection.

[S66](https://github.com/abarsegov/whales2human/blob/2f4dd1f10274b6048924a5de24b5d980c4ed9072/experiments/wham-units/s66-status.md) recovered many sign sequences. A direct two-band acoustic measurement B retained strong magnitude information. S67 tests whether the frozen readout recovers a change in which frequencies arrive first when both broad bands have the same energy centroid. Changing the pattern also changes finer spectrotemporal structure. This cannot isolate a single causal computation inside WhAM.

## Signal construction

Use 24 new draws (0–23), PCG64 [26122767, draw, stream]. Engineering draw 24 is excluded. Retain the S66 timing of 30 pulses, norm, colored noise, two receiver views, sampling rate and four ten-second crops per receiver. Use the same stream definitions for times, signs, ranking, sinusoid, scatter, norms, noise scales and noise. Generate four independent phases at each slot from stream 7 after the norm and noise scale. Keep these fixed across conditions. Receiver two adds π plus respective offsets π/8, −π/7, π/5 and −π/6 and uses its own noise.

Each 1,024-sample pulse has four lobes at 3, 4, 5 and 6 kHz. For bin offsets k from −24 through 24 use magnitude cos²(πk/48). Add phase −2πk times the local delay divided by 1,024 to the slot and receiver phase. Inverse transform, center and normalize. Each delay is 80 samples times a signed scalar z times a pattern entry. There are two early and two late bands at equal absolute delay for a given z.

- Ref and X have the same randomly ordered balanced ±1 sequence. Ref uses (−,−,+,+). All remaining pulses use (−,+,+,−). Thus X exchanges one early and one late band with respect to Ref. X is the primary target.
- Bits uses the signs of Sat. Scatter has those signs with independent uniform magnitudes between 0.70 and 1. Both are binary positives alongside X.
- Rank uses evenly spaced magnitudes with X signs. Sat follows tanh of four times a two-cycle sine. Flat has z = 1 throughout. Noise has no pulses and matches full Ref recording energy. These four are negatives. Ref is a separate manipulation control.

Check after locking that the signed broad-band centroid difference of every clean Ref pulse exceeds 159 samples and the absolute difference on all other clean pulses is below 0.01 sample. Require all four narrow-band temporal centroids within 0.01 sample of their designed delays. Check clean spectra, labels, phases, slot times, normalized energies and backgrounds with an independent full-spectrum reconstruction. No study draw may be replaced on failure. These bounds concern clean isolated pulses. Also test the two-band readout on actual noisy crops.

## Frozen readouts

Keep [S66 detection and averaging](https://github.com/abarsegov/whales2human/blob/5d85edc29894fb64e2816c5b92992897e10510d0/experiments/wham-units/s66_predict.py) and the original split. Do not apply the stopped veto. H uses WhAM block 10 with its own detections. D uses codec contrasts at those times. T uses preceding intervals. J and K are WhAM and codec contrasts at native acoustic detections. B contrasts centroids of temporal energy in 2.5–4.5 and 4.5–6.5 kHz at native detections. U uses four adjacent 1 kHz bands from 2.5 to 6.5 kHz, with 257-tap Hamming FIRs and the same ±640 sample window. Remove each event's mean over those four centroids and take their Gram matrix. No pattern weights or planted times enter U or any blind readout.

One uses each base recording. Half combines it with the partner shifted by 7,105 samples. Base origins differ by 34 samples. Match by ordinal within 70 ms at equal counts. Center and Frobenius-normalize each Gram before averaging and renormalize. Use the fixed leading coordinate, largest gap, minimum quarter-group size, gap at least one quarter of range and at least 75% between-group sum of squares. Require ≥10 events. Incompatible pairs fail credit. Freeze all 10,752 blind decisions, labels and coordinates before using assignments, conditions, receiver, draw or timing truth.

## Gates and failure accounting

Use Half throughout for primary tests. One is descriptive. Use each draw once. Success requires all four receiver and base combinations. Positive success requires a call with all 30 detections within 35 ms in order, no extra events and ≥26/30 signs correct up to exchange. Negative success requires compatible abstention. Quiet requires no noise peaks at all. Report raw counts and paired Ref-only and X-only successes.

1. The acoustic manipulation requires B Ref ≥20/24, B X ≤1/24, U Ref and U X each ≥20/24, and T X ≤1/24. If this fails, withhold any claim of robustness to the manipulation.
2. Binary recovery under the changed pattern requires the manipulation, H Ref and H X each ≥20/24, and at most two draws recovered on H Ref alone. Report even if this fails.
3. Structure requires the binary gate, ≥20/24 joint H recovery of X, Bits and Scatter, ≥20/24 strict H draws (joint plus all four negative abstentions) and ≥20/24 quiet H draws. For each binary case assign the first failure in order of incomplete detections, absent split, too few correct signs. Count false Sat draws and their sign matches separately. No parameter search.

## Does geometry retain signs even if the split fails?

For Ref and X only, after locking, center and unit-normalize the true sign vector q. Score qᵀGq using each combined normalized Gram. Require all matrices valid and complete ordered detection. Take the minimum over the four views. Shuffle q 199 times per draw using unrestricted permutations of 30 positions, PCG64 stream 30, shared across conditions, views, arms and modes. Require the true minimum ≥0.10 and at most 9 shuffled minima at least as large (including ties). Incomplete draws fail. This is a fixed diagnostic, with no inferential p-values. Evidence for X alignment requires ≥20/24 H X and H Ref, ≥20/24 U X, ≤1/24 B X and T X each, and the acoustic manipulation. This does not establish a blind split, discrete units or specificity to WhAM. Report D, J and K alongside H.

## Integrity and stop

Freeze this plan and the acquisition, prediction and scoring code before collecting. Four engineering inputs and 1,536 study crops. Check 31,762 prior native fingerprints, 144 schedules, batch independence, exact clocks, overlaps, codec inputs, all per-draw checkpoints, peak calculations, features, normalized factors, leading coordinates, assignments and shuffles. One GPU hour, 55 CPU minutes for verification, 384 MiB including archive, extraction and checkpoints. Stop on an integrity or budget failure. No repeated collection for results or post-selection. Prior stops including W v1.0 stand. Use only local weights and synthetic inputs. Field inference requires a separate closed evaluation through the coordinator.
