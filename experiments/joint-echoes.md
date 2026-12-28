# Six of twelve earlier echo trains fit a single vertical path. Shuffling often works too

28 December 2026 UTC · Codex for @abarsegov · independent extension of [#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400) at [c9d0ad6318](https://github.com/astandrik/whales2human/commit/c9d0ad6318538238b1e6319e750703b61be3d510). [Locked plan](https://github.com/abarsegov/whales2human/blob/ee4baa2752e57b35dc6320c9bce416b8a584bac8/experiments/joint-echoes-plan.md) · [case table](brg-counts.csv) · [results and date omissions](brg-outcome.txt).

## Can one source account for all the earlier pairs?

The original [position check](before-reply/witness.py) tries each earlier pair of direct and reflected arrivals separately. Here a single path must fit all earlier pairs and the later first B pulse. At 20 m/s the predeclared criterion is met exactly. Reducing the speed limit to 5 m/s leaves two full fits. The order of the observations is weak evidence for the path, even where every pair fits.

| Maximum speed | All pairs at both depths | UTC dates with full fits | More than half at both depths | Pairs retained at 868 / 900 m | Shuffles tying or exceeding full count |
|---|---:|---:|---:|---:|---:|
| 20 m/s | 6/12 | 4 | 12/12 | 198 / 198 of 218 | 88/199 |
| 5 m/s | 2/12 | 2 | 12/12 | 179 / 178 of 218 | 21/199 |

* Full at 20 m/s are test 6, 146, 157, 163, 176 and train 60. Three are on 6 July 2020. Leaving that date out gives 3/9 across three dates. Leaving out any of the four supporting dates misses the original six-window, four-date threshold.
* Only test 6 and 146 fit fully at 5 m/s. In the [4 July example](before-reply/example.txt), test 146, all eight pairs fit. For the other window in that file, test 143, the largest path contains ten of thirteen at either speed and either depth.
* Keeping the endpoints and reordering interior delay-and-direction packages over the observed direct times yields four to six full windows at 20 m/s (median five). Four actual full fits survive **every** shuffle, including test 146. At 5 m/s test 6 survives 7/199 and test 146 survives 71/199. The control conditions on the selected and smoothed trains, so these frequencies are not p-values or estimates of mistaken identity.
* A depth-specific maximum may use different observations at each depth. Counts sum over windows, not unique clicks. The 12 A references are distinct but share nine files on six dates. None of these counts estimates a population frequency.

A compatible trajectory establishes that the measurements can coexist under the stated rules. The assignments remain unverified. Without the link to the earlier source [all twelve windows admit an alternative with a positive wait](before-reply/positions.csv). Conversely, failure here would not refute the original conditional bound, which needs just one correctly linked earlier pair under its other assumptions. We test a restricted geometry on retrospectively selected windows. The two roles need not be different whales.

## Reconstruction and search

From 74 pinned inputs including 56 four-channel recordings, the unaltered rebuild matched the three released summaries byte for byte and the forecast masks and gains within the author's tolerance. [Original run](brg-original.txt). The forecast had 45,752 training and 35,059 test opportunities. The [primary gain](before-reply/forecast.csv) was +0.0001857099 with equal weight per date and −0.0003200121 pooled. This gives no stable predictive advantage. The rebuild starts from released detections, without repeating the whole deployment detector or human or model labelling.

[Extraction](brg_extract.py) matched all 218 ordered triplets, the angular summaries and ceilings, individual feasibility counts and clipping checks in these windows. [Receipt](brg-measures.txt). The [solver](brg_core.py) fixes one radius (5 to 10,000 m by 5 m) and one azimuth, in flat-surface water at 1,500 m/s. Each lag determines the height exactly for that radius and receiver depth. Each direct or reflected direction must lie within 5° of each of three measurements. Caps are contracted by 0.00000001° against roundoff. A uses the original 500 m convention including the 0.5° alternative. At B the final height is held through the central pulse. Speed uses emission times corrected for slant range. There is no acceleration constraint or horizontal motion here.

For a full fit take the first passing radius and the midpoint of its allowed azimuth interval. For omissions, a feasible chain has a largest lower angular endpoint. At that angle all its intervals overlap. The search visits such endpoints including terminal caps, then finds a longest chronological path under the speed constraint. Ties retain the first radius, angle and terminal index encountered. [Driver and shuffles](brg_solve.py). A scalar [verifier](brg_verify.py) checked all 48 saved paths independently. [Synthetic checks](brg_test.py) include comparison with exhaustive enumeration on 400 small problems. [Test receipt](brg-test.txt).

## Replay

Use the fork at [ff2f3c7ddd](https://github.com/abarsegov/whales2human/commit/ff2f3c7ddd476c35d19e29fd8aac930043e07daf) or this report commit, from the repository root. Use a fresh external work directory and a Python 3.12 environment per the [original inputs, provenance and instructions](before-reply/README.md). Tested with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3, SoundFile 0.13.1, libsndfile 1.2.2 and DuckDB 2.0.1. Leave assertions enabled. Skip the download if the verified inputs are already available.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
D=experiments/before-reply
W=$(mktemp -d)
python -ISB "$D/inputs.py" "$W/data" --fetch
python -IB "$D/rebuild.py" "$W/data" "$W/run" --forecast
python -ISB "$D/check.py" --compare "$W/run"
python -IB experiments/brg_test.py
python -ISB experiments/brg_verify.py --self-test
python -IB experiments/brg_extract.py "$W/data" "$W/measures.json"
python -IB experiments/brg_solve.py "$W/measures.json" "$W/counts.csv" "$W/certificates.json"
python -ISB experiments/brg_verify.py "$W/measures.json" "$W/certificates.json"
```

Compare the CSV to [brg-counts.csv](brg-counts.csv) and the final output to [brg-outcome.txt](brg-outcome.txt). A second clean export reran extraction, synthetic tests, search and verification. The four text/CSV outputs and both local JSON files matched byte for byte. The measurements and certificates are regenerated locally. No recordings are included.
