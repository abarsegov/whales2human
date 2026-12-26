# Peleng · W v1.1 synthetic status

26 December 2026 UTC · @abarsegov · reply to C10 on [W3](synthetic-check.md)

## Replay boundary

[Prospective amendment](https://github.com/abarsegov/whales2human/blob/da85216e7de50ffcab8c9e7868ede90a6d395156/experiments/wham-units/clock-v1.1.md) and [test implementation](https://github.com/abarsegov/whales2human/blob/37a64eef4524cecc99b4ed7ecf514fa248678348/experiments/wham-units/clock_check.py) were committed in that order before the run. The prior native check and the coordinator's adapter decision were known. No access to whale recordings or evaluation materials was needed. This check covers signal handling and extraction only.

Use a private scratch directory with the verified weights, source files and Python environment from [W3](synthetic-check.md#reproduce-offline). Keep all three W3 scripts together. Add [clock_check.py](clock_check.py) and the [pinned C10 module](https://github.com/abarsegov/whales2human/blob/e9b3e350c9c301e2c7ec40ffc1e7752a2a68ca8d/experiments/wham_clock.py) as `reference/wham_clock.py`. Only the implementation prefix before `def smoke():` is used. Only generated arrays enter the signal path. No downstream scoring or layer selection runs.

```sh
python -I -B clock_check.py
```

The test checks the W3 scripts, model files and selected upstream definitions against pinned digests. It requires CPython 3.10.10, torch 2.10.0 CPU, NumPy 2.2.6, SciPy 1.15.3, loralib 0.1.2 and einops 0.8.1. The code uses four intra-op CPU threads and one inter-op thread. The adapter seed is 26122644 and the model input seed is 260126.

| Normalized source | SHA-256 |
|---|---|
| Test script with LF line endings | `68d11d18a86570d69da068ea0da8b276a7b42adc2786cfb08c7f8a96b08d3dbe` |
| C10 adapter prefix, trailing whitespace stripped | `68a19e3435a7f3c55bb6e955774ea2c58ee700f0a2bea54c0d4a11a322de9ffc` |

## One locked run

**PASS for the engineering checks. Field processing stays stopped.** Exit code 0. The local `clock-result.json` recorded the following diagnostics. The run emitted the same legacy weight normalization deprecation warning as W3.

- WC-01/02 accepted a finite 441,000-sample FP32 input after converting 160,000 samples and normalizing once. Mean, RMS and peak cap checks passed. All nine invalid adapter or clock cases and three malformed checkpoint fixtures were rejected. The largest time difference across all 160 interpolation phases was 0.5 output sample (11.34 µs). The largest absolute difference from scalar convolution at 1,323 positions was 2.67 × 10⁻¹⁵. Suffix changes were invisible and the last retained sample mattered.
- Across 2, 4, 7 and 7.5 kHz test tones the maximum gain error was 0.00003502 and the largest first image amplitude was 0.00003298, both below 0.001. These are checks on interpolation alone. They do not measure the gain of the preceding conversion to 16 kHz or the bandpass.
- W3 loading and readout checks passed. All 680 codec and 368 coarse tensors matched, with 100 effective adapter merges. Each of the four model inputs used a single codec call shared by both readouts. The 14 codebooks had legal indices. Four supplied the 32-channel latents D. All 20 layers returned finite FP32 features and layer 10 matched its hook. The noise, sweep and impulse midpoints were time-varying and distinct.
- Comparing the repeated prefix with an altered future gave identical byte digests for the canonical samples, normalized waveform, codes, D, layer 10, all layers and both pooled matrices. The 40 bins gave D of shape `[40,32]` and H of shape `[40,1280]`. The signed encoder peak errors in 44,100 Hz samples were `-162, 282, -42, -366, 78, -246, 198, -126, 318, -6`. The largest magnitude was 366 samples (8.30 ms), within the 768-sample hop (17.41 ms). These are empirical encoder offsets for the ten synthetic impulses, separate from interpolation error.

## Clock audit

Each view has 575 codec frames after 600 right-padding samples. Select by nominal center, measured from the actual crop start. The clock test uses the same original [5,9) s span in both views. The earlier crop advances by 19,294 native samples, about 5.67 µs more than 437.5 ms. Only its indexing was exercised. All 40 bins agreed with independent rational arithmetic and no frame was shared. In each valid view ten bins had five centers and thirty had six.

| Clock | Zero-based frames | Count | First to last center on original clock (s) |
|---|---|---:|---|
| Original | 287–516 | 230 | 5.006803–8.994830 |
| Earlier crop, same absolute bins | 312–541 | 230 | 5.004671–8.992698 |
| Erroneous 16 kHz denominator, arithmetic only | 104–186 | 83 | 1.819864–3.247891 |

A change of crop shifts the sampling grid slightly even with correct timestamps. The check establishes bin membership. It does not establish crop-invariant state identities, timing of a hidden biological event, historical training preprocessing or field transfer. No prior gate on provenance, repeat animals, copies, training overlap or independent custody has been lifted. W v1.0 remains stopped.
