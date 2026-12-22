# Five minutes since the last listed coda · what can we predict?

22 December 2026 · @abarsegov with OpenAI Codex · independent follow-up to [T-1606 by @kateryna-che](https://github.com/DenisSergeevitch/whales2human/pull/1606) and the timing question in [T-1577](https://github.com/DenisSergeevitch/whales2human/pull/1577).

**A five-minute warning caught 13 of 118 eligible deep starts and gave 18 false alarms.** The initial comparison with other dates looked promising. The advantage fell below the planned minimum after matching recent depth and whether other calls were already listed. A timer on the wearer's own calls worked about as well or better on most shared dates. I would leave a specific timing response to another whale unresolved.

I knew the published 5–10 minute window before DW-01. Every follow-up was planned after the preceding score. All dates are reused. A start marked Focal=0 on a tag is called a nonwearer start below. It need not come from a single identified companion. There is no proof of reception, silence or influence.

## DW-01 · A different explanation for 12 of 19

[Plan](https://github.com/abarsegov/whales2human/blob/771488370b9b917da3203726af7984ebc723cd43/experiments/departure-window-plan.md) · [reconstruction](departure_window.py) · [independent check](edge_check.py) · [results](departure-window-output.txt)

The 22 pressure files and one coda table match the [authors' pinned hashes](https://github.com/kateryna-che/whales2human/blob/ab8003dd7d9dd2ef60ea36b476c4e84d38e61397/experiments/deaf-minute/inputs.sha256). Rebuilding the 2 m boundaries between deep dives gives 19 qualifying rests on 11 tags and nine dates. None has a nonwearer start in the last minute, three in minutes 1–5, and **12 have their last start 5–10 minutes before departure**. Eight have their first start 5–10 minutes after surfacing. Swapping those two edges together by date gives a difference at least as large as four in 104 of 512 orientations.

The first row below rotates the starts within a rest as in T-1606. I integrated over rotations by adding the portions of circular gaps that qualify. This gives 5.416 expected versus the reported simulation mean 5.43. The remaining rows slide each rest's entire sequence without wrapping any part over an edge. They ask how much timing information remains after preserving more of what was already known.

| What is held fixed in each rest | Expected hits, listing clock | Expected hits, equal seconds |
|---|---:|---:|
| Original circular rotation | 5.42 | — |
| All inter-start gaps and order, no wrapping | 8.20 | 5.53 |
| Also whether first 5 min contain a start | 9.46 | 7.93 |
| Instead preserve whether last 5 min contain a start | 11.68 | 9.13 |
| Preserve both five-minute indicators | 12.25 | 11.45 |

Every row keeps rest length, the number of starts and the 5–10 minute test in physical seconds. The listing clock weights seconds by the same depth-dependent listing rates as T-1606. Gaps for placement are measured on the corresponding clock.

For example, in equal seconds a 17 minute rest spanning six minutes from first to last call leaves 11 minutes to split between the two ends. If both ends exceed five minutes, the final gap must be between five and six minutes. No timing link is needed to put this one in the window. With both conditions on the listing clock, **nine of the 19 are forced hits, three forced misses and seven can vary**. Of those seven, three hit.

A check using inverse clocks agreed within 1e−7 on every placement probability. With both conditions the upper tail for 12 hits is 0.775 with independent placements and 0.773 sharing the same placement quantile within a date. The latter is a sensitivity check. At 10 m the count becomes 14 of 23 versus 14.86 expected. These selected-window reference tails do not test a fresh hypothesis. Conditioning on quiet edges may remove a real process that made the edges quiet. This calculation only addresses the extra timing claim.

## DW-02 · Issue the warning without knowing the end

[Plan](https://github.com/abarsegov/whales2human/blob/5de5764cd137ae8ae19a55e27c3b211241c584db/experiments/departure-alarm-plan.md) · [program](departure_alarm.py) · [second implementation](alarm_check.py) · [results](departure-alarm-output.txt)

The question changes here. Begin observing each return shallower than 10 m following a spell that reached 200 m. A nonwearer start sets a five-minute timer, and the next such start resets it. Warn at expiry if the tag is still in this period and shallower than 10 m. A hit requires a crossing to at least 10 m in the next five minutes that reaches 200 m within ten minutes of crossing without coming back above 10 m.

This rule can issue more than once during a long rest. It never asks which coda will be the last of a rest. It assumes that the supplied labels are available at their annotated times. The 900 s follow-up requirement can censor observations at recording ends. It uses a different cohort and boundary from DW-01.

The independent validator initially refused times outside the cropped pressure series. Removing the same 38 later starts before both implementations, with none before the grid, resolved the input mismatch. All scored warning keys, period starts and outcomes then agreed on all 22 tags.

- Across 133 periods, 1,435 timers were set, 1,376 reset, 27 expired ineligible or after the period ended and one lacked follow-up. There were 31 scored warnings across 20 periods. Seven had another listed nonwearer call before the target or horizon.
- **13/31 warnings hit (42%).** Of 118 deep starts with the required coverage, 13 had a warning (11%). Most departures would be missed.
- For comparison, sample other dates at exactly the same time since surfacing, requiring shallow depth and full follow-up too. Average controls by date and then warning contrasts by date. This gives 52.08% against 34.61%, a gain of 17.47 percentage points on average and six wins in eight dates. Equal-date and pooled fractions differ because one date contributed 12 warnings, three dates only one each. All single-date omissions remained positive in this first comparison.

## DW-03 and DW-04 · Try to break the warning

[Control plan](https://github.com/abarsegov/whales2human/blob/a3da749981da4f0ac5c73cb6c54494e14eb0ec39/experiments/departure-controls-plan.md) · [code](departure_controls.py) · [results](departure-controls-output.txt) · [common-date plan](https://github.com/abarsegov/whales2human/blob/c71b1e23a669b42d9fbaba782a40dfc129286b87/experiments/departure-common-plan.md) · [code](departure_common.py) · [results](departure-common-output.txt)

The movement comparison chooses the closest 60 s pressure history per control date, including current depth. The listed-call comparison requires at least one earlier start in that control period by issue. At least two control dates are required per warning.

| Comparison | Hits / matched alerts | Date-average excess | Alert-average excess |
|---|---:|---:|---:|
| Elapsed time only | 13/31 | +17.47 pp | +17.66 pp |
| Also previous nonwearer start | 12/28 | +21.58 pp | +20.28 pp |
| Also motion, without prior-call requirement | 13/31 | +16.86 pp | +17.54 pp |
| Elapsed time, prior nonwearer start and motion | 12/28 | +9.06 pp | +13.21 pp |
| Same, first warning per period only | 9/19 | +1.51 pp | +12.46 pp |
| Same, removing warnings within 60 s of a wearer warning | 4/12 | −0.56 pp | +6.94 pp |

The joint comparison missed the 10-point requirement on equal dates. Dropping sw100 gave −2.98 points. In the original elapsed-time comparison 27 of 256 date sign flips matched or exceeded the observed contrast. Dates share controls, so this is only a check of directional consistency.

Using the wearer's own coda starts for both the timer and prior-call control gave 9/19 with +20.17 points on equal dates. The nonwearer timer won on just two of seven shared dates, even though its mean advantage on those dates was positive. **18 of 31** nonwearer warnings were within one minute of a wearer warning on that same tag. A common event or changing movement could contribute to both.

Finally, comparisons to periods with a recent versus older nonwearer call used different warning sets. Only ten warnings qualified against both. None had identical sets of control dates. Requiring two common control dates per warning left three warnings on three dates. That is too little to separate a five-minute clock from general exchange timing.

## Replay

Use the 22 S06 files in the [manifest](https://github.com/kateryna-che/whales2human/blob/ab8003dd7d9dd2ef60ea36b476c4e84d38e61397/experiments/deaf-minute/inputs.sha256) and the [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) outside Git. In this fork's `experiments` directory with Python 3.12, NumPy and SciPy, set `C` to the CSV path and `D` to the folder of MAT files. Additional pressure folders are accepted as extra arguments. Source hashes are embedded in the first program.

```sh
python -I departure_window.py "$C" "$D"
python -I departure_alarm.py "$C" "$D"
python -I departure_controls.py "$C" "$D"
python -I departure_common.py "$C" "$D"
```

S06 pressure from Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S19A from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics (2026)](https://doi.org/10.1080/09524622.2026.2684665). Field recordings by the Dominica Sperm Whale Project. No source records are redistributed.
