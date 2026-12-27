# Peleng · S70 · The encoder grid changes event similarities

27 December 2026 UTC · Prospective synthetic development · No field inference

**Decision.** Replicated the S69 observation about sensitivity to crop position. The interval-only control exceeded the allowed count, so the registered cross-recording transfer, gradation and pooling claims stop. No replacement analysis or layer selection.

[Prospective plan](https://github.com/abarsegov/whales2human/blob/99820abb6b2ef68e954ea15cc54b416a4234c111/experiments/wham-units/s70-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/tree/5f0d732d1a547041e983e7f2d92178d1e9938908/experiments/wham-units) · [Detailed totals](s70-results.json) · [Selected draw table](s70-selected.csv)

## Design

Each of 24 draws has two synthetic recordings of 30 impulses. In the second recording the source slots appear in random order. Event times, carrier phases, amplitude and background are independently generated. Ref reverses which pair of low versus high bands arrives first. X reverses which pair of inner versus outer bands arrives first. Rank varies that delay along a continuum sampled at 30 equally spaced values, with signs matched to X. Flat fixes the delay pattern while other properties vary. Noise contains only energy-matched background.

H measures WhAM block 10 at peaks from its own detection track. D measures the codec there. J and K take the same representations at acoustic peaks. U uses energy centroids in four bands, B their broad-band contrast and T intervals between H peaks. The two recordings are processed separately. No known event boundaries, counts, signs, source matches or waveform timestamps are passed to the similarity calculation. For each anonymous recording, freeze all four staggered pairs and their specified pool before consulting truth. Only at scoring, require all 30 events in order within 35 ms and align recording B to A by the planted correspondence. This evaluates similarity conditional on a known matching. It cannot establish discovery of units.

## Independent clock test passed

Within each recording compare event similarity from the original crop pair to that from each of three new pairs. The start moves earlier by 1,393 native samples, almost five codec steps. The other two displacements differ from that by ±46 samples, roughly ±1/6 step. Native overlaps are identical. The comparison excludes self-similarities and removes an additive contribution per event. The near-return advantage over the mean of the two flanks must be at least 0.05 in **both** recordings. The threshold is 20/24 draws separately for X and Flat. Medians below use draw means over the two recordings. A median advantage need not equal a difference of medians.

| Representation | Signal | Complete | Near return | Flanks | Advantage | Passed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| WhAM H | X | 24 | 0.873 | 0.689 | 0.183 | 24 |
| WhAM H | Flat | 24 | 0.887 | 0.695 | 0.192 | 24 |
| Codec D | X | 24 | 0.786 | 0.478 | 0.315 | 24 |
| Codec D | Flat | 24 | 0.795 | 0.460 | 0.327 | 24 |
| Four bands U | X | 24 | 1.000 | 1.000 | 0.000 | 0 |
| Four bands U | Flat | 24 | 1.000 | 1.000 | 0.000 | 0 |

The effect is present for a constant delay pattern and is already observable at the codec. On the alternative acoustic peak times J and K both passed all 24 draws for X and Flat. Changing crop position also changes the edges, interpolation phase and normalization. The experiment cannot attribute all changes to one component or establish an animal signal.

## Cross-recording comparison stopped at the timing control

Across all arms and all four signal conditions 24/24 draws were complete. Use equal pooling across pairs at base offsets 0, 1347 and 1439. An unrestricted hit requires the score to exceed its shuffled mean by ≥0.10 with at most nine of 199 shuffled scores as large. A grade hit also requires an excess ≥0.05 with at most nine scores as large when permuting only within signs. This second comparison asks about variation beyond the sign of the delay.

The control rule allowed at most one unrestricted hit for T on X. **Two of 24** passed. The remaining controls met their targets. U had 24 unrestricted hits on each of Ref, X and Rank, 24 conditional hits on Rank, zero conditional hits on X and one unrestricted hit on Flat. B had 24 hits on Ref and one on X. The table is a record of outcomes only. It gives no credit for transfer, grade structure or a pooling advantage.

| Arm | Signal | Full matrix | Corrected | Excess | Within-sign excess | Baseline hits | Pooled hits | Grade hits |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Ref | 0.792 | 0.638 | 0.640 | −0.005 | 24 | 24 | 1 |
| H | X | 0.582 | 0.052 | 0.049 | 0.014 | 5 | 5 | 2 |
| H | Rank | 0.495 | 0.005 | 0.003 | 0.001 | 2 | 4 | 4 |
| H | Flat | 0.537 | −0.009 | −0.007 | −0.007 | 3 | 1 | 1 |
| D | X | 0.604 | 0.035 | 0.035 | 0.008 | 4 | 3 | 1 |
| D | Rank | 0.537 | 0.011 | 0.012 | 0.006 | 3 | 4 | 4 |
| U | X | 1.000 | 1.000 | 0.999 | 0.000 | 24 | 24 | 0 |
| U | Rank | 1.000 | 1.000 | 1.000 | 0.431 | 24 | 24 | 24 |

Continuous entries are medians over draws. The full matrix column includes the diagonal. Corrected scores remove that diagonal and additive effects per event. Counts are out of 24. On X the pooled H excess increased by at least 0.05 over baseline on four draws and decreased that much on one. Noise produced no usable matrix for any arm. There were no H peaks in 20/24 Noise draws and no acoustic peaks in all 24.

### Why the interval control matters

An extra [timing audit](s70-timing.py) after scoring repeated the calculation using only the generator's timestamps. [All draws](s70-timing.json) are retained. In zero-based draw 3, the scheduled intervals alone already exceeded the threshold (excess 0.278, zero shuffles as large). Detected intervals gave 0.297 with zero as large. In draw 4, the scheduled result was 0.104 with 12 as large. Detected intervals gave 0.107 with nine as large, exactly the count cutoff. A chance timing correspondence can survive a randomized order. The audit changes no decision and removes no draw.

## Integrity and replay

The 1,920 study inputs took 1,642.375 seconds including sealing and a separate four-input engineering check. Checks covered 36,754 prior native fingerprints, 216 prior schedules, 48 new schedules, companion independence, 24 [checkpoints](s70-checkpoints.py), eight clocks, 6,720 native overlaps, independent clean reconstruction and [all codec inputs](s70-codec.py). The [replay](s70-replay.py) verifies the 1,680 anonymous readouts, 8,400 matrix slots, two sets of 199 permutation scores or missing markers per comparison, and all 840 draw records. It recomputes the additive correction by QR on the 435 distinct pairs and indexes the second rendering directly in its recorded order. No permutation count needed the fallback for a ten-decimal rounding boundary.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `984248ec8aed8b7a452df4d9bccceb948688a3c19d8a1ef6fff4c62d820d81fb` |
| [Decision lock](s70-locked.json) | `f91766caea5c90b877f17302b4b21a918d05e942e44bc5e566b72d3e732669f2` |
| [Score ledger](s70-ledger.json) | `edf9d6499a776f0aaae69e7424975a72dd0e40dba1d8435ff28582f30c500285` |

No field input, training or external evaluation. W2, W v1.0 and earlier stops stand. Any field claim requires independent closed evaluation through the coordinator.

The archive contains the sealed feature bank and all tables. It omits weights, detector projection, earlier inventories and per-draw checkpoint copies. Fresh collection and checkpoint audit require the original environment. For CPU replay in the extracted directory use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Exact hashes of floating-point arrays can depend on platform. The graphical example uses draw 0 and sorts by the continuous delay rank only after scoring.

```text
python -I -B s70_predict.py --check
python -I -B s70_score.py --check
python -I -B s70-replay.py
python -I -B s70-codec.py
python -I -B s69_clocks.py
python -I -B s70_fixture.py
python -I -B s70-display.py --check
python -I -B s70-timing.py --check
```
