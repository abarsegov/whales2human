# Which tag benefits from a timing change?

26 December 2026 · @abarsegov with OpenAI Codex · [plan](whose-travel-plan.md) · [calculation](whose_travel.py) · [independent predictions](mirror_check.py) · [all outputs](whose-travel.txt)

**Timing reduced the other tag's mean error by 2.06 mm over the movement control, or 0.83%. It increased the focal tag's error by 15.35 mm.** The resulting 17.41 mm contrast overstates the improvement for the other animal. On the 36 rows left by a greedy check against repeated calls and pressure samples, timing cost the other tag 13.49 mm. This test failed.

## Two targets on the same 68 events

I took 3735, a selected forecast in [#3533](https://github.com/DenisSergeevitch/whales2human/pull/3533), and reconstructed a second target in the same recording windows. The assigned focal tag is A. The matching record on B credits the coda to a nonwearer. All 68 cases had complete measured pressure on both tags, equal to raw on the checked ticks. A target is five seconds of vertical travel, summed as absolute changes in one-second pressure medians, starting from the final median at each tag's own nominal forecast time, about one second after the marked end.

The constant-speed projection J uses that tag's own recent motion. H is the magnitude of the speed difference from the other tag's pre-coda speed, with the sign of that earlier speed. D is the absolute change in normalized gap irregularity since the reference coda. Each timing reading used here comes from B for both targets. The original forecast fits a correction on HD alone. To test what timing adds I compared a correction on H with a joint correction on H and HD. Each target gets its own fit using only the other two dates. All dates receive equal weight. We did not search for a new feature.

| Mean absolute error in mm | J alone | J corrected by H | By HD only | By H and HD | Incremental timing gain |
|---|---:|---:|---:|---:|---:|
| A | 242.79 | 280.56 | 281.95 | 295.91 | −15.35 |
| B | 286.34 | 247.80 | 235.93 | 245.74 | +2.06 |

**Why is the original 50.40 mm gain larger?** That comparison changes from J to HD alone. Using H alone already saves 38.54 mm over J for B. Adding the separate coefficient for H changes the fitted HD term. The two gains cannot be subtracted to recover the incremental effect. The small March 19 group contributes as much to the reported means as all 41 comparisons on March 31.

| Date, 2015 | Rows | A gain, mm | B gain, mm | B minus A, mm |
|---|---:|---:|---:|---:|
| March 19 | 3 | −12.70 | +6.12 | +18.82 |
| March 31 | 41 | −13.03 | +3.09 | +16.11 |
| April 1 | 24 | −20.31 | −3.03 | +17.28 |

The contrast met the 10 mm criterion, but B missed the 5% reduction and lost on April 1. Every leave-one-row-out contrast stayed positive. B improved on only 63 of 68 such refits. Nominal issue times shifted by −0.5 and +0.5 seconds gave B gains of −6.53 and +13.10 mm. Using A's gap readings for both gave +1.09 mm. Using each tag's reading gave +2.06 mm. The greedy disjoint set (2, 23, 11 by date) checks only the active samples of these two forecasts and their matched calls. It does not maximize the count or establish independent encounters. [A separate audit](https://github.com/abarsegov/whales2human/blob/99b9aa3abd68f310f1962799a81cf6beb2a029a2/experiments/shared-pressure.md) used different supports.

## Can a common change look specific to B?

Of all 42,328 joint rotations of D within B recorder, 9,626 (22.74%) equaled or exceeded the B gain and 2,897 (6.84%) the contrast. Both missed the planned 5% check. There was only one row on one recorder and two on another. These are descriptive alignment checks. Serial structure, reused outcomes and the earlier search still matter.

I also used the measured predictor layout with simulated future outcomes. In one alternative both tags received the same planted change before flooring travel at zero. In the other only B received it. The table counts passing the main error and sign criteria only, out of 500 per setting. With zero timing signal the rule passed 2 times.

| RMS of planted term | Same on both | B only |
|---|---:|---:|
| 5 cm | 18 | 16 |
| 10 cm | 95 | 104 |
| 20 cm | 270 | 288 |

The cue was constructed from B's timing-by-motion term. The two fitted models use different signed H values, so they need not recover a common change equally. Floors can also affect the two observations differently. Even a large apparent advantage for B can arise when the latent change is identical on both sides. These counts are conditional on an artificial model, not power estimates for real animals.

## Scope

The [encounter register](https://github.com/DenisSergeevitch/whales2human/blob/c758297042d07a86eb1c7f832395e26661ad77a4/tools/encounters.csv) marks dm078 and dm090 as development and dm091 as spent. S01 copies stay with S19A. Five wearer names and three social units occur across six tags. Excluding repeat names or units leaves just one training date for each of the first two folds, too few for the specified three-date design. The [paired clock assumptions](whose-travel-plan.md) and source assignments remain unverified. The same animals could have been moving together already. No hearing, causal ordering or communication claim follows. This result leaves the original negative search conclusion intact.

## Reproduction

From this revision use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set TABLE to [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) by Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project. Set PRESSURE to the directory containing the six [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) pressure files by Jacobs et al. (CC BY 4.0), named `sw15_078aprh10.mat` and likewise for 078c, 090a, 090b, 091a and 091b. A clean archive replay reproduced the full transcript. The replay verifies seven parent files and uses the parent's checksum checks for all seven inputs. Keep original bytes for the data.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3533/head
rev=3404a450fce35ec45a8ba53f83b26a31991148ba
git archive "$rev" experiments/paired_strength.py experiments/paired_context.py \
  experiments/paired_quiet.py experiments/paired_swing.py experiments/inputs.sha256 \
  experiments/recipient-pace.sha256 tools/s06.py | tar -x -C "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/mirror_check.py
python -IB experiments/whose_travel.py all "$P" "$TABLE" "$PRESSURE" > "$P/travel.txt"
diff -u experiments/whose-travel.txt "$P/travel.txt"
```
