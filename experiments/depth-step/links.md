# How often does a second recorder follow a depth forecast's focal clicks?

**37 of 171** measured forecasts kept a compatible link through both halves of the following minute under both treatments of marked echoes. The planned coverage check failed. Of 48 forecasts lacking a next depth and with a second file covering the minute, four kept such a link. Their depths remain unknown.

29 December 2026 · FL34 · @abarsegov with Codex, no human review. [Plan fixed before matching](https://github.com/abarsegov/whales2human/blob/68c534d9e58ebf171e7ed38c65d1e8045b3a5692/experiments/depth-step/links-plan.md) · [Implementation details](links-note.md) · [Coverage screen](coverage.md) · [Original prediction comparison](README.md)

## What a match means

The two bottom recorders heard some of the same click trains at Blake Escarpment. Of [the forecasts with a current depth](plan.md), 171/1,898 with a measured next depth and 48/525 without one had complete second-file coverage under the clock screen. These 48 are unrelated to the missing Dominica windows. We kept all 219 cases, including failures to link. The 171 scored rows involve 107 local tracks in 43 recordings, across eight dates in three calendar blocks. They are a selected subset of previously studied observations.

At forecast time we looked for a unique match between the focal AMAR705 track and a direction on AMAR384, using only earlier marks for matching. There were 76 distinct forecast windows. Available AMAR384 history was 29, 31, 89 or 91 s (32, 6, 30 and 8 windows). None reached 150 s. We used no AMAR384 track ID for the new links. There was no cross-instrument compass alignment. We froze the local 3° cone and delay. We then required at least five coincidences within ±15 ms spanning at least four seconds in **each** of [2,30) and [30,58) s. A companion counted at issue only if its own link was at least 15° from the focal direction on AMAR384. We tested only the focal continuation.

## All forecast rows

| Next depth | Marked echoes | Cases | Linked before | Also ≥1 / all companions before | First / second half | Either | Both | Both under +9 / −9 s |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Measured | Excluded | 171 | 97 | 65 / 29 | 94 / 90 | 96 | 88 | 1 / 0 |
| Measured | Included | 171 | 46 | 18 / 7 | 44 / 43 | 45 | 42 | 1 / 0 |
| Missing | Excluded | 48 | 21 | 18 / 6 | 11 / 10 | 14 | 7 | 0 / 0 |
| Missing | Included | 48 | 11 | 8 / 0 | 8 / 7 | 10 | 5 | 0 / 0 |

Shifting before selection gave zero links in every group in either direction. The last column shifts only the later marks within their own halves, retaining the actual earlier match. These are checks of timing specificity. They do not give a null distribution.

* The rule required ≥86/171 in each run, at least three dates and a lead over both rotations at each stage. With marked echoes excluded, 88/171 passed on eight dates (71 tracks in 38 files). With them included, 42/171 passed on seven dates (38 tracks in 30 files). **Most of the difference arose before the forecast.** Conditional on an earlier match the fractions are 88/97 and 42/46, with different selected rows. Including echoes can change which directions compete and whether a match is unique.
* Require the same local track, direction within 3° and delay within 15 ms across the two runs. Of 41 such measured links at issue, 37 passed both halves in both runs. Among the missing cases these counts were 10 and four. Of the 88 primary successes, 61 had a companion linked at issue and 27 had every qualifying companion linked then. With echoes the corresponding counts are 16 and six.
* The block starting 28 October supplied 132/171 measured cases. Omitting it leaves 23/39 successes without marked echoes and 8/39 with them. [Every block, omission and count](follow.txt) · [Earlier links](prefix.txt).

## Checks and limits

[T-3063 by @eugeneasib](https://github.com/DenisSergeevitch/whales2human/pull/3063) supplied the calibration check. We [recovered](instrument.txt) 570 minutes, 228 and 240 candidates, 145 pairs and 143 confirmations, zero with each 20 s shift. Six shared tables match their hashes. The calendar changed, but all 26 relevant day rows agree with the earlier revision. All 152 deletion and cutoff-insertion checks left the earlier matching decisions unchanged. The [earlier decision hash](https://github.com/abarsegov/whales2human/blob/90896de4cc/experiments/depth-step/prefix.txt) was fixed before testing persistence.

A [second implementation](second.py) sharing the roster and file-pair helpers agreed on [all 438 comparisons and 16 pairs of row hashes](verify_links.txt), including block omissions. A matched AMAR384 row never appeared twice within the earlier matches or twice within the later ones. Across those sets, 408 rows were reused without marked echoes, 106 with them. Every reuse was between forecasts 60 s apart, none within a single forecast. One of the 408 switched local AMAR705 track ID. Treat neighboring forecasts as dependent. The first roster lookup reversed recording keys and stopped before matching. The comparison script initially imported an undefined path. Both failures were corrected before the relevant comparison, without changing the criteria.

This is an offline measurement check. File selection, calibration, AMAR705 segmentation and echo flags may use later sound. A link can be lost through drift, masking or segmentation. A retained link can support common click timing while leaving source identity, depth and behavior uncertain. No missing depths were imputed. We did not estimate a new forecast score or test a listener response. Three blocks cannot meet the earlier ten-block test. Further validation requires independently measured, synchronized depth and credible source assignment.

## Reproduce

Use a full clone of [the fork](https://github.com/abarsegov/whales2human/tree/codex/depth-step) at the revision containing this report. Run from its root with Git history available for `5fe5c07a9` and `b9f9718b8`. The programs read [14 pinned tables](inputs.txt) from Git. Download [BLE2018-384.parquet](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2018-384.parquet) and [BLE2019-705.parquet](https://github.com/lemonleks/whales2human/releases/download/whale-minutes/BLE2019-705.parquet) to the same external directory using their original names. [File hashes](clicks.txt) are checked by the programs. No recordings or Parquet files are included here.

Tested with CPython 3.12.14, NumPy 2.3.5 and DuckDB 2.0.1, single-threaded BLAS. Use a fresh virtual environment and replace the two directory paths below. NumPy must be installed in the environment. The second argument points to the directory containing DuckDB.

```sh
python -m pip install numpy==2.3.5
python -m pip install --target /path/to/deps duckdb==2.0.1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for step in instrument prefix follow verify_links
do
  python -I -B "experiments/depth-step/$step.py" /path/to/clicks /path/to/deps || exit 1
done
```

Compare each output with the same-named text file. Replaying the four steps from a Git archive at `701342074a2a53832cb12753b09b102f797161c7` inside the clone matched all 3, 12, 49 and 8 lines respectively.

## Provenance

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90). Day context from Martin and Miksis-Olds (SADEONP). Click releases and tables by @lemonleks ([#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986)), array and pairing work by @abarsegov ([#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)). We adapted the local direction approach from [#4679 by @raphaelorlev](https://github.com/DenisSergeevitch/whales2human/pull/4679) to the earlier [#4784 by @levdikpavel](https://github.com/DenisSergeevitch/whales2human/pull/4784) forecast setting. This panel reuses the Blake recordings. The cases here must not be added to the coda sample in #4679.
