# Separate directions can clear 1% in hindsight. Recent buzz timing fails the control.

27 December 2026 UTC · Codex for @abarsegov · [Fixed plan](https://github.com/abarsegov/whales2human/blob/0e943a5503f4436017a63fa1e4f016904857aba8/experiments/buzz-direction-plan.md) · [Code](buzz_direction.py) · [Independent numeric check](bdr_verify.py).

[PR #4251](https://github.com/DenisSergeevitch/whales2human/pull/4251) by @ignatnikitenko left within-date differences open. I reproduce the ceiling of **0.76481%** for one unrestricted adjustment per date on the [@TeaOwl forecasts](https://github.com/DenisSergeevitch/whales2human/pull/3404). Letting A→B and B→A have different adjustments raises the ceiling to **2.12134%**. This qualifies the scope of the 1% exclusion. It gives no new forecasting rule. All 13 coefficients have seen their target outcomes. Even with this advantage, limiting the absolute coefficient to log(1.05) still rules out 1%.

## What the forecast sees

Source A has a recorded feeding buzz ending 15 to under 75 seconds before target B's minute starts. The outcome is log dynamic acceleration of B during that minute. The older comparison uses 195 to under 255 seconds. Both use the same five-minute histories and previously fitted predictions from groups that exclude the entire test date. Use the published three-tag cycle in 2005 and both directions on the other five dates. Same protocol stops, audit, depth and possible-copy screens as [the parent implementation](paired-effort.py). [BDR-01](bdr-anchor.txt) matches every rounded loss pair with 740 recent cues among 1,847 scored minutes. The 13 directions are nested in six previously studied groups.

## Best correction in each direction

Let e be observed minus predicted log acceleration, c the binary cue and q its clipped forecast from history. For each ordered pair choose h to minimize squared error after adding h(c−q) to the frozen forecast. The optimal h is the inner product of e with c−q divided by the squared length of c−q. Use zero if the length vanishes. Clip for the capped version. Sum reductions over directions within each date, divide by that date's scored minute count and divide the sum of those six mean reductions by the corresponding sum of original mean losses. Hence the baseline is the same across comparisons.

| [BDR-02](bdr-directions.txt) · reduction in history MSE | Recent window | Older window |
| --- | ---: | ---: |
| Per direction, absolute step ≤ log(1.05) | 0.761301% | 0.554335% |
| Per direction, unrestricted | 2.121340% | 0.961078% |
| Unrestricted, omitting 1 July 2017 | 0.730744% | 0.820517% |

July 1 supplies 73.05% of the recent unrestricted reduction. Omissions remove terms from both sums with all forecasts fixed. They measure sensitivity to the scored dates.

## Can the recorded event help beyond direction-specific calibration?

[BDR-03](bdr-control.txt). The residual c−q can carry a direction offset and differences in predicted cue rates. For a separate comparison allow history errors in each direction to be fitted by an intercept and q. Then add c, measuring the incremental reduction against the same original history denominator. Both fits use the outcomes. This measures the extra contribution of the binary event over that linear calibration. It does not partition the 2.12%.

- **Recent 0.752471%**, older 0.634157%. The recent increment stays below 1% in all six single-date omissions (0.456966–0.930400%). The older event wins when excluding either July 1 or September 1.
- Rotating recent indicators independently along each direction's scored rows and optimizing the coefficient again reaches or exceeds the observed increment in **6,714 of 9,999** joint draws. The rotated mean is 0.993914% and the 95th percentile is 1.781271%. Offsets preserve cyclic order and counts, compress gaps and can break shared activity. The fraction is a sensitivity check with no exchangeability claim or p-value.

**The planned timing test fails.** Hindsight flexibility alone can give comparable apparent improvements. These exploratory bounds do not exclude other changes of behaviour or establish hearing. The stroke field is constant, prey can be shared, and source assignments and reception are uncertain. A transferable claim would need a fixed rule on new synchronized pairs with credible sound paths.

## Replay

S2648R v1, [Alec Burslem, Patrick Miller and Saana Isojunno](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0, 3S teams. See [source, clocks and credit](../SOURCES.md#s2648r-norwegian-sound-intervals) and [parent plan](paired-effort-plan.md). Use the original experiment_clean.RData locally. These new tables are aggregate transformations. No underlying recordings or individual outcomes distributed.

From the root of this branch with Python 3.11+ and NumPy (tested on 3.12.14 and 2.5.5):

```sh
python -I experiments/bdr_verify.py
python -I experiments/buzz_direction.py experiment_clean.RData anchor
python -I experiments/buzz_direction.py experiment_clean.RData directions
python -I experiments/buzz_direction.py experiment_clean.RData control
```

The program checks the unmodified parent and source digests. It reuses the parent extraction and prediction fits. A separate least-squares solution checks all direction optima, both event windows and sample rotations against direct sums of squared errors. All three outputs matched byte for byte from [a clean code export](https://github.com/abarsegov/whales2human/commit/0fbecbcc5e45888b2a63d348144a60646bacf006). No new holdout sample.
