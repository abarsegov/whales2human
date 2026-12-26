# Does the previous outside click sound different before a wearer click?

26 December 2026 · @abarsegov with OpenAI Codex · [Frozen plan](past-spectrum-plan.md) · [Code](past_spectrum.py) · [All checks and scores](past-spectrum.txt)

**Adding the click spectrum made the forecast worse on both dates.** The strongest limitation is sensitivity. The same pipeline recognized a deliberately planted dependence in only 8 of 200 trials. A weak or different acoustic signal could have escaped this test.

## Exactly the same targets

Return to the two previously examined May 2018 dates in [PT](pulse-transfer.md). At the start of a complete 32 ms bin, predict a wearer click mark if there was a wearer mark in the previous 12 bins and an outside mark in the previous four. Include eligible silence. No target selection by sound quality. Of 17 core files, 13 contribute 1,051 bins. May 20 has 86 occupied bins in 910. May 23 has only 6 in 141. Fit on one date and test on the other, then reverse. Give the two dates equal weight.

"Outside" is the worksheet role, not a verified second source or proof of hearing. Retrospective human annotations and their roles may have used context outside the forecast prefix. This is a conditional prediction from labeled histories. It is not a real-time caller identification system or an independent test of the WhAM model.

## What did sound add?

The existing shared-activity and own-history model B supplies an offset. Every fit uses the same ridge penalty and training-day scaling. T includes the two timing forecasts, ages, previous gaps and recent counts, plus availability. N adds signal and background levels and the nearer background spectrum. R adds a fixed impulse's spectrum on the estimated background. P instead adds a second background spectrum. X adds the observed central spectrum to N.

| History and additional inputs | Log loss May 20 | Log loss May 23 | Equal-date log saving of X | Brier saving of X |
|---|---:|---:|---:|---:|
| T · timing | 0.378695 | 0.204893 | −0.005189 | −0.000963 |
| N · levels and nearby noise | 0.379407 | 0.205995 | −0.004282 | −0.000854 |
| R · fixed impulse and noise | 0.378632 | 0.206937 | −0.004198 | −0.000906 |
| P · earlier background | 0.379966 | 0.205141 | −0.004430 | −0.000697 |
| X · actual spectral shape | 0.381476 | 0.212490 | | |

Log losses are in bits per bin, lower is better. Positive savings would favor X. The planned minimum across the four comparisons was +0.005. The measured minimum was **−0.005189**. Omitting each of the 13 contributing files from training and scoring gave minima from −0.014481 to −0.003227. Omitting any of the four unused files leaves the fits unchanged. These are shared observations, not 13 independent tests.

The most recent outside mark must be at least 8 ms old with 26 ms of earlier recording available. We used the 6 ms from 2 ms before to 4 ms after that mark. Even the newest sample precedes the cutoff by at least 4 ms. For the other 64 rows all acoustic features are unavailable. Restricting both fits and evaluation to 987 usable rows (88 occupied) gives −0.006358. Requiring no other annotated mark in the local window leaves 925 rows (86 occupied) and gives −0.007346. Neither check excludes unannotated clicks or echoes.

The observed feature uses relative power in six bands from 2 to 26 kHz. The fixed-impulse comparison spreads the nonnegative excess in-band power uniformly over the bands, adding it to **the same measured earlier noise spectrum**. It is a reconstruction at the level of band powers. It does not recover the true noise under the received pulse. If the measured pulse band power is lower than the preceding background, the reconstruction keeps the background alone.

## Can the comparison see a known effect?

Keeping features and opportunities fixed, draw labels independently at B probabilities. The practical rule passed 0/200 times. Adding twice the high-minus-low power contrast divided by total power to B log odds gave 8/200 passes. The latter also reduced average event counts from 107 to 30.645. This is a conditional check on this contrast and event rate, not a general estimate of power on whales. The required 80% sensitivity was missed. These labels do not generate a new self-consistent click history. No change to the model or the threshold followed the comparison.

## Data and verification

* [S04](../SOURCES.md#s04-may-recordings) by [Gubnitsky, Mevorach, Gero, Gruber and Diamant](https://doi.org/10.1038/s41598-025-97009-z), Dominica Sperm Whale Project and Project CETI field and annotation teams. Use original worksheets and FLACs. [The reader](pt_read.py) checks all 30 worksheet digests and the 19 relevant audio files before selecting the core. Alternate views and the two disputed files remain out. Keep all inputs and the intermediate array local.
* [Copy checks](pw_duplicates.md) found no full-file PCM duplicates. A 5 s energy screen flagged 28/72 between-date and 24/64 same-date pairs. No best match passed the two-region waveform check. A shifted scaled positive passed and independent noise failed. This screen cannot rule out shorter copies, lower-ranked candidates, common sensor effects or repeated animals.
* All 39 checks with truncated audio and annotation prefixes gave identical features and timing probabilities. [An independent calculation](pw_check.py) enumerated the target bins as set intersections, checked direct Fourier sums on all 987 usable rows and re-solved ten fits with BFGS. Maximum feature error was 6.12e−13 and maximum difference over 5,255 probabilities was 3.74e−10.

## Replay

Use CPython 3.12.14, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1 with libsndfile 1.2.2. From the repository root point S04 at the local input folder as in [PT](pulse-transfer.md#replay). Put the intermediate array in a new scratch directory outside Git.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
python -I experiments/pw_duplicates.py "$S04"
python -I experiments/pw_copy.py "$S04"
python -I experiments/past_spectrum.py build "$S04" "$D/field.npy"
python -I experiments/past_spectrum.py control "$D/field.npy"
python -I experiments/past_spectrum.py score "$D/field.npy"
python -I experiments/past_spectrum.py stress "$D/field.npy"
python -I experiments/pw_check.py "$S04" "$D/field.npy"
```

Only a small number of events in the transfer date could challenge any generalization. Useful new evidence would be more synchronized encounters with independently assigned sources, adequate events on each held date and continuous audio on both sides of the observation.
