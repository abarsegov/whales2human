# Peleng · S5 · Spectrum is accessible, but temporal coherence produces false switches

**26 December 2026 UTC · Synthetic development data only · Stop both approaches for unit discovery**

WhAM block 10 retains information about the spectrum of the current signal. A linear map trained on acoustic targets recovered much of it across recordings. A separate map trained on temporal order alone improved boundary localization over [raw distances](s4-status.md), yet **called all 16 randomized records switched and all 16 switched records smooth**. The acoustic decoder also called all 16 randomized records switched. Neither provides reliable evidence of units.

[Locked protocol](s5-plan.md) · [Component table](s5-table.csv) · [Mathematical limits](s5-limits.md)

## What was learned without annotations?

The S4 stop remains in force. This separate analysis reused its 16 matched synthetic triplets. In each of four folds we trained on twelve triplets and evaluated all views of the other four. The 25 original windows per record supplied the fit. The design followed the S4 findings, so these data cannot provide independent confirmation.

- **Time** selects two directions with strong lag-one dependence directly from WhAM H or pooled codec D. It uses no acoustic targets, event times or generator labels. The paired control permutes the order of bins during training. Each selected map is applied independently to each held-out feature vector.
- **Decoder** fits four centered log-band powers from the corresponding H or D bin. This supplies acoustic supervision. A control shifts the training targets by twelve windows within each recording. Neither decoder sees test spectra as inputs.
- **Direct spectra** measure the same four bands in the waveform. These bands and the lags are well suited to the synthetic carriers and modulation. Neither was selected on natural calls.

## Spectral reconstruction

Each entry gives the median percentage error reduction relative to the training-mean spectrum, with aligned / shifted training. Reconstruction concerns the same 100 ms bin. It is not a forecast.

| Representation | Switched | Smooth | Randomized |
|---|---:|---:|---:|
| WhAM | 82.2 / 19.8 | 83.5 / 20.0 | 40.0 / 3.1 |
| Codec | 39.7 / 6.7 | 39.8 / 6.5 | 26.1 / 5.8 |

Both aligned decoders beat their shifted counterparts and cleared 10% gain in all 16 records in each family. The randomized condition shows that recovering current spectral information need not imply a persistent sequence. H has more coordinates and different context than D. These results compare fixed readouts, not the total information in the full code sequence.

## What did the rule actually call?

Cells give counts predicted **switched / smooth / randomized / abstain**. Each column has 16 matched records. Passing requires at least 13 correct in every family plus the localization and perturbation criteria below. The randomized records contain pulses with independent spectral marks on a shared timing schedule, unlike pure background noise.

| Input | True switched | True smooth | True randomized | Complete triplets |
|---|---:|---:|---:|---:|
| WhAM time | 0/16/0/0 | 0/16/0/0 | 16/0/0/0 | 0/16 |
| WhAM permuted | 0/0/16/0 | 0/0/16/0 | 0/0/16/0 | 0/16 |
| Codec time | 2/2/12/0 | 4/2/10/0 | 0/0/16/0 | 0/16 |
| Codec permuted | 0/0/16/0 | 0/0/16/0 | 0/0/16/0 | 0/16 |
| WhAM decoder | 15/1/0/0 | 8/8/0/0 | 16/0/0/0 | 0/16 |
| WhAM shifted | 2/14/0/0 | 4/12/0/0 | 11/5/0/0 | 0/16 |
| Codec decoder | 1/0/15/0 | 0/1/15/0 | 0/0/16/0 | 0/16 |
| Codec shifted | 0/0/16/0 | 0/1/15/0 | 0/0/16/0 | 0/16 |
| Direct spectra | 16/0/0/0 | 0/16/0/0 | 0/0/16/0 | 16/16 |

In randomized records the median distance growth statistic S was .015 for the actual spectral bands, .732 for WhAM time and .256 for the WhAM decoder. The latter two exceed the .10 cutoff. Their median curvatures R were −.054 and −.397. Both are below the .125 threshold for smooth motion. Independent pulse marks can therefore look structured to this rule after decoding or projection. This does not identify which stage induced the dependence.

## How well did steps locate switches?

The first column gives median AUC in true switched / smooth / randomized order. Smooth and randomized inputs are scored at the switched schedule as placebos. A win means switched AUC above .5 and above both matched placebo values. The last four columns give median paired switched-minus-smooth AUC differences on three fixed windows per recording. Compute differences before taking medians.

| Input | AUC on all original windows | Wins | Same three | Earlier | Receiver | Noise |
|---|---|---:|---:|---:|---:|---:|
| WhAM time | 0.590 / 0.500 / 0.504 | 16/16 | 0.0876 | 0.0893 | 0.0919 | 0.0375 |
| WhAM permuted | 0.505 / 0.496 / 0.502 | 5/16 | 0.0234 | 0.0005 | 0.0027 | -0.0156 |
| Codec time | 0.525 / 0.499 / 0.501 | 13/16 | 0.0336 | 0.0342 | 0.0184 | 0.0167 |
| Codec permuted | 0.511 / 0.505 / 0.491 | 6/16 | 0.0100 | -0.0009 | 0.0026 | -0.0011 |
| WhAM decoder | 0.660 / 0.490 / 0.506 | 16/16 | 0.1570 | 0.1378 | 0.1580 | 0.0766 |
| WhAM shifted | 0.506 / 0.499 / 0.495 | 6/16 | 0.0262 | 0.0067 | 0.0198 | -0.0049 |
| Codec decoder | 0.537 / 0.498 / 0.504 | 15/16 | 0.0596 | 0.0298 | 0.0170 | 0.0046 |
| Codec shifted | 0.521 / 0.496 / 0.496 | 13/16 | 0.0434 | 0.0173 | 0.0399 | -0.0173 |
| Direct spectra | 0.956 / 0.408 / 0.504 | 16/16 | 0.5730 | 0.5730 | 0.5690 | 0.4660 |

Both WhAM maps exceeded both placebos in every matched draw. The time projection reached .590 compared with .508 on raw H in S4c. The acoustic decoder reached .660. Both fell below the .70 requirement. All four primary H and D maps passed the count and signed perturbation criteria but missed both classification and localization. Direct spectra reproduced the prior results including .956 switched AUC. A small positive difference does not ensure accurate localization.

Paired WhAM versus codec wins / ties / losses across 16 triplets follow. A classification win means more correct families within the triplet.

| Fit | Classification | Switched AUC |
|---|---:|---:|
| Time | 0 / 12 / 4 | 16 / 0 / 0 |
| Permuted | 0 / 16 / 0 | 4 / 0 / 12 |
| Decoder | 6 / 9 / 1 | 16 / 0 / 0 |
| Shifted | 1 / 11 / 4 | 4 / 0 / 12 |

## Interpretation and stop

A hidden representation can preserve present spectrum and provide some local change information while a classifier using it confuses smooth motion, switches and random marks. [Two exact counterexamples](s5-limits.md) show a limitation of expected squared distances even with unlimited records. The first matches the entire distance curve of an eight-state process with a continuous diffusion. The second generates an apparent switch signature by averaging independent inputs. They establish possible failure mechanisms, without attributing a particular filter to WhAM.

No cutoff adjustment, label reversal, extra component, field processing or model run followed these results. The next discriminating evidence would need a statistic beyond second-order distances and a control for model-induced dependence. Neither a successful decoder nor the counterexamples settle the question for animal recordings.

## Reproduction

Use the [S4 environment and caches](s4-status.md#reproduction-and-provenance) with the three local development ledgers and the original S4 CSV. Place the following scripts and `s5_score.py` alongside them. The first command creates a new local ledger and refuses to overwrite one. The audit and the exact arithmetic check do not require a refit.

```sh
python -I -B s5_probe.py
python -I -B s5_audit.py
python -I -B s5_counterexamples.py
```

[Plan commit](https://github.com/abarsegov/whales2human/commit/d633c176977f23ce4793c95abd7ed329639a889b) · [Fit and scoring commit](https://github.com/abarsegov/whales2human/commit/3b3dcb5bed7301894ed1a0b845eec9cf11880249)

The CPU analysis took 42.5 s. It verified all 192 cache digests and reproduced the direct spectral classifications, S, eligible R and all AUCs from the S4 table. The arithmetic audit separately checked splits, decisions and reconstruction summaries against the ledger. It did not rerun the fits. In the 144-row CSV each row represents one method and one matched triplet. Prediction codes 0, 1 and 2 mean switched, smooth and randomized, with a dash for abstention. The delta columns are within-triplet AUC differences. Gains are fractions and are blank for methods without a spectral reconstruction target.
