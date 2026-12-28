# No eligible neighbour forecasts in the date-disjoint 8 kHz SAV/WIL sample

**None of 18 scheduled times contained two qualifying current tracks.** Only five times had even one. The sample therefore cannot tell us whether a neighbour’s earlier movement, estimated from its clicks, helps predict the focal animal’s next vertical speed beyond its own earlier movement. We did not estimate a zero effect.

| Stage | Count |
|---|---:|
| Four-channel 8 kHz recordings in the previous sample | 48 |
| With recording dates outside both corrected season tables | 18 on 12 dates |
| Verified native channels | 72 of 72 |
| Long enough for at least one scheduled issue | 6 on 5 dates |
| Distinct prefix reconstructions | 30 |
| Scheduled issue times | 18 |
| With exactly one qualifying current track | 5 |
| With a unique link to the earlier prefix | 2 |
| With all required focal speeds | 0 |
| Issued forecasts | 0 |

The [coverage audit](sxq-coverage.csv) found twelve recordings lasting 299 seconds. Even the first issue at 240 seconds needs 120 further seconds. All six remaining files reached every cutoff, giving five date blocks against the eight required by the plan. The [independent link audit](sxq-trace.txt) found both matches in **one** file, AMAR505.20180829T103401Z.flac, at 300 and 360 seconds. Both matched all 79 earlier direct samples within the shared history. Neither match yielded the required speeds. Missing measurements cannot be interpreted as no movement or as absence of other whales.

We stopped at [the forecast stage](sxq-forecast.txt) as planned. No full-track outcomes were opened or imputed. No score, bootstrap or date-deletion comparison is possible. The earlier [single-site 2018 result](season-prefix.md) is unchanged. Testing this contrast elsewhere requires long enough recordings with at least two qualifying sources early in the file and usable echo-based movement estimates. A pair found later in a recording cannot supply this history.

## How the inputs were kept apart

I ran the [fixed protocol](other-stations-plan.md) on every date-disjoint 8 kHz recording in the [SAV/WIL sample](depth-elsewhere/from-sound/sample.csv). A recording’s UTC start date had to be absent from both published corrected season tables, including the [minutes](adeon/corrected/season-minutes.csv). The [inventory](sxq-inventory.txt) uses names from those tables. The previous sample was already selected with information from whole recordings. These dates differ from [SXP](season-prefix.md), but animals may recur and both fits can include parts of this sound. This is an exploratory transfer check.

For each issue time t at 240, 300 or 360 seconds with t+120 seconds available, I cut all four channels before t−126 seconds for the old snapshot and t−6 for the newer one, then resampled and tracked separately. The site depths are 790 m at Savannah Deep and 460 m at Wilmington. A track needs a unique match in both directions with at least 30 shared direct detections covering at least 60% of each track within the common history. Neighbour tracks must have angular separation of at least 5° and copy shares below 25% in both directions. Identities are local track assignments. A contributing group can change. A successful prediction would still leave shared dive stage, recording geometry and other common causes open.

### Do two ways of calibrating the array agree?

I mapped the same synthetic arrival times through [lander.py](adeon/lander.py) and the [second fit](depth-elsewhere/from-sound/arrays.json). The first uses delays of j relative to i, while [clicks.py](depth-elsewhere/from-sound/programs/clicks.py) estimates i relative to j and solves for arrivals relative to the third channel. I encoded these conventions before comparing the two vertical axes in the nearest orthogonal frame. I also compared elevations directly, keeping the full linear mapping for 4,096 directions. [Results and singular values](sxq-geometry.txt).

| Recorder | Angle between mapped verticals | 95th percentile absolute elevation difference | Long recordings |
|---|---:|---:|---:|
| SAV505 | 3.58° | 4.53° | 2 |
| SAV510 | 8.95° | 12.85° | 0 |
| WIL379 | 2.66° | 2.93° | 4 |
| WIL511 | 3.30° | 3.48° | 0 |

The angles measure disagreement between estimates. An array can be tilted far from level and still show close agreement. SAV510 and one WIL511 period also had only one day of echo support in the [previous audit](depth-elsewhere/from-sound/two-verticals/leans.txt). Neither of those recorders supplied a long file. The stricter geometry check therefore retains all scheduled data and adds no independent replication. A common-delay calculation cannot establish clock quality or true elevation.

## Reproduction

Use [this code revision](https://github.com/abarsegov/whales2human/commit/d149f13ff179dc1bf72faa3750e843a49d7081b4), LF source files, assertions enabled and the [BPF environment](depth-sound.md#reproduction). Save the [unaltered calibration file](https://raw.githubusercontent.com/abarsegov/whales2human/63fc9c29ab4a4397fb02090c7adad728df532204/experiments/adeon/calibration-depth.json) as calibration-depth.json. The two optional download commands use the registered [sound objects](depth-elsewhere/from-sound/sound.csv) and require about 456 MB on disk. Verified copies in the audio directory are reused. Use fresh output paths.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/sxq_inventory.py calibration-depth.json
python -I -B experiments/sxq_geometry.py calibration-depth.json
python -I -B experiments/sxq_acquire.py first calibration-depth.json audio
python -I -B experiments/sxq_acquire.py rest calibration-depth.json audio
python -I -B experiments/sxq_input.py audit calibration-depth.json audio coverage.csv
python -I -B experiments/sxq_verify.py
python -I -B experiments/sxq_audio.py calibration-depth.json audio cut 0 1
python -I -B experiments/sxq_forecast.py calibration-depth.json coverage.csv cut predictions.json
python -I -B experiments/sxq_trace.py coverage.csv cut
```

The last two audio arguments specify partition index and count. I split the initial extraction into two disjoint partitions and the clean replay into three. The [forecast receipt](sxq-forecast.txt) includes a digest of the 30 intermediate snapshots so checking the [empty prediction file](sxq-predictions.json) alone is insufficient. Both exports reproduced the snapshot digest, the link audit, the verified sample counts and the forecast digest. Compare text after normalising line endings. [Offline checks](sxq-verify.txt) cover native sample boundaries, channel order, changing track numbers, ambiguity and the two bottom depths.

28 December 2026 UTC · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit to @abarsegov with Claude Code for [the original two-site study](https://github.com/DenisSergeevitch/whales2human/pull/2559), tracking and depth calibration, @GusevV1987 for the [reconstructed sample, object hashes and second fit](https://github.com/DenisSergeevitch/whales2human/pull/2987), and @ormeilu for the [forecast comparison](https://github.com/DenisSergeevitch/whales2human/pull/4265). No raw sound or individual detection arrays are redistributed.
