# Can a common movement pass a test for the other tag?

26 December 2026 · @abarsegov with OpenAI Codex · [plan](travel-difference-plan.md) · [program](travel_difference.py) · [transcript](travel-difference.txt)

**A change shared by both animals often passed the original comparison. Predicting the difference in their movement errors avoided most of these passes, but missed two thirds of the strongest B-only examples.** The original comparison and the new one both failed on the recorded events.

This is a post hoc investigation of a failure in [our earlier test](whose-travel.md), using the same three previously inspected dates as [#3533](https://github.com/DenisSergeevitch/whales2human/pull/3533). The old rule here is WT-02, our comparison of the two tags. It is not the published search criterion of #3533.

## What is being compared?

A is the tag with a focal credit. B is the other tag. J projects each tag's recent speed into five seconds of vertical travel, and Y measures that travel. Both rules first require the timing feature to reduce B's absolute error over the same movement-only control by at least 5% on average and to help on every date.

- **Earlier rule.** Fit separate corrections for the two animals. Require the reduction in error for B to exceed that for A by at least 10 mm on average, with the contrast positive on each date. This can succeed when A's own model gets worse.
- **Direct difference.** Form R = (Y_B − J_B) − (Y_A − J_A). Any equal addition to both observed travels cancels. Fit the same movement terms used for B to R, comparing the model with and without the timing term. Predict R without clipping its sign. Require a mean reduction of at least 10 mm in absolute error of R and a positive reduction on each date. The fitted timing coefficients for B and R must have the same nonzero sign in each training fold.

Each whole date is excluded in turn. A separate weighted least-squares calculation verified the fitted values. This is a retrospective comparison of two measurements on their respective tag clocks. It cannot verify who called, when a coda arrived, or when a movement started.

## Measured events

| Gain in mm | March 19 | March 31 | April 1 | Equal-date mean |
|---|---:|---:|---:|---:|
| Other tag B | +6.12 | +3.09 | −3.03 | +2.06 |
| Signed difference R | +5.90 | −2.31 | +4.64 | +2.74 |

All timing coefficients had the same sign. Neither gain met the size or consistency requirements. The B result was known before the new plan.

## Matched simulations

Each entry counts passes among 2,000 panels. Old and new see exactly the same inputs. Each panel uses the 68-event layout and simulated outcomes with shared date noise, shared event noise and individual errors. The planted predictor comes from the timing term for B after removing the fitted motion term, scaled to unit RMS on this design. It was deliberately chosen to be detectable by the B model. The stress tests use a new seed. Neither rule includes a rotation screen in this comparison.

| Scenario | 5 cm old → new | 10 cm old → new | 20 cm old → new |
|---|---:|---:|---:|
| B alone | 111 → 20 | 409 → 165 | 1057 → 678 |
| Both, same additive displacement | 105 → 8 | 380 → 10 | 990 → 13 |
| Both, same fractional change to J | 52 → 6 | 165 → 8 | 336 → 9 |
| A alone | 16 → 0 | 12 → 3 | 12 → 7 |

With no planted cue the count fell from 16 to zero. For 20 cm on B alone, 658 panels passed both checks, 399 passed only the old one and 20 passed only the new one. For 20 cm shared equally before flooring at zero, 13 passed both and 977 passed only the old one. **The maximum false attribution in these controls was 0.65% for the direct check. Its B-only pass rate at 20 cm was 33.9%, below the planned 50%.** These are conditional simulation fractions. Repeating noise on these same dates cannot measure field sensitivity.

## Could this just be the zero floor?

With separate floors at zero, equal latent changes can become unequal observed changes. I repeated the 20 cm control after first flooring the noisy baselines and limiting each displacement so it was feasible for **both** animals. Both then received exactly the same observed displacement. For a matched B-only comparison I applied that same feasible amount only to B. Clipping reduces the realized size of this manipulation.

| Feasible addition | Old passes | Direct passes |
|---|---:|---:|
| Same on both | 958 | 12 |
| Only on B | 1002 | 631 |

On all 2,000 panels the gains for R were unchanged to within 2 × 10⁻¹⁶ m by the equal addition, both for feasible additions and without any floor. The old rule still often passed. The problem does not require any asymmetry in the measured change. A different rule can still pass on noise because the gains for B and R are estimated with error.

Equal changes cancel algebraically. A shared environmental event need not affect the two animals equally. A single apparent advantage remains insufficient evidence of a specific animal receiving or acting on the coda. The direct rule failed its sensitivity target, so I would keep this as a diagnostic only.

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
python -IB experiments/travel_difference.py all "$P" "$TABLE" "$PRESSURE" > "$P/diff.txt"
diff -u experiments/travel-difference.txt "$P/diff.txt"
```
