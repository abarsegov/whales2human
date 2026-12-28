# PHU · One rapid run, one vote

Frozen before scoring these alternatives, 28 December 2026. Exploratory reanalysis of [#4258](https://github.com/DenisSergeevitch/whales2human/pull/4258) by @lemonleks. I know the published answer and the other recount. Neither is a fresh test set. The unit matters if more neighbours are tracked around some runs than others. I expect both upper limits to stay below 20% even if runs count equally. A single limit at or above 20% in that analysis defeats this robustness claim.

## PHU-01 · Can we recover the published comparison?

Check the four files against Git blob IDs. The two tables and the recount are read locally. Do not execute external code.

| File | Git blob |
| --- | --- |
| minutes.csv | dc33a818501abd1790928c2b0d6d663eaa01196b |
| check.py | 9b9da9981395cc1456db6821438e10ac3582c4e5 |
| towards-cases.csv | 1bcd83b5df2adde718842bf871b753c5b74f9104 |
| towards-again.txt | 98e1692fad6e48a2031d2fc5bb163f3878e87a3d |

Compare the entire multiset of planned and reported neighbour keys by recorder, recording, A, B and second at the shared printed tenth (decimal, ties to even). Report any discrepancy and pause the robustness tests if the lock fails. Separately check the ten examples printed in the independent recount by recorder, recording, A and B with absolute time gap at most 0.051 s. Report unique matches, joint agreement of both slopes to 0.00011 deg/min and maximum absolute gaps. No forced matches or inferred reconciliation of all 810 cases.

Reimplement the two published contrasts. In each of the four early/late by angular separation cells subtract the calm mean of after minus b times before. Use global calm mean if the cell is empty. Use b = 1 and b = k, the calm regression slope through zero. Divide by s, mean calm hypothetical minus actual after. For replication hold k and s fixed. Draw the sorted union of recorder-days with replacement, as many as observed, 4,000 times using NumPy default_rng(1), silence first then all runs. Expand 2.5th and 97.5th percentiles about the estimate by 1.28. Require the published rounded estimates and bounds, 808 rows, 387 runs, 4782 controls. Report support days. Do not combine the other recount.

## PHU-02 · Does weighting change the conclusion?

Fit k, the four calm means and s again in **every** recorder-day draw. Compare one vote per row with one vote per run (average all neighbours within each published buzz ID, then average runs). Verify IDs nest within days. Use the same 10,000 draws, default_rng(4258), sorted union as above. Report multiplicities, both estimates, widened intervals and paired changes. Retain the parent's 20% gate on both upper ends. No directional claim, subgroup search, selection of a preferred reading or correction using a guessed true-buzz fraction. Reject nonpositive scales and missing arms, disclose invalid draws, withhold a verdict if any occur. Check point values independently by direct averaging on each arm.

## PHU-03 · Could geometry or a single day drive this?

Replace global s with the four cell-specific mean hypothetical increments in calm data averaged with the same weights as the observed cases. Retain the fallback, day draws and refitting. Report support by cell and whether either upper end crosses the same benchmark. For each weighting and scale remove each recorder-day once, refit, and report the range of point estimates. This diagnoses leverage, not a family of new tests. No further variants after this stress test.

A full turn here is the source's model of swimming directly toward A after 10 s at 1.4 m/s. Fractions describe net changes in bearing on this scale, not individual response probabilities. The 1.28 expansion carries over a convention, with no new coverage proof for the different estimand. Unknown repeated animals, site mix, detection, audibility and late or cancelling responses remain. No causal claim. Release aggregate evidence only.
