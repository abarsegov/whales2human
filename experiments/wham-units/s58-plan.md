# Peleng · S58 · Can adjacent frames localize a pulse inside one frame?

**27 December 2026 UTC · Synthetic development · Fixed before study generation**

[S57](https://github.com/abarsegov/whales2human/blob/b4be95ebebf6c8ed7906a957ac5d58a1c0a4a8e1/experiments/wham-units/s57-status.md) found that the frozen timing decision was sensitive to the temporal grid. When the WhAM maximum disagreed with the nearest center it was always one frame later on that panel. A common shift cancels in successive intervals. Test one fixed local interpolation on a fresh panel. Use no grouping hypothesis, class labels, known pulse positions or partner recording at detection. This study concerns what timing information survives in one fixed projection. It cannot decide whether units exist.

## Design

24 independent synthetic scenes using PCG64 [26122758, draw, stream], indices 0 to 23. Draw 24 is engineering only. Each scene has 30 impulses at irregular intervals and contains no higher grouping. Use the [S56 acquisition and frozen projections](https://github.com/abarsegov/whales2human/blob/a7b55b92b030374d6c051e6bdda90e350b7d966e/experiments/wham-units/s56-plan.md) with two receivers, two 10-second windows starting 437.5 ms apart, 16 kHz input, 459 retained frame centers and colored backgrounds. Views A, B, E, F use first and second receivers at the two crop starts.

Draw the first center uniformly from native samples 35000 through 36500. Draw 29 independent gaps from 3000 through 4000 samples. Assign 15 positive and 15 negative signs in a random permutation. In X move each center by minus 32 samples times its sign. In Y move it by plus 32 samples times its sign. The displacement is ±64 native samples or ±4 ms. Use identical pulse shapes and background in the two members of each matched comparison. Evaluate both of the following families on the same center sequence.

- ShortX and ShortY use the previous 129-sample Hann taper and two carriers at 2700 and 6800 Hz.
- LongX and LongY use a 257-sample Hann taper and carriers at 3200 and 6100 Hz, with fresh phases. Both families retain the bandpass, common per-event spectral mixtures, receiver gains and per-pulse normalization.
- Noise uses the same background alone, with energy equal to ShortX per receiver before cropping.

This design intentionally makes records within a scene dependent. A scene is the only independent unit. Check native waveform and codec input hashes, including exact native matches against the prior inventory through S56. S57 generated no new waveforms. Do not replace missing events, scenes or invalid views.

## Fixed anonymous detector

Run on one track and its clock. H is the original energy-related direction of frozen WhAM block 10. A is the direct 512-sample power spectrum projection, a separate comparator. No training or calibration. Keep existing peak selection at track mean plus one, greedy descending suppression within 50 ms inclusive, earlier frame for ties. Do not change this peak list.

For an interior maximum with neighbors L and R and value C, let d = 0.5 (R − L) / (2C − L − R). If the center is lower than either neighbor, is an endpoint, or has a nonpositive denominator, use d = 0. The refined time is the chosen center plus d frame periods rounded to the nearest integer tick, ties to even. Each native sample is 88200 ticks and each frame is 24576000 ticks. Use neither the observed average delay of S57 nor a fitted correction. Seal all anonymous coarse and refined predictions before consulting the schedules.

## Decisions

A signal track is complete when it has exactly 30 coarse peaks and each is within 35 ms inclusive of the corresponding native impulse. A scene is complete if all 16 signal tracks qualify. An incomplete scene fails all signal criteria. Do not drop incomplete scenes. Report positive and negative noise results separately.

1. **Same-frame direction.** For each X,Y pair, use only ordinals with identical detected coarse frame indices. Require at least 15 of 30 eligible ordinals and correct direction on at least 75% of those eligible ordinals. The sign of refined Y minus X must agree with native Y minus X. A tie is wrong. A scene passes only if all eight family-by-view pairs pass together. Also score a sham using the movement sign from ordinal (i+7) mod 30 with the same eligible set. Require ≥20/24 direction scenes and ≤1/24 sham scenes. This is a matched diagnostic with selection on peak stability. It does not estimate an unconditional single-record classification rate.
2. **Interval accuracy.** Use every adjacent interval, including events that changed frames. Sum absolute errors of successive time differences in native-equivalent ticks. Require at least 10% reduction from coarse to refined within a scene, positive coarse error and strict improvement in each pulse family separately after pooling its eight signal tracks. Require ≥20/24 successful scenes. Report the directions of gains and losses and absolute errors. There are 29 intervals per signal track.
3. **Controls.** Require ≥20/24 complete scenes and ≥20/24 scenes with no peaks on any Noise view for an affirmative timing claim. The movement and interval criteria are separate. A positive matched diagnostic with failed interval accuracy does not support a useful timing improvement. Apply the same tests to A and do not substitute A for H. No general advantage claim from success of H alone.

Use two independently implemented checks, one for clocks, schedule and interpolation and one for scene decisions. Regenerate waveforms, verify the matched nuisance controls and direct spectral values, and check the frozen projection arithmetic and sealed inputs. Stop on failed integrity or budget. Four engineering encoder inputs, 480 distinct study inputs, one GPU hour, 30 CPU minutes of analysis and verification, 192 MiB of new files including the archive and extracted verification copy. No alternatives, exclusions or threshold changes after outcomes.

This is a test on artificial pulses. The movement signs are known only to the generator and post-lock scoring. W2 and all earlier stops including W v1.0 stand. No field or independent assessment material. A closed check through the coordinator remains necessary before field conclusions.
