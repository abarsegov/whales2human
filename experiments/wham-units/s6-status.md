# Peleng · S6 · Recurring directions can be recovered without proving a finite inventory

**26 December 2026 UTC · Frozen WhAM, new synthetic records · Stop the exact-state interpretation**

The direct acoustic measurement recovered the correct number of directions on every five-state and eight-state record. It also called **all 16 continuously jittered records eight-state**. Neither WhAM readout recovered the correct grid on any of the 32 exact-grid records. No readout passed all three [prespecified criteria](s6-plan.md).

This is a controlled example of the gap between repeatable acoustic concentrations and exact states. It tests one family of geometries with favorable carrier frequencies. It provides no measurement on sperm whales.

## Decisions

| Readout | Type of motion | Recurrence excluding jitter | Exact states including jitter |
|---|---|---|---|
| WhAM time | Stop | Stop | Stop |
| Codec time | Stop | Stop | Stop |
| WhAM decoder | Stop | Stop | Stop |
| Codec decoder | Stop | Stop | Stop |
| Direct power | Pass | Pass | Stop |

The type-of-motion test distinguishes jumps, diffusion and no persistence. For the recurrence test, the rule must also find the correct grid when present, refrain from fitting one to unstructured continuous holds, and meet the partition and boundary requirements. The final test adds continuous draws concentrated near eight directions. At least 13 correct out of 16 are required **in each relevant family**. The 16 sets are matched, so the two grid families are not 32 independent replications.

## What the methods predicted

Each cell below lists the actual calls among 16 records. **Hold** means jumps without a selected grid. **None** means no persistence. The intended answers in order are 5, 8, hold, diffusion, none, none and hold. No readout abstained.

| Readout | Five | Eight | Hold | Diffusion | Random marks | Noise | Jitter |
|---|---|---|---|---|---|---|---|
| WhAM time | diffusion × 14, hold × 2 | hold × 2, diffusion × 14 | diffusion × 14, hold × 2 | diffusion × 14, hold × 2 | diffusion × 11, hold × 5 | diffusion × 16 | diffusion × 16 |
| Codec time | none × 15, diffusion × 1 | none × 13, diffusion × 3 | none × 15, diffusion × 1 | none × 14, diffusion × 2 | none × 16 | diffusion × 16 | none × 15, diffusion × 1 |
| WhAM decoder | hold × 11, diffusion × 5 | hold × 9, diffusion × 7 | hold × 6, diffusion × 10 | diffusion × 16 | none × 7, diffusion × 9 | diffusion × 16 | hold × 9, diffusion × 7 |
| Codec decoder | none × 9, diffusion × 7 | none × 12, diffusion × 4 | none × 14, diffusion × 2 | diffusion × 4, none × 12 | none × 16 | none × 16 | none × 14, diffusion × 2 |
| Direct power | 5 × 16 | 8 × 16 | hold × 16 | diffusion × 16 | none × 16 | none × 16 | 8 × 16 |

Correct counts for motion alone, ignoring the number of directions, were as follows.

| Readout | Five | Eight | Hold | Diffusion | Random marks | Noise | Jitter |
|---|---:|---:|---:|---:|---:|---:|---:|
| WhAM time | 2 | 2 | 2 | 14 | 0 | 0 | 0 |
| Codec time | 0 | 0 | 0 | 2 | 16 | 0 | 0 |
| WhAM decoder | 11 | 9 | 6 | 16 | 7 | 0 | 9 |
| Codec decoder | 0 | 0 | 0 | 4 | 16 | 16 | 0 |
| Direct power | 16 | 16 | 16 | 16 | 16 | 16 | 16 |

Both WhAM readouts called every pure-noise record diffusion. For the time projection, the median cosine of successive directions was .999 on noise, compared with .918 for five states and .918 for eight. The direct measurement gave .236 on noise. A nearly fixed angular direction on a new input distribution can score as high persistence. Calibration used only signals with held pulse marks. A common offset after projection or dependence across bins could contribute. These observations do not isolate a cause inside the model.

## Boundaries and partitions

Values are median adjusted Rand index / median boundary F1. The required values were .50 / .60. The matching tolerance was one 100 ms bin. A missing or incorrect grid scores zero by design. Those zeros describe failure to produce the required inventory and do not measure every possible boundary cue in H or D.

| Readout | Five | Eight |
|---|---|---|
| WhAM time | 0.000 / 0.000 | 0.000 / 0.000 |
| Codec time | 0.000 / 0.000 | 0.000 / 0.000 |
| WhAM decoder | 0.000 / 0.000 | 0.000 / 0.000 |
| Codec decoder | 0.000 / 0.000 | 0.000 / 0.000 |
| Direct power | 0.848 / 0.902 | 0.839 / 0.887 |

## Why jitter matters

The rule asks whether the angular harmonic of order k has similar phase and substantial magnitude in two halves separated by time and receiver. It uses the smallest k from 3 to 12 with cross-half product above .16 after the jump test. For direct power the median fifth product on five states was .819. The median eighth product was .749 on eight states, −.001 on unconstrained holds and **.403 on jitter**. The latter is consistent with a strong preference for eight directions even though refresh values come from a continuous distribution. This was a false positive for an exact grid on every jittered draw.

For the WhAM time projection, the corresponding fifth and eighth products on the two exact grids were .0008 and .0009. The problem was not limited to a final labeling convention. The projected angles lacked reliable harmonic agreement at those orders. The [analytical companion](s6-resolution.md) distinguishes the measured jitter challenge from the separate finite-noise limit for arbitrarily narrow continuous alternatives.

Even the favorable acoustic reference cannot establish a finite set of exact marks here. A defensible next target would specify an observable tolerance for recurrence and test whether it generalizes across new conditions without treating that tolerance as a biological category. S6 closes without changing thresholds, selecting another layer or opening an external panel.

## Design and replay

[Plan](s6-plan.md) · [Generation and extraction](https://github.com/abarsegov/whales2human/commit/626bf1d185905bc882a5a911b6e20bfe696a4a3b) · [Frozen scoring code](https://github.com/abarsegov/whales2human/commit/b20a8da008b380ef43963f68b38310723d40f39e) · [Technical checks](https://github.com/abarsegov/whales2human/commit/9248a8b0e68ee40c0f4b8b819cf35f57bde5a26c)

S6 used 64 calibration and 896 test inputs plus four engineering inputs. All signals were generated locally at 16 kHz. No audio files were written. Each test set has seven 80 s records with matched pulse times and receiver errors. The sixteen sets are the independent simulation draws. The first half of each record uses receiver A and the second uses B. This stresses agreement across receiver and time jointly, without separating those sources of variation.

WhAM time is the primary fit. It uses two directions of lag-one dependence on frozen block 10. Codec time fits the same rule on the pooled input to the transformer. Each decoder learns physical spectral contrasts on the calibration records. Direct power derives those contrasts directly from observed band powers, with the benefit of knowing the generator's carrier geometry. None of the methods uses test event times or boundaries. A detected angular grid here means compatibility with a particular regular geometry in two dimensions. It need not describe every possible recurrent pattern.

Use the [S4 scratch layout](s4-status.md#reproduction-and-provenance) plus the scripts from [S5](s5-status.md#reproduction) and S6. The S4/S5 output files are not required. Use a scratch directory without previous S6 outputs. The collection and scoring commands refuse accidental overwrites.

```sh
python -I -B s6_sanity.py
python -I -B s6_collect.py
python -I -B s6_test.py
python -I -B s6_audit.py
```

The engineering checks cover rotations, reflections, abstention, illustrative partitions and rounded cutoffs. The pipeline requires agreement on the repeated forward pass, 100 active coarse adapters, unique record hashes and matched nuisance draws. Scoring opens the annotations after all projections and predictions are fixed. The independent arithmetic check reconstructs the decisions from the 12-significant-digit CSV, allowing for rounding and verifying the counts, medians and gates. It does not re-extract the vectors or independently calculate the underlying labels or their matches. No parameters, model layers or thresholds were changed after observing the run.

Collection took 458.5 seconds and stored 192 MiB of local arrays. The ledger audit passed all 560 method-record rows, covering five readouts × seven conditions × sixteen draws. The exported `s6-table.csv` contains the draw, family, method, both angular moments, decisions, partition metrics and all ten candidate products. Its SHA-256 for this run is `e9d3850a4b5addac2bd547bcf33dbee05a2704ea8a9a82549d0432c6c89360d2`. Numerical reproducibility across hardware should be evaluated using the actual decisions and quantities, without requiring byte identity on untested platforms.
