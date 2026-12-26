# Peleng · S22 · Blind retrieval from an unpaired bank after training with matched changes

**26 December 2026 UTC · Prospective synthetic transfer study · Lock before fitting or generating any input**

[S21](s21-status.md) required the analyst to supply two histories differing only in spectral allocation. Here matched changes are available **only during training**. At test time each search sees just one query record and one candidate, with no counterpart, boundaries, candidate identity, spectral targets or decoder adaptation. The bank decision uses the resulting scores. The goal is retrieval and localization of a repeated **continuous** trajectory, with abstention when the order is absent. No result can establish discrete states from this task.

## One direction per representation

Use the original and B windows of the three S21 archives in order S12, S13, S20, each with draws 0–23. No earlier crops. For each representation H (frozen WhAM block 10) and D (pooled codec), temporal-mean center each 40-bin window in float64. Let U be binary minus phase and V the same difference at B. Stack all 72 windows, N = 2,880 rows per side. No contrast amplitude, P, sign label, transition time or numerical spectrum enters the fit. The supplied within-draw pairing and controlled spectral manipulation are supervision. Timing, carrier phase, nominal energies and backgrounds are held fixed within each difference.

Form R = (UᵀU + VᵀV)/(2N), L = (UᵀV + VᵀU)/(2N). Use R* = R + 0.1 trace(R)/dimension times the identity. As in [S20](s20-plan.md), take only the leading algebraic eigenvector of L v = λ R* v. Euclidean norm one, largest absolute coordinate positive, first on ties. Require finite inputs, a positive ridge, leading gap >1e−10 and norm of equation residual divided by the sum of both side norms ≤1e−8. For the control replace V for each draw i with V from (i+1) modulo 24 within its archive. Recompute the matrices. This destroys correct change pairing without changing bin order. No tuning or selection. Seal directions before generating the new data.

Seven readouts. **H** and **D** are the paired projections, **HR** and **DR** the mismatched controls, **U** and **V** the original full WhAM and codec vectors respectively, **P** the S12 direct band power contrast. H is primary. U is the primary full-vector reference. No prior acoustic decoder. Arm names are local to this report.

## Fresh bank

Repeat the [S15 rendering](s15_source.py) with prefix 26122722, calibration indices 0–23, test indices 24–47 and engineering index 48. Use a constant receiver A prefilter sigma of .0037 for every record and the previous 1.1 multiplier at B. This removes a shared draw-index cue from the bank. No other source change. The [W v1.1](clock-v1.1.md) clock, 10 s input and 4 s readout are unchanged.

Each calibration draw has a query and an unrelated target. Each test query contains an unmarked 16–24 bin spectral trajectory of continuous uniform values, with the last equal to the first. Its independent target repeats the order at another random start. The starts may coincide by chance. The common 100 ms bin grid and carrier frequencies favor transfer. Query and target have separate timings inside bins, phases, gain, backgrounds and surrounding marks. The other 23 targets have their own hidden trajectories. There is no shared pulse recording.

Use all 24 targets in the corresponding view, original (A), changed target background (B) or earlier target crop (E). Queries always retain their original view. In a separate negative decision for each query and each view, replace only its own positive by the matched reversal and leave its 23 competitors untouched. This negative uses the same target nuisance draws and unordered motif values. For another negative on A, replace its own candidate with the unrelated original background marks. For noise, search all 24 noise-only query records against all 24 independent target noise records. No threshold calibration on the study bank.

## Unchanged span search and locked bank decision

For each pair use the [S15 span score](s15-plan.md#locked-selector). All durations 12–28 and all legal starts on both sides. Center the candidate spans separately by column. With Frobenius cosine r, score √(n−3) atanh(r clipped to ±.999999). A norm ≤1e−12 gives zero correlation. Maximum wins, breaking within-pair ties by shorter length then earlier query and target starts. A tied winning target score is a retrieval failure and abstention. Do not use identity or a one-to-one assignment across queries. No margin tuning, timing search outside these spans or frequency choices.

For each arm use the largest of the **576 calibration pair maxima** as the bank threshold. Seal it before test searches. A declaration requires a unique bank maximum strictly above this threshold. The extreme-value rule is conservative and uncalibrated for distribution shift. Seal all 7 × (576 calibration + 1,728 positive bank + 72 individual replacements by reversal + 24 individual unrelated replacements + 576 noise) = 20,832 pair proposals before truth replay. Competitor scores are reused unchanged when one record is replaced. Recover span endpoints as half-open bin indices. A localization requires the correct first-ranked record and all four endpoints within two bins of their true positions. It can be measured without a declaration.

## Fixed decisions and stop

Report median true-target rank (pessimistic on ties), correct first ranks, localizations, declared localizations and bank calls on replacement and noise controls. Tabulate same-query intersections across A, B and E. For each arm separately:

1. **Retrieval** requires ≥20/24 unique correct first ranks on the same queries in all three views.
2. **Localization** requires ≥20/24 same-query localizations in all three views.
3. **Open-set detection** requires ≥20/24 same queries with declared localization and rejection of the reversed bank in all three views, ≤3/24 calls on each reversed bank, ≤3/24 on unrelated replacement and ≤3/24 on noise.
4. Attribute an advantage in retrieval to correct training pairing only if its projection passes retrieval and beats its mismatched projection by ≥5 jointly correct queries. Report full-vector counts alongside. No claim of a specific pretraining mechanism.

The shared competitor pool creates dependence. Counts describe one bank, not independent replication or calibrated probabilities. An assay missed by P is limited even with direct acoustic access. Failure of a gate stops that interpretation. No action on natural recordings or coordinator-held materials. No old decision changes.

One fit, four engineering inputs and 288 new synthetic study inputs. Enforce S15 energy, Fourier, repeatability, crop and fingerprint checks, distinct input hashes against S12, S13, S15 and S20. No audio saved. At most one GPU hour, 30 CPU minutes for fitting, scoring and independent verification, 512 MiB of new derived artifacts. Check eigenvectors independently, verify the search on explicit toy spans, replay all winning correlations and independently verify all maxima, thresholds and decisions. On invalid data, numerical disagreement or overrun report incomplete. No replacements, additional draws or method changes on this bank.
