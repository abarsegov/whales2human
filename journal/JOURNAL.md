# Research journal

Persistent state for the autonomous research program run by @abarsegov with Claude Code.
Read this first when resuming. Times are UTC. Raw audio never enters the repository.

A second agent (Codex) works in parallel on `codex/*` branches as a reviewer and re-analyst of
existing pull requests. This program looks for **new findings on recordings the project has not used**.
Do not touch `codex/*`, including `codex/entry-next-gap` (PR #91).

## Current scientific understanding

- Upstream `main` at 9fd51e07 (2026-12-21) plus about 1,050 pull requests rework essentially the same
  Dominica recordings (S01, S19A, S04). Standing pattern there: voices start within 0.5 s of each other
  about twice as often as their rhythms explain, then fewer starts at 1-3 s and more at 3-4 s
  (#902, #1002, #1027, #929). Caller labels come from human annotation, so an assignment made
  independently of timing is the missing ingredient.
- No forecast of a listener has held (stage 4 of the progress bar is 0 of 4).

## Datasets

| Dataset | Reachable from the cloud container | Status |
| --- | --- | --- |
| ADEON bottom landers, NOAA NCEI (`gs://noaa-passive-bioacoustic/adeon`) | yes, about 70 MB/s | **new to the project**. Tetrahedral 4-hydrophone arrays, 16 kHz, 7 sites, Nov 2018 to Dec 2020 |
| S01, S19A (GitHub) | yes | heavily reused |
| S05 workbook (PMC S3) | yes | one encounter |
| OSF, Hugging Face, Zenodo, Figshare, Google Drive, Mendeley | no, blocked by network policy | unblock by allowing the hosts |

**Split fixed before any detection was run (2026-12-21):** the 2018-2019 ADEON deployments are for
development. The 2019-2020 deployments (BLE 705, HAT 378, WIL 532, SAV 679, CHB 706, VAC adeon_vac_amar510,
JAX 495) stay unopened until a plan is frozen.

## Experiments

### E001 ADEON feasibility (2026-12-21, development)

- Direction of every click from time differences on four hydrophones. The array geometry is self-calibrated:
  all plane waves must lie on one ellipsoid in delay space. At BLE 99.6% of loud clicks lie on it, spread 1.3%.
- The vertical is recovered twice, from the horizon (all sources are above a bottom lander) and from
  direct/echo pairs (they share a vertical plane). The two estimates agree within about 3 degrees.
- Several sperm whales clicking at once separate by direction. Surface echoes appear as a second track with
  the same rhythm at a constant lag.
- Isolated codas are rare in the first few hundred files, and delphinid click bursts imitate them at HAT and WIL.

### E002 "The whole group falls silent" (rejected the same hour)

- BLE, 2019-02-08 09:46 UTC: about six click tracks all vanished from 340 s to 416 s of the file.
- **Artefact.** The noise floor in the 2-7.6 kHz band stepped up by 20 dB at 340 s and back at 416 s,
  uncorrelated between hydrophones. The clicks were masked. Any test of silence must gate on the noise floor.

### E003 Whales in three dimensions from one lander (2026-12-21, development, BLE)

- A direct click and its surface echo share an azimuth and differ in elevation and arrival time. The pair gives
  range and depth from a single lander. Echoes are recognised by a lag that drifts slowly and is shared by many clicks.
- One 9-minute file resolves up to ten diving whales. Descents run at 0.6 to 2 m/s, foraging depths at 300 to 850 m.
- 91 dive-click onsets caught in the act, at a depth near 50 to 120 m.
- **Rejected on the way:** "the inter-click interval grows with depth". It was the surface echo's lag. A fixed-lag
  echo filter fails when a whale descends; the lag must be allowed to drift.

### E004 Do foraging whales react to a neighbour's clicks? (2026-12-21, exploratory, BLE development, 12 to 17 dates)

Nulls shift one whale's record against the other's inside the same file.

| Question | Observed | Null |
| --- | ---: | ---: |
| Next interval against the time a neighbour's click reached the whale, 85,241 clicks, 1,007 ordered pairs | flat within about 0.4% of the interval | sd 0.12 to 0.29% |
| Correlation of slow interval changes, 700 pairs, lag 0 | -0.004 | sd 0.011 |
| Pause starts 0 to 10 s after a neighbour's pause starts | 403 | 420 expected |
| Net approach in 60 s to where a neighbour paused, 400 to 1,000 m, 445 events | -9 m | -6 m, sd 5 |
| Interval change when a neighbour begins its dive clicking, 55 events | -1.0% | -3.6%, sd 2.2 |
| Pause starts 0 to 10 s after a distant coda | 68 | 65.6, sd 8.7 |

Every test is compatible with no reaction. The working hypothesis is now **independence**, to be tested with
bounds fixed in advance on the 2019-2020 deployments.

## Unresolved methodological concerns

- A missing detection is not silence: received level swings as a whale turns.
- Whales closer than about 3 degrees in azimuth merge into one track.
- Files are 9 or 5 minutes long with gaps between them (duty cycle).
