# Peleng · S12 · Two levels or a continuous contrast with the same power spectrum?

**26 December 2026 UTC · New synthetic inputs · Locked before generating any study draw**

[S11](s11-status.md) showed that a timing search aligned continuously varying tempo and drew on an energy-related direction. This test removes both timing and total bin energy as explanations of a difference between paired signal families. It asks whether a simple boundary-free readout of one frozen layer can find recurrent **spectral** levels, locate their changes and transfer their identities between records. This deliberately favors two opposite regimes. It does not discover the number of possible states.

## Design

Use 24 independent synthetic draws i=0…23. Index 24 alone is for engineering. PCG64 with SeedSequence([26122712, i, stream]). In stream 0, form a balanced 40-vector x of ±1 with four alternating runs of each sign. The four run lengths per sign are 3 plus a multinomial draw of eight items with equal probabilities. Randomly rotate the sequence. Construct a real vector y by retaining the modulus of every discrete Fourier coefficient of x with independent uniform phases for positive frequencies 1…19, a random sign at Nyquist and zero mean. Set c=.95/max(1,max|y|).

| Family | Contrast per 100 ms bin | Required interpretation |
|---|---|---|
| Binary | c x | Two recurrent levels with persistent runs |
| Phase | c y | Continuous-valued phase surrogate, no categorical states |
| Saturated | c tanh(4 y) | Continuous transformation with two preferred ranges |
| Shuffle | c times a fresh permutation of x | Same levels without prescribed runs |
| Noise | Background only | No signal |

Binary and phase have the same **latent contrast** Fourier modulus and circular autocorrelation, including variance. This is not a claim of equal waveform spectra. The phase surrogate samples a continuous trigonometric curve that can change rapidly. The saturated condition preserves its zero crossings and need not share its spectrum. It tests whether a two-level call would overstate the precision of recovery. Retain chance runs in the shuffles.

Render 11 s at 16 kHz, repeating the contrast schedule with bin 60 mapping to element 0. Use one pulse per bin with shared centers, phases, gain and background across all signal families. Stream 1 chooses centers at sample 800 plus an integer in [−400,400] within each bin, carrier phases and one gain from [.60,.85]. Form 129-sample Hann pulses at 2700 and 6800 Hz. Convolve each with the S4 bandpass, normalize the low atom, remove it from the high atom and normalize the latter. Their full 385-sample supports stay inside the bin. Independent Gaussian receiver errors from streams 2 and 3 have prefilter standard deviations .003+.0002(i mod 8) and 1.1 times this value. Bandpass these and remove both atom projections before adding the pulse. With contrast z the two coefficients are gain times √((1±z)/2). Thus each signal bin has the same observed energy across all four signal families for that receiver. No second filtering. Noise alone retains this projected background without a pulse. This favorable source construction is artificial.

## Readout fixed for every recording

Take [1,11) s input and [6,10) s absolute support. For binary and phase also test receiver B and a crop of A starting 7/16 s earlier with unchanged absolute support. The frozen [W v1.1](clock-v1.1.md) adapter and [S4 extractor](s4_engine.py) give 40 bins. H is WhAM block 10. D is the pooled codec input. P is an acoustic control, the low minus high power divided by their sum from each 1600-sample bin's unwindowed real FFT. Use [2000,4750) and [4750,7500] Hz. No supplied transition times, period, frequency labels for the neural readouts or training examples. The common bin grid favors all readouts.

For each arm and window, subtract the 40-bin mean feature vector. Project onto the first principal component without whitening, choosing the loading sign to make its largest absolute coordinate positive. Abstain if the largest squared singular value is ≤1e−12 or exceeds the next by ≤1e−10 of itself. Otherwise form bits by the sign of the projection (zero positive). Count changes across the 39 internal edges, never the wrap. A declaration requires both

- mean fourth power of the scores divided by squared mean second power ≤1.50, favoring two opposite levels
- 3 to 12 changes inclusive, requiring recurrence and some persistence.

This is a new, restricted detector. It is intentionally sensitive to balanced polarities. Do not choose another projection, cutoff or layer. Save decisions and the signs of the inner products of loadings for the 12 fixed disjoint draw pairs (0,1), …, (22,23) before replaying reference labels.

## Evaluation and refusal

- On binary, score per-window label accuracy under the better polarity, and one-to-one transition F1 within one bin. A successful recovery requires a declaration, accuracy ≥.90 and F1 ≥.80. Require at least 20/24 recoveries in **each** view.
- Transfer between two draws requires successful recovery of both and a loading dot product >1e−12 after orienting each by its better truth polarity. This checks whether the label correspondence chosen by loading agreement alone was correct. Require ≥10/12 disjoint pairs in **each** binary view. Use positive orientation on ties.
- Require ≤3/24 declarations on each phase view, original shuffle and original noise. In each view require ≥20/24 joint binary recoveries with rejection of the paired phase surrogate. These criteria together with the two above define recovery of persistent regimes against the specified controls.
- A stricter interpretation of **exact discrete levels** additionally requires ≤3/24 declarations on saturated. Its failure excludes that interpretation even if the rest pass. Report each criterion per arm. No rescue of H by D or P. If P fails a criterion, the difficulty of that criterion for this assay remains unresolved.

The independent unit is the draw, or the disjoint pair for transfer. No counting windows, bins or related views as independent replicates. This is a falsification exercise with fixed thresholds, not an error-rate certification or a field result.

## Checks and limits

One pass, 216 test inputs plus four engineering inputs, ≤1 GPU hour, ≤15 CPU minutes for analysis and ≤512 MiB of derived files. Verify latent magnitude and circular autocorrelation, timing, support, matched nuisance fingerprints, relative observed energy discrepancy <1e−10, unique inputs, finite arrays, crop registration, repeatability and code digests. Check the scoring with an independent implementation. Save no audio. On an invalid pair, numerical failure or budget overrun stop as incomplete. No additional draws, adaptive repair or scoring changes. All prior stops remain in effect. Natural recordings and the coordinator's independent materials stay closed.
