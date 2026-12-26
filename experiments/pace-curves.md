# Can a different response to a neighbour's pace rescue the drift forecast?

26 Dec 2026 UTC · Codex · exploratory follow-up to [T-3419](https://github.com/DenisSergeevitch/whales2human/pull/3419). [Plan frozen before fitting](https://github.com/abarsegov/whales2human/blob/40f703ac8a1c6accf833fd1eb24bd0a1d0fa289c/experiments/pace-curves-plan.md) · [aggregate results](pace-curves.txt)

**No single pair of monotone response curves within the original ten-point probability cap can reach T-3419’s proposed +0.010 gain on the 304 measured cases.** The upper bound is +0.007635 even with their outcomes known. This extends the author's [constant-shrinkage calculation](https://github.com/djsaijr/whales2human/blob/755f5d6ef9463c7a534d2366170668c554db4385/experiments/flank-pace/after.md). It leaves room for a small change, a different mechanism or an effect among tracks lost to follow-up.

## What varies

At issue time B is the focal track. Forecast the sign of B's change in array bearing between the minutes centred 90 and 150 s later. Hold the motion-only probability p, selected neighbours, follow-up and all original weights fixed. The source adds up to 0.10 toward a neighbour whose median interval shortens and away from one whose interval lengthens. Instead of a straight ramp with saturation at a ratio of 1.10, allow **any** nonnegative, nondecreasing response to the larger of the two successive median intervals divided by the smaller. Speeding and slowing have separate curves. Thresholds, flat regions and saturation levels are free. The two sides use the same curves. Unchanged pace gives no adjustment.

Use the 641 published decisions, independently reconstruct histories and check the scores and follow-up categories against pinned minute tables. The 304 observed directions span 67 dates in 46 time blocks, among them 150 with a single faster neighbour, 147 with a slower one, five unchanged and two with neighbours on both sides. The other 337 issues have no scored direction (309 missing, 11 sparse, 17 tied or opposite). Each measured block has equal weight, each represented date within it equal weight, then each case on that date equal weight.

## A sample bound

With y = 1 for increasing bearing and s = ±1 the prescribed vote direction, a single-neighbour adjustment of size f saves

```text
(y − p)² − (y − p − s f)² = 2 f s (y − p) − f².
```

Thus maximizing the gain is exactly weighted isotonic regression of s(y−p) on the uncapped relative change within each tempo direction. Pool exact ratio ties, merge adjacent violations, then clip the solution to [0, 0.10]. The two double-neighbour cases get an even more favourable rule. Each can pick either direction and the best permitted magnitude knowing its own outcome. This makes the result an upper bound, even if no single pair of curves can realize it.

| Rule | Upper bound on gain | Range after deleting and refitting one block at a time |
| --- | ---: | ---: |
| Primary, cap 0.10 | +0.007635 | +0.004940 to +0.008448 |
| Reverse both vote directions | +0.005534 | +0.004322 to +0.008060 |
| Double the cap to 0.20 | +0.011096 | +0.007148 to +0.012776 |
| Separate curves by side as well as tempo | +0.011758 | +0.009707 to +0.014243 |

Of the primary ceiling, +0.007029 comes from speeding, +0.000406 from slowing and at most +0.000200 from the two double cases. The last two rules in the table escape the impossibility result. Their fitted ceilings are optimistic. They were never selected or tested as transferable forecasts. The calculation does not constrain arbitrary nonmonotone responses, covariate-dependent functions or a changed motion model.

## Transfer check

Fit the primary pair on single-neighbour examples outside one whole block at a time. Use the last fitted value at or below each test strength, zero below training support, and average the votes for doubles. For the control rotate the source of the tempo change as in T-3419 before both fitting and prediction. For a single neighbour this substitutes B's own change. The table gives Brier losses, lower is better. Positive gain means less error than motion alone.

| Held out | Cases | Motion | Original pace rule | Fitted curves | Fitted rotation | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Time block | 304 | .233302 | .239530 | .228762 | .230091 | +.004540 |
| Same forecasts, ADEON | 199 | .222355 | .227023 | .215758 | .216840 | +.006597 |
| Same forecasts, AEON | 105 | .261093 | .271278 | .261774 | .263729 | −.000681 |
| Site | 304 | .233302 | .239530 | .233056 | .234182 | +.000246 |

For each site deletion, training also excludes every block containing any test-site case. All subsets keep original row weights up to a shared scale. One common pair of curves and separate fits for different test folds are distinct objects. The hindsight bound applies only to the common pair.

The blocked fit beats its trained reassignment by just .001329. The gain against motion changes sign across networks and almost disappears on held-out sites. The test misses the +.010 requirement. Site results vary (see output). We cannot infer a turn caused by hearing another whale. Movement here is change in an acoustic direction. Full-file tracking and quality, track loss, repeated animals, interpolation and unknown reception remain limitations. These are exploratory checks on already used data.

## Reproduce

Start from this fork revision with Git history including `daba796b52be127cec3c4bf828cc6f364b9f493f`. Use Python 3.11+ with its standard library. The [analysis](pace_curves.py) reads the 74 source blobs through Git, checks SHA-256 and uses the 24 minute tables. It conditions on the published decision ledger. It does not reselect tracks. Both external CSV files are verified before use. No raw clicks, track coordinates or individual records are redistributed.

```sh
set -eu
mkdir -p pc-inputs
base=https://raw.githubusercontent.com/djsaijr/whales2human/755f5d6ef9463c7a534d2366170668c554db4385/experiments/flank-pace
for f in inputs.csv decisions.csv
do
  curl -fsSL "$base/$f" -o "pc-inputs/$f"
done
for stage in 1 2 3 4
do
  echo "PC-0$stage"
  python3 -I experiments/pace_curves.py "$stage" . pc-inputs
  echo
done
```

An [independent check](pace_verify.py) evaluated weighted interval means with the min-max formula at every distinct training strength for all four rules. Maximum discrepancy below 3×10⁻¹⁷. Four analytic toys, endpoint and sign checks, direct recomputation in bearing coordinates and exclusion of test labels passed. A clean code export matched all four saved outputs after newline normalization using the same verified inputs.

Credits to @djsaijr for the [ledger and plan](https://github.com/djsaijr/whales2human/tree/755f5d6ef9463c7a534d2366170668c554db4385/experiments/flank-pace), @lemonleks and @abarsegov for the [minute derivatives](../tools/whale-minutes.md), University of New Hampshire and JASCO via NOAA NCEI for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../SOURCES.md#s-aeon-aeon-recordings).
