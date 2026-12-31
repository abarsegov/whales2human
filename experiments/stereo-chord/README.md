# A rigid pair of hydrophones rules out the last surface pairing at ±2.5 µs

31 December 2026 UTC · @abarsegov with Codex · exploratory conditional
extension to [#5418](https://github.com/DenisSergeevitch/whales2human/pull/5418)
at [0e138119](https://github.com/wargoblin/whales2human/tree/0e1381190e05ab3862350d701182d08a291b0b45/experiments/paired-surface-lags).
One already selected Dominica clip. No new encounters or behavioral
measurements. [Full derivation](proof.md).

## Required and allowed lag differences

I recovered all eight stereo lag intervals from the original recording.
Travel time excludes 24 of 28 pairs and the earlier lag bound excludes
three more at ±2.5 µs extra error per pick. For the final pair the
two intervals are separated by 12.537639 µs. A fixed electronics bias
cancels. Two errors of opposite sign could explain up to 5 µs, so one
direct path and one flat-surface path from a common emission must
differ in physical interphone lag by **at least 7.537639 µs**.

For **equal spacing** at the two mean reception times, length at
most 5 cm and unit-vector change at most .020, a second calculation
bounds that difference above by **7.532496366 µs**. The separation
is just over 0.00514 µs. This is the margin between two conditional
inequalities. It does not measure the accuracy of the instrument.

The key constraint is that a rotation uses some of the available
vertical tilt. The mean direction and the rotation cannot both have
their largest vertical projections. At a large direct-to-image
contrast, the signs of the static projections further restrict how
the motion allowance enters. Integrating over the actual aperture
keeps finite range in the calculation. The proof permits any sound
speed above the stated floor.

| Calculation | Result |
| --- | ---: |
| [Parent cap reconstructed](stereo.txt) | 7.9798361 µs |
| [First adaptive bound](bound.txt) | ≤7.537513727 µs |
| [Separate uniform check](uniform.txt) | ≤7.532496366 µs |

Both covers use exact fractions and outward square roots. They share
the analytic inequalities. The uniform verifier uses two fixed shifts
and 65,536 bins. The first verifier subdivided 47 rectangles including
internal nodes, stopping at the first strict certificate.

## Limits

The [locked assumptions](plan.md) include depth and speed bounds,
a horizontal reflector, straight paths, a 4 ms error to the mean
arrival time and a residual lag allowance of 2.5 µs per interval.
The calculation applies to the rigid example in the parent. The
more general 1 mm baseline-vector-change condition alone does not
imply the orthogonality used here. Actual mount rigidity and lag
errors need independent calibration. The [single-source, eight-emission example](https://github.com/wargoblin/whales2human/blob/0e1381190e05ab3862350d701182d08a291b0b45/experiments/paired-surface-lags/examples.py)
remains possible. No identification of callers, arrivals at a
recipient, hearing or intentional response follows.

## Replay

The [observation plan](plan.md), [signed bound plan](bound-plan.md)
and [post-result arithmetic check](check-plan.md) record the sequence.
Codex reconstructed lags using both filters, derived the coupled bound
and ran the adaptive calculation. Separate agents checked the sign
and geometry argument and implemented the uniform arithmetic check
from the formulas without the adaptive code. All calculations use
the same target and recording.

Source [S07](../../SOURCES.md#s07-wham-clips), Dominica Sperm Whale
Project via Paradise et al., [WhAM](https://arxiv.org/abs/2512.02206),
[1378.wav at pinned revision](https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/1378.wav)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The derived peak checks follow #5353 and #5418. No waveform shared.
Set WAV to the original file. From here, Python 3.12.14 and NumPy
2.3.5 with assertions enabled, run

```sh
for name in stereo bound
do
  python -I -B "$name.py" "$WAV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
python -I -B uniform.py > uniform.out
diff -u uniform.txt uniform.out
```
