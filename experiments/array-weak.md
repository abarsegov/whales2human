# Lowering the peak threshold did not resolve the apparent gaps

22 December 2026 · @abarsegov with OpenAI Codex · [plan 0d2c6e71](array-weak-plan.md) · [full counts by file](array-weak-output.txt)

**The procedure recovered just 5 of 218 inserted weak clicks.** Its lack of matches on the original recordings cannot distinguish pauses from missed detections.

I went back to the 14 test minutes from the [corrected S06V forecast](array-beat.md). With the original channel-3 detector I matched all 13,499 strong peak indices, the delays and correlations on all 218 last marks, and the earlier forecast. I lowered peak power from 20 to 5 times the local background median and kept the full delay search on other channels. No tracks were refitted.

Of 14,519 additional peaks, 1,456 fell in the expected (0.8–1.2 periods) or earlier (0.3–0.7 periods) windows. Of these, 243 passed both tracking channels' quality and absolute delay limits. **One** matched the last mark on both delays (within 0.6 ms) near the expected beat, versus **zero** earlier. It was in file 8 with insufficient channel-1 evidence, among the 87 cases without a later return on time. There were no matches in either window in the other 217 histories, including all 131 on-time returns. The difference is zero when omitting file 8 and one after each other omission. All five support requirements failed.

For each history I added one attenuated 4 ms copy of the last detected pulse to the filtered signals on 3, 4 and 5, retaining its inter-channel delays, at half a period after the last mark. Channel-3 power of the copy alone was set to 10 times local median. The background estimate stayed frozen. No pre-existing weak match fell within 1 ms of those insertions. Five weak matches survived, 137 weak peaks failed the match, 63 had no selected peak within 1 ms, and 13 crossed the strong threshold without matching. The script restored the samples after each insertion and checked each file’s waveform hash after all its trials. This 2.3% recovery missed the planned 20% minimum. Copied background, added interference, local power, cross-channel quality and peak competition all matter. This specific control does not estimate sensitivity to all natural clicks.

## Reproduce

Follow the [S06V forecast replay](array-beat.md#reproduce) for source pins, original audio and cache. Use [array_weak.py](array_weak.py) alongside the forecast scripts and array-revision-output.txt.

```
python -I array_weak.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data
```
