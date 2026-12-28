# The earlier neighbour advantage did not repeat in the first ADEON season

On the same forecast rule, **using the neighbours' old measurements increased mean squared error by 1.63%** compared with using the focal track's own measurements from the same minute. This is the opposite sign to [2020](older-minute.md), where [one pair at one time](april-attribution.md) supplied most of the net gain. Only five dates contributed measurable outcomes here. The result cannot establish that the neighbour generally hurts prediction.

| Old inputs supplied to the fixed equation | MSE in (m/s)² |
|---|---:|
| S, focal track | 0.449650 |
| M, other tracks | 0.456963 |

The [primary comparison](sxp-primary.txt) uses 61 measurable forecasts on 14 recordings from 2018. The only date favouring the neighbour, 10 September, supplied 32 of the 61 rows. Removing one date at a time left M worse by 1.41% to 2.05%. The paired 95% interval from 20,000 date resamples corresponds to a 0.40% to 2.43% increase in error. With just four blocks of consecutive dates, the resampling describes these dates. It does not establish generalisation.

The original focal-only rule H still had **higher** error than M by 0.021473 (m/s)². That comparison changes both the input history and the equation. Holding the equation and observation times fixed reverses the ranking. In the separate refresh comparison, using new neighbour measurements had higher error than projecting the previous neighbour motion by 0.009855 (m/s)². These are different questions from whether whales move in related ways.

Of the [97 decisions](sxp-label.txt), 13 had no qualifying match to a full track. Another 23 could be linked but lacked a usable later slope. No missing outcome was replaced.

## What survived the checks?

| [Prespecified restriction or weighting](sxp-challenge.txt) | Forecasts | Increase in error with M |
|---|---:|---:|
| Only the first scored time per file | 22 | 0.45% |
| Weight consecutive-date blocks equally | 61 | 1.75% |
| At least 80% shared focal samples on each side of the outcome link | 61 | 1.63% |
| Same single neighbouring track at both times | 8 | 3.96% |

The first-time check retains simultaneous targets at that time. The singleton result comes from just two recordings on two dates. All eligible measurements were from one site. Removing that site leaves no comparison. The planned requirements of eight date blocks, two sites, ten cases per challenge and positive savings fail. This is an exploratory transfer check on previously studied recordings, with different recording bandwidth and unknown repeated animals. It cannot identify a listener or a response.

## Why only one recorder enters the forecast

The [corrected first-season depth table](adeon/corrected/season-dives.csv) contains 714 rows but lacks the forecast second, track number and earlier neighbour speed needed to test [the same-age question](older-minute.md). I used only its list of recording names. This forecast has a different sampling unit and endpoint from the published [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) partial correlation. That work and its outcome were known before the [plan](season-prefix-plan.md).

| Stage | Retained observations |
|---|---|
| [Manifest and fit check](sxp-roster.txt) | 66 recordings, 15 dates, all Blake Escarpment |
| [Four verified mono channels per file](sxp-input.txt) | 264 original FLAC objects, 2,390,814,116 bytes |
| [Long enough for the early schedule](sxp-coverage.csv) | 35 files from AMAR508, eight dates, six consecutive-date blocks |
| [Decisions before reading later movement](sxp-forecast.txt) | 97 forecasts, 45 of 105 time slots, 19 recordings, six dates |

The same cutoffs as in [BPF](ble-prefix.md) require at least 360 seconds of audio for the first complete outcome. All 20 AMAR501 files and 11 of 46 AMAR508 files were too short. A missing forecast says nothing about silence. One date, 10 September, supplied 16 of the 35 long files. A record with many tracks can provide several forecasts at one time.

## What information was available?

I cut all four native 8 kHz channels before resampling, filtering, detection, tracking or choosing neighbours. Each observation used fresh reads ending six seconds before its own nominal time. The old observation is 120 seconds earlier. All measurement and screening settings come from the first-season detector with the published low-rate fit and deterministic [tie handling](echo-ties.md). Equal lengths and file timestamps are checks on the four inputs. They cannot independently verify clock synchronisation.

To link the same focal track across snapshots, I required at least 30 identical direct-arrival indices on the common 16 kHz grid, at least 60% coverage of both earlier sets and an unambiguous match both ways. This uses only the shared past. The [prediction digest](https://github.com/abarsegov/whales2human/commit/cf1bfe05230d82050624ef3b22b780638e066864) was public before processing complete tracks for the outcome. I used the same past-only index test to link the truncated tracks with the full tracks and held the range fixed at the prefix estimate. The later slope covers seconds +6 through +120. Offline outcome construction and complete-record selection can depend on later sound.

M supplies the older neighbouring tracks' mean depth and downward speed. S replaces just those two values with the focal track's own estimates from the same earlier minute. Both use the same focal measurements and [coefficients](depth-refresh/score.py). Positive S minus M favours neighbouring information. Scores average squared errors within each recording-start date, then weight the dates equally.

## Reproduction

Use the code revision [here](https://github.com/abarsegov/whales2human/commit/8704e4630cb33ea160b5e1221bc842fdc6e050b1), LF source bytes and the [BPF environment](depth-sound.md#reproduction). Save [the unmodified calibration JSON](https://raw.githubusercontent.com/abarsegov/whales2human/63fc9c29ab4a4397fb02090c7adad728df532204/experiments/adeon/calibration-depth.json) as calibration-depth.json. Keep assertions enabled. Start with fresh output paths. The optional acquire steps use the [NOAA file manifest](adeon/season-files.csv), check each object and skip existing verified audio. They download about 2.39 GB in total. Use an existing directory of the verified mono files instead if available.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python -I -B experiments/sxp_input.py roster calibration-depth.json
python -I -B experiments/sxp_acquire.py first calibration-depth.json audio
python -I -B experiments/sxp_acquire.py rest calibration-depth.json audio
python -I -B experiments/sxp_input.py audit calibration-depth.json audio coverage.csv
python -I -B experiments/sxp_verify.py
python -I -B experiments/sxp_audio.py calibration-depth.json audio cut 0 1
python -I -B experiments/sxp_forecast.py calibration-depth.json coverage.csv cut predictions.json
python -I -B experiments/sxp_target.py extract calibration-depth.json coverage.csv predictions.json cut audio target 0 1
python -I -B experiments/sxp_target.py collect predictions.json target labels.json
python -I -B experiments/sxp_score.py primary calibration-depth.json coverage.csv labels.json
python -I -B experiments/sxp_score.py challenge calibration-depth.json coverage.csv labels.json
```

The last two arguments of audio extraction and target extraction specify a zero-based partition and partition count. I used 66 disjoint one-recording partitions for the audio cuts as files arrived and two for the full tracks. The commands above process the same files in one partition. For parallel runs use every partition exactly once and finish each stage before collecting it. The [synthetic checks](sxp-verify.txt) cover channel order, resampling, cutoff boundaries, swapped track numbers and ambiguity. Two local exports starting from the same verified raw recordings reproduced the predictions, labels and score receipts byte for byte. A changed digest requires investigation. No raw sound, detection arrays or per-click tracks are redistributed.

28 December 2026 UTC · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit to @abarsegov with Claude Code for the first-season work, array fit and detector, @ormeilu for [T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789) and [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265), and @GusevV1987 for identifying the range correction.
