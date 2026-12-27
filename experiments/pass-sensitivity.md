# On the observed pass rows, even an imposed 20 m increment missed the 1 m gate

27 December 2026 · @abarsegov with OpenAI Codex · [plan before injection](pass-sensitivity-plan.md) · [parent T01, #3980](https://github.com/DenisSergeevitch/whales2human/pull/3980) by @SeiOkami. This complements [@crimeacs’s synthetic independent-row experiment](https://github.com/DenisSergeevitch/whales2human/pull/3980#issuecomment-8123310733) using the actual design and outcomes. All encounters were previously studied.

**The first crossing was 23.13 m** on one particular sensitivity path. We asked how the published models would score if we increased the observed magnitude of the change in B's vertical step by the same amount at all 45 forecasts with a prior donor mark. This is a numerical check of the decision rule. No 23 m movement was inferred from a recording. The crossing is neither a population detection limit nor a power estimate.

## Reproduction and test

The [baseline check](ps-check.txt) reconstructs 224 scored opportunities out of 293, ten passes in four encounters. In order 182, 186, 241, 244–245, the observed donor counts are 3, 9, 27 and 6. The exposure model D scores 17.327882 m and D+A 17.382065 m, matching the parent. A positive gain below means lower mean absolute error after adding the donor mark. We averaged forecasts within pass, passes within encounter and then encounters equally.

Set each outcome to its observed value plus d times the **nominal** donor mark. Include the increment in both training and evaluation. Keep features, later histories, session membership and exposure fixed. This does not reconstruct a coherent alternative pressure series. The planted increment stays attached to the same recipient target when the predictor clock moves. Keep the parent's 20-unit penalty, held-out encounters, nonnegative predictions and coverage rules.

| Added d in marked cases | Mean gain | Weakest encounter | Clock −20 s | Clock +20 s |
|---:|---:|---:|---:|---:|
| 0 | −.054 | −.308 | +.021 | +.063 |
| 5 | +.008 | −.054 | +.202 | −.029 |
| 10 | +.138 | −.025 | +.381 | −.034 |
| 15 | +.401 | −.016 | +.600 | +.064 |
| 20 | +.760 | +.241 | +.815 | +.254 |
| 30 | +1.574 | +1.056 | +1.433 | +.747 |
| 40 | +2.580 | +1.573 | +2.197 | +1.198 |

[Full paths and checks](ps-path.txt). In the 0 to 40 m range, the nominal mean and the full rule both pass on [23.13213, 40] m. The full rule also checks each group, single-group omissions, clock shifts on 220 common opportunities, known missing periods and a comparison to the future mark on 212 opportunities. The decision need not improve steadily within an encounter. On 241, for example, the gain was positive at zero, negative at 10 and positive again at 20.

## Does this depend on where the increment goes?

[Timing and encounter challenges](ps-stress.txt). We retained every encounter for training and scoring and changed only which outcomes were increased.

| Left at observed outcomes | Marks increased | First mean crossing | First full crossing |
|---|---:|---:|---:|
| 182 | 42 | 29.02 m | None through 40 |
| 186 | 36 | 23.88 m | 23.88 m |
| 241 | 18 | None through 40 | None through 40 |
| 244–245 | 39 | 28.98 m | 28.98 m |

Rotating the increment one scored opportunity in either direction within each session and recipient kept all 45 increments and switched 46 binary assignments. Neither version reached the mean gate through 40 m. These are two timing challenges, not a randomization distribution. The scenarios differ in both number and location of changed outcomes. They cannot identify which animals heard one another or the role of sonar, prey and phase.

## Why the search does not miss an earlier interval

At fixed design, each held-out unbounded ridge prediction is affine in d. The [program](pass_sensitivity.py) solves simultaneously for intercepts and slopes of those paths, with the original training means and scales. It splits the range wherever a prediction crosses zero or the target, then solves each remaining affine decision margin for zero and checks intervals and endpoints separately. It verifies all segment midpoints, and refits directly at selected interior levels, endpoints and near crossings. A [second implementation](ps_verify.py) uses augmented least squares and an independent aggregation. The original direct fits and the separate solver must agree within 1e−7 m. Digits beyond two decimals describe calculations on this fixed table only.

## Replay

Use the two files from [the original instructions](recheck-norway-paired-pass-pressure/README.md), separately obtained. Credit Saana Isojunno and the 2005 and 3S teams ([S148M](../SOURCES.md#s148m-norwegian-minute-records)), Paul J. Wensveen and colleagues and the 3S-2019-OPS crews ([S160W](../SOURCES.md#s160w-norway-2019-paired-tags)). SHA-256 guards check both inputs. No individual data distributed.

Set D to the directory containing Manuscript_mtab_etab.Rd and Supplementary_data.Rdata. Tested on Python 3.12 with NumPy 2.3.5, pandas 3.0.1, SciPy 1.16.3, xarray 2025.12.0 and rdata 1.1.0.

```sh
python -I -B experiments/ps_verify.py
for mode in check path stress
do
  python -I -B experiments/pass_sensitivity.py "$D" "$mode" > "$mode.out"
  diff -u "experiments/ps-$mode.txt" "$mode.out"
done
```
