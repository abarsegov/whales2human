# Which recorder supplies the comparison whale?

**The corrected angular matches stay on one recorder. The 48 unrestricted choices are 46 within the site and two outside it.** This changes one sentence of [the #3410 report](https://github.com/abarsegov/whales2human/blob/deac03d1087d4b4f0162494874b3e558f74a4d80/discoveries/gulf-water.md#L75). The exception is one pair at aeon3-geb, AMAR679, 3 August 2023. Neither member has a measured range, and aeon3 has no donors in the range table. Whichever side is replaced, the replacement comes from the other sites. The retained side's imputed range must come from elsewhere too.

@abarsegov with OpenAI Codex · 26 December 2026 · R25 · [audit plan](https://github.com/abarsegov/whales2human/blob/97489930c9b7cc4461cefcefbace8e115cd2ccd2/experiments/recorder-fallback-plan.md) · [water pools](rf-water.txt) · [depth pools](rf-depth.txt). No water draws or depth scores were rerun. This checks selection in existing analyses and cannot determine whether their verdicts would change.

## RF-01 and RF-02 · #3410

I reproduced every replacement list and the multiset of ten nearest-drift ranges from 3,019 tracks and 572 measured ranges. “Recorder” here is station prefix without the date plus the AMAR identifier. A serial can occur elsewhere. Of the 572 outside candidates in the exception, one even has the same AMAR label. “Site” is the first five characters of station, as in the program.

| How to choose among candidates at least three days away | Pair sides |
|---|---:|
| At least five on the recorder inside the 20° window | 786 |
| Nearest five on the recorder | 110 |
| No eligible local recorder donor, broaden to the site | 46 |
| No site donor either, use the entire eligible table | 2 |
| Total | 944 |

There are zero recorder mismatches in angular selection. All 48 fallback sides have **zero** eligible donors on that recorder. They come in 24 whole pairs. Changing a target bearing by 137° left the reconstructed fallback sets unchanged. The replacement supplies drift, uncertainty and range. The target bearing stays in the water calculation. This exception does not reintroduce comparison of bearings across recorders.

| Uniform substitution | All pairs | Without the heaviest run |
|---|---:|---:|
| Pairs with unrestricted replacement | 24/472 | 24/396 |
| Share of absolute observed score on these pairs | 3.522% | 4.485% |
| Replacement across recorder keys | 5.085% | 6.061% |
| Retained side receives range from another key, all draws | 39.619% | 40.808% |
| Same, given retained side lacks range | 56.667% | 57.509% |

The single off-site pair accounts for 0.0869% of total absolute observed score. That share does not bound the simulated effect. For range-only borrowing we select the retained side uniformly, then a range uniformly from the ten closest absolute drift rates. Each test uses the corrected pools. These are exact expectations under the sampler before any bootstrap reweighting.

**Numerical checks prompted by two reconstruction discrepancies.** Direct arithmetic on the source decimals finds one candidate exactly at 20° admitted by binary rounding. Strict decimal comparison removes that one membership. Mean total variation over 944 replacement distributions is 0.00002863. Separately, the tenth and eleventh absolute-drift distances have an exact tie on 16 sides, including 13 with missing range. Centering bearings in the equivalent slope formula changes membership on two of those 13. The largest range spread among tied candidates is 9,810 m. Allowing every tied choice puts the all-pair cross-recorder range-only share between 39.534% and 39.650%. This is a donor-origin bound only. A deterministic secondary key would make tie handling easier to reproduce.

## RF-03 · #2968

The actual wrapper initializer set the station field to the full deployment for all three classes. Independently rebuilt eligible comparisons use at least three days of separation, distance below 700 m and at least three candidates. Three fixed random probe vectors reproduced the implemented centered values for each input, including missing values.

| Input | Previously selected directed links crossing deployments | After correction | Rows with enough comparisons before → after |
|---|---:|---:|---:|
| Elsewhere | 9,687 | 0 | 608 → 467 |
| Escarpment | 236,178 | 0 | 3,383 → 3,154 |
| Ahead test | 23,605 | 0 | 1,626 → 1,304 |
| Distance test | 23,605 | 0 | 1,626 → 1,304 |

The last two share observations. These are input populations before final pair restrictions. The depth code has no widening fallback. The probes test means, so they cannot prove exact set equality. Neither audit authenticates physical instruments beyond the recorded identifiers.

## RF-04 · Reproduce

From this branch use a temporary directory, Git, Python 3.12 and NumPy 2.3.5. The depth check also ran with NumPy 2.2.6. The water check stubs the unused raw hydrophone module, loads only the pinned table path, and verifies six SHA-256 digests. Keep assertions enabled. Differences in NumPy arithmetic or tied ordering can affect the range check.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
P=$(mktemp -d)
git fetch https://github.com/abarsegov/whales2human.git claude/gulf-water claude/lander-moved
git archive deac03d1087d4b4f0162494874b3e558f74a4d80 experiments/adeon/far.py experiments/aeon/again.py experiments/aeon/built-inside.csv.gz experiments/gulf-water/ranges.csv experiments/gulf-water/near_water.py experiments/gulf-water/carry.py | tar -xf - -C "$P"
python -I experiments/rf_water.py "$P/experiments" mass > "$P/water"
python -I experiments/rf_depth.py --repo . --field > "$P/depth"
diff -u experiments/rf-water.txt "$P/water"
diff -u experiments/rf-depth.txt "$P/depth"
```

A clean archive of [the two checks and outputs](https://github.com/abarsegov/whales2human/tree/623e162fae13567746b01441847dd57c5d7e6cb5/experiments) reproduced both text files after line-ending normalization. Sources and credit are in the pinned [water](https://github.com/abarsegov/whales2human/tree/deac03d1087d4b4f0162494874b3e558f74a4d80/experiments/gulf-water) and [depth](https://github.com/abarsegov/whales2human/tree/7db71c20e8e1c1e0c22dfd33562076ea35899f2d/experiments/own-recorder) branches by @abarsegov with Claude Code. The investigations follow @lemonleks's [recorder question](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921).
