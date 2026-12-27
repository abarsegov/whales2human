# Can changing which companion to follow save a metre on this panel?

XPC-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory reanalysis of published Blake Escarpment tracks

**On the 1,193 measured forecasts, even seeing the answers would buy at most 0.349 m for choosing one companion or 0.436 m for blending two.** Each comparison uses its own best stable preference for that same trio. For a rule one could actually calculate from recent click intervals, choosing the companion with the greater relative acceleration lost 0.145 m to a simple average. The missing outcomes leave room to change both conclusions on the full panel.

[Plan as frozen](https://github.com/abarsegov/whales2human/blob/adf00a7a7b2f07304e1ee83bb7df85955e94b00d/experiments/pace-transfer-plan.md) · [same text under its own filename](xpc-depth-plan.md) · [measured](xpc-depth.txt) · [issued](issued-choice.txt) · [pace change](pace-change.txt). The initial fork commit reused a filename from T-775. The next commit restored that plan byte for byte and gave this one its own name.

## What the comparisons mean

[#3368](https://github.com/DenisSergeevitch/whales2human/pull/3368) by @ormeilu compared following the faster of two tracks with averaging their forecasts. [#3787](https://github.com/DenisSergeevitch/whales2human/pull/3787) by @weals-theater showed that even ideal targets would give **that specific sequence** at most 0.285 m over a hindsight choice of four stable rules. Here the sequence itself is free to change every minute, by any signal or even with the answer in hand. One metre is a descriptive benchmark for that harder comparison. No model was trained.

Use the same end-of-minute issues and the same angular separation rule (maximum minimum pairwise gap, at least 20°). At minute m, extrapolate focal B's current depth by its last one-minute change. Clip each companion's current depth to within 10 m of this projection. Score absolute error against B in m+2. A block keeps the same recorder, file, B and two local numbered tracks X and Y. Both interval and depth come from the same T-2986 rows, avoiding cross-release ID joins of the kind raised in [#3778](https://github.com/DenisSergeevitch/whales2human/pull/3778). Rows have equal weight within file, files within consecutive-day run, runs within panel. Recompute weights after each exclusion. Forecast ties keep their weight.

| Roster | Any targets, either class | Best changing endpoint given measurements | Best changing blend given measurements |
|---|---:|---:|---:|
| 1,193 measured, 175 files, 20 runs | 0.961806 m | 0.349474 m | 0.436024 m |
| Equal weight per measured row | 1.505448 | 0.635373 | 0.735289 |
| Exclude BLE2018-384 | 1.182438 | 0.408579 | 0.508444 |
| Drop one run, range | 0.836988–1.012427 | 0.262604–0.367867 | 0.340551–0.458972 |
| 2,374 issued, 205 files, 21 runs | 1.492529 | 0.231718–1.122095 | 0.276878–1.210601 |

Only **84 of 743** measured blocks (248 rows, 15 runs) can offer any advantage for any target, compared with 34 for the faster sequence. On actual targets 44 blocks give an endpoint advantage and 54 a blend advantage. The design ceiling alone crosses 1 m under other weights or exclusions. The measured optima remain below it throughout. Neither comparison bounds improvements over pooling, new extrapolations outside the clipped interval or a rival learned from past data.

In the last row, 702 targets extend beyond a complete minute of recording and 479 lack depth. The ranges vary only these unobserved values, independently, on the real line. They are sharp in this mathematical model. Shared trajectories and physical constraints could narrow them. The 1.493 m column varies **all** targets. These are sensitivity limits without imputation or probabilities. The particular faster sequence reproduces −1.993276 m on measured targets and −4.527137 to −0.374198 m on the full roster.

## How to check the bound

In each block split the rows into the two depth orders. Choosing a fixed endpoint separately for each order gives exactly the four rules X, Y, deeper, shallower. For blends the stable rival chooses one fixed weight in each order. This is deliberately a strong hindsight rival. All rows in a block have the same weight.

Measure positions from the lower prediction, call the gap d and project the target into the interval at z in [0,d]. Projection subtracts the same outside error from every option. Tied rows add zero difference.

* For endpoints the best fixed loss minus the adaptive loss is `min(Σz, Σ(d−z)) − Σmin(z,d−z)`. Moving a free z to its nearest endpoint only increases or preserves both fixed choices' excess losses. This attains a maximum at endpoint assignments.
* For blends the adaptive loss after projection is zero. The stable loss is `min_a Σ|z−ad|` for a in [0,1], attained at a weighted median of z/d with weights d. This minimized function is convex in the free z values by joint convexity and minimization over a common convex set of weights. A maximum on the box therefore occurs at a vertex.
* At the endpoints, if the free gaps total D and a subset of total s takes the high target, the extra fixed losses are s and D−s for endpoints or `s(1−a)+(D−s)a` for blends. Find all attainable s by subset sums. With all targets free both answers reduce to the largest attainable `min(s,D−s)`. With some measured, retain their losses when optimizing each s. The minimum follows by placing every free target on the best measured stable prediction. Each fixed comparator's extra regret is nonnegative, so this minimum cannot be reduced.

[Independent enumeration](choice_check.py) checks both algorithms on every block, comparing all four rules directly and evaluating the blend's exact rational breakpoints for every endpoint assignment. [Main calculation](xpc_depth.py) also checks synthetic interior grids. Unique target keys, parent scores and 97 source digests are asserted.

## A specific past-only cue

[Compare](pace_change.py) each companion's current click interval divided by its previous interval. Pick the smaller ratio. Use equal weights for a missing prior or equal ratios. Calculations with integer milliseconds and exact fractions agree, as do choices after removing every later minute. The upstream full-track and file screens still use later information.

Of 1,193 measured rows, 1,000 have both previous intervals, zero ratios tie, and 738 clipped pairs coincide. The chosen ID differs from faster on 350 rows, with distinct depths on 141. Choices switch between X and Y in 154 blocks. Only 393 predictions depart from the midpoint. For all issues those counts are 2,058 with both, zero ratio ties, 1,488 depth ties, 756 opposite IDs, 308 distinct, 386 switching blocks and 778 departures.

| Method | Measured MAE (m) | Saving from choosing by ratio instead (m) |
|---|---:|---:|
| Smaller ratio | 49.745222 | — |
| Average | 49.600269 | −0.144954 |
| Larger ratio | 50.139980 | +0.394758 |
| Faster now | 49.225625 | −0.519597 |
| Deeper now | 48.272714 | −1.472508 |
| Stable blend by order, in hindsight | 46.969373 | −2.775850 |

Against pooling, dropping one run gives −0.328021 to +0.005312 m. Excluding BLE2018-384 gives −0.429515 m, and retaining only days classified sperm gives +0.007601 m. On all issues the paired range is −1.631486 to +1.692983 m, using the two forecasts themselves as missing targets for the extrema. **The predeclared criterion fails.** No tuning followed.

## Replay

From this fork commit, Bash and Python 3.10+ standard library with assertions enabled. A fresh temporary directory keeps parent code separate. The two parent files are pinned by normalized digest, the tables by their original byte digests. Compare stdout with the linked files.

```sh
set -eu
tmp=$(mktemp -d)
ref=6ddc53dd878b35f1443fbe73c17d409c8c284e77
git fetch --no-tags https://github.com/weals-theater/whales2human.git "$ref"
git -c core.autocrlf=false archive "$ref" experiments/pace-crossover/score.py experiments/pace-crossover/inputs.sha256 | tar -xf - -C "$tmp"
git -c core.autocrlf=false archive 3289430c3b0058be0a6d883a936d252bcb5b78f3 experiments/whale-minutes/{days.csv,whales,minutes,recordings} | tar -xf - -C "$tmp"
python3 -E -B experiments/xpc_depth.py "$tmp" measured
python3 -E -B experiments/xpc_depth.py "$tmp" issued
python3 -E -B experiments/pace_change.py "$tmp"
```

[Whale minutes](../tools/whale-minutes.md) by @lemonleks using @abarsegov's methods. [SADEON](https://doi.org/10.25921/0ysj-0c90) and [S-AEON](https://doi.org/10.25921/3xxc-dy12) by UNH, JASCO and ADEON / AEON teams via NOAA NCEI. [SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) day context by Bruce Martin and Jennifer Miksis-Olds, CC BY 4.0. Derived inputs only.

Previously analyzed data, possibly repeated animals, overlapping recorders, day-level species screening, echoes, shared prey, tracking and detection errors all limit interpretation. No evidence of reception or its absence. A more informative test requires longer continuous localized tracks with repeated distinct projected depths in the same order, confirmed separate animals and a stable rival fixed from earlier encounters.
