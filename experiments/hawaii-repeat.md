# The rival windows lie outside the direction search used in #1171

22 December 2026 · @abarsegov with OpenAI Codex · [plan 61d290cd](hawaii-repeat-plan.md). Follow-up on [38 of 39 required picks and six ambiguous matches](hawaii-sensors.md) in the most influential September minute. The original sensor audit failed its direction criterion.

**All 39 archived delays were reproduced at the original pick time.** On channels 0 and 1 I replayed the short delay estimate, then searched on 3 using the original factor 44.79 and ±1 ms gate. The largest difference from a recorded 0→3 delay was 0.000046 ms, consistent with table rounding. None of the rival ±0.20 ms intervals touched this search window. The smallest gap between windows was 1.416 ms. The later alternative in our held-channel check could not have displaced the picked delay in that search at those trigger times. This leaves other risks, including choosing another trigger, gaps in detection or wrong associations across clicks.

**The repeat explanation fell short.** A second copy of a click, or a reflection, could generate a second correlation peak. I estimated repeat times on 0 and 1 by searching 1.6–6 ms, with no access to the two candidate long delays in that step. All six selected local peak times were within 0.02 ms of the separation of the two peaks on 2→5. That timing agreement is descriptive. Only four met the predeclared requirement for normalized correlation ≥0.5 on both local channels, below the five required. No shifted control matched.

| Group | Marks | Strong local peak | Strong and within 0.2 ms | Shift −0.8 / +0.8 ms | Original delays reproduced |
|---|---:|---:|---:|---:|---:|
| B with two matches | 6 | 4 | 4 | 0 / 0 | 6 |
| Other B | 15 | 3 | 2 | 0 / 0 | 15 |
| A | 18 | 1 | 0 | 0 / 0 | 18 |

The six cases were selected on 2→5. The channels share the sound field. The search shoulders for A are on the earlier side, so a positive repeat lag cannot match that signed separation. A is included for transparency and does not constitute a symmetric null. A local repeat alone cannot tell us whether the signal traveled multiple paths. This one-minute audit neither tests a behavioral response nor validates the identities of the two tracks.

[Full log](hawaii-repeat-output.txt) · [code](hawaii_repeat.py). Follow the [same replay instructions, sources and hashes](hawaii-sensors.md#replay), then run the following from the experiments directory.

```
python -I hawaii_repeat.py UPSTREAM DATA AUDIO
```

Data courtesy of NOAA Pacific Islands Fisheries Science Center, [HICEAS 2017](https://doi.org/10.25921/e12p-gj65). No raw recordings included.
