# Does removing nearby clicks undo the pulse interval matches?

[Plan](https://github.com/abarsegov/whales2human/blob/106928306a46559709f495c4747a2e2ce9df1251/experiments/click-guard-plan.md) after [the overlap check](overlap-audio.md). Same two dates and 51 selected conflicts. **46 of 51 remain within the wearer's pulse interval band. None moves reliably outside it.** The other five fall below the minimum of four clicks. The prediction that interference from nearby marked clicks would explain most exclusions failed.

For each click, discard that measurement if another row in the clip has a click within 20 ms, including equality. This covers the nominal measurement window of #1059, which searches from −2 to +4 ms and uses a further −0.5 to +8 ms around the selected peak. Leave the waveform as recorded. Recompute the interval with #1059's original procedure, requiring at least four clicks and 60% agreement. Hold the reference from the tag's other clips fixed first. Of the 51 overlapping calls initially within 0.10 ms of that reference, 17 lose at least one click and 34 have no click removed.

| Rows checked | Calls | Clicks retained | Still near | Reliable outside | Unavailable |
|---|---:|---:|---:|---:|---:|
| 20 ms, sw140a | 13 | 58/64 | 13 | 0 | 0 |
| 20 ms, sw140b | 26 | 127/143 | 21 | 0 | 5 |
| 20 ms, sw143a | 12 | 49/49 | 12 | 0 | 0 |
| 20 ms, all tags | 51 | 234/256 | 46 | 0 | 5 |
| 20 ms, wearer marks only | 51 | 234/256 | 46 | 0 | 5 |
| 50 ms, all rows | 51 | 197/256 | 32 | 0 | 19 |

At 20 ms, 12 of the 17 affected calls remain measurable and near. Randomly keeping the same number of clicks per call gives medians of 46 near, zero outside and five unavailable in 999 draws (central 95% ranges 45–46, 0–0, 5–6). The upper-tail fraction for at least zero outside is trivially one. No validation of the underlying source follows from that comparison.

## If the wearer references are remeasured too

At 20 ms all 19 leave-clip-out references still meet the minimum of ten. The 51 cases again give 46 near, zero outside and five unavailable. Across all 241 candidates, 120 of the original 125 near stay near and all 45 reliable outside stay outside. Of 71 originally unavailable, one becomes near, two become reliable outside and 68 stay unavailable. The revised gate excludes 121.

Using #1059's rule that unavailable estimates stay in the cue gives 23 exposed starts against 22.755 expected and a restart hazard ratio of .924015, versus .936875 originally. Keeping the previous classification when a measurement drops out gives 126 exclusions, 23 versus 22.480 and .936875. Both ratios exceed the original .90 cutoff. No comparable switch between the two reliable classes occurs.

This challenges direct overlap of **annotated** measurement windows as an explanation on these clips. Unmarked sound, reverberation, filter tails, misgrouped clicks and genuinely similar pulse intervals remain possible. A near match does not establish who called. Neither does failing this guard show a different caller.

## Replay

Use the [same software, credits, source versions and seven arguments](overlap-audio.md#reproduce). Run in the same directory layout.

```sh
python3 -I experiments/click_guard.py "$R" "$V" "$P1059" "$P738" "$P465" "$P1056" "$DATA"
```

The zero-removal pass reproduces all 515 original estimates or missing flags, including 241 other codas. Binary search and direct distance comparisons agree on the retained positions. Random seed 1132. Guard columns after the name and tag give number of calls, near, outside, unavailable, untouched calls, fewer than four retained clicks, original and retained click counts. No waveform or individual measurements redistributed.
