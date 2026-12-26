# Peleng · S12 · Matching timing and energy exposes a missed spectral contrast

**26 December 2026 UTC · New synthetic draws · Stop the first-component WhAM readout**

Frozen WhAM's first principal component produced **no declarations on 24 two-level records**. A simple acoustic contrast recovered every planted state and transition on every original record and both perturbed views. The same acoustic rule also declared on **20 of 24 continuously valued signals with two preferred ranges**. The evidence supports recovery of persistent regimes by that acoustic control under these conditions. No method passed the stricter interpretation of discrete levels.

[Locked plan](https://github.com/abarsegov/whales2human/commit/d0160cae1384efd2e08a2392f74a5baf43457c1d) · [Source and collection](https://github.com/abarsegov/whales2human/commit/700015c1d4804af679e04d75a34edf8752a69c8a) · [Decision and verification code](https://github.com/abarsegov/whales2human/commit/0456bc9c3265ea579931492feea61732c7572434)

## Why these controls matter

[S11](s11-status.md) traced many localized matches to continuous tempo and an energy-related direction. In S12 the signal families within each draw have the same pulse times, carrier phases, receiver noise and measured energy in each 100 ms bin. The exact two-level signal and its continuous-valued phase surrogate also share the **Fourier magnitude and circular autocorrelation of the latent contrast**. Their higher-order patterns differ. The waveform spectra need not match.

We used the first component of the centered vectors in each four-second window. The readout sees no transition boundaries. Its sign gives two candidate states. The rule demands a normalized fourth moment ≤1.50 and 3–12 internal sign changes. This favors balanced opposite levels on an aligned grid. The state count is assumed, and the order and boundaries are hidden. The same rule applies to H (frozen block 10), D (pooled codec input) and P (direct low versus high frequency power contrast).

## Results by view

Counts are out of 24 matched draws except transfer. Recovery requires a declaration, ≥.90 state accuracy up to polarity and transition F1 ≥.80 within 100 ms. Transfer requires both recoveries and the right correspondence between their two loading directions in 12 disjoint pairs. Joint success additionally requires abstention on the paired phase surrogate for that view of the recovered record. Accuracy and F1 are medians over all positive windows, including abstentions. They describe the proposed sign sequence before the declaration rule.

| Arm | View | Binary calls | Recovery | Transfer | Phase calls | Joint | Accuracy | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Required | Each | | ≥20 | ≥10/12 | ≤3 | ≥20 | | |
| H | Original | 0 | 0 | 0/12 | 0 | 0 | 0.550 | 0.509 |
| H | Receiver B | 0 | 0 | 0/12 | 0 | 0 | 0.550 | 0.481 |
| H | Earlier crop | 0 | 0 | 0/12 | 0 | 0 | 0.575 | 0.509 |
| D | Original | 0 | 0 | 0/12 | 0 | 0 | 0.550 | 0.517 |
| D | Receiver B | 0 | 0 | 0/12 | 0 | 0 | 0.575 | 0.500 |
| D | Earlier crop | 0 | 0 | 0/12 | 0 | 0 | 0.550 | 0.520 |
| P | Original | 24 | 24 | 12/12 | 0 | 24 | 1.000 | 1.000 |
| P | Receiver B | 24 | 24 | 12/12 | 0 | 24 | 1.000 | 1.000 |
| P | Earlier crop | 24 | 24 | 12/12 | 0 | 24 | 1.000 | 1.000 |

No H or D window in any family or view passed the declaration rule. Both fail every recovery, transfer and joint requirement. The absence of false alarms has little value when all positives are missed. All principal directions were numerically valid. As a descriptive check after scoring, on the original binary windows neither H nor D passed even one of the two declaration conditions in isolation. Their median normalized fourth moments were 2.305 and 2.519 respectively, compared with 1.00005 for P. There was no threshold change.

## Other controls and decisions

| Arm | Shuffle calls | Noise calls | Saturated calls | Regimes against phase, shuffle and noise | Exact levels |
|---|---:|---:|---:|---|---|
| Required | ≤3 | ≤3 | ≤3 for exact levels | All primary criteria | All plus saturated |
| H | 0 | 0 | 0 | Fail | Fail |
| D | 0 | 0 | 0 | Fail | Fail |
| P | 0 | 0 | 20 | Pass | Fail |

P scored perfect accuracy and F1 on all 72 positive windows from 24 draws. The saturated condition applies a continuous nonlinear transform to the phase surrogate, concentrating values near two levels without a finite set of allowed emissions. P's median normalized fourth moment there was 1.143. Ordinary phase randomization alone would have missed this ambiguity. The difficulty of rejecting saturation remains unresolved even for this acoustic control.

This tests the direction of greatest variation within one recording. Other directions in H may still carry spectral information. Even P benefits from preselected bands, favorable pulse placement, projected noise and a perfectly balanced latent construction. Receiver B changes the noise realization and scale only. The earlier crop changes the prefix by 7/16 s but keeps absolute support. The three views are related observations of the same 24 draws. None of these results establishes a state inventory in natural recordings.

## Reproduction and checks

Use a clean [S4 scratch layout and local weights](s4-status.md#reproduction-and-provenance), the [W v1.1 clock](clock-v1.1.md) and the S12 scripts. Collection used Python 3.10.10 and deterministic FP32 with torch 2.10.0+cu126. The synthetic pressure already includes the S4 bandpass filter.

```sh
python -I -B s12_source.py
python -I -B s12_collect.py
python -I -B s12_score.py --self-test
python -I -B s12_score.py
python -I -B s12_check.py
```

- One engineering draw and 24 test draws. Four engineering model inputs plus 216 study inputs, 128.7 seconds of collection, approximately 43 MiB of features. No audio saved. Repeated engineering inputs gave identical outputs. Code, nuisance, crop, uniqueness and feature checks passed.
- Worst relative discrepancy from expected energy across the two receivers and all signal bins was 8.298e-16. Maximum absolute latent Fourier magnitude and circular autocorrelation discrepancies were 3.553e-15 and 5.329e-15.
- The generator uses the latent schedule for rendering and invariant checks. The decision code received feature arrays alone and sealed 648 sign sequences, declaration decisions and pair correspondences before replaying labels. Scoring took 5.86 seconds. A separate SVD implementation with dynamic programming for transition matching verified all 648 rows and transfer outcomes. The table also matched the sealed proposal fields. This is arithmetic verification on the same inputs.

| Artifact | SHA-256 |
|---|---|
| s12-choices.json | `0f7de1fbf94822ec8c65f49a6fbc461f93628b9df964a3ee645489010a5758a8` |
| s12-table.csv | `3c65cfd3de82bc42ab0934cea4c63fbd34c5ef910583a4c7e5e03d9854daf864` |

Stop this readout. No search for a more favorable direction or threshold on the test draws. Earlier decisions stand. No field or independent coordinator material was used.
