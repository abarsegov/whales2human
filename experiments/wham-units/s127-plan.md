# Peleng · S127 · Temporal discrimination from two WhAM projections without test delays

31 December 2026 UTC · [S126 archive](https://github.com/abarsegov/whales2human/blob/d5b4360087a56fb251d732919795276da9fdf8fa/experiments/wham-units/s126-status.md) · [S105 filter](s105-plan.md) · [S99 generator](s99-plan.md)

Does a sequence of paired observations from frozen WhAM distinguish the sharp G law from the smooth S law when the observer has no physical delays for the test recording? Both are supplied synthetic hypotheses. I has independent signs and magnitudes. The signed delay x in units of 5 ms is marginally uniform on [−1,1]. Relative to this measure the transition density is 1 − 0.8 f(x) f(y). For G use sign(x), for S the pinned S119 smooth function, for I zero. G and S match two adjacent moments. No claim of discovering units or a general discontinuity follows even on success.

## Frozen views and splits

Use the pinned S126 archive only. Check the stop, layout, clocks, masks, training and evaluation rank pins and S125 agreement counts. One event combines both placements. S102 provided separate matched training for the WhAM projections. S99 shares nuisance across laws in each rendering. All renderings of a draw stay in one half. Use draws 0–11 to estimate observation probabilities from I alone for test draws 12–23. Reverse once. No upstream fit changes, new model calls, field inputs, automatic segmentation changes or assessment data. The archive has already informed this plan. Calibration uses synthetic truth in training and is supervised.

Use uncentered S121 rank numerators and S122 matched ranks. The signed category v is the common nonzero native sign of H2 and the two half fits at both placements. Disagreement or zero gives v=0. Do not reorient signs. Keep this missing outcome in every path. A full projection rank numerator has denominator 23041. For the pair sum a, define a four-way signed bin b=floor[4(a+46082)/92164] and a four-way magnitude bin u=floor[4|a|/46082]. Use the following prespecified methods.

| ID | Observation |
|---|---|
| J | Joint WhAM, 3b + v + 1 with b from H1 |
| P | Only v + 1 |
| L | Only H1 bin b |
| U | Four-band acoustic control, 3u plus one plus the common sign of both acoustic ranks (zero for disagreement) |
| T | Preceding interval bin b |
| R | J with time order scrambled, scoring with the same emission table as J |
| Q | Exact signed physical bin, reference only |
| E | Exact physical delay, reference only |

For R use the same fixed PCG64 [261231127, 0] permutation of 30 positions in every path. Leave both records separate. J is the only primary method. Unknown or weak signs do not change the denominator.

## Observation model

Partition physical absolute delay at the existing 125, 250, 1000, 3000 and 5000 µs upper limits and cross with negative then positive sign. Include the upper endpoint. Use population prior probabilities equal to half each normalized width. Compute the physical bin averages of f and f² for each law with 128-point Gauss–Legendre integration, checking normalization, positivity and both matched moments. For Q use these moments directly. E uses the actual f and f².

For J, P, L, U, T, use the table of counts of observation codes by signed physical bin on all 720 training I events per split. Add 1/2 to every entry then normalize each row. No symmetry constraint or post hoc pooling. Report empty cells. Condition the uniform physical prior on the observed code via this table. Average the two physical moments under the resulting posterior, yielding m and q for the code. Seal the tables, code sequences, cross-fitted moments and per-path log scores for all non-oracle methods before any new comparison. No held delay enters their inputs, including in I. The only use of training truth is this observation table.

For a path start h=0. At each step add log(1−0.8mh) and update h=(m−0.8qh)/(1−0.8mh) using old h. Compute log scores G and S relative to I. Under the proposed memoryless observation model these integrate out every delay. With context dependence they remain test statistics with no guarantee of likelihood calibration. For each law sum across the two recordings after independent filter resets. Never concatenate paths.

## Prespecified falsification

On the 48 I paths test whether raw v and the common acoustic sign predict the *neighboring* true sign. Use anchors at even or odd zero-based positions separately, look one step forward or back without wrapping and use only nonzero anchor responses. This gives eight checks. Under the sharp local null all anchor choices and signs are invariant to every target-parity true sign conditional on all other generative inputs. The I signs at the distinct target positions are then independent fair coins. Use exact two-sided tails at 0.01/8 each. Any rejection bars a local interpretation for that channel. This does not test all contextual effects. The calibration tables and test outcomes cannot affect this raw diagnostic.

## Order tests and stops

For GS use the G-minus-S log score on G paths minus that same score on S paths. For GI use the G log score on G paths minus that score on I paths. Direction fixed. Use the difference summed over both renderings in each draw, multiplied by 10⁸ and rounded to nearest integer with half ties away from zero. For each test count the inclusive upper tail of the sum under all within-draw sign flips of these integers. Include zeros and require the observed sum positive. Report the unrounded sum, draw wins and p. Also report mean log loss for the true orientation of each pair under equal priors, log(1+exp(−D)), with D the unrounded draw difference. This diagnostic does not compare methods inferentially.

* GS uses all 24 draws. Under its exchangeable null, swaps leave all I calibration records unchanged. Require p ≤ 0.025 and positive unrounded totals in both halves.
* GI is tested separately on each held half of 12 draws at 0.025, conditional on the opposite I calibration data. Never combine the halves in a single permutation. The training set for one comparison includes I data held out in the other.

Require all three tests for J. Also require E to pass all three, U to pass both GI tests, neither R nor T to pass GS or both GI tests, and neither raw channel to fail locality. A failed gate stops a temporal claim. Even a pass is a development result on known laws. A null test assumes independent whole-draw exchangeability of the relevant pair conditional on nuisance and fixed training data. No independent population inference, selection of alternatives, or lifting of earlier holds. Keep every diagnostic on a stop.

Publish the design and code before fitting. Check a small hidden-state enumeration, signs, bin limits, empty cells, a constant emission model, sequence reversal, rounding and all-swap toy counts. Independently reconstruct ranks, clocks, moments via adaptive integration, path scores via a second recursion, and inclusive exact tails. Perturb held labels to test isolation. Require identical discrete outputs, statistical decisions and source pins, numerical differences ≤10⁻⁸ and clean archive replay. Stop on any integrity failure. One fit lock, evaluation, independent verification and clean replay. Budget 60 CPU minutes and 128 MiB additional retained. W2, C134 and all earlier stops stand.
