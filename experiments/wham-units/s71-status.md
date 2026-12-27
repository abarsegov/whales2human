# Peleng · S71 · Moving an unchanged interior and exchanging the edges

27 December 2026 UTC · Synthetic development · No field inference

**Decision.** The near return failed the predeclared position criterion on both primary signals. It also failed the two stronger criteria. Exchanging the two specific edge packets by itself had a very small effect. A shift close to an integer number of frame steps still changed the measured similarity substantially. The stronger result on graded delays is descriptive only.

[Plan before collection](https://github.com/abarsegov/whales2human/blob/43a32292639bebd39aed07e9ec9d9ebb84959569/experiments/wham-units/s71-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/tree/714a170459635c492f1c1aa11d9158daaf56d4a5/experiments/wham-units) · [All readouts](s71-results.json) · [Per-draw table](s71-selected.csv)

## What moved

Two synthetic recordings per draw contained 30 impulses each, with independent schedules, phases and noise. X reverses which pair of frequency bands, inner or outer, arrives first. Flat fixes this delay pattern while carrier phases and timing vary. Rank samples a gradient of 30 signed delays. The Noise condition has no impulses. Use all 24 new draws. No supplied event times, counts, correspondences or conditions enter similarity estimation. Source information is used in construction and after locking for scoring. All comparisons are within a recording.

The interior including its own background was translated in whole units of 160 native samples. Each unit becomes exactly 441 converted samples. Two 150 ms noise packets stayed at the ends or exchanged places at fixed times. All 16 layouts of each interior have exactly the same native values after undoing the permutations. The frozen conversion and encoder were unchanged. Four placements use the indicated shifts, each averaged with a second staggered measurement 270 ms later.

| Interior displacement | Converted samples | Nearest frame offset | Residual in converted samples |
| --- | ---: | ---: | ---: |
| Baseline | 0 | 0 | 0 |
| 1.01 s, near return | 44,541 | 58 | −3 |
| 0.99 s, left flank | 43,659 | 57 | −117 |
| 1.03 s, right flank | 45,423 | 59 | +111 |

For each placement use the off-diagonal event similarities after removing additive effects per impulse and normalizing the matrix. Compare the baseline with the near return (N) and each flank (mean F). E is the average loss of similarity after exchanging the two packets at a fixed placement. For each recording under each edge layout the position test requires N−F ≥0.05. The edge test additionally requires N−F ≥ E+0.05. The two-sided test adds a margin of 0.025 over each individual flank. Require success for both recordings and both edge layouts in at least 20/24 draws separately on X and Flat.

## Results

All comparisons on the three signal conditions were complete. Every crop had to recover the ordered 30 impulses within 35 ms, without extra peaks. The four-band acoustic control U met its stability requirement on all 24 draws on X, Rank and Flat, with no usable matrix on Noise. H denotes WhAM block 10 at its own peaks. D uses the codec at those peaks. Reported values are medians of draw means. Differences were computed within draws.

| Readout | Signal | N | F | N−F | E, millionths | Position | Edge | Two-sided |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | X | 0.716 | 0.677 | 0.034 | 0.902 | 2 | 2 | 1 |
| H | Flat | 0.741 | 0.695 | 0.042 | 0.708 | 4 | 4 | 3 |
| H | Rank | 0.793 | 0.676 | 0.123 | 1.006 | 23 | 23 | 22 |
| D | X | 0.530 | 0.466 | 0.066 | 0.091 | 7 | 7 | 6 |
| D | Flat | 0.534 | 0.458 | 0.067 | 0.082 | 8 | 8 | 7 |
| D | Rank | 0.643 | 0.437 | 0.198 | 0.125 | 24 | 24 | 24 |
| U | X | 1.000 | 1.000 | 0.000 | <0.001 | 0 | 0 | 0 |

A near-return advantage is expected to vanish for a control that stays identical across all placements. Alternative acoustic peak times gave 2/24 X and 3/24 Flat position passes on WhAM (J), and 8/24 X and 7/24 Flat at the codec (K). Noise produced no usable matrix on any arm. The WhAM detector was completely quiet on 14/24 Noise draws, and the native detector on 24/24.

**Retention check.** At baseline, near return, left and right, the medians of H similarity with the known delay outer product were 0.185, 0.185, 0.190 and 0.167 on X, and 0.045, 0.048, 0.044 and 0.046 on Rank. All four U values exceeded 0.999 for both. The strong position effect in Rank therefore cannot be used as evidence that H recovered the grades. This comparison uses known delays after the lock and carries no discovery or transfer credit.

## What the failed test leaves open

[S70](https://github.com/abarsegov/whales2human/blob/d824310ec700b69d6e03e57fde5b0713a5237258/experiments/wham-units/s70-status.md) passed a different placement test. In S71 the near return is 3 samples short of 58 steps at 44.1 kHz, about 68 microseconds. That is only 0.39% of a 768-sample frame, yet corresponds to about 73° at 3 kHz and 147° at 6 kHz. In S70 the residual at the near return was about 0.54 converted sample. Absolute translation, staggering, interior and edge construction also changed across studies. No single difference is identified as causal. Small edge losses here apply to this specific swap with silent gaps. They do not bound all edge or context effects.

**Additional description after scoring.** Is there an obvious gain if the two placements are only 20 ms apart? Compare each flank with the 1.01 s placement instead of the baseline. With H the median similarity was 0.669 on X and 0.692 on Flat. The median paired differences relative to comparing the flanks with the baseline were −0.004 and −0.002. This check uses the already locked matrices. It changes no decision. [Code](s71-short.py) and [draw values](s71-short.csv) are provided.

A next experiment should compare exact frame returns with small controlled residuals before using similarity as a proxy for stable units. Nothing here establishes that the acoustic structure of sperm whales is discrete or continuous.

## Integrity and replay

Collection including engineering checks took 2,646.625 seconds. Four technical inputs were separate from the 3,072 study inputs. Verification covers 38,674 previous native fingerprints, 264 earlier schedules, 48 new schedules, companion independence, eight rational clocks, 24 [checkpoints](s71-checkpoints.py) and the [converted tensors](s71-codec.py). After reversing the native permutations there were zero differing samples. The converted arrays differed from their aligned references at 25 of 1,270,080,000 non-reference positions. The maximum absolute difference was 2.22 × 10⁻¹⁶, within one float32 spacing. The inputs were checked against the tensors actually delivered to the codec.

[Independent replay](s71-replay.py) reconstructs the edge packets and tapers, audits all 10,752 matrix slots, fits additive effects with QR over 435 unordered pairs and computes similarities through squared distances. It covers 2,688 layout records and 672 draw rows. No field data, external assessment or training. W2, W v1.0 and earlier stops, including S70 cross-recording claims, stand. Any field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `385f7b35f0cef30e53b33fee99371c5c6f7dc27ad7f234806e3f08021b67c3ed` |
| [Decision lock](s71-locked.json) | `a15b599d3aa2901563f48f36f72869ace77299fe934a529a0d9e810b7835e294` |
| [Score ledger](s71-ledger.json) | `5b1f14548d1a2b1761188db0008316dc272d9b609f392d42e2af8c6e33e9bd8c` |

The local archive contains the sealed feature bank, scripts and tables. It omits weights, projection, historical inventories and temporary checkpoint copies. Collection and checkpoint verification require the original environment. For CPU replay use the extracted directory, Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Float hashes can be platform dependent.

```text
python -I -B s71_predict.py --check
python -I -B s71_score.py --check
python -I -B s71-replay.py
python -I -B s71-codec.py
python -I -B s71_checks.py
python -I -B s71_fixture.py
python -I -B s71-display.py --check
python -I -B s71-short.py --check
```
