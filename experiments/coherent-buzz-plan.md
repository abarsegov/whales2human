# COH · Do the locally movable histories fit together?

Frozen 28 December 2026 after [#4261](https://github.com/DenisSergeevitch/whales2human/pull/4261). I know the published T-3839 losses and local support counts. The question left open is whether we can vary adjacency while keeping a single binary series per tag consistent with **every overlapping scored window**. I expect fewer than half of the 101 locally movable rows to survive even the sender-only overlap check. At least 51 survivors would falsify that prediction. Treat this as finite-table combinatorics, not a new outcome test.

## COH-01 · Anchor

Use [the original selector](paired-buzz-clustering/score.py) at upstream 729af985a91b1c223919adc305cbde1bedac50b6 (Git blob d105abef201581e25e7387db3211b62265da0e3d), its pinned S160W input and T-3375 repair. Require row counts 815, 779, 715 for repaired, original and omitted-window versions. Require published numbers of rows in groups with at least two observed cue values for direction, dose and age (719/684/623), then also lag sum (101/94/80). Stop on disagreement. Rebuild each selected six-minute sender word from its original row ID in the chronologically sorted tag. Check the cue, sum, most recent age, mean lag and the receiver's own dose and most recent bit. Do not fit a model or analyse outcomes.

## COH-02 · One timeline

Enumerate all 64 ordered six-bit words. For each selected sender window keep only words with that window's count, latest positive age and integer sum of positive lags. Thus the last flag and mean lag are fixed too. Impose these constraints for **all** rows of one tag together. Windows sharing a minute must agree on its value. Use forward and backward reachability on ordered starts, checking against an independent overlap-pruning implementation with brute-force fixtures. The observed history must always be feasible.

Report how many locally movable rows can have a different adjacency in at least one such stream. Also report the number free without the requirement of a locally observed alternative and distinguish these from the primary subset. Repeat with the same tag's windows as receiver in reverse-direction forecasts, preserving their prior six-minute count and last bit. No future stroke fields enter the support calculations.

## COH-03 · Can changed rows trade places?

With all sender and receiver constraints, require in addition that each direction / dose / age / lag-sum stratum has exactly the observed histogram of adjacency. Seek arbitrary permutations, a superset of single cyclic offsets. For each tag scan feasible words in time order, carrying histogram counts. Merge paths with equal last word and counts, recording the union of changed row indices. Drop over-capacity states. Stop with the previous upper bound if the frontier exceeds 50,000 states for any tag. Validate on small brute-force streams before reading counts. Report movable rows, groups and directions across the three lists. This is a union over possible alternatives. It does not imply simultaneous independent changes.

These are relaxed controls for the **selected** windows. We do not require that other candidate windows stay ineligible, nor any physical feasibility or exchangeability beyond the listed constraints. Zero support would exclude nontrivial rearrangement of these scores subject to the conditions. Nonzero support is an upper bound on opportunities, not a valid randomization test. No post hoc grouping variants or forecast reruns. Publish aggregate information only.
