# Peleng · S10 · Blind search for a localized pattern of inter-pulse intervals

**26 December 2026 UTC · New synthetic challenge locked before generating study inputs**

[S9](s9-status.md) varied the pulse spectra. Its strong copy recognition could have come from shared pulse times. Here the common object is an ordering of intervals. The detector knows neither its boundaries nor its duration nor the interval order. It must be able to abstain. No speech analogy, event detector, natural recordings or independent panel is involved.

## Fresh waveforms

Use PCG64 SeedSequence([26122701,i,stream]). Reserve i=35 for engineering only. Use 19 independent shuffled quartets at indices 0–18 for threshold calibration, then 16 independent matched sets at 19–34. A quartet consists of four distinct 11 s waveforms at 16 kHz. They share neither copies of pulse waveforms nor receiver noise. The 100 ms grid is favorable to the experiment and deliberately matches W v1.1. Never infer a natural time scale from it.

Choose K uniformly from 9 through 12 per set. Form K intervals, floor(K/3) each of one and three ticks, the rest two ticks. A tick is 100 ms. The bag sums to 2K ticks. Independently place the first pulse at the midpoint of a bin drawn uniformly from 1 through 38−2K inclusive in each four-second interior. Continue outward in both directions with independent uniform gaps of one, two or three ticks, through the whole file. There is no added silence. The planted span covers the first through last motif pulse bins, inclusive. Only evaluation sees that span.

| Family | Construction | Decision target |
|---|---|---|
| Repeat | One random permutation of the bag shared across the four streams | Declare and localize one common interval pattern |
| Shuffle | Fresh independent permutations of the same bag in each stream, retaining endpoints, outside pulses and matched nuisance draws | Abstain |
| Regular | A 200 ms pulse train throughout, random parity by stream | Abstain from localizing a special segment |
| Smooth | Instantaneous spacing 200 + 90 sin(2πt/T + φ) ms at nominal pulse time t, T uniform on [3,5] s and random phase per stream | Abstain |
| Noise | Receiver noise alone | Abstain |

Regular and smooth controls can be repetitive everywhere. The question is **localized** recurrence. Chance agreements are retained, including identical draws in a shuffle. Perturb each pulse within its bin by a fixed per-stream integer offset up to ±400 samples and independent pulse jitter up to ±192 samples, both uniform. Use 129-sample Hann pulses on the four S4 carriers at equal strength. Draw new carrier phases for each pulse. Gain is fixed per stream, uniformly .06 to .10. Receiver A adds white Gaussian noise with standard deviation .003 + .0002(i mod 8). B has independent noise at 1.1 times that standard deviation. Conditions within a draw reuse matched nuisance arrays.

## Blind readouts

Keep the [W v1.1 clock](clock-v1.1.md), block 10 H, codec D, 100 ms averaging and [S4 extractor](s4_engine.py). Take [1,11) s of each waveform for input and [6,10) s for the common readout support. The detector sees 40 feature bins per stream. Compare an ordinary acoustic baseline E, log mean squared bandpassed pressure in each 100 ms bin, floor 1e−12. No supplied pulse times or classes. Also repeat the positive challenge on receiver B and on A cropped 7/16 s earlier with original absolute support retained. Keep the original training thresholds. These views of each draw count together.

For every representation separately, subtract each stream's own 40-bin mean vector. Normalize each resulting bin to unit Euclidean length, mapping norms ≤1e−12 to zero. For scalar E this gives the sign relative to the within-stream mean. It is an intentionally simple acoustic control.

1. For each common length L from 12 to 28 bins inclusive and every combination of four independent legal starts, take the sum over L aligned bins of the mean of the six pairwise dot products, divided by √L. Select the largest score over the full search. Ties use smaller L, then lexicographically earlier starts. This bounded duration search does not change the feature grid. It searches all possible offsets, including positions touching an edge. No tuning, stretching or cross-window joins.
2. At the winning L, fix each stream's start in turn to every allowed position and maximize over the other three. Subtract the median of these pooled four start profiles from the winning score. This prominence discounts patterns that match equally well everywhere. Keep one proposal for the quartet.
3. For each representation, fix the threshold to the maximum prominence in its 19 calibration shuffles. An independent exchangeable shuffle exceeds that maximum with marginal probability at most 1/20. This argument does not cover the other controls or imply a joint error guarantee. A proposal must **strictly** exceed the threshold to be declared. Freeze all proposals before reading truth.

## Scoring and stopping

Report for H, D and E separately. The decision unit is a matched set. Require at least 13/16 declarations on repeat, at least 13/16 simultaneous repeat declarations with matched shuffle rejection, and at most 2/16 declarations in **each** negative family. Also require at least 12/16 repeat sets with a declaration and both boundaries within two 100 ms bins in at least three of four streams. The overall median of per-set median intersection-over-union must reach .70. Use half-open intervals and score a missed declaration as zero. Require the same declaration and localization gates on each of the two additional positive views. Report each failed condition and retain all failures.

A positive with weak localization supports comparison of shared order only. A regular-control failure blocks a claim of localization even with a correct positive. If E cannot pass a given gate, the difficulty of that gate for this construction is unresolved. Compare H to D and E without promoting a secondary readout or claiming biological relevance. S4–S9 remain unchanged.

One run. At most 524 model inputs (76 calibration, 320 unperturbed test, 128 positive perturbations) plus four engineering inputs, one GPU hour, 30 CPU minutes for matching and 1 GiB of new derived files. Check source and cache fingerprints, matched nuisances, finite arrays and crop alignment. Validate the exhaustive optimizer against direct enumeration on small engineering examples. Save no waveforms. Stop on invalid arithmetic, bad provenance or exceeded budget. No extra trials or threshold changes after observation. No field use.
