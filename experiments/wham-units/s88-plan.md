# Peleng · S88 · Does a local response survive fixing the readout times?

29 December 2026 UTC · Prospective synthetic panel · Registered before panel generation

[S87](https://github.com/abarsegov/whales2human/blob/027fa92ece02e2da59c899365af42c8a227cb035/experiments/wham-units/s87-status.md) localized modified events between precisely paired versions. The result disappeared under a change in relative placement. Peak displacement itself was informative. The compact reductions in S86 cannot transport a contrast to another set of peak times. Use **new signals** and measure the two factors separately.

## Inputs and freeze

Use the [S86 simulator](https://github.com/abarsegov/whales2human/blob/bb0d524a218ab5b6e4981dde9b2645b5e7e99c5e/experiments/wham-units/s86_source.py) with the sole seed-family change to [26122988, draw, stream]. Use 24 new independent draws, two contexts with shuffled identities, and two placements k = 0 and 192 within each context. Reserve draw 24 for engineering. Probe (P) and Binary (B) share phase, event schedule, level, edge packets and background. P changes the four-band delay magnitudes at seven events per sign. The other eight per sign stay physically unchanged. Burst (S) replaces all events with random-phase transients. Noise has no events. Keep the same fixed S85 transition, matched spectra before adding noise, W v1.1 clock, S80 layout checks, preflight and batch invariance check. Exclude all prior native inputs and schedules in the S86 inventory plus S86 itself. Check codec input uniqueness within S88 and against S80, S81 preflight and S86. Freeze all 384 inputs before collection. No S81 or S86 inference repeat.

Use the same frozen local model, S61 contrast and automatic peak detectors as S86. Retain each non-noise block 10 and codec frame sequence in the original coordinates for CPU reconstruction. No layer search, training, boundary hint, supplied time, sign or probe identity enters the readout. Detections are always made independently before transporting peak times. Before opening simulator labels, lock event scores, peak counts and factorial summaries by event. Match detections by chronological position within a context, then use simulator identities for evaluation across contexts. Require exactly 30 detected events with no extras and errors ≤35 ms in every signal view of an eligible draw. Require complete P, B and S together within a detector. Incomplete draws fail all its counts. Never substitute true times for detections.

## Crossed readout

Write Xy for the vectors measured on waveform X using automatic times from waveform Y in the same context and placement. Lowercase p, b and s denote times from P, B and S. H (primary) and D use frozen block 10 and codec frames respectively at WhAM peak times. J and K use the same frames at acoustic peak times. U and L use the four-band energy centroids and broad-band delay difference at acoustic times. Use the original two Gaussian lobes centered 12 ms on either side of an event, width 10 ms, truncated at 45 ms for the frame contrasts. Preserve the same master clock in both placements.

- Total compares Pp with Bb and replicates matched S87 localization.
- FixedB compares Pb with Bb. Both use times from the untouched version. **This is the primary contrast.**
- FixedP compares Pp with Bp. Both use times from the version containing the intervention.
- TimeB compares Bp with Bb. The same B features are sampled at different centers. TimeP compares Pp with Pb. Both test relocation alone.
- Cross compares Pp with Bb from the other placement. CrossFixed compares P sampled at b from that other placement against B at that placement and the same b. This changes window context and frame alignment while preserving agreed times.
- NullTotal, NullFixed and NullTime compare Ss with Bb, Sb with Bb and Bs with Bb, respectively. The nominal changed subset has no special role in these comparisons.

For each comparison use **two** fixed scores. The relational score is the S87 median absolute change in the 29 Euclidean distances from an event to its peers, divided by the largest distance in either version. The direct score is the Euclidean norm of the difference of that event's vectors, divided by the largest event-vector norm across both versions. This checks that localization can be seen without edges to affected neighbors. The original coordinates are common within each arm. Separately repeat S87 centrality for Pp, Bb and Ss alone, and use absolute peak movement between P and B as a timing benchmark. Dimensionless scores round to 10⁻⁸ with ties to even. Zero denominator gives all ties. Peak times use integer ticks.

## Decomposition and decisions

For every event retain the following vector decomposition **before** nonlinear readouts.

    F = ((Pp − Bp) + (Pb − Bb)) / 2
    T = ((Pp − Pb) + (Bp − Bb)) / 2
    I = (Pp − Bp) − (Pb − Bb)
    F + T = Pp − Bb

Check the identity and its squared norm including 2⟨F,T⟩. For edited events and anchors separately sum squared norms and dot products in each view. Report F and T root mean square norms, the contrast-energy ratio Σ‖F‖² / (Σ‖F‖² + Σ‖T‖²), interaction magnitude √(Σ‖I‖² / (Σ‖F‖² + Σ‖T‖²)), and the normalized cross term 2Σ⟨F,T⟩ / (Σ‖F‖² + Σ‖T‖²). Omit undefined ratios at zero energy. Report view summaries and the median across complete draws of the minimum edited-event ratio. These quantities describe vector contrasts. They are not fractions of the localization score or causal estimates. Count draws exceeding or equaling 0.75 for the edited-event ratio in every view as a secondary magnitude diagnostic.

Use S87's 112 within-sign comparisons per view, half credit for ties and strict wins for joint consistency. Require AUC ≥0.75 in **each** placement and context plus ≥56 of the same comparisons won in all four views. Report every view. A method passes a paired comparison only with **both** scores passing on the same ≥20 draws out of 24, a one-sided exact 95% binomial lower bound >0.5 on this draw success probability, and clean controls. Report each score marginally too. Clean requires ≥20 complete draws, fewer than 20 passing draws on every individual null score and fewer than 20 Noise draws with ≥30 detections on all views. Single centrality requires its own success count and the two corresponding centrality controls on B and S. Missing draws always fail. Use draws as independent units.

Calibration requires U to pass Total, FixedB, FixedP, CrossFixed and single P with clean controls. Stop substantive interpretation if it fails. The primary claim requires H to pass FixedB. Require ≥20 overlapping successful draws on both FixedB and FixedP for agreement across donor times. Require ≥20 overlapping successful draws on FixedB and CrossFixed for placement robustness. A shared response needs H and D to pass FixedB with ≥20 overlapping draws. A timing-only success is separately informative and cannot qualify any fixed-time claim. A matched result does not qualify single-record discovery.

## Integrity and stop

Freeze implementation before the experimental inputs. Use engineered null, feature-only, timing-only, interaction, threshold and identity-permutation fixtures. Verify input hashes, raw and converted alignment, clock, automatic centers, alternate extraction, scores, contrasts, summary rows and gates independently on CPU. For independent arithmetic tolerate at most 10⁻¹⁰ absolute discrepancy in dimensionless pre-rounding scores. A different integer is acceptable only for adjacent quantization bins with a shared boundary inside that discrepancy, logged and counted. Require exact locked scores on standard replay.

One preflight up to 1,200 s and one GPU collection up to 2,400 s with per-draw checkpoints. Single blind lock and score. CPU analysis and verification including extracted replay limited to 120 CPU minutes. Additional retained files including ZIP and extracted copy ≤3,200 MiB. Stop on incomplete collection, integrity, audit or budget failure. No post hoc arm or threshold changes. No field inputs, external assessment, training or changes to earlier holds. Closed evaluation through the coordinator is necessary before any field inference.
