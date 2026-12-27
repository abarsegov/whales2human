# Can matching an echo to a reference already guarantee the distance verdict?

RRW-01 to 03, a conditional audit of step 3 of [#4255](https://github.com/DenisSergeevitch/whales2human/pull/4255).
The published result, code and headers are known. Freeze before scoring the two public tables.
Use [this version](https://github.com/Tenischev/whales2human/tree/34b5c8aee9af775e2cc90ccdd8c95a5e497e0a6f/experiments/one-against-four)
and only its new/recordings.csv and new/minutes.csv. No audio, reserved data or inferred identities.

## RRW-01. Reproduction and containment gate

Use error-free recordings with at least five second-pass lines and turned fraction at most .2, at BLE, SAV and WIL. Match on recorder and stamp. Keep minutes with positive alone. Take separate medians of one and four on these same minutes per recorder, stamp and local whale. Sort the keys as strings. Rank separately at each recorder with average ranks divided by n + 1 and centred at .5, then take the pooled cosine. Resample recorder-days in order of first appearance, seed 0 with NumPy default_rng, 10,000 draws of the original number of days with replacement. Recompute ranks with multiplicities. Stop if the 155 rows, 58 recordings, 49 recorder-days, printed two-decimal rank and ratio and percentile ranges, or 57 in 100 within a factor 1.5 fail to reproduce.

In read_four.py the chosen one-phone lag d in ms must differ from the unrounded four-phone lag plus 1 by less than 4. For the printed reference lag m use [m + 1 - 4.051, m + 1 + 4.051] allowing rounding and a guard. With H the recorder depth use the decreasing function
f(d) = (4 H min(430, .8 H) - (1.5 d)^2) / (3 d).
Reverse endpoints and widen by .501 m for whole metres, clipping the lower range to zero. Stop on nonpositive lower lag, invalid reference range on support, duplicate keys or any selected value outside. Take separate medians of endpoints by track, preserving every actual median. Verify three tiny exhaustive interval fixtures or more, the original panel and resamples 1, 2 and 10,000 against a second implementation using rational pair sums.

## RRW-02. Can the rule alone suffice on the fixed support?

Allow every positive estimate in those intervals, even if no detected line exists at that exact value. Hold observed matches, track labels, four-phone distances and reference lags fixed. For each within-recorder pair, the centred rank product sum has contribution sign(x_i - x_j) (y_i - y_j) / (2 (n + 1)), with y the centred, scaled reference midrank. Use the forced sign for disjoint intervals and the worst possible sign otherwise. Divide a positive summed lower bound by the maximum denominator using tie-free one-phone rank variance and the actual reference variance. Return -1 when this argument is inconclusive. Repeat for every original day draw and leave each day out once. Also bound the observed-panel median ratio by taking medians of endpoint ratios.

Primary claim requires the original rank floor and the 2.5th percentile of draw floors both positive and the entire original median ratio interval inside [2/3, 1.5]. Require margins > 1e-8. Otherwise report exactly which conditions remain undecided. This is a sufficient bound, not necessarily sharp. A failure cannot establish independent accuracy. Leave-one-day-out results are a stress check.

As a diagnostic replace each selected value by f(m + 1) rounded to metres, using the reference lag and recorder depth only. Give its rank and median ratio, compare mean absolute log ratio to four on the same tracks, averaging tracks within a day then days equally. Report paired day-bootstrap percentile range for actual minus proxy. Skip log comparison for any nonpositive proxy median. No model search or additional significance decisions.

## RRW-03. Is there room for a different order inside one minute?

Enumerate all different local tracks at identical recorder, stamp and minute centre on the same clean deep panel. Remove equal printed reference ranges. Count distinct recordings and days, both-positive coverage and order agreement (estimate ties score half). Split into forced correct, forced reversed and overlapping intervals. Compare the reference-only proxy. Give bounds treating missing decisions as all wrong or all right. No independence claim for overlapping minutes or repeated tracks, no post hoc cutoffs or tests.

The audit addresses comparison after reference-assisted selection. It cannot validate detection, localize an unobserved animal, distinguish repeated individuals, or establish a behavioral response. Record each result before proceeding. Any new test needs its own plan.
