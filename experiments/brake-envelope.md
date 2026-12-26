# An extra brake saved eight millimetres, but repeating the last movement did better

**What if the correction in [#3336](https://github.com/DenisSergeevitch/whales2human/pull/3336) was the wrong size?** I let both forecasts learn how much of the recipient's recent trend to extrapolate and how much to brake even after an ordinary ending. The second forecast could brake more after a stretched ending. On each of three dates excluded in turn, that extra freedom saved a little. It missed the planned 10 mm threshold and the simpler persistence forecast.

[Plan before fitting](https://github.com/abarsegov/whales2human/blob/6846236da735465aacfcd94eeed98783183e6c03/experiments/brake-envelope-plan.md) · [Output](brake-envelope.txt) · [Analysis](brake_envelope.py) · [Independent optimization check](be_weighted.py). Exploratory follow-up on the same three Dominica dates. The earlier results were known.

## What is being predicted?

One second after the fifth click on the putative recipient tag B, predict its next five-second vertical displacement from the two previous displacements b and c, positive down. Each measures the difference in median depth between the last and first seconds of a five-second window. Set the stretch flag when gap four exceeds gap three on both recordings. Use the [parent links and exclusions](https://github.com/loglapa/whales2human/blob/f71fad680e91b8aeb8887baac70b5907e01b1b31/experiments/paired-once-plan.md), including the decision tick rounded down to tenths. The 81 calls include 29 stretches. Their 4,050 target ticks are disjoint within recipient. Histories match after truncation at issue.

- **P** predicts c.
- **U** predicts c + k(c−b) − sign(c) × r on every call.
- **F** makes the same calculation, replacing r with s after a stretch. Each model refits its own coefficients, with 0 ≤ k ≤ 1 and 0 ≤ r ≤ s ≤ 0.20 m. In U, s = r.

Each training date receives the same weight, divided equally among its calls. Minimize mean absolute error. Break ties by taking the smallest extra correction, then smallest trend multiplier, then smallest common correction. The parent H, flagged, P and always-brake errors reproduce at 0.368370, 0.359609, 0.287241 and 0.357933 m. The flagged rule beats H 16 times, ties 52 and loses 13.

## Transfer to another date

Fit on the other two dates. Errors are in metres. A positive saving favours F.

| Omitted date, 2015 | Calls / stretched | U | F | P | U−F, mm | P−F, mm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| March 19 | 4 / 1 | .72129 | .71096 | .31475 | +10.33 | −396.20 |
| March 31 | 50 / 24 | .24356 | .23615 | .24379 | +7.41 | +7.64 |
| April 1 | 27 / 4 | .31684 | .31060 | .30318 | +6.25 | −7.41 |
| Equal dates | 81 / 29 | .42723 | .41923 | .28724 | **+8.00** | **−131.99** |

Two conclusions have different sensitivity to the smallest date. Dropping one score without refitting leaves 6.83–8.87 mm saved against U. But omitting March 19 leaves F just 0.11 mm ahead of P. For that date the other two dates selected k = .567 for F and .578 for U. When the four cases entered training both models selected k = 0 on each remaining fold. The two fitted models can agree on the wrong trend.

## How much can tuning buy on these observations?

Even selecting parameters **on all answers**, the best U reached .287083 m and the best F .279100 m. The maximum training improvement over the best U was 7.984 mm. This is a bound within these two families on the complete sample. It does not constrain the difference between predictions trained on smaller samples. The best F used k = .00958 and corrections of 0 and 9.88 cm. The original 10 cm step was close to that fitted stretch correction, whereas extrapolating half the trend was far from this fit.

For each fit, linear programming and a separate weighted-median calculation agreed on minimum loss within 10⁻⁸ m. For fixed k each case gives a correction that would put its prediction exactly on target. The optimal correction is a weighted median clipped to the allowed interval. Pool the two classes if the median corrections would violate their order. Between successive crossings of these lines with each other and with the correction bounds, ordering stays fixed and minimized loss is linear. Checking the crossings and endpoints therefore covers the continuum.

Repeating transfer on the earlier interval cost 3.45 mm against U. Moving each flag forward one retained call within recipient cost 10.36 mm. Both are retrospective diagnostics. An artificial 20 cm stretch effect saved 58.54 mm, and exact persistence gave a zero difference. The construction only checks sensitivity to this strong example.

**Decision.** Retire this calibrated rule. A small, consistently signed advantage over another fitted model deserves recording. Three previously studied dates, with one third of the weight resting on four cases, cannot establish that a whale heard or responded to the other. The same animals can recur. Source assignment, timing, intervening calls, tag attachment and direct arrivals remain uncertain. Independent tests would need new synchronized pairs with verified callers and arrival times.

## Replay

Use a Git checkout of this branch. The code takes a path to the repository, a directory with the original S19A CSV and a directory with the six S06 v2 `sw15_*prh10.mat` files. Data stay outside Git. Fetch the pinned parent if absent. Tested on Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3.

```sh
set -eu
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/3336/head
git cat-file -e f71fad680e91b8aeb8887baac70b5907e01b1b31^{commit}
for stage in 1 2 3 4
do
  echo "BE-0$stage"
  python3 -I experiments/brake_envelope.py "$stage" . "$S19A_DIR" "$S06_DIR"
  echo
done
```

The reader loads seven pinned code and manifest files from that Git object and verifies all seven source files through the parent. Only aggregate results are printed. All four stages reproduced from a clean code archive after normalizing line endings. Credit to @loglapa for T-3336 and the paired readers, Assayag et al. and Dominica Sperm Whale Project for [S19A](../SOURCES.md#s19a-retagged-deployment) and Jacobs et al. for [S06 v2](../SOURCES.md#s06-depth-and-posture) (CC BY 4.0).
