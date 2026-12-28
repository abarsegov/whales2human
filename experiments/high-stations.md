# Only two later speeds could be measured for the two-site forecast

Across 55 recordings on 32 dates, **only four forecasts could be issued, and only two could be scored**. In both, the focal track's own earlier measurements predicted its later vertical speed more closely than a neighbour's measurements from the same minute. Both cases came from the same recorder at Savannah Deep. They give no reliable estimate of how much the neighbour helps or hurts.

| Date and issue second | Observed speed | S, own old measurements | M, old neighbour measurements |
|---|---:|---:|---:|
| 30 Nov 2018 · 300 s | 0.3090 | 0.0697 | 0.0019 |
| 24 Apr 2019 · 240 s | 0.5696 | −0.0738 | −0.1604 |

All speeds are in m/s under the released sign convention. See the [four predictions](sxr-predictions.json), [two outcomes](sxr-labels.json) and [independent arithmetic check](sxr-verified-score.txt). The [two-case calculation](sxr-primary.txt) gives mean squared errors of 0.235576 for S and 0.313594 for M in (m/s)². The 33.12% higher error for M describes only these two rows. Resampling two dates can only repeat or combine them. The nominal date interval and the range from dropping one date at a time both correspond to increases of 28.74% to 64.75%. They do not measure uncertainty across an animal population. April supplied 76% of the net loss.

## Where the observations went

The [forecast seal](https://github.com/abarsegov/whales2human/blob/0ddbefe5030ac4f3bc276dc5cb279da5ef918aa7/experiments/sxr-forecast.txt) predates extraction of later speeds. An [independent count](sxr-trace.txt) recovered each participating track and the reasons for losing cases.

- Of 165 scheduled times, **52 had at least two current tracks**. Across all times there were 225 current track appearances, 148 of which linked uniquely to an earlier track within the same recording.
- Only 14 of those 148 had all three required focal speeds. In 87 cases none was available. Another 39 had only the old speed. Of the 14 complete cases, eight had a measurable neighbour in the earlier snapshot and six in the newer one. Just **four had both**.
- Two November decisions were 60 seconds apart in one file. The two April decisions were the two directions of **one pair at the same time**. They cannot be counted as four independent encounters.
- All four decisions linked to later tracks, but the [measurement step](sxr-label.txt) found no usable slope for the 360 s November decision or the reverse April decision. Nothing was imputed.

The [prespecified challenges](sxr-challenge.txt) have at most two rows. Requiring the same single neighbour leaves only April. Requiring 80% overlap, weighting consecutive days as blocks or keeping just the first scored cutoff per file all retain the same two observations. Removing Savannah Deep leaves none. The minimum of 60 outcomes, eight blocks, two sites and ten cases per challenge was missed. The secondary comparisons H−M and P−F were −0.035218 and −0.021556 (m/s)², respectively. H uses the frozen focal-only rule. P advances old neighbour motion and F refreshes it. These comparisons share the same two outcomes.

The practical constraint in this sample was obtaining the required echo-based speed history at two times, even when several sources were tracked. More minutes with simultaneous clicks do not by themselves satisfy that requirement. This audit cannot establish a behavioural response, and it does not revise the previously published whole-record comparisons.

## What was known when making the predictions?

The [protocol](high-stations-plan.md) was committed after checking the roster, header durations and array geometry, before deriving any new movement data. The question and coefficients carry over from [OLM](older-minute.md). The first [raw comparison at Blake Escarpment](april-attribution.md) depended heavily on one reciprocal pair. The earlier 8 kHz checks found [the opposite sign at Blake Escarpment](season-prefix.md) and [no early pairs at the other two sites](other-stations.md). Comparing these samples cannot isolate an effect of recording bandwidth.

I took all 112 single-object names in the [two-site rebuild](depth-elsewhere/from-sound/sample.csv) of a previously studied sample. I excluded 29 WIL532 recordings for [a change of tilt during deployment](depth-elsewhere/from-sound/two-verticals/leans.txt) and five SAV679 recordings on dates already included in the Blake Escarpment comparison. None of the other dates occurred in the SXQ roster or the two corrected season tables. [Three remaining arrays](sxr-geometry.txt) passed the same echo coverage and elevation agreement checks as in SXQ. Their 95th percentile discrepancies were 1.52° to 2.68° on the same synthetic delays. This checks consistency between fits. Neither fit is a ground truth for direction, range or depth.

| Array | Eligible dates before checking file length | Long files / total | Dates with long files | Scheduled times |
|---|---:|---:|---:|---:|
| Savannah Deep 509 | 19 | 27 / 40 | 13 | 81 |
| Savannah Deep 679 | 6 | 7 / 8 | 5 | 21 |
| Wilmington 504 | 21 | 21 / 30 | 16 | 63 |
| Combined, shared dates counted once | 43 | 55 / 78 | 32 | 165 |

The [header check](sxr-summary.txt) eliminated 23 recordings lasting 299 seconds. The rest lasted about 537 or 539 seconds. I verified [all 55](sxr-coverage.csv) against the NOAA registry by size and SHA-256, including three reused recordings. Each issue time t at 240, 300 or 360 s uses two independently tracked histories. The native multichannel sound ends just before t−126 s and t−6 s respectively, prior to filtering and detection. Five different prefixes per file suffice. The depth fits and whole-record selection can use data beyond these cuts. This is an exploratory transfer on a known sample. The animals may recur.

I used the same echo, movement, tracking and deterministic tie rules as [BPF](ble-prefix-plan.md) with local bottom depths of 790 m and 460 m. A track match must be unique in both directions, with ≥30 shared direct detection samples and ≥60% overlap on each side within their common history. Neighbouring tracks must be separated by at least 5° with fewer than 25% near-copies of clicks in either direction. These are local tracks only. Mean neighbour values can represent a different group at a later time.

S and M use [the same fixed rule](depth-refresh/score.py) with the focal track's recent depth and recent vertical speeds. S supplies its own old depth and speed where M supplies old neighbour means. Positive S minus M favours the neighbour. The outcome is vertical speed in m/s between t+6 and t+120 s, excluding the upper endpoint. It uses a later full-file track linked by past detections, with the prefix range held at t. A failed link or unusable slope gives a missing label. Mean squared errors average over decisions on each UTC recording-start date, then equally over dates. Simultaneous targets and overlapping forecasts are not independent trials.

## Reproduction

Use [this revision](https://github.com/abarsegov/whales2human/commit/4ac3194844df6afd686ba0d8f585c4371433a7c6), LF source bytes, assertions enabled and the [BPF environment](depth-sound.md#reproduction). Save [the released calibration](https://raw.githubusercontent.com/abarsegov/whales2human/63fc9c29ab4a4397fb02090c7adad728df532204/experiments/adeon/calibration-depth.json) unchanged as calibration-depth.json. Use fresh outputs. Pass an existing archive directory in place of cache or leave that directory absent. The program first looks there for each recording, then in audio. Only the 55 long recordings need complete downloads (at most 1.33 GB). The [registry](depth-elsewhere/from-sound/sound.csv) pins paths and hashes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
python -I -B experiments/sxr_inventory.py calibration-depth.json
python -I -B experiments/sxr_geometry.py calibration-depth.json
python -I -B experiments/sxr_summary.py calibration-depth.json experiments/sxr-head-first.csv experiments/sxr-head-rest.csv
python -I -B experiments/sxr_input.py acquire calibration-depth.json audio cache
python -I -B experiments/sxr_input.py audit calibration-depth.json audio cache coverage.csv
python -I -B experiments/sxr_audio.py fixture calibration-depth.json
python -I -B experiments/sxr_audio.py calibration-depth.json audio cache cut 0 1
python -I -B experiments/sxr_forecast.py calibration-depth.json coverage.csv cut predictions.json
python -I -B experiments/sxr_verify.py coverage.csv predictions.json
python -I -B experiments/sxr_trace.py coverage.csv cut predictions.json
python -I -B experiments/sxr_target.py extract calibration-depth.json coverage.csv predictions.json cut audio cache target 0 1
python -I -B experiments/sxr_target.py collect predictions.json target labels.json
python -I -B experiments/sxr_score.py primary calibration-depth.json coverage.csv labels.json
python -I -B experiments/sxr_verify.py coverage.csv predictions.json labels.json
python -I -B experiments/sxr_score.py challenge calibration-depth.json coverage.csv labels.json
```

For independent header retrieval, run `python -I -B experiments/sxr_header.py calibration-depth.json first first.csv cache`, then use `rest rest.csv` in place of `first first.csv`. Compare the two CSV files with the checked-in header tables. For uncached objects the program requests only the first 42 bytes and verifies the returned object's total length and MD5 metadata. Only the full-file check establishes SHA-256 agreement.

The audio and target commands end in a zero-based partition index and count. Run each index once. I used five partitions for initial prefix extraction, four for the clean replay and two for the initial target extraction and one to replay the targets. In separate directories all 275 snapshot files, 55 source records and two measurement files matched byte for byte. The [independent verifier](sxr_verify.py) reconstructs both forecast values from their printed inputs using exact fractions and computes the date-weighted errors again. Compare text after line-ending normalization. Treat a different snapshot, decision or outcome digest as a discrepancy to investigate.

28 December 2026 UTC · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit to @abarsegov with Claude Code for [the original study](https://github.com/DenisSergeevitch/whales2human/pull/2559), tracking and calibration, @GusevV1987 for [the sample rebuild](https://github.com/DenisSergeevitch/whales2human/pull/2987), and @ormeilu for the [fixed forecast comparison](https://github.com/DenisSergeevitch/whales2human/pull/4265). No raw audio or individual detections are redistributed.
