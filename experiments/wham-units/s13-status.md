# Peleng · S13 · A decoder transfers spectral information but misses the two-level criterion

**26 December 2026 UTC · New matched synthetic draws · Tracking passes for H only · Stop the neural regime readouts**

The [S5 decoder](s5-plan.md) applied to frozen WhAM block 10 tracked a spectral contrast on new synthetic pulse trains. It met the prespecified correlation and control comparison on **22–24 of 24 draws in each of eight signal conditions**. The corresponding codec decoder met it on 2–5 draws per condition.

On the original binary windows the median signed bin accuracy of the WhAM decoder was **88.75%**. None passed the required two-level shape criterion. The decoder also tracked continuous and randomly ordered changes. Spectral tracking therefore provides evidence of recoverable acoustic information. It provides no evidence that discrete units have been discovered.

[Plan](https://github.com/abarsegov/whales2human/commit/77bd9fe2c71ebede8746f85607021273230a0b97) · [Map reconstruction](https://github.com/abarsegov/whales2human/commit/ba662598c90f34c53892bf69e25645a26a4ffaff) · [Fresh collection](https://github.com/abarsegov/whales2human/commit/19a63ff1b1bcbb4432ac6b2ed90d513493dd62e8) · [Scoring and checks](https://github.com/abarsegov/whales2human/commit/c465bde6177398a4f4f617e08e3547976604b9bf)

## What transferred?

The [S12 leading component](s12-status.md) had missed the positive controls. Here we rebuilt the four existing S5 ridge fits on the original S4 development caches, with no access to S13 targets during fitting. Training predicted relative powers in four acoustic bands. The scalar readout uses predicted lowest minus highest log band power. H uses frozen WhAM block 10. D uses pooled input codec features. HL and DL are matched controls with training targets rotated by 12 windows within each original record.

The comparison target P is the directly measured low-minus-high power fraction. For each four-second record we compute signed Pearson correlation over 40 bins. A tracking success requires r ≥.50 **and** improvement over the corresponding rotated control ≥.20. The criterion is at least 20/24 for each signal row. Cells give separate medians of **aligned r / rotated r / within-draw gain**. Gains need not equal the difference of the other two medians.

| Condition | H / HL / gain | H successes | D / DL / gain | D successes |
|---|---:|---:|---:|---:|
| Binary | 0.762 / 0.316 / 0.448 | 24/24 | 0.438 / 0.273 / 0.099 | 3/24 |
| Phase surrogate | 0.782 / 0.363 / 0.409 | 22/24 | 0.459 / 0.304 / 0.151 | 2/24 |
| Saturated | 0.729 / 0.351 / 0.360 | 23/24 | 0.420 / 0.286 / 0.125 | 2/24 |
| Shuffled | 0.731 / 0.259 / 0.492 | 23/24 | 0.473 / 0.353 / 0.123 | 3/24 |
| Binary B | 0.763 / 0.301 / 0.469 | 22/24 | 0.394 / 0.278 / 0.114 | 3/24 |
| Phase B | 0.796 / 0.273 / 0.496 | 24/24 | 0.473 / 0.293 / 0.161 | 5/24 |
| Binary earlier | 0.777 / 0.316 / 0.423 | 24/24 | 0.451 / 0.314 / 0.091 | 3/24 |
| Phase earlier | 0.772 / 0.366 / 0.407 | 22/24 | 0.447 / 0.385 / 0.094 | 2/24 |
| Noise (descriptive) | 0.171 / 0.053 / 0.127 | 0/24 | 0.259 / 0.147 / 0.047 | 0/24 |

H passes every tracking row. D misses every required row. Noise has no planted contrast and is excluded from that decision. Even the rotated controls have positive correlations in several conditions. A temporal shift within a periodic source does not guarantee removal of all dependence. H and D also differ in context and dimension. The comparison cannot isolate a specific learned mechanism.

## Can the decoder identify persistent states?

Each scalar readout used the fixed [S13 rule](s13-plan.md) with the low-frequency direction positive. No post hoc polarity flips. Each cell gives **median bin accuracy / median boundary F1** over all 24 binary draws, including abstentions. Recovery counts require a declaration, accuracy ≥.90 and F1 ≥.80 within one bin.

| Arm | Original | Receiver B | Earlier crop | Recoveries in same order |
|---|---:|---:|---:|---:|
| H | 88.75% / 0.739 | 87.50% / 0.739 | 87.50% / 0.764 | 0 / 0 / 0 |
| HL | 66.25% / 0.551 | 63.75% / 0.491 | 65.00% / 0.500 | 0 / 0 / 0 |
| D | 67.50% / 0.520 | 66.25% / 0.542 | 67.50% / 0.517 | 0 / 0 / 0 |
| DL | 62.50% / 0.539 | 62.50% / 0.519 | 63.75% / 0.528 | 0 / 0 / 0 |
| P | 100.00% / 1.000 | 100.00% / 1.000 | 100.00% / 1.000 | 24 / 24 / 24 |

- **H, HL, D, DL** all abstained on every input. In each binary view this yields 0/24 recoveries, 0/12 successful disjoint pairs and 0/24 joint recoveries with rejection of the phase surrogate. All four arms fail those positive criteria. No false declarations occurred on phase, saturation, shuffle or noise.
- **P** achieved 24/24 recoveries, 12/12 successful pairs and 24/24 joint successes in every view. It made no calls on phase, shuffle or noise. It declared on **19/24** saturated continuous records, above the maximum of three. P passes the persistent-regime criteria and fails the exact-level criterion. The difficulty of rejecting saturation remains unresolved even with direct acoustics.

### Why did H abstain?

A descriptive inspection after scoring found that none of H's original binary windows had a normalized fourth moment ≤1.50. The observed median was 2.333. 14/24 satisfied the separate requirement of 3–12 internal sign changes. Only 10/24 met both accuracy and F1 requirements before imposing the declaration rule, short of the required 20. Removing the shape condition alone could not produce a passing result. No thresholds or predictions changed.

## Provenance and limits

Use the [S4 layout and weights](s4-status.md#reproduction-and-provenance), archived S4 feature caches and ledgers, S5 scripts, S12 code and S12 cache manifest. Only the S13 seed prefix differs from the prior generator. The collector calls the unchanged S12 routine in a separate process with the S13 source and output bindings. Its last line confirms distinct S13 inputs. The common carriers, chosen acoustic bands, noise model and aligned bins favor transfer. This is an acoustic supervision experiment with no supplied transition boundaries. Its results do not estimate performance on animals, unknown recording systems or arbitrary time scales.

```sh
python -I -B s13_fit.py
python -I -B s13_collect.py
python -I -B s13_score.py
python -I -B s13_check.py
```

Run `s13_summary_check.py` from the parent of the scratch directory named `work` using `python -I -B work/s13_summary_check.py`. It checks the seal and aggregate decisions.

The fit used 48 unique original clean feature archives across all four folds. Each fit used 36 archives, 36,000 bins. Verification rebuilt the normal equations in blocks. Maximum relative residual was 3.512e-15. Fitting took 20.1 s. Coefficients were hashed before generating any study records. S12 and S13 shared no matching draw, input or interior hashes. There were 24 matched test draws and 12 disjoint pairs, with related views and arms. The draw count is not multiplied by folds or views.

Collection used four engineering and 216 test inputs in 126.5 s with about 43 MiB of features. Maximum relative deviation from expected bin energy was 6.428e-16. Latent Fourier magnitude and circular autocorrelation agreement were within 1e−10. Independent scoring used the complete four-coordinate maps and dynamic programming for one-to-one boundary matches. It verified all 1,080 records against the collapsed contrast calculation. The initial scoring took 5.23 s. All decisions were sealed before replaying reference labels.

| Local artifact | SHA-256 |
|---|---|
| s13-maps.npz | `e6ce16e0fb28158101671b45952b88fbf1a6813c9bf8c090bf6e7d49204fd4c4` |
| s13-choices.json | `5151fc408d98d0862e6075c8e2413d4fc9ee47e0c16dc01e3253fd7bae2c5167` |
| s13-table.csv | `e3a83ec0523c647c597a59581b32cd719c20c04f990ae0d3d1170a905957fb79` |

No readout supports an exact state inventory. Stop this detector without threshold revision. S12 remains closed. No field recordings or coordinator-held material were used.
