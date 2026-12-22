# Can the published pace examples be reconstructed without later detections?

22 December 2026 UTC · @abarsegov with Codex · post hoc implementation
check for [#1064 at f0aa2f1f](https://github.com/DenisSergeevitch/whales2human/pull/1064).
All three cases selected by the original report as counterexamples.
No independent dates, no new performance or power estimate. The test
asks whether a stated history survives truncation of the information
used to assign the tracks.

## Spent inputs and timing assumptions

S09 WhaleSonic, Rychen et al., ETH Zurich 2026, CC BY 4.0. Use only the
two 600 s, seven-channel 200 kHz bottom hydrophone files below. Use
the [manifest](https://github.com/dreamdes7/whales2human/blob/f0aa2f1f7acce9dcc9a5d30f2393a496b5987e8e/experiments/bmh-3d-pace.sha256)
for the FLAC and both receiver metadata hashes. All channels, detected
tracks and shifted controls of one date form one group. Unknown
overlap in animals across dates. Nothing reserved here.

| File UTC | t0 (s) | Candidate A → B | Distance (m) | A change | B outcome |
| --- | ---: | --- | ---: | ---: | ---: |
| 2023-11-29 21:00 | 300 | A#11 → B#0 | 12235 | −.500 | +.500 |
| 2023-11-29 21:00 | 350 | B#0 → A#11 | 12235 | −.500 | +.500 |
| 2023-12-08 21:00 | 370 | A#8 → B#18 | 1685 | +.500 | +.008 |

Use the parent's midpoint clock correction, static positions per
track, 1471 m/s path, reference hydrophone times corrected to
emission, modelled A arrival at B, and nearest eligible neighbour.
The parent processes consecutive 10 s blocks, carries forward the
filter state and enforces a backwards-only 30 ms refractory period
after peak detection. Restrict raw detected times at block boundaries.
Centered smoothing and peak selection occur inside each block.
Verify by re-decoding to the first cutoff per file. No direct
observations at B. Clock residual uncertainty, localization errors,
track motion, echoes, clipping, masking and filter delays are not
bounded here. Distinct track estimates cannot verify distinct
animals. Analyze timing on candidate tracks only.

## Frozen checks

1. Require hashes, original full-file replay of the reported three
   directed anchors, distances within 1 m and shifts to .001. Check
   the two ten-second feature bins directly and reproduce the closest
   selection. If the full-file anchor differs report and leave it
   unscored. Report per-file window counts. No 35-date refit.
2. Primary perturbation: remove every detection at or after t0+40 s
   on all seven channels, rerun the complete localization and
   duplicate rejection with unchanged clock corrections. This leaves
   28 s after the outcome and eight after the future-cue control.
   Check the latest reference-channel detections used in the full
   past and outcome bins against each cutoff. Repeat at t0+20 and t0,
   the latter testing actual availability at the array. A signal can
   reach the array later than B. Do not attribute a prefix failure
   at t0 exclusively to track fitting.
3. Link each original track to the prefix independently of numeric
   track ID. Require same reference channel and ≥6 identical reference
   detections in [t0−25,t0+15) clipped to the available prefix, covering
   more than half of each track's detections in that interval. Require
   a unique such match per track. Report absent or ambiguous links.
   Recompute eligibility and nearest-A selection without the original
   function's requirement for B's future continuation. Recompute A
   change, B prior change, log current gap, relative gap IQR, distance,
   and B outcome where available. Changes >1e−6 for predictors
   or >1 m distance are flagged. A new track ID by itself is no change.
4. Reconstructibility at +40 requires both tracks, same closest
   selection and unchanged historical features in every replayable
   example. Distinguish missing links from changed values. Show
   decoy-shift windows as a control. At fixed full-file locations
   separately remove later reference marks without re-localization
   to distinguish propagation from track construction. Shift the
   modelled A arrival ±.1 s as a sensitivity check. These are not
   physical error bounds. The two-second separation of feature and
   outcome bins is conditional on the model. Abstain on order of
   actual receipt or action. No verdict on the population or on
   the sign of the reported score from this targeted check.
