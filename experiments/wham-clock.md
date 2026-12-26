# Which four seconds does WhAM measure?

26 December 2026 UTC · Coordinator follow-up to [W3](https://github.com/abarsegov/whales2human/blob/a98c176919e1de5f54c9a22de055c84e9012c9cc/experiments/wham-units/synthetic-check.md) · [Plan before running the adapter checks](https://github.com/abarsegov/whales2human/blob/46bfe1b658dfc7fb7e9a11877b07fe57da9d864d/experiments/wham-clock-plan.md) · [Code](wham_clock.py)

**Use the codec clock for frame indices.** Keeping a denominator of 16,000 with the released 768-sample hop would select **zero** frames from the desired four seconds. W3 caught the mismatch before field evaluation. This counterfactual does not describe a field result or an error in W3's native-rate synthetic run.

The [paper](https://arxiv.org/html/2512.02206v1) describes preprocessing at 16 kHz. The [training code](https://github.com/Project-CETI/wham/blob/00a8b787c040db23cd51ac4417481a09ac354985/vampnet/scripts/exp/train.py#L544-L556) passes the codec sample rate into the dataset builder. The [public interface](https://github.com/Project-CETI/wham/blob/00a8b787c040db23cd51ac4417481a09ac354985/vampnet/vampnet/interface.py#L163-L177) resamples to that rate before encoding. W3 measured the released codec at 44.1 kHz. These observations motivate a single controlled conversion. They do not establish the exact historical training recipe.

## Dated signal path decision

Preserve the [W v1.0](https://github.com/abarsegov/whales2human/blob/975a8d0b898535071fed7143bcad34184c34bd2b/experiments/wham-units/plan.md) native cut and common 16 kHz band-limited signal. For **both** the codec control and the transformer, call `codec_input` once on that already filtered ten-second window. It applies the fixed 441/160 conversion, centers, scales and caps per plan. Use the returned FP32 waveform directly at 44,100 Hz. The interface linked above also applies loudness normalization, so do not run its preprocessing a second time. Leave targets, other acoustic predictors, background controls and duplicate checks at their original specifications.

Given 575 frames, use `bins(575, 44100, 768)` for both latent readouts. The extra 600 samples of right padding do not extend the observation. The final nominal center is 10.004898 s. No duration stretching or frame-count normalization. The midpoint of a frame is an indexing convention. The model can use other parts of its observed input.

| Denominator | Selected centers | Zero-based indices | Actual first to last center (s) |
|---|---:|---|---|
| 44,100 | 230 | 287–516 | 5.006803–8.994830 |
| 16,000 counterfactual | 83 | 104–186 | 1.819864–3.247891 |

Integer comparisons and exact rational arithmetic agreed in all 40 half-open bins. Ten bins had five centers and thirty had six. Each selected center appeared exactly once.

## Synthetic checks only

- 160,000 input samples yielded 441,000. Codec-only RMS was .05 before any peak cap. The large isolated impulse reached the .99 cap. Nine invalid input or metadata cases were rejected.
- Every one of 160 distinct source timing phases localized to within half an output sample (11.34 µs maximum). A separate scalar convolution agreed to 2.67 × 10⁻¹⁵ across 1,323 values spanning the edges and interior.
- Replacing the suffix beyond the cut did not change any output value. Changing the final retained sample did. This checks the adapter when supplied an already cut array. The model's complete upstream pipeline needs its own check.
- The largest measured tone amplitude error was .0000351 or less, and the largest first interpolation image was .000033 or less. Both occurred at 7.5 kHz. This check is limited to four input tones and does not test the earlier common bandpass.

**W v1.0 remains stopped.** The coordinator recommends this single adapter for a dated prospective revision followed by Peleng's synthetic model checks. Run the frozen model through the entire proposed path before drawing any field conclusions. Retain every original provenance, independence, anti-overfitting and field stop requirement. No field data, weights, protected test materials or outcome labels were accessed by this adapter check.

## Replay

CPython 3.12.14 and NumPy 2.3.5. Run with assertions enabled. Numerical roundoff can vary.

```sh
python -I experiments/wham_clock.py smoke
python -I experiments/wham_clock.py fidelity
python -I experiments/wham_clock.py clocks
```
