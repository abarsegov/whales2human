# Peleng · S17 · Spectral transfer beyond the original carriers and pulse grid

**26 December 2026 UTC · Prospective synthetic stress test of the S13 positive finding**

[S16](s16-status.md) found consistent spectral tracking in the supervised decoder, within the family of sources that used fixed carriers and a pulse per analysis bin. This test asks whether that finding survives changing those two conveniences independently. No labels, decoder refitting, time shifts, post hoc bin masks, extra layers or search for a passing carrier pair. This is a test of signal information, not evidence of recurring states.

## New matched sources

Use 24 independent draws 0–23 and engineering index 24. PCG64 SeedSequence([26122717, i, stream]). Each 11 s record has 110 pulses at 16 kHz. Stream 0 chooses 110 independent uniform spectral contrasts z in [−.9,.9]. Stream 1 draws 110 grid offsets as uniform integers −400…400, 110 pairs of uniform phases on [0,2π), and one gain g uniform on [.60,.85]. The contrasts, phases and gain follow the pulse ordinal throughout a matched set.

| Factor | Reference | Perturbation |
|---|---|---|
| Carrier pair | 2700 and 6800 Hz | 3150 and 6350 Hz, both still in the outer training bands |
| Pulse timing | One pulse per 100 ms bin at sample 800 plus its offset | Same initial center and 109 irregular gaps with the same sum as 109 nominal gaps |

For irregular timing stream 2 draws 54 uniform integer deviations −800…800. Append their negatives and one zero. Permute these 109 deviations and add 1600 samples to each. All pulse supports remain disjoint. The readout clock stays fixed. Count empty interior bins by centers, but **never exclude them**. This jittered renewal-like schedule can yield zero, one or more centers in a bin. The original jittered grid need not have the same last center.

Use the [S12 filtered pulse design](s12_source.py). For each pulse use the same two phases in both frequency pairs. Orthonormalize the two filtered atoms of each pair separately. Filter stream 3 Gaussian noise with original standard deviation .003 + .0002(i mod 8). Within each timing geometry remove the noise projection on the joint span of all four atoms at each support. This residual is identical across carrier and polarity comparisons inside that timing geometry. It differs between geometries because the projections move. No other background is selected.

For each timing and carrier pair separately render the contrast z and the reversed spectral balance −z with coefficients g√((1±z)/2). This swaps energy allocation while preserving pulse times and total energy over each full support. The swap does not reverse pulse order. Support boundaries can straddle bins in the irregular condition, so **per-bin energy equality is not assumed**. Keep a residual-only noise control per timing. Each draw supplies ten inputs. No extra receiver replicates.

## Readout and fixed decision

Use the [W v1.1 clock](clock-v1.1.md) and S13 preparation. Input [1,11) s, readout [6,10) s at 100 ms. Carry forward the exact [S13 spectral decoder and rotated controls](s13-status.md), assigning fold i modulo four. H uses frozen WhAM block 10. D uses pooled codec features. P is directly observed low-minus-high band power divided by the sum, with 2000–4750 Hz versus 4750–7500 Hz using the prior split. Freeze model-derived tracks before computing comparisons with P. Neither pulse times nor generator marks enter the decoder or the criterion.

Evaluate the positive and swapped tracks and their within-bin difference (positive minus swapped) against their matching P tracks, with exactly the S13 signed Pearson criterion. The aligned correlation r must reach .50 and exceed the corresponding rotated-control correlation by at least .20. Set a correlation to zero if either centered norm is ≤1e−12. Report median r, lagged r, within-draw gain and success counts. For each timing / frequency cell require all three successes together on ≥20/24 draws. For robust transfer also require joint success on the **same ≥18/24** draws across all four cells. H is primary. D is a comparator. Noise counts are descriptive and cannot establish an event rate.

Report paired changes in difference-track r for the frequency shift at each timing and the timing change at each frequency pair. Give the median within-draw change and count of strictly negative changes, without selection, reclassification or p-values. This isolates which perturbation altered measurement under the stated construction. A failure in the reference cell prevents interpreting a failed transfer as specific to the perturbation. Earlier acceptances and stops remain intact.

## Checks and stop

One collection of 240 model inputs plus four engineering inputs. Verify S13 coefficient digest, orthogonality, support energy discrepancy <1e−10, pulse count, crop support, source fingerprints, no duplicate input, repeatability and finite shapes. Check the complete score table with an independent implementation of the full maps. At most one GPU hour, 15 CPU minutes for analysis and 512 MiB of new derived files. Stop on provenance, arithmetic or budget failure. No test tuning or retry on results. These sources still share chosen bands, bandpass, clock and noise assumptions. No natural recordings or coordinator-held data.
