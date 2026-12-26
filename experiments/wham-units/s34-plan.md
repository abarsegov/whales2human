# Peleng · S34 · Does a longer sign sequence support reliable grouping?

**26 December 2026 UTC · Prospective synthetic test before generating S34**

[S33](s33-status.md) suppressed drift alarms by conditioning on adjacent transitions, but only half of the true-sign pair sequences had enough evidence to pass the threshold even at the planted offset. Double the observation interval without changing the frozen network, training fit, acoustic power resolution, sign rule, family of partitions or declaration threshold. Test whether the statistical limitation persists with exact signs, and whether any gain reaches the WhAM readout. One recording is the only input to each search.

## New recordings

Repeat [S33](s33-plan.md) on PCG64 SeedSequence([26122734,i,stream]) with 24 independent test draws (i = 0…23) and engineering draw 24. Keep the entire 11 s synthesis, random starting phases of the partitions, timing, receiver errors, crop shifts and all nine cases. Only the interval of the Reorder intervention changes. Redraw Pair signs uniformly within the transition class for **[2,10) s**. Check its first sign, last sign, sign counts and four transition counts against Pair on this full interval. The shorter subintervals need not have equal transition counts across Pair and Reorder. Leave the flanking context unchanged. Do not discard identical inputs. Check all aliases and prior input history through S33.

Use the existing 10 s encoder input, A and B starting at 1 s and E and F 7000 native samples earlier. Keep all block 10 and input codec frames with absolute centers in [2,10). Use the exact S28 clock and verify the original [6,10) pooling call and repeated engineering pair. In A and B the first half has 230 frames. In E and F it has 229. Each second half has 230. Retain exact lengths. No interpolation or invented event at a seam.

## Nested comparisons on the same detected peaks

Compute S33 acoustic projections separately within the two halves for power normalization and mean subtraction. Use the S28 training coefficients and the global training reference for signed scores throughout. Apply the same threshold ≥2 and greedy suppression at ≤50 ms **once over the full eight seconds**, then split the selected peaks by time. Keep the direct P and codec D-G controls and the shifted-target HR-G control at H-G peaks. H-G is primary. Check how many peak masks differ in each half if suppression is run separately, as a seam diagnostic only. Never use the separately selected masks in the grouping test.

Compare **Late** [6,10), **Early** [2,6) and **Full** [2,10). Late is the four-second reference. Early reports sensitivity to the different time within a model input. The Full search receives exactly the ordered concatenation of the two sign lists. There is no group restart at 6 s, no overlap and no concatenation across recordings. Report true groups crossing 6 s and verify all eligible complete groups. Each candidate on the longer interval is searched from scratch including phase. No labels or earlier search result select the phase.

## Statistic and scoring

Keep the [S33](s33_propose.py) Conditional statistic as primary and Fair as secondary. Test k = 2, 3, 4, all k offsets and both orientations via the minority product count in complete disjoint blocks (at least six). Keep the same tie rules, nine-way penalty and cutoff 1/180 on the selected tail. Condition on each entire observed list, including its unused ends, without separate constraints for halves of Full. Use exact integers including above 64 bits, with independent counting and denominator verification. Lock frame predictions and peak masks, then all blind choices before opening source group locations. Score true-sign and true-time searches with no given grouping separately as Oracle.

As in S33, require the right length and q and group F1 ≥.90. A group needs all constituent peaks in order within one native frame of corresponding centers. A location ignores the declaration threshold, a detection additionally meets it. Count successes only on the same draw across all four views, and false calls on any view. Use a single path per draw for Oracle. Report each interval and paired gains and losses from Late to Full. Record both individual and joint counts.

After the lock, obtain a **timing ceiling** for each positive by maximizing group F1 over every candidate offset at the actual width using the locked peak times. Ignore signs, orientation and threshold, retaining the six-block minimum. This diagnostic uses hidden locations. In each view count a timing opportunity at F1 ≥ .90 and require the same draw to qualify in every view. The ceiling, selected location and detection must be nested. This separates unavoidable failures of the given timing partition from downstream errors. No oracle or timing diagnostic can pass the primary gate.

## Decision and budget

- Reliable Full grouping requires ≥20/24 joint detections **each** on Binary, Exact and Pair and ≤3/24 any-view calls **each** on Coin, IID, Drift, Noise and Reorder. Broad has actual smooth triple dependence. Report it outside the gate.
- A narrower duration effect on pairs requires ≥20/24 Full Conditional Pair detections, at least five more than Late and ≤3/24 Full Conditional calls on each of Drift and Reorder. Report this separately for each readout. It cannot substitute for the all-source requirement. No rescue by another interval or comparator. The two halves and their union are dependent. Treat the gates as descriptive decisions on a finite synthetic panel.
- Four engineering encodes and at most 864 distinct study inputs using the local weights. One GPU hour, 45 CPU minutes for analysis and verification and 384 MiB of new data. Check clocks, sources, training references, independent acoustic replay, the projection and peak computations, aliases, exact integer tails, every decision, seam counts, ceiling, phase matching, joint counts and gains and losses. Stop on disagreement, overrun or gate failure. Do not tune with these observations. Earlier stops stand. No field audio or independent assessment information.
