# Peleng · S35 · Which part of the S34 comparison loses the triple rule?

**26 December 2026 UTC · Retrospective diagnostic specified before computing the new breakdown**

[S34](s34-status.md) has already been evaluated. We know that H-G recovered 22/24 Full Binary and 0/24 Full Exact draws under the conditional rule. The H-G timing ceiling was 24 on both. This analysis can explain that gap on these records only. It supplies no fresh test, training, threshold selection, deployment decision or field claim. S34 remains stopped for WhAM.

## Frozen observations

Use only S34 Full [2,10) and its locked tracks, source law, aggregate and per-record results. Use all 24 draws, views A, B, E, F and readouts H-G (primary), HR-G, D-G and P. **Triple** pairs Binary (F, fixed absolute contrast .9/√3) with Exact (V, uniform absolute contrast on [0,.9]). **Random** pairs Coin with IID in the same order, without a planted partition. Times, mark signs, local carrier phases, gain, receiver errors and power on the pulse support are shared within each pair. Each timing mask and each signed score comes from a separate encoding of a complete 10 s waveform. Do not merge views.

For every peak, match at most one source event within one native frame inclusive as in S34. Count missed and extra peaks. For corresponding events use the variable member's true absolute mark even when reporting fixed-record errors. Split [0,.9] into three equal-width bands Low [0,.30), Mid [.30,.60) and High [.60,.90]. These are diagnostic strata. Report errors among matched signs by band with denominators, as well as coverage. Pool only as descriptive counts. Count draws with more low-band errors under V than F over the same four views. Do not infer independent replication from pulses or views.

## Two crossed inputs and three label-assisted diagnostics

Run the unchanged S34 exact Conditional search (nine partitions, minimum six complete blocks, 1/180 tail, group F1 ≥ .90 with correct q). The first letter gives the retained peaks, the second the signed score at those very frames. For each draw, arm, panel and view run all seven rows.

| Row | Time list | Sign list |
|---|---|---|
| FF | F | F, original |
| VV | V | V, original |
| VF | V | F sampled at V's frames |
| FV | F | V sampled at F's frames |
| Low | V | V with true signs supplied only at matched Low pulses |
| Other | V | V with true signs supplied only at matched Mid and High pulses |
| All | V | V with true signs supplied at every matched pulse |

No re-peaking or nearest alternative score lookup. Unmatched peaks keep V signs in the three correction diagnostics. Do not insert missing events. The crossed lists are artificial combinations that need a second signal. The three correction lists require true times, magnitudes and signs. None is a proposed blind estimator.

Report timing, location and detection jointly across all four views of a draw, plus separate view counts, and any-view calls on Random. Match both original rows against their archived results including exact conditional numerators. For Triple classify each view exactly once, in this order. If no length-three phase attains F1 ≥ .90, classify as timing. If none of those phases has the right majority product, classify as orientation. If none with the right orientation passes the threshold, classify as evidence. If at least one passes but the chosen candidate is not a detection, classify as competition. Otherwise count a hit. These are diagnostics on eligible candidates using true groups after the original lock.

## Product errors and equal-size reference

On VV Triple count groups fully matched to three consecutive peaks. Report how many have 0, 1, 2 or 3 wrong signs. Only odd error counts reverse a true product. Compare the number of wrong products left after Low or Other. Also compute the **exact expected** number remaining under uniform random correction of K of the M matched signs without replacement, where K is the number of matched Low events in that record. For a group with r wrong signs, corrected wrong signs J have the hypergeometric law with population M, successes r and sample size K. Sum Pr(r − J is odd) over complete groups. This controls the number of revealed labels for the product diagnostic only. Report the number of draws for which Low leaves fewer wrong products than that expectation, summed over the four views. Correcting an error can expose a previously cancelled error.

## Stop and checks

Report all rows. No test of a new positive claim or search for an optimal cutoff on this archive. Any independent mechanistic confirmation would need fresh signals. Fail closed on mismatched hashes, reproduction failure or arithmetic disagreement. Require agreement with the independent S34 integer counter, peak-to-event reconstruction, full decisions, failure decomposition, oracle corrections and error totals. Check the expectation against small exhaustive draws. Allow no model execution, up to 30 CPU minutes for analysis and checks and 192 MiB new data. No field or external assessment material. All prior stops stand.