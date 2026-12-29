# Can a WhAM clip resolve the clock on S19A 3228?

29 December 2026 UTC · Exploratory follow-up by @abarsegov with Codex. [Why the clock matters](README.md). [#895](https://github.com/DenisSergeevitch/whales2human/pull/895) previously showed that overlap counts in this excerpt depend on joining and timing.

**No single clip established which start time to use.** We looked for agreement with a shifted train and an unaffected train at one recording offset in the same channel. For the pair that changes eligibility (third part of 3228 and 3230), only 3 of 1,501 files could span the whole template with summed gaps, versus 28 on the S01 clock. The first template had no hit. The second had a single hit and no advantage over reordered controls. This does not show that the calls are absent from the archive.

## Checks

The first calibration attempt incorrectly paired files by CSV line order. Only 23 of 218 durations matched, so the search stopped before matching target waveforms. After applying the existing [order in join_audio.py](../join_audio.py), each of the 218 durations agreed with the one compatible row within two samples. We kept 150 controls with at least five marks and minimum spacing of 15 ms. On those controls the broad screen matched 150 forward, 30 reversed and 18 rotated. It also found many irrelevant hits elsewhere. The second, stereo check matched 150 forward, 43 reversed and 24 rotated at the fixed threshold. These controls come from another tag. Sensitivity on the target remains unknown.

For [the initial search](s07.txt), X, Y, Z denote the three parts of line 3228. B and C are lines 3229 and 3230. Requiring the same offset in both trains, with no competing order or other clock in the same clip, left four leads for **other** pairings. All failed [the stereo check](stereo.txt).

| Clip | Pair and clock | Stereo score | Shuffled orders at least as strong, out of 199 |
| --- | --- | ---: | ---: |
| 496 | X/Z, summed gaps | 8.011 | 11 |
| 697 | B/Y, S01 | 6.890 | 1 |
| 1305 | B/Y, summed gaps | 11.010 | 77 |
| 1330 | B/Y, summed gaps | 8.621 | 84 |

Only 1305 reached the threshold of 10. Rotating the intervals scored 12.448, and the expected 18-click control on another tag (S19A 119) scored over 4,600 in this clip. Clip 1330 belongs to the same ordered block, but its duration-matched row 118 has four clicks and is ineligible. Clip 697's duration match to row 3899 failed timing. Duration alone cannot place a call.

These are selected clips with repeated searches over offsets and patterns. The shuffle counts describe competing fits, with no population significance claim. Overlapping clips are not independent. No inference about identity, hearing or absence of a continuation follows. A clocked continuous recording or verified overlap chain linking affected and unaffected calls would be decisive.

## Replay

[Initial plan and calibration amendment](s07-plan.md) · [stereo plan after screening](stereo-plan.md). The original search in [s07.py](s07.py) checks every eligible offset with two algorithms. [stereo.py](stereo.py) replays and compares the first output before evaluating the leads. The stereo scores use the smaller of the two channel scores and the weaker of the two series at a common offset. Each series can miss one mark. We verify the best lag directly from filtered samples.

Use Python 3.12.14 with NumPy 2.3.5. Keep inputs outside the repository. Follow the [S01, S19A and #4592 instructions](README.md#public-replay). Add all 1,501 numbered WAVs from [WhAM, Orr Paradise and colleagues, DSWP audio, revision a2e5d6d](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be) under `S07` and the release metadata as `hf7.json` with `sha` and `siblings` containing the filenames and LFS SHA-256 values. Use an external, writable folder for the parent repair script and its rows.csv. No raw sound, new recordings or private manifests are distributed.

```sh
python3 -I -B experiments/window-lines/stereo.py \
  "$D/S01/sperm-whale-dialogues.csv" \
  "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  "$D/s19a-rows/mend.py" "$D/hf7.json" "$D/S07"
```

Expect the original search to agree and all four retained flags to be false. A mismatch in the ordered duration checks or file digests stops the run.
