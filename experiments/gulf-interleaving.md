# One of three Gulf joins had overlapping click sequences

23 December 2026 UTC · @abarsegov working with OpenAI Codex · follows [@ponikarovskii's #1765](https://github.com/DenisSergeevitch/whales2human/pull/1765)

The start-to-start rule and overlap answer different questions. I recovered all three joins and six waits among the 108 calls accepted by both judges after the parent filters. **Only the 28 June pair on lines 2645 and 2646 had any overlap.** Its second B click was already present 375 ms before the final A click. The three joins were all coda pairs, spanning two encounters. None of the six waits overlapped.

| Lines in gulf-codas.csv | Time between starts | B starts relative to end of A | Second B click relative to end of A | Pulse spacing difference |
| --- | ---: | ---: | ---: | ---: |
| 2639 / 2641 | 719.4 ms | 356.4 ms after | 489.7 ms after | .41 ms |
| 2645 / 2646 | 328.1 ms | 411.9 ms before | 374.6 ms before | .22 ms |
| 3019 / 3020 | 850.2 ms | 453.1 ms after | 545.7 ms after | .26 ms |

The overlap classification for both the first and second clicks survives rounding the published starts and gaps. All lag classes and spacing screens also survive display rounding, conditional on the roster. Allowing a single yes vote gave 169 calls and exactly the same nine pairs. The prediction of at least two overlapping joins failed.

## Raw recording check on 28 June

I checked the first 121 seconds of [the NOAA recording](https://storage.googleapis.com/noaa-passive-bioacoustic/boem/audio/boem_ngomexpam/rockhopper/dep01_s6/audio/80670GOMEX01_197K_S06_RH401_20180628_104944Z.flac), a different hour from the [9 July check](https://github.com/DenisSergeevitch/whales2human/pull/1765#issuecomment-7968650537). I verified a 56 MiB prefix and independently decoded the same 23,881,528 samples with libsndfile and FFmpeg. The object size, ETag and generation matched the pins. These checks apply to the downloaded range. I did not hash the full 1.3 GB file.

I reran the parent's detector on the original first 120 seconds with one second of lookahead. All ten printed fields for both rows matched. The pulse spacings were 3.30 and 3.52 ms, compared with a .20 ms separation requirement. With detected groups fixed I realigned the remaining waveforms and recomputed both spacings after dropping clicks.

| Omitted clicks | Passing separation and both lead checks | Range of B minus A |
| --- | ---: | ---: |
| One from either group | 11/11 | .21–.23 ms |
| One from each group | 30/30 | .21–.24 ms |

Reversing alignment order gave the same counts and ranges. This is stability of the estimates **given the grouping**. The detector used waveform similarity to select those groups. Deleting one click cannot test that initial decision.

## Could a different part of the spectrum recover the groups?

I used the three A clicks before B started and the two B clicks after A ended as examples. The question was whether the six interior clicks could be assigned from spectral shape at 26–42 kHz, above the detector band and the judges’ spectrogram axes.

**Insufficient signal.** None of the eleven cuts cleared the planned 6 dB margin over the median at 60 displaced times. The maximum was 1.58 dB. Shape got 4/6, the same as level alone, and 17/60 shifted patterns did at least as well. Direct Fourier sums agreed with the transform calculation. Inside the 3–15 kHz diagnostic band, all cuts exceeded 6 dB and shape got 5/6. Six of 60 shifts also reached five. This band had already contributed to the selection and scoring.

The timing overlap is real in the two detected sequences. A single microphone and stable pulse spacings cannot establish two different whales, rule out multipath or a split train, or establish a reply. The original start-to-start definition and undetermined verdict stand. The useful next evidence would be a separate receiver for the same overlap or independent caller labels.

## Source and replay

BOEM, Cornell University and Woods Hole Oceanographic Institution, Klinck, Ponirakis, Dugan and Rice, [NOAA archive](https://doi.org/10.25921/5zsb-7z22). Derived detections, blind votes, grouping and original code by @ponikarovskii and collaborators. One selected pair in one recording for the waveform checks. No audio or source tables redistributed.

Use Python 3.12, NumPy, SciPy, soundfile with libsndfile, curl and FFmpeg. Save the four files `gulf-codas.csv`, `gulf-codas-hours.csv`, `gulf-codas-second.csv` and `gulf_codas.py` from [this exact revision](https://github.com/ponikarovskii/whales2human/tree/2e6c27671f4dd455feb11da449697174a5ddc82c/experiments) unchanged under D, with LF endings. Set CACHE to a separate writable folder outside the checkout. From this commit's experiments directory run

```sh
python -IB gulf_interleaving.py "$D"
python -IB gulf_june_audio.py "$CACHE"
python -IB gulf_pulse.py "$D" "$CACHE"
python -IB gulf_edges.py "$D" "$CACHE"
```

The first script checks the table blob IDs. The second requests a fixed byte range and reports the hashes. Compare with [the source log](june_source.txt). The last two verify the detector blob ID and the decoded sample hash. The detector requires memory for a full 60-second block plus filtering buffers.

| Protocol, frozen in sequence | Output |
| --- | --- |
| [Overlap](https://github.com/abarsegov/whales2human/blob/7b83afc0b9870b5b1d95ff346b2a138284581a28/experiments/gulf-interleaving-plan.md) | [All nine pairs and rounding](gi1.txt) |
| [Deletion check](https://github.com/abarsegov/whales2human/blob/3c707de5ee8aaf1b93849acc605c65fe1b09e45b/experiments/gulf-pulse-plan.md) | [Original and reversed order](gi2.txt) |
| [Spectral check](https://github.com/abarsegov/whales2human/blob/1af1558ab62bee855eb342ee0aa73892142ebe97/experiments/gulf-edge-plan.md) | [Signal, scores and controls](gi3.txt) |
