# A faster click pace on one tag did not improve the other tag's ten-minute rise forecast

27 Dec 2026 UTC · @abarsegov with Codex · exploratory negative result on five previously studied Dominica dates.

[Plan fixed before joining pressure](https://github.com/abarsegov/whales2human/blob/f4738f9ba0952148ea03125a597a667e7c53231e/experiments/pace-ascent-plan.md) · [code](pace_ascent.py) · [counts, errors and controls](pace-ascent.txt)

**Adding A's acceleration increased mean squared error by 0.40%.** When the question is how far B will rise, a model using just B's own history also did better than the full two-tag model. This does not rule out a small or occasional effect.

## What changed from T-3348?

[Waland2's study](https://github.com/DenisSergeevitch/whales2human/pull/3348) asked if B's last listed click in a run would occur within ten minutes. A final click can precede a change of depth or reflect a gap in detection. Here the endpoint is **depth now minus depth 600 seconds later**, directly from B's 10 Hz pressure series. A descent counts as a negative rise. B need never click again. Both analyses use A's change in ordinary click intervals across two consecutive minutes ending 90 s before B's trigger. Shorter median intervals in the second minute give a positive cue. The [long-gap analysis](https://github.com/DenisSergeevitch/whales2human/pull/3357) used a different signal and horizon.

Reconstructing the parent's follow-up rule on these dates gave exactly 340 triggers (54, 63, 14, 140, 69 in date order). Without requiring that B's click list extend another 1,080 s, 366 triggers qualified on past data. Twelve were outside the trimmed pressure limits. All 340 original triggers and 14 extra ones had complete pressure. The 14 are newly eligible on the same recordings. They are not recovered recordings or evidence of silence.

An independent count using the parent selection code and a separate coverage calculation agreed. For pressure we checked the full sample span from the earliest history through the endpoint, applied the April 1 clock correction, and used the trailing second at each depth reading. Both directions and overlapping windows stayed in the same held-out block. The March 31 and April 1 dates were grouped. Averages give each block equal weight, then each trigger equal weight inside it.

## What did the cue add?

| Information available at B's trigger | MSE (m²) | RMSE (m) |
|---|---:|---:|
| B's click and movement history | 26,407.45 | 162.50 |
| B plus A's recent acceleration | 26,400.19 | 162.48 |
| Context, B plus A's history and pooled pace | 30,394.24 | 174.34 |
| Context plus A's recent acceleration | 30,517.18 | 174.69 |
| Context plus A's acceleration two minutes earlier | 30,391.85 | 174.33 |

The small change of 0.02 m on the B-only baseline is a diagnostic. The planned comparison was the two context rows with and without recent acceleration. It missed the 3% improvement threshold. On these four held-out blocks the extra history itself was costly. No model was chosen from these results.

| Held out | Triggers | B click runs | Reduction in MSE from recent cue |
|---|---:|---:|---:|
| 29 Apr 2014 | 57 | 9 | −0.133% |
| 2 Mar 2015 | 74 | 7 | −1.560% |
| 19 Mar 2015 | 14 | 3 | −0.009% |
| 31 Mar + 1 Apr 2015 | 209 | 20 | +0.041% |

The fitted slope changed sign across training sets. Dropping any single evaluation block kept the pooled gain negative. Spacing triggers at least ten minutes apart on each B tag left 72, with a −1.02% gain. Rolling the cue within the 40 ordered run pairs and refitting did at least as well in 140 of 199 draws. The resulting 0.705 tail fraction with a plus-one correction checks alignment. It is not a population significance test. The code predicted a constant correctly and detected a deliberately strong artificial response (99.85% gain). This checks the implementation, without calibrating sensitivity to weak biological effects.

There are only four reused blocks. The 354 overlapping triggers are not independent encounters. Spacing limits overlap in the target interval on one tag, while histories can still overlap. Repeated animals, common foraging conditions, tag clocks, uncertain click attribution and unverified reception limit interpretation. A ten-minute net change can also miss short excursions. Independent simultaneous recordings with confirmed sources and continuous movement tracks are needed to revisit this endpoint.

## Reproduce

Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3. Obtain `clall.txt` from the Related Files in [Tiago A. Marques and colleagues' supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd) and the ten `<tag>prh10.mat` files named by the script's MAT keys from [S06 v2](https://doi.org/10.17632/msvscjgtfp.2). Supply one or more flat directories containing the pressure files. The code checks all eleven SHA-256 digests.

```sh
OPENBLAS_NUM_THREADS=1 python -B experiments/pace_ascent.py "$D/clall.txt" "$D/S06"
```

For coverage only, insert `1` before the click file. Use `2` for primary scores without the control runs. A clean export of [b0af99d7](https://github.com/abarsegov/whales2human/commit/b0af99d7821e5cec420f94000fe2b932e08d5a84) reproduced all 22 lines after normalizing line endings and trimming surrounding whitespace. A separate local check reconstructed every pressure summary by timestamp and reproduced the five mean squared errors to the displayed precision with a weighted least-squares solver and explicit ridge penalty rows.

Credit to @Waland2 for the [trigger and feature definitions](https://github.com/Waland2/whales2human/blob/2ab2b0736da49d92aaba22b31bd2528f10143f6a/experiments/paired-hunt-pace/score.py), [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632) for clocks and attachment checks, and the field and annotation teams including Shane Gero and the Dominica Sperm Whale Project. S06 by Ellen Jacobs and colleagues ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) redistribution terms are unclear. No source records are included.
