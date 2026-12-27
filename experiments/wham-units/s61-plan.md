# Peleng · S61 · Do frozen event features keep within-pulse order?

**27 December 2026 UTC · Registered before generation · Synthetic only**

[S60](https://github.com/abarsegov/whales2human/blob/653ce328bea3e3b6dca1719f261ca552eade2f5a/experiments/wham-units/s60-status.md) demonstrated exact timing ambiguity. It leaves open whether information other than timing is usable when a second physical cue exists. Here the changing property is the order of frequencies inside a pulse. Test sensitivity to this cue and unsupervised discrete recovery separately. This is an engineering test of identifiability with controlled signals. It does not posit any such mechanism in animal recordings.

## Panel

PCG64 streams [26122761, draw, stream], 24 new draws numbered 0–23. Reserve draw 24 for engineering. A draw has 30 pulse centers, first sample chosen uniformly in [35000,36500], then 29 independent intervals of 3000–4000 samples inclusive at 16 kHz. Use these same times for all six signal cases. Two receivers and two 10 s crops offset by 437.5 ms give A, B, E, F as in [S59](https://github.com/abarsegov/whales2human/blob/f9964ae2f4fa643833646edff2a725afb714f98e/experiments/wham-units/s59-plan.md). Count only whole draws. Check new raw crops against the earlier inventory and require unique study crops and unique codec inputs.

Each isolated 1024-sample pulse uses positive frequency bins 160–416 around bin 288. Let k be the signed bin difference from 288. Set magnitude proportional to cos²(πk/256), and phase to a shared random carrier phase per ordinal minus π × 2.5 × z × k²/1024. Center the inverse real DFT by a circular shift of 512 samples. At z = ±1 the group delay slopes have opposite signs. Match clean pulse norm within each draw, uniformly chosen from .60 to .85. Receiver B uses a fixed spectral tilt 1 + .2k/128 and reversed polarity. Match norm after tilt. Use common colored backgrounds within each receiver and draw, with noise scale uniform from .0030 to .0044 and a 1.1 factor on B. The band filter is inherited from S59. Require equality of energy and of the magnitude of the isolated clean pulse's 1024-point DFT across signal cases within each receiver and ordinal. This constraint does not extend to interference terms of entire recordings or to arbitrary window lengths.

- X uses randomly ordered balanced signs. Y swaps seven signs in each direction. Both use only ±1. They differ at 14 of the same 30 times. A fixed partition based solely on the planted times cannot match both up to sign within four errors each.
- Rank uses the signs of X with distinct evenly spaced values from −29/30 to 29/30 in random order within signs.
- Arc uses one sinusoidal cycle at a random starting phase. Sat applies tanh(4 × Arc) at the same phase. Both are smooth controls.
- Flat uses constant z = 1, keeping random carrier phase per pulse. Noise has no pulses, matching the energy of X per receiver before cropping.

## Blind decisions

Process one anonymous crop at a time. No event count, event positions, signs, source class, view, or second recording is given to the algorithm. Use a single block and a single feature scale. No tuning, model updates, alternate projections, paired fitting or test-time choice of a component.

1. **H** uses the frozen WhAM block 10 and the same projection, suppression and three-point peak times as S59 H1. For each detected event, use frames within 45 ms. Average their vectors using Gaussian weights centered 12 ms after and 12 ms before the event with standard deviation 10 ms. Normalize each side separately, then subtract the earlier mean from the later one.
2. **D** applies the same contrast at the same detected times to the 32-dimensional codec features entering the coarse module. This shares H's detector.
3. **T** uses H's detected event times alone. Represent each event by the preceding interval in samples, copying the second event's value to the first, or zero for a singleton. This comparison can reflect timing errors caused by pulse shape.
4. **B** uses the independent native broadband event detector from S59 on the same recording support. For each event compute the difference between the energy centroids of the upper (4500–6500 Hz) and lower (2500–4500 Hz) bands in ±640 samples. Filter the full crop with 257-tap centered Hamming FIRs. This positive acoustic control knows the frequency ranges.

Use the same decision on each set of event features. Save uncentered inner products and center within the recording. The axis is the first principal coordinate (leading unit eigenvector times the square root of its eigenvalue). Use zeros for fewer than ten events or a leading eigenvalue ≤10⁻¹⁶. Abstain for axis range ≤10⁻¹⁰ or fewer than ten events. Otherwise split the sorted axis at the first largest gap. Call two levels only if each side has at least a quarter of the events, the gap spans ≥25% of the range, and between-group variation accounts for ≥75% of the total on this axis. Seal anonymous decisions before opening the schedules for scoring.

## Separate outcomes

- **Sensitivity.** For X and Y with a complete detection, compute the fraction of total feature variation between the two planted groups. With centered Gram G and balanced signs y this is yᵀGy / (30 tr(G)), zero if the trace is ≤10⁻¹⁶. Use the other case's assignment on the very same features as a negative control. Require ≥.10 for the correct signs and ≥.05 advantage over the other signs on both cases in every view of ≥20/24 draws. For a feature result beyond the interval comparison also require T to pass on ≤1 draw. This is a diagnostic using labels only after the lock. No supervised direction is fitted. It cannot substitute for blind recovery.
- **Recovery.** A complete detection has the exact event count and all sorted times within 35 ms including ties. A positive needs completeness, a call and at least 26/30 correct assignments, allowing exchange of group names separately on each recording. Require both X and Y on every view in ≥20 draws.
- **Strict.** Require recovery and no two-level calls on Rank, Arc, Sat, Flat or Noise in any view of the same draw. Require ≥20/24 draws. Report all component counts and draws without any noise peaks separately. A silent detector cannot earn recovery. A full H result requires sensitivity beyond T, recovery, strict success and ≥20 draws without noise peaks. Failure stops this H route. Report D, T and B descriptively and do not claim neural superiority.

## Integrity and limits

Freeze generator, encoder path, prediction, scoring and independent checks before the study. Verify batch independence on engineering input, codec bytes, clocks, pulse magnitude and schedule controls, independent contrast and broadband calculations, centered eigenpairs, scoring, raw hashes and counts. Stop on an integrity failure or budget limit. Four engineering encoder inputs and 672 study inputs, one GPU hour, 45 CPU minutes for checks, scoring and replay, 256 MiB including archive and extracted copy. Keep every scene. No extra layers, scales, exclusions or retries for a weak outcome. No field inputs or external assessment. W2 and all earlier stops including W v1.0 remain. Field conclusions require a closed independent check through the coordinator.
