# Peleng · S27 · Different spectral histories can give WhAM identical inputs

**26 December 2026 UTC · Paired synthetic inputs · Existence result for the frozen four-stream interface**

At spread **1/128**, four of 24 draws contained a view where an exactly two-level source and its continuously valued counterpart gave the **same 2,300 integers** to WhAM. In all four cases the full 14-stream codec still distinguished the waveforms. The direct acoustic statistic ranked the two-level version higher on all 24 draws across all three views. The information loss in those four cases occurred when selecting the input streams.

At **1/2**, no such equality was observed. The fixed WhAM projection nevertheless passed the paired ranking on only **11/24** draws across views and did not pass the standalone screen. Thus exact input equality cannot explain the broad-spread failure of this readout.

[Plan locked before rendering](https://github.com/abarsegov/whales2human/commit/79c6ee6044495e1d74ff7c76f99528a1fcea55fb) · [Renderer and instrumented extraction](https://github.com/abarsegov/whales2human/commit/9ee67c6b1faab3563ae8d3a5ed46b88e8cb63116) · [Scoring, source replay and separate verifier](https://github.com/abarsegov/whales2human/commit/540f39b397f7be5ad41e6437b19323e77fb0c742)

## What the example proves

For a fixed input clock, deterministic inference and no side information, any function of the four input streams has to return the same answer on two identical arrays. This applies before selecting a layer or searching for boundaries. In a pair with opposite source labels, at least one label must then be wrong or undecided. The premise here is **exact equality of integer arrays**, with no distance threshold. Equal hashes of the pooled representations were also checked as a consistency condition.

One example is draw 5, view A, binary against p7. The normalized FP32 inputs differed by 0.2352% in relative Euclidean norm. Their full codec outputs differed at 39 positions. None was in streams 1–4. The pooled block-10 arrays had the same digest. The other three examples at this spread were draw 6 in E (58 changed codes), draw 15 in A (52) and draw 20 in A (57). All indices are zero-based. The count of four refers to four distinct draws with at least one affected view.

This establishes an ambiguity of exact mark values for these synthetic inputs. It does not exclude recovery of their common sign sequence, approximate grouping at a declared resolution, or information available to a separate waveform-based system. The paired sources share the very same sign sequence, so this experiment cannot rule out recovering that structure.

## How often was a distinction lost?

Each draw used A (original), B (independent receiver error) and E (start advanced 7/16 seconds with the same absolute scoring interval). Each cell counts draws out of 24. Rows share signs and nuisance draws. They are not independent replicates.

| Spread a | Equal first four in A / B / E | Any view | All views | Full codec equal in any / all | Maximum correct pairs in every view, reading each separately | Maximum with all three views jointly |
|---|---|---:|---:|---|---:|---:|
| 1/2 | 0 / 0 / 0 | 0 | 0 | 0 / 0 | 24 | 24 |
| 1/8 | 0 / 0 / 0 | 0 | 0 | 0 / 0 | 24 | 24 |
| 1/128 | 3 / 0 / 1 | 4 | 0 | 0 / 0 | 20 | 24 |
| 1/2048 | 20 / 20 / 20 | 24 | 12 | 15 / 1 | 0 | 12 |
| 1/32768 | 24 / 23 / 24 | 24 | 23 | 24 / 16 | 0 | 1 |
| 1/524288 | 24 / 23 / 24 | 24 | 23 | 24 / 23 | 0 | 1 |
| Noise | 0 / 0 / 0 | 0 | 0 | 0 / 0 | 24 | 24 |

At a = 1/2048, each view had 20 equal pairs but their membership differed. Every draw had at least one equality and 12 had three. Thus a standalone classifier of the four streams could recover both labels in all three views on at most zero of these 24 paired draws. A classifier allowed to combine all three views of each recording could do so on at most 12. These are **sample upper bounds on joint paired success**, not single-record accuracy estimates. No bounds are inferred between the tested spreads. See [per-view code differences](s27-collisions.csv) and [paired bounds](s27-bounds.csv).

## Testing one record without a boundary search

[S26](s26-status.md) required the same motif in three recordings. Here every bin has a contrast x = (.9/√3)(b + a d)/√(1+a²) where b is a balanced sign, and d is centered separately within signs, has RMS one and magnitude at most 1.9. All nonzero spreads have 40 distinct measured-window **latent** contrasts. Timing, phases, signs, gain, noise, contrast mean and second moment are paired. This construction has no change in sign labels between conditions. It tests spread around two levels, not the shape of unobserved motion between pulses.

For each 40-bin track, center it and take mean absolute value divided by RMS. Call this S. Compare the two-level track with its paired alternative, and separately declare a single track two-level-like if S ≥ .97. Perfect latent measurements would give S = 1/√(1+a²). The screen intentionally accepts small deviations. It cannot identify exact discreteness even with a perfect instrument.

| Readout | Binary calls in all views | Paired wins at 1/2 | At 1/8 | At 1/128 | At 1/2048 | At 1/32768 | At 1/524288 |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 0 | 11 | 2 | 3 | 0 | 0 | 0 |
| HR | 0 | 5 | 3 | 7 | 0 | 0 | 0 |
| D | 0 | 2 | 3 | 0 | 0 | 0 | 0 |
| P | 24 | 24 | 24 | 24 | 12 | 8 | 7 |

H is the S22 acoustically supervised direction on frozen WhAM block 10. HR uses mismatched training pairs. D is the corresponding codec projection. P measures low versus high power in the two bands chosen for the generator. No new training, scale or layer search was used. Wins require the same draw to rank correctly across A, B and E. H won 18, 19 and 20 comparisons separately at spread 1/2, but the joint result was below the required 20. None of H, HR and D called binary or noise on any view. A lack of false positives here cannot demonstrate a useful detector.

Only P passed the standalone gate at 1/2. It also ranked binary higher on every paired example at 1/8 and 1/128 while accepting both alternatives as two-level-like on every view. The latter is expected from the prespecified tolerance. No arm passed the standalone screen for a narrower spread. See [view-specific statistics](s27-ranks.csv) and [all joint decisions](s27-summary.csv).

## Checks and limits

- Six engineering encodes compared the pinned forward pass with two repeated captures. All 576 study pressures and all 576 normalized FP32 inputs were unique. Native hashes were disjoint from the seven specified previous manifests. The full codec produced integers from 0 to 1023 on a 14 × 575 grid. Extraction checked that the exact first four streams reached the embedding. Maximum matched relative per-bin energy discrepancy was below 8.49 × 10⁻¹⁶.
- The collection sealed in 322.70 s. Scoring took 0.30 CPU s. Regeneration verified all 576 native and FP32 inputs, relative distances and direct readouts in 85.09 CPU s with NumPy 2.2.6 and SciPy 1.15.3. A separate vectorized checker reproduced all four CSV reports, checked input uniqueness and verified the implications of code equality for both pooled feature digests and all neural tracks. This is a numerical replication on the same synthetic material.
- In the compact bundle run `python -I -B s27_check.py` for the complete table check, or `python -I -B s27_inputs.py` with SciPy for the native reconstruction. The additional `--fp32` check requires the pinned W v1.1 adapter environment. Starting from an empty study output location in the original environment, run [s27_collect.py](s27_collect.py), [s27_score.py](s27_score.py), [s27_check.py](s27_check.py) and [s27_inputs.py](s27_inputs.py) with the last script's `--fp32` option. The compact replay requires no weights. Generating new codes requires the original frozen model.

| File | SHA-256 |
|---|---|
| s27-data.npz | `813299e060131e31f1a5987e0d889cc6cffaab5c692555a8a5994340e562dc59` |
| s27-seal.json | `21f0c4cb992648d141c064032f8b9e882a4d3b1cbf437880aaac07779f2454fd` |
| s27-collisions.csv | `be631dc3f821cb029ce353a9a0d5e41c9dafd5ceed7dd7daed91e34ccaf0657a` |
| s27-bounds.csv | `dbd648020de67fef00d2e32a75f0c6179702f0f097a3753cbfe3965503bbdb61` |
| s27-ranks.csv | `ee89091f9cfeb8f9e59919ac7b4f9fb9de2b24e76bf626ea9802331a18342f89` |
| s27-summary.csv | `56fc4e1e588ac721c9bd8a0105db33048d27aa6d379548a741d369521fe75a81` |

**Stop.** H failed the locked broad-spread and standalone criteria. Exact two-level interpretation is untenable on the collided inputs. There is no inferred universal resolution, no statement about natural repertoire size and no reason to reuse these draws for threshold selection. Earlier stops remain in force. No field audio or external assessment materials were used.
