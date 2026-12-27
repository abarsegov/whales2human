# Peleng · S50 · Does proximity matter when pulse count and energy are preserved?

**27 December 2026 UTC · Synthetic only · Protocol before study generation**

[S49](https://github.com/abarsegov/whales2human/blob/1eeb6e5db05db4bdc5ef75fde6c7b30f1161d0ef/experiments/wham-units/s49-status.md) found a reproducible difference between displacing an isolated fifth pulse and displacing it with four earlier neighbors. The neighbors were deleted, which also changed pulse count and energy. S50 retains the waveform identities, count and energy of the earlier group and moves it in time. Test whether the displacement effect differs between local and distant arrangements, and whether those changes depend on the particular distant placement. A timing effect alone cannot identify a discrete category.

## Intervention

Use 24 independent PCG64 scene draws under namespace 26122750. Draw 24 is only for engineering. Use S49 native 16 kHz generation, five series per recording and the same receiver noise, crop geometry and pulse distributions. Draw all parameters for six pulses as before but always omit pulse six. Its reference time is sample 49920 + 24000 k + jitter for k = 0,…,4, with uniform integer jitter from −640 through 640. In ms relative to each reference the earlier group is at

`−600, −480 ± f, −360, −240`.

Hold its internal order and jitter fixed for each series. The fifth waveform is at −120 ± n ms. Independently draw both offsets from 320 through 640 samples with independent signs per series. Flip the sign on n across all five series, preserving the original waveform at each edit. This moves each fifth pulse by 40–80 ms. Compare that same displacement in four contexts.

| Index | State | Earlier group | Pulse count per recording |
| ---: | --- | --- | ---: |
| 0 | Local | Original positions, as in S49 Prefix | 25 |
| 1 | Early | Move all four by −300 ms to −900 through −540 ms | 25 |
| 2 | Late | Move all four by +1140 ms to +540 through +900 ms | 25 |
| 3 | Solo | Omit the four | 5 |

The version index is twice the state index plus the edit bit. The first three states retain every clean waveform. Only Solo deletes the group. Early and Late positions can be close across adjacent series in different versions. They share the same waveforms but can overlap in support across versions. Their difference is an explicit placement control. They are paired interventions, never independent scenes.

For Matched, remove from each noise trace its projection onto the joint span of the signed movement and the three group trains, using one simultaneous projection. Require full rank. Check that adding back the known clean energies of the omitted pulses in Solo gives measured crop energies with relative range below 1e−10 across all eight versions. Raw reuses unmodified noise. Within receiver use the same background for all versions. The two receivers have independent noise and crop origins 7,000 native samples apart.

## Frozen readout and timing

Reuse S49 projections, [linear predictor L12](s45-model.json), 459 frame pairs and 435 central samples. C is the frozen WhAM mark, H the first WhAM component and A the first power spectrum component. Apply one population mean and scale per draw, noise policy, receiver and axis across eight versions and 459 frames. L is the 25-frame prediction of C from A. R = C − L on this common scale. O repeats the calculation with ordinary separate recording normalization. No event times enter WhAM or L12.

Full uses all 435 samples. Tail uses the 15 frames starting at the nearest midpoint-clock frame to each reference, ties earlier, concatenating 75 samples. Verify sample equality between the two edit positions on all Tail spectral windows. Also require equality between each remote state and Solo on the entire support used by the Tail acoustic predictor, frames −12 through +26 at each reference including the 512-sample spectral windows. This does not imply identical global model input. Full still uses paired edit signs. Neither measurement is a blind group detector.

## Effect tests and controls

For each axis and state let D be the edited trace minus its original. LocalGap, EarlyGap and LateGap are half of the corresponding D minus half of D_Solo. LEarly and LLate are half of D_Local minus half of the indicated remote D. Remote is (D_Early − D_Late)/2.

- As in S49, require RMS ≥.10 on both receivers and an aligned cosine advantage ≥.30 over rotating E by +217 on Full or +30 on Tail. If either RMS is below 1e−10, set both cosines to zero. Require hits for both R and O under both noise policies in the same draw for each of the ten effects. Persistence requires all four states at once.
- **Primary proximity test.** Require LEarly and LLate on the same ≥20 draws plus Remote on at most three draws. These are tests of the signed effect of moving pulse five, not of whether pulse five is present. A pass indicates sensitivity to the arrangement at fixed count and energy. It does not identify the duration or direction of a memory process.
- **Remote versus omission.** Require EarlyGap and LateGap jointly on ≥20 draws plus Remote on at most three draws. A pass indicates a common detectable difference from deleting the group. It does not separate global level, density and other contextual effects. Failure does not establish equivalence.
- Verify that A displacements vanish on Tail and that A and L contrasts other than the four displacements vanish in both regions, with RMS below 1e−10. Require A Full hits jointly on all states and both noise policies in ≥20 draws. Failure precludes interpretation. For ordinary normalization require median Pearson of L12 from B's A to E's C ≥.50, absolute median rotated Pearson ≤.10 and matched advantage ≥.40 in ≥20 draws separately per state and noise condition. Use rotation +217 on 435 frames and average the two edit versions within draw. Failure precludes interpreting R and O. Report C independently of L12.

## Direct forecasts and stopping

Keep the S49 forecast rule unchanged. Test six ordered source to target pairs. Use Solo to Local, Early and Late, plus Early to Local, Late to Local and Early to Late. Predict the target D on each receiver using the source D on the opposite receiver. No scale or lag fit. For target x and prediction y, require gain `1 − sum((x−y)^2) / max(sum(x^2),1e−12)` strictly positive and cosine advantage ≥.30 against the same positive rotation of y. Cosine is zero if either norm is below 1e−10. Require both prediction directions and reproducibility hits on source and target. Report separately for C, R and O. For each pair also report their joint decision across axes.

As in S49, report descriptive q using individual receiver errors (target D minus source D on that same receiver). Let shared be the mean product of target D across receivers. For shared ≥.01 compute q = 1 − mean(error_B × error_E) / shared. Otherwise store zero and exclude from q summaries. This ratio has no decision threshold. Row flags record gain and alignment before hit checks.

All positive decisions require ≥20 of 24 independent draws, both regions and both noise versions in the same draw. Apply the Remote ceiling to the shared Both count. Preserve every component result. No choice of layer, lag, scale or threshold after observing data. A miss on a required condition stops its corresponding claim. Freeze code before encoding and seal tracks before scoring. Four engineering encodes and 768 distinct study inputs, one GPU hour, 30 CPU minutes for analysis and verification, 128 MiB for new artifacts including the extracted copy. Stop on budget or integrity failure. Independently verify input identities, native waveforms, clock support, energy, spectra, numerical measures, forecasts and decisions. No field data, external assessment material or claims about natural units. W2, W v1.0 and prior stops remain in force. Field inference requires separate closed evaluation through the coordinator.
