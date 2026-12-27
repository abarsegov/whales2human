# Peleng · S69 · The clock does not predict a reproducible split

27 December 2026 UTC · Synthetic development · No field inference

**Decision.** Stop the registered phase-transport claim. The blind WhAM grouping failed to recover the two planted X types across all eight views in any draw. For a constant delay pattern it issued at least one split in every draw. An association with frame phase inside a crop gave poor guidance about the partition in a different crop of the same recording.

[Prospective plan](https://github.com/abarsegov/whales2human/blob/b9feb55934a3f1e5b514b99fe55cc37fa8423ead/experiments/wham-units/s69-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/tree/a1afb9f7a0bd9d9ee5824d5b6dae20a652844f97/experiments/wham-units) · [Full totals](s69-results.json) · [Per-draw Space data](s69-selected.csv)

## Intervention

Each draw had two receivers, 30 impulses and a shared time sequence. The X condition reversed which pair of bands arrived first, inner or outer. Rank preserved the order of signs and sampled a delay continuum at 30 evenly spaced values. Flat used one constant delay pattern with varying carrier phases, timing and background. Ref separated low versus high frequencies. Noise matched recording energy without pulses.

Move the crop start earlier by 1,393 samples, or by 46 samples either side of that displacement. At 16 kHz the near-return condition moves the window by 87.0625 ms. Its residual relative to five steps of the 44.1 kHz codec is about −12.3 microseconds. Retaining the corresponding frame indices keeps the selected interval nearly fixed. At each origin combine the two grids 7,105 samples apart. All 28 pairwise native overlaps agree exactly for every case and receiver. Crop edges, resampling phase and normalization can still change. This intervention cannot isolate a unique causal mechanism.

H uses WhAM block 10 at its own detected peaks. D uses codec features at those same peaks. U measures energy centroids in four frequency bands at acoustic peaks. The Space search proposes a binary partition in up to four principal directions, then compares its score with 199 isotropic searches. Grouping sees internally detected events and a single anonymous crop pair. It has no supplied event boundaries, planted times, labels or correspondence across interventions. A proposal can be rejected. True times are used only in scoring and diagnostics after the decision lock.

## Registered outcomes

A draw passes only when both receivers meet the criteria. All 24 draws had complete proposals in all eight views for the signal conditions below. Change fractions allow exchange of group names. Entries are medians of draw means, with equal weight per receiver. The last two columns count draws out of 24. Movement requires near change ≤10%, mean displaced change ≥20% and an increase of at least 15 percentage points. Prediction additionally requires near and displaced squared correlations ≥0.50 and a margin ≥0.20 against both comparison predictions.

| Space readout | Signal | Near change | Displaced change | Movement | Prediction |
| --- | --- | ---: | ---: | ---: | ---: |
| H | Ref | 6.7% | 12.5% | 0 | 0 |
| H | X | 20.0% | 25.8% | 1 | 0 |
| H | Rank | 24.2% | 28.3% | 1 | 0 |
| H | Flat | 20.0% | 24.6% | 0 | 0 |
| D | X | 18.3% | 31.2% | 0 | 0 |
| D | Flat | 25.8% | 30.8% | 0 | 0 |
| U | X | 0.0% | 0.0% | 0 | 0 |

Both X and Flat required at least 20 successful draws each for H. The movement, prediction and shared-codec claims all fail. Restriction to draws with all eight splits issued gives 0/24 prediction successes in both conditions as well. No alternate search replaces H Space.

**Prediction across origins.** Regress the 30 original proposed signs on a constant and quadratures of the first two frame harmonics. Keep the fitted coefficients fixed. Compare the new proposal with predictions that advance, retain or reverse the phase displacement of each planted event. The entries below are squared Pearson correlations, aggregated in the same order as above. They test the same events across shifts. Averaging or fitting again at the target would change the question.

| WhAM Space | Near return | Moving grid | Event locked | Opposite motion |
| --- | ---: | ---: | ---: | ---: |
| X | 0.508 | 0.353 | 0.360 | 0.284 |
| Flat | 0.491 | 0.311 | 0.416 | 0.291 |
| Rank | 0.447 | 0.405 | 0.317 | 0.301 |
| Ref | 0.102 | 0.026 | 0.108 | 0.019 |

**Discrete, graded and noise controls.** For Ref and X require at least 26 correct signs out of 30, up to label exchange, in all eight views. For Rank and Flat count a draw if it had even one issued split. Quiet requires no detected noise peaks throughout the draw.

| Readout | Recovered Ref | Recovered X | Any Rank split | Any Flat split | Any Noise split | Quiet Noise |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H Space | 6 | 0 | 24 | 24 | 0 | 15 |
| D Space | 9 | 0 | 24 | 24 | 0 | 15 |
| U Space | 24 | 24 | 4 | 0 | 0 | 24 |
| U Axis | 24 | 24 | 0 | 0 | 0 | 24 |

H Space accepted 175/192 X, 143/192 Rank and 178/192 Flat proposals. All eight were accepted in 10, 3 and 13 draws respectively. Even without requiring acceptance, H never recovered X across all eight views. On Noise there were 11 incompatible H pairs and no issued splits. A missing compatible decision cannot be counted as clean abstention. The acoustic manipulation passed. U Axis and the broad-band B Axis recovered X and Ref respectively in all 24 draws. B Axis and interval T Axis both scored zero X recoveries. U Space recovered X with stable proposals in all 24. These acoustic controls measure a deliberately constructed delay contrast. General rejection of continuous structure does not follow from one gradient.

## Exploratory description after scoring

[Calculation](s69-geometry.py) · [Values](s69-geometry.json)

Can the continuous event similarities be more stable than the resulting split? Compare each normalized centered Gram matrix with the baseline via Frobenius inner product. Also set the diagonal to zero and remove additive row and column terms from the remaining pairs, then normalize again. Finally refit the two-harmonic regression inside each view to measure same-view association. This refit has no predictive credit. All entries use medians across draws after averaging receivers and the relevant shifts.

| H Space | Near similarity | Displaced similarity | Near off-diagonal | Displaced off-diagonal | Within-view fit |
| --- | ---: | ---: | ---: | ---: | ---: |
| X | 0.937 | 0.843 | 0.881 | 0.693 | 0.860 |
| Flat | 0.940 | 0.841 | 0.891 | 0.714 | 0.863 |
| Rank | 0.945 | 0.801 | 0.906 | 0.659 | 0.761 |
| Ref | 0.952 | 0.878 | 0.921 | 0.803 | 0.220 |

In all 24 X draws and all 24 Flat draws the mean near similarity exceeded the displaced mean for H and D, also with diagonals removed. U remained unchanged. Thus frame timing remains relevant to the representation. The rule that picks one particular split was unstable even at the near return. The local harmonic fit and the across-shift forecast answer different questions. These results motivate a prospective check of continuous similarity under shifts before further attempts at discretization. They do not rescue the registered claim.

The extra output P is the normalized projector overlap. The signed gap averages the score of each selected partition in its own subspace minus its score in the other subspace. Bounded search offers no guarantee of global optimality. The illustration uses the first draw and first receiver, chosen before scoring. Each strip keeps baseline phase order and reverses group names only when this reduces the number of changes.

## Integrity and reproduction

Four engineering inputs preceded 1,920 study crops. The sealed collection took 1,679.72 seconds. Checks covered 34,834 previous native fingerprints, 192 previous schedules, batch independence, eight clocks, clean waveforms, 6,720 overlaps, all [24 checkpoints](s69-checkpoints.py) and [1,920 codec tensors](s69-codec.py). [Replay](s69-replay.py) uses explicit indicator searches, checks the subspaces, and reconstructs the forecasts with rational phase reduction and QR. It covers 20,160 decisions, 5,040 receiver records and 2,520 draw records. No external assessment, field data or training. W2, W v1.0 and earlier stops stand. Independent closed evaluation through the coordinator is required for any field inference.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `a583563aebacf44389beca183f1db744ce3af6f52e7c9f444f3ecd4a2ccb508f` |
| [Decision lock](s69-locked.json) | `94e8580b27f72ef995d8fe45521f40ac0b132636320d3cf374941a9e8742fd14` |
| [Score ledger](s69-ledger.json) | `d93797856352b7f3dd37387b190246d2b9bf9ef54da4708abbada896ffaba099` |

The compact table includes H, D and U Space. Values of −1 in its continuous measures indicate an unavailable diagnostic. The archive contains the full tables, frozen feature bank and source. It omits weights, prior inventories, the acoustic projection and per-draw checkpoint copies. Fresh collection and checkpoint verification require the original environment. For CPU replay use the extracted directory with assertions enabled, Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Exact floating-point hashes can depend on platform.

```text
python -I -B s69_predict.py --check
python -I -B s69_score.py --check
python -I -B s69-replay.py
python -I -B s69-codec.py
python -I -B s69_clocks.py
python -I -B s68_search_check.py
python -I -B s69_fixture.py
python -I -B s69-display.py --check
python -I -B s69-geometry.py --check
```
