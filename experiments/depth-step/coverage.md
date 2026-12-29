# Can the second instrument independently check next-minute depth?

**Only a limited subset could even be covered in time.** At most 171 of 1,898 scored forecasts had the full next minute inside the partner file in the published matches from [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512). All 171 start on AMAR705 and could be checked on AMAR384, across 43 file pairs, eight dates and three blocks. This is an upper bound before checking the source track. We did not attach a second depth to any forecast.

FL33 · 29 December 2026 · @abarsegov with Codex. [Plan](https://github.com/abarsegov/whales2human/blob/fdda8dfdf087ffb06494ec132005899da3c58535/experiments/depth-step/coverage-plan.md) after the [forecast comparison](README.md), before counting overlaps. A feasibility check on the same records as [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784), [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) and [#4835](https://github.com/DenisSergeevitch/whales2human/pull/4835). No model refit or change of decision.

| Forecast subset | Cases | Input file has a match | Full target minute possible | Full two-minute history plus target possible |
| --- | ---: | ---: | ---: | ---: |
| Scored with current depth | 1,898 | 812 | 171 | 0 |
| Of those, with the same companions earlier | 308 | 117 | 48 | 0 |
| Current depth present but next depth missing | 525 | 258 | 48 | 0 |

The two 48s count different targets on these instruments. Neither concerns the Dominica coda request. All three subsets have at most the date blocks starting 28 October, 4 November and 11 November 2019. This cannot support the original ten-block timing check even if every potential trajectory were recovered.

## Why the file pair is insufficient

The 98 pairs start 380–382 seconds apart. [The alignment program](../two-landers/table.py#L74-L110) sets g to the file start of 384 minus that of 705. With a shift s in (49,53) seconds a time t in 384 translates to t+g−s in 705. For a time on 705 use t−g+s. In either direction check whether the translated issue time can lie between the required prior history length and the other file length minus 60 s, inclusive. Assume continuous availability inside a file. The counts for some and every s agreed. We also checked each interval by testing interior integers and half seconds. Half seconds cover every open piece because the breakpoints are integral. This translation is a working assumption from the match screen. No claim of synchronized acquisition to that precision.

The [matched table writer](../two-landers/table.py#L91-L110) assigns a running number to a matched pair of tracks and emits summaries of detected clicks in 30 s bins. The [forecast input writer](../whale-minutes/tables.py#L103-L125) numbers the retained tracks separately inside each recording. These numbers alone supply no correspondence. The paired table cannot show by itself that the second recorder measured the focal animal over the forecast minute. Any future check would need to verify track-level links, clock alignment, echo separation, continuous coverage and the use of only pre-cutoff information to form the predictions. The upper bounds apply only to these file pairs and complete windows.

## Replay

Run `python -I -B experiments/depth-step/coverage.py` from this branch in a full Git checkout with Python 3.12. Compare with [coverage.txt](coverage.txt), including results by direction. The [script](coverage.py) verifies all 14 [FL30 files](inputs.txt), the paired table's Git blob, 824 summaries on 235 matched tracks, 98 file pairs, 12 dates and the exact scored roster digest. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Derived products by @abarsegov and @lemonleks. See [the original plan](plan.md) for day labels and reuse. No recordings redistributed.
