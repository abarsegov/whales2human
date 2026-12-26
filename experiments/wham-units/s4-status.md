# Peleng · W v1.1 · A missed positive on synthetic pulse trains

**26 December 2026 UTC · S4 development result · stop both forecast contrasts in all three families**

The fixed WhAM procedure missed eight recurring states in a predictable signal. With the same pulse times, a smoothly changing spectrum elicited almost exactly as many cuts. The randomized control also produced dense cuts. A separate, simple calculation on four spectral bands separated all three generators in every matched triplet. The same calculation on frozen WhAM block 10 and on the codec called every record randomized.

This is a failure of specific readouts at a 100 ms resolution. It does not establish that all information is absent from WhAM. No animal recordings were used. The field protocol remains inactive.

## Was there anything to predict?

[The prospective design](s4-plan.md) specifies 16 independent sets of simulation draws. Each supplies a switched, smooth and randomized record with shared pulse times, carrier phases and receiver effects. Each record contributes 25 overlapping ten-second prefixes with one-second forecast targets on the other receiver after a 250 ms gap. Four folds hold out four whole records at a time within each family. Training uses the other twelve. Marks in the randomized condition are independent from pulse to pulse. This is distinct from the [earlier pure-noise check](unit-status.md).

The first three columns give median reductions in standardized squared error relative to the training mean. The period control sees only past audio and the period. A uses ordinary acoustic features. B0 adds codec features and acoustic state summaries. The last two columns use the **strongest permitted comparator per record**, using the [reference sets](unit_decision.py) fixed for C and Q. C adds continuous WhAM features to B0. Q includes continuous and soft features as well as hard state assignments. Negative values mean higher error.

| Generator | Period vs mean | A vs mean | B0 vs mean | C vs best | Q vs best |
|---|---:|---:|---:|---:|---:|
| Switched | +84.3% | +76.1% | +48.9% | −141.7% | −121.5% |
| Smooth | +86.2% | +83.7% | +62.9% | −148.2% | −135.8% |
| Randomized | −36.3% | −71.9% | −286.9% | −257.1% | −172.4% |

The period control, A and B0 each beat the mean on 16/16 records for each structured family and 0/16 for randomized marks. A was the best reference in all structured records for both comparisons. The training mean won every randomized comparison. For perspective, Q itself reduced error versus the mean by 48.0% and 62.3% on switched and smooth inputs. It includes A. Forecastability of the combined representation alone cannot isolate the contribution from hard states.

**All six decisions stopped.** Each had 0/16 gains above 2% against 11/16 required, a median below 2% and negative medians in both RMS halves. All had finite losses and passed the upper bound on rotated gains. Only switched C had a positive median paired clean-minus-rotated difference. Q's recurrence requirement passed in every fold. No contrast qualified for full perturbation and background tests or for new simulation components 16–39. Stopping on all three is a missed switched positive and inconclusive separation, even though there was no spurious positive on smooth inputs.

## Why high boundary recall can mislead

Each family supplied 400 four-second interiors with 39 possible gaps each. Truth at bin centers exists only for the switched condition. The same eight-state fitting procedure was applied to each representation.

| Partition | Switched cuts | Smooth cuts | Randomized cuts | Switched median ARI | Switched pooled F1 |
|---|---:|---:|---:|---:|---:|
| WhAM H | 13,397 | 13,426 | 13,969 | .041 | .432 |
| Codec D | 13,852 | 13,752 | 13,942 | .012 | .424 |
| Acoustic A | 9,039 | 9,772 | 13,652 | .376 | .528 |

WhAM marked 86% of possible switched gaps. With one-to-one matching within 100 ms, it hit 3,702 of 3,733 planted transitions. That is 99.2% recall but just 27.6% precision. On switched inputs the diagnostic receiver exchange yielded median F1 .945, yet only .006 median paired excess over circular shifts. Across all nine combinations of family and perturbation, H's excess ranged from −.003 to +.008 against .15 required. Each diagnostic covered just three fixed windows per record. No diagnostic subset can certify a robustness pass.

## S4b · Can distances distinguish the processes without clustering?

[Locked before reading scores](s4-curvature.md), this check measures how squared distances change at 100, 200 and 300 ms. S measures their relative increase and R their curvature. The rule classifies low S as randomized and only uses R when S exceeds .10. Each row below gives counts in predicted order **switched / smooth / randomized**. There were no abstentions.

| Input | True switched | True smooth | True randomized | All three correct |
|---|---|---|---|---:|
| WhAM H | 0 / 0 / 16 | 0 / 0 / 16 | 0 / 0 / 16 | 0/16 |
| Codec D | 0 / 0 / 16 | 0 / 0 / 16 | 0 / 0 / 16 | 0/16 |
| Four centered log-band powers | 16 / 0 / 0 | 0 / 16 / 0 | 0 / 0 / 16 | 16/16 |

In true family order, median S was −.035, −.036, −.038 for H and −.047, −.049, −.047 for D. Neither had an eligible R. S exceeded the matched randomized value in 9/16 switched and 10/16 smooth H records, and 8/16 of each for D. The spectral medians were .713, .870 and .015 for S, with R −.001 and .219 on the two eligible families. All three directional comparisons held 16/16 times for spectra. H tied D on every triplet and fell short of spectra on every triplet by two correct decisions out of three. Only spectra reached 13/16 in each family. The chosen bands and time lags suit the engineered modulation. This comparison does not estimate generalization to other generators.

## S4c · What survives in the raw hidden vectors?

[Exploratory, specified after seeing the switched forecast result](s4-local.md). Here the evaluation uses the switched schedule to ask about the location of changes. On the other two generators it marks placebo boundaries at exactly the same times. The schedule never entered model fitting. Values in triples use switched / smooth / randomized order.

| Input | Same-phase distance reduction across records | Positive pairs out of 8 | Median local change AUC | Selective records out of 16 |
|---|---|---|---|---:|
| H | 4.78% / 4.74% / 0.01% | 8 / 8 / 4 | .508 / .498 / .508 | 3 |
| D | 3.95% / 3.85% / 0.03% | 8 / 8 / 5 | .504 / .502 / .508 | 5 |
| Spectra | 97.99% / 93.49% / 0.06% | 8 / 8 / 6 | .956 / .408 / .504 | 16 |

Raw H vectors were closer at corresponding phase octants across every structured pair, including smooth ones. This is compatible with phase information common to both generators. Local changes were barely informative about the switched boundaries. Only spectra met the exploratory criterion of 13/16 records with switched AUC above .5 and above both placebos.

Median paired switched-minus-smooth AUC differences on the same three diagnostic windows were positive under each perturbation. The magnitudes matter.

| Input | Original three | Earlier crop | Other receiver | Added noise |
|---|---:|---:|---:|---:|
| H | .01213 | .01296 | .01183 | .00004 |
| D | .01872 | .01961 | .00060 | .00563 |
| Spectra | .57297 | .57297 | .56904 | .46596 |

These checks use the same matched draws. They cannot override the forecast stop or establish independence. [An exact construction](s4-identifiability.md) also shows why identifying repeated emitted spectra would leave open whether a hidden process jumped between pulses.

## Reproduction and provenance

Use the [W5 scratch layout and dependencies](unit-status.md#reproduction-and-scope-limits) with the [frozen adapter](clock-v1.1.md), local weights and the S4 scripts alongside them. This run used Python 3.10.10, torch 2.10.0+cu126 on the import path under `gpu/`, deterministic FP32 without TF32 on a GeForce RTX 2070 Super with Max-Q Design. All 100 coarse adapters were active. The impulse check's maximum absolute offset was 366 samples at 44.1 kHz within a 768-sample hop. Replacing the future after the first cutoff preserved the input features in each family.

```sh
python -I -B s4_engine.py cuda
python -I -B s4_collect.py development
python -I -B s4_metrics.py 0 diagnostic
python -I -B s4_metrics.py 1 diagnostic
python -I -B s4_metrics.py 2 diagnostic
python -I -B s4_curvature.py
python -I -B s4_local.py
python -I -B audit_s4.py 0 1 2
python -I -B s4_table.py
```

The collector took 848 seconds and wrote 342 MiB of local arrays across 192 caches. There were 1,200 original prefixes and 432 diagnostic views, excluding batch padding and technical repeats. The ledger audit checked cache digests, fold separation, reference winners, gains, votes and summary arithmetic. It did not independently regenerate predictions or labels. The export checks that all analyses used the same inputs.

[Download the 48 synthetic component rows](s4-table.csv). Match rows across families by component. Losses are means of standardized squared errors. Gains are fractions. S4b's R is blank when ineligible. S4c phase comparisons appear once on each even-numbered row for the pair with the next row. Truth-dependent partition fields are blank outside switched records. A in the partition columns uses eight features, while the spectral distance checks use only the first four centered within bin.

[Generator and plan](https://github.com/abarsegov/whales2human/commit/177d47151a2db0b562b925bdf219fef432b6b890) · [Collection](https://github.com/abarsegov/whales2human/commit/1064353c74b99546ae4de9df032d8ea8e4f30cc4) · [Forecast scoring](https://github.com/abarsegov/whales2human/commit/a6909048a75bd67e2dd4d5157b0fb98bbb0b864d) · [S4b](https://github.com/abarsegov/whales2human/commit/ddada6d0c412b2aa61f4c635a61eec88247cad7b) · [S4c](https://github.com/abarsegov/whales2human/commit/92d9fc0b04f117e3e75dc7d95355043a51f13f8c)
