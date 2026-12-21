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
JAX 495) stayed unopened until the E007 plan was frozen. They are now spent for tests of neighbour timing, pace,
pauses and approach. Any other question on them must say what had been seen.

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
bounds fixed in advance on the 2019-2020 deployments. Superseded by the tighter run in E007.

### E005 Lead rejected: "whales start clicking earlier in the dive when a neighbour is already clicking" (2026-12-21)

- First look: 94 m with an active neighbour against 143 m without, n = 137 starts, 41 days, p = 0.0007, within-day p = 0.009.
  It survived SNR, range and date splits, and planting or deleting neighbours at click level did not move the measured depth.
- A depth-clock hazard model that switches the neighbour on and off during the silent descent gave only 1.31 (0.93 to 1.84).
  That disagreement led to plotting the raw detections before each deep start.
- **Artefact.** The noise step at 340 to 416 s (E002) silences every whale. All of them "start" together when it ends, deep and with no active neighbour.
  With a truly quiet minute required in the raw detections, 20 of 137 starts remain, and rho is 0.01.
- Lesson: a start or an end needs raw silence and a normal noise floor. Matching on SNR does not reveal a shared mask.

### E006 Two click paces on the way down (2026-12-21, exploratory, BLE development, open)

- 3,079 windows of 15 s from 945 trains. Near the lander the interval follows the two-way travel time to the seafloor from 100 to about 400 m,
  then stays near 0.55 s. Other descents use 0.55 to 0.60 s from the start.
- Seafloor-paced descents are known for single whales. Whether there are two distinct modes, and what selects them, is open.
  The same relation should shift at sites with another seafloor depth (WIL 460 m, CHB 401 m, JAX 317 m, HAT 291 m).
- Neighbours explain little of the choice: rho 0.14 before and about zero after SNR, depth and descent speed.

### E007 Independence, tightened, then frozen (2026-12-21)

- Development, BLE 2018-2019: 185,890 forecasts of the next interval, 2,456 pairs, 38 days. No bin moves by more than 0.25% (sd 0.11).
- A delay-free phase test first showed 10 sd. All of it came from 52 pairs that were two echo paths of one whale. Without them 1.155 against 1.151 (sd 0.023).
- Planted couplings are recovered. Plan and code frozen on branch `claude/adeon-neighbour-independence`, commit 5186b5a1. The 2019-2020 deployments were opened after that commit.

## Unresolved methodological concerns

- Files repeat a noise step near 340 to 416 s. Gate starts, ends and pauses on the per-second noise floor.
- One whale can appear twice through different echo paths. Drop pairs with a constant click-to-click lag.
- The vertical is known to about 4 degrees, so ranges beyond 2 km are uncertain by some 10 to 20%.
- A missing detection is not silence: received level swings as a whale turns.
- Whales closer than about 3 degrees in azimuth merge into one track.
- Files are 9 or 5 minutes long with gaps between them (duty cycle).
