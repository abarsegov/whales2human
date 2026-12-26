# Peleng · S39 · Timing and sign errors in a frozen WhAM readout

**26 December 2026 UTC · Synthetic only · Handoff criterion met · H-G stopped on sensitivity**

The time-only handoff eliminated observed double counting and raised constant-contrast success from 19 to 23 of 24. On varying contrast, the limiting step was reading which carrier had more energy. Keeping WhAM peak times and measuring the sign directly recovered the initial grouping in all 24 draws of each positive series. Replacing peak times alone gave 17, 14 and 5 of 24 on the three varying series. This is a diagnostic of a fixed readout on this simulator. The two crossed paths were never used for continuation or to rescue the primary result.

[Preregistered plan](https://github.com/abarsegov/whales2human/blob/68c0bcaba434833f5e0ad8910cbaf04a4060c7e2/experiments/wham-units/s39-plan.md) · [Input inventory and locked search](https://github.com/abarsegov/whales2human/commit/abe1af4884bde9db937b938b95ee168c18f50960) · [Paired forecasts and verification](https://github.com/abarsegov/whales2human/commit/55ea2e72c39d7bfe3632735cc9245a397903ed62) · [Crossover audit](https://github.com/abarsegov/whales2human/commit/b674825663c42457e1dbe61216bd681021c6c114)

## What was tested

A synthetic impulse can be hard to place in time or its relative band energy can be hard to read. It can also be counted twice where two detectors hand off at 10 s. S38 suggested all-view failures could persist even if an overlap were fixed. S39 tests those possibilities on a new PCG64 panel (26122739). It shares the simulation law with S38. This is a within-simulator replication.

The primary method H-G uses one fitted synthetic projection of frozen WhAM block 10. HR-G uses shifted training targets. D-G uses the codec. P has direct access to power in the two known bands. Oracle has true times and signs with no group boundaries. The search sees a sequence of peaks in [2,10) s. It considers 18 hypotheses from lengths two through four, every offset and both orientations of the sign product. It receives no true impulse or group boundaries. The previous prefix-only cutoff has no veto over a forecast.

A new guard keeps the last selected prefix peak and omits only the first bridge peak if separated by at most two frame steps, about 34.83 ms. The original paired policy counts both. This comparison leaves the prefix search untouched. Observations in [10,12) s update the position and predictor histories. All blind paths receive the same measured signs in [12,20) s. Each forecasts the **sign conditional on the next detected event**. No time prediction is required. WhAM input ends by 11 s.

For transfer, require ≥48 scored observations and at least log(100) advantage over every competing sign predictor, including alternative boundaries, fair signs, persistence and a matched noisy phase process. A positive draw must also match the orientation and the groups at F1 ≥ .90 on each interval in all four views. For a control, any transfer on any view counts. The units are 24 draws. Two crop origins and two noise streams per draw are dependent, as are the ten conditions and the two policies. No pooling with older runs.

The first four series have disjoint triples with constant sign product. Absolute contrast is constant in Binary. M0 and M2 match mean and mean square magnitude while M2 has two weak marks per complete randomized ten. Uniform varies continuously in magnitude but retains the discrete sign rule. Random, Drift, Wave, Spin and Noise cover unstructured signs, smooth drift, noisy and exact rotating phase, and background alone. Flip reverses the product. It still has groups and tests the transfer of the original rule.

## Paired forecast results

For each path, a changed count is shown as original → guarded. Unchanged counts appear once. The first four columns are correct all-view detections (minimum 20 per case). The last six count any-view control calls (maximum three per case).

| Readout | Binary | M0 | M2 | Uniform | Random | Drift | Wave | Spin | Noise | Flip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H-G | 19 → 23 | 10 → 14 | 9 → 12 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| HR-G | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| D-G | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| P | 20 → 24 | 20 → 24 | 20 → 24 | 20 → 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| Oracle | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 | 0 | 0 |

The guarded H-G readout cleared all controls and Binary. It missed all three remaining sensitivity gates. Direct power and the Oracle passed the complete criterion. A shifted-target readout called Flip in seven draws. Control rejection therefore depends on the readout. It is not a guarantee of the test alone.

[Guarded gates](s39-gates.csv) · [Original gates](s39-original-gates.csv) · [Guarded stages](s39-summary.csv) · [Original stages](s39-original-summary.csv)

## Does the handoff guard help?

**Yes under the fixed diagnostic criterion.** H-G had duplicates in four distinct positive draws (1, 4, 20 and 22). Across all conditions 107 dependent pairs of peaks matched a shared center. All 107 second peaks were omitted. No pair with different or unassigned centers was removed. The audit found 757 retained different-center pairs with both peaks within 160 ms of the seam. For P the counts were 108 and 756. The same four sources underlie these counts. None of the 107 or 108 pairs should be counted as independent evidence.

The rule gained four Binary draws, four M0 draws, three M2 draws and zero Uniform draws for H-G. There were no lost positives or newly called controls. Every guarded H-G view with a correctly grouped prefix transferred correctly on positives. The all-view counts consequently reached the ceilings set by the prefix. The guard is warranted by this panel under the specified simulator spacing. It would need a separate test with close, overlapping or reflected signals.

The first three columns within each path count dependent views with a same-center pair, an omission, or a nearby distinct pair retained. The next two count gained and lost **draws**. A gain on a control would be a new false call.

| Case | H same | H omitted | H distinct | H gain | H loss | P same | P omitted | P distinct | P gain | P loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Binary | 12 | 12 | 84 | 4 | 0 | 12 | 12 | 84 | 4 | 0 |
| M0 | 12 | 12 | 84 | 4 | 0 | 12 | 12 | 84 | 4 | 0 |
| M2 | 12 | 12 | 84 | 3 | 0 | 12 | 12 | 84 | 4 | 0 |
| Uniform | 12 | 12 | 84 | 0 | 0 | 12 | 12 | 84 | 4 | 0 |
| Random | 12 | 12 | 84 | 0 | 0 | 12 | 12 | 84 | 0 | 0 |
| Drift | 12 | 12 | 84 | 0 | 0 | 12 | 12 | 84 | 0 | 0 |
| Wave | 12 | 12 | 84 | 0 | 0 | 12 | 12 | 84 | 0 | 0 |
| Spin | 11 | 11 | 85 | 0 | 0 | 12 | 12 | 84 | 0 | 0 |
| Noise | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Flip | 12 | 12 | 84 | 0 | 0 | 12 | 12 | 84 | 0 | 0 |

[Exact time audit](s39-handoff.csv) · [Paired decisions by draw](s39-paired.csv)

## What limits the prefix?

The first letter identifies the peak selector and the second the sign source at that frame. H uses the H-G projection and P uses measured power. The four paths have the same search. The first four columns below count draws with correct geometry and product in every view. Each arrow column reports gained / lost draws under the specified swap.

| Case | HH | HP | PH | PP | HH→HP | HH→PH | PH→PP | HP→PP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Binary | 23 | 24 | 24 | 24 | 1 / 0 | 1 / 0 | 0 / 0 | 0 / 0 |
| M0 | 14 | 24 | 17 | 24 | 10 / 0 | 4 / 1 | 7 / 0 | 0 / 0 |
| M2 | 12 | 24 | 14 | 24 | 12 / 0 | 2 / 0 | 10 / 0 | 0 / 0 |
| Uniform | 3 | 24 | 5 | 24 | 21 / 0 | 2 / 0 | 19 / 0 | 0 / 0 |

HP exceeded PH by 7, 10 and 19 draws in M0, M2 and Uniform. Replacing the sign was consistently more helpful by the registered criterion. Peak choice still mattered. With H signs in M0, switching to P peaks gained four draws and lost one. All HP and PP prefixes met the criterion even though five individual signs were wrong on Uniform for each path.

**Matched event audit.** The weak stratum means absolute planted contrast below .30. Total signal energy is held fixed across the contrast changes. The two strata measure closeness of the two band energies. Among HH matches on M2, 32.4% of weak signs and 2.6% of the remaining signs were wrong. Uniform gave 30.2% and 3.4%. M0 also lost draws without any sub-.30 events. A single threshold on contrast does not explain every failure.

| Case | Path | Correct views /96 | Missed | Extra | Wrong / matched | Weak wrong / matched | Other wrong / matched |
|---|---|---:|---:|---:|---:|---:|---:|
| Binary | HH | 95 | 2 | 6 | 202 / 6438 | — | 202 / 6438 |
| Binary | HP | 96 | 2 | 6 | 0 / 6438 | — | 0 / 6438 |
| Binary | PH | 96 | 2 | 6 | 200 / 6438 | — | 200 / 6438 |
| Binary | PP | 96 | 2 | 6 | 0 / 6438 | — | 0 / 6438 |
| M0 | HH | 83 | 2 | 6 | 458 / 6438 | — | 458 / 6438 |
| M0 | HP | 96 | 2 | 6 | 0 / 6438 | — | 0 / 6438 |
| M0 | PH | 87 | 2 | 6 | 441 / 6438 | — | 441 / 6438 |
| M0 | PP | 96 | 2 | 6 | 0 / 6438 | — | 0 / 6438 |
| M2 | HH | 79 | 2 | 6 | 515 / 6438 | 379 / 1168 | 136 / 5270 |
| M2 | HP | 96 | 2 | 6 | 0 / 6438 | 0 / 1168 | 0 / 5270 |
| M2 | PH | 80 | 2 | 6 | 506 / 6438 | 372 / 1168 | 134 / 5270 |
| M2 | PP | 96 | 2 | 6 | 0 / 6438 | 0 / 1168 | 0 / 5270 |
| Uniform | HH | 54 | 2 | 6 | 775 / 6438 | 628 / 2080 | 147 / 4358 |
| Uniform | HP | 96 | 2 | 6 | 5 / 6438 | 5 / 2080 | 0 / 4358 |
| Uniform | PH | 60 | 2 | 6 | 786 / 6438 | 643 / 2080 | 143 / 4358 |
| Uniform | PP | 96 | 2 | 6 | 5 / 6438 | 5 / 2080 | 0 / 4358 |

All rows have 6,440 true event occurrences summed over dependent views. Peak matches use one frame step in the initial interval. Extra detections have no assigned contrast. Dashes indicate an empty stratum. [Prefix totals](s39-prefix-summary.csv) include stratum-specific misses. [Paired changes](s39-prefix-pairs.csv) give the draw indices.

**Scope.** The [generator](s39_source.py) uses 2.7 and 6.8 kHz carriers and projects receiver noise off both pulse components at each event. Power in the known bands is a particularly favorable baseline. HP therefore tests where errors enter this pipeline. It cannot establish that other WhAM readouts lack the information, or that known-band measurement would retain its advantage in realistic noise. A useful next test would retain the same search and handoff while varying this noise assumption on new paired sources.

## Integrity

Four engineering encodes preceded the 960 study entries. There were 864 distinct inputs, 96 planned Binary/Flip aliases and no unplanned prior input reuse through S38. The collection took 501.281 s with maximum projection discrepancy 1.43e−14 or less. Independent waveform replay verified 5,520 training reference frames, all 960 inputs and 480 lists of observed marks. It reproduced pressure within 1.4e−16.

The independent verifier checked 3,840 paired blind forecasts and 240 shared Oracle choices under both policies. Maximum absolute log score discrepancy over 8,160 rows × 21 predictors was 1.137e−13 or less against the fixed 1e−8 tolerance. All decisions and summary gates agreed. The separate crossover calculation verified 1,920 choices including exact conditional counts. The audit checked every omission against the clocks. Compute and storage remained within budget.

## Reproduction and limits

Independent implementation of the log scores used a full 192 by 192 transition matrix. The forecast used direct circular folding of nonnegative probabilities. The manufactured tests included empty lists, threshold equality, the next clock tick, one event with extreme location errors and different events with minimum spacing perturbed inward. Across 931 manufactured comparisons the maximum absolute discrepancy was below 4.6e−13.

The local verification bundle contains tables and frozen projections. With Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0, run these commands in the extracted directory without disabling assertions.

```text
python -I -B s39_preflight.py
python -I -B s39_check.py
python -I -B s39_handoff.py
python -I -B s39_diagnostic.py
```

New encoding needs local weights and the earlier S28 environment. Full native replay also uses prior inventories, training features and raw projections. Those dependencies are excluded from the verification bundle. The two policies use paired draws and one shared Oracle. Verification rechecks Oracle rows for each policy, with no additional independent samples.

The minimum spacing, pulse shape, two carriers and matched phase competitor constrain the inference. A lack of false calls in 24 draws cannot establish general rejection of continuous mechanisms. Both the previous stops and W2 remain in effect. No natural inputs or independent assessment material were used. No threshold tuning or selection of a replacement for H-G is permitted here.

### Sealed analysis artifacts

| File | SHA-256 |
|---|---|
| s39-seal.json | `2c47cff14b306dfd8eee8b5405fbb4a007977ae84c4c5dd9b7c60fa692d292d9` |
| s39-tracks.npz | `ee1af3aea6514b9e0103710779fb5169668e0b55220e9b49ced29be5c36f5347` |
| s39-proposed.json | `a3feefe865c8c27228294b1916c817b39b35460397845da457252f7843272ff8` |
| s39-forecast-lock.json | `869aa44531f562be7caaed4aafd4ea96d9e72f3167fbaa522b0c860fd88c0329` |
| s39-ledger.json | `d5d4690bc1fb4c70797f89a114321cdaf40b258bbc9ff9866aeedd052082bd06` |
| s39-truth.csv | `4043f189bb86514772fe5fd3e61843722c979c0ac5ede8f3642f910996f969f0` |
| s39-quality.csv | `ac4bc0c4d47927e1d9bd491a7b6ecc6fa5cd05627f9e45722629989f5cc808a9` |
| s39-results.csv | `075085329c63a7bc4ff56c96a07198fdc0ab2e9328fcbf96ae46071174fb95a7` |
| s39-summary.csv | `9ad517736edfc22601654b111b998024a86fb249085bbe04883dc58863641298` |
| s39-gates.csv | `e9f8c07fa0bf8c6548f8648e1e8a2e6041c7fa3d2fb40b09b8d0f721816dd206` |
| s39-original-results.csv | `80a0493436fe1abf02f4096ff29a36d5f033de2f0428b36e32e2003dbcdc9395` |
| s39-original-summary.csv | `dcab27c2c8acf24fe4aca0bb49a810b9b4111de43233ff85760390ab31c1f8ef` |
| s39-original-gates.csv | `f4d20e2597c8b38bb77c281f81a0a635186a7cc11faa4bab1a10d37192bfbdc3` |
