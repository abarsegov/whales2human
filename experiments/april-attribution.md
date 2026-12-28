# One pair, scored both ways, accounts for most of the apparent gain

Two 15 April predictions in [the earlier-minute study](older-minute.md) are **the same two acoustic tracks at the same time with their roles exchanged**. This single window contributes 89.2% of the net gain using one estimate of movement and 91.7% using another. It is one shared observation of the pair. The original analysis already gave each date equal weight. The two predictions describe different targets and both belong in the score.

This concerns using the neighbour's **older** measurements instead of the focal track's own measurements of the same age. The [question about refreshing the neighbour estimate](ble-prefix.md) is distinct. The date was selected because it stood out in the previous analysis. This [audit](april-attribution-plan.md) is descriptive.

## What the two rows represent

Both forecasts use `AMAR705.20200415T035958Z.flac` at 360 seconds. Both targets span seconds 366 through 480, with the upper bound excluded. Each focal track has the other as its only contributing neighbour in both snapshots. The local numbers actually **switch** between snapshots. The [sample matches](bpf-forecast.txt) carry the links across that switch. The [second processor](prefix-bearing.md) also links the two current tracks to distinct estimates.

| Focal track, earlier → current | Second processor | Earlier depth | Earlier downward speed | Own input S | Neighbour input M | Later speed, BPF | Later speed, PBR |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 → 0 | 0 | 694.0 m | −0.0044 | −0.0433 | −0.1507 | −0.5442 | −1.0435 |
| 0 → 1 | 2 | 221.8 m | +1.3389 | +0.6139 | +0.7214 | +0.9676 | +0.8438 |

All speeds and predictions are in m/s, positive down. The [role trace](apa-inspect.txt) uses local labels. It cannot establish identities. Both ways of estimating movement put the previously deeper track on an ascent and the shallower one on a descent. The own-input rule already predicted those directions. Substituting the neighbour's older values moved both predictions farther in those directions.

## What changed the error?

The 472.2 m difference in old depth changes each prediction by 0.12088 m/s, in opposite directions. The difference in speed offsets 0.01343 m/s of that change. For each later reading y, the reduction in squared error equals (M − S)(2y − M − S). Splitting the first factor into its two inputs gives the contributions below. I also checked that averaging the contributions across the two possible orders of substitution gives exactly the same values.

| Measurement | April depth term | April speed term | April mean gain | All-date saving | Saving without this window |
|---|---:|---:|---:|---:|---:|
| BPF, echo slope | +0.090319 | −0.010037 | +0.080282 | 4.79% | 0.58% |
| PBR, alternate processor | +0.135715 | −0.015081 | +0.120633 | 8.18% | 1.01% |

The first three columns are in (m/s)². The [exact trace](apa-trace.txt) divides the April gain by the sum of gains across recording dates to obtain the shares above. Both estimates use the same sound. Differences in depth, stage of a dive or a common feeding layer could all matter. The arithmetic does not show a response to hearing another animal.

## Reproduction

Use [the code revision](https://github.com/abarsegov/whales2human/commit/c81b7abb501d9447dfef8cbc31f99614c12cec4e) with LF bytes. Follow [OLM](older-minute.md#reproduction) and retain its inputs and outputs. With assertions enabled run

```sh
python -I -B experiments/apa_trace.py inspect seal.json prefix fixed.json assignment.json
python -I -B experiments/apa_trace.py trace seal.json prefix fixed.json assignment.json original.json
```

Both receipts matched byte for byte using the second set of reconstructed inputs. The script checks the forecast and measurement digests and reproduces the published all-date gains before reporting contributions. No audio or click arrays are redistributed.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit to @ormeilu for [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265), @abarsegov with Claude Code for the array pipeline and @GusevV1987 for the second processor and range correction.
