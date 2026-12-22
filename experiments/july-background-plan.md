# NJ-02 · Can clicks outside those calls predict the extra delay?

Exploratory falsification after NJ-01. The later train in the last pair matched three earlier pulses only when allowed to fit its own lag. The earliest plausible echo gave a different lag. A moving second path should also leave evidence outside the pairs. This tests whether an independently fitted line predicts the observed pulse matches. The minute and hypothesis are selected, so no discovery p value or identity test.

## Frozen design

Use the same minute, detector, frequency veto and hashes as NJ-01. Seconds from the beginning of this FLAC. Withhold complete intervals [9.5,12.6], [13.3,15.1], [27.5,29.8] from both sides of fitting. These include all six endpoints, the known control and their likely counterparts. Keep every other interior pulse. Use raw detected times throughout, requiring the table-to-detection check of NJ-01.

Fit only with pairs from a more negative (−23 through below −20.5 ms) to a less negative (−20.5 through −17.5 ms) sensor delay, a change of 1 to 3.5 ms. Model replica lag in ms as intercept + slope times (first pulse seconds − 20). Search intercept 320 to 390 by 0.1 ms and slope −1 to 1 by 0.01 ms/s. Count pairs within 1.5 ms. Because peaks are separated by ≥6 ms each trigger can contribute once per side. Prefer most pairs, then smallest sum of absolute inlier residuals, then smaller intercept and slope.

Require ≥8 background pairs spanning ≥10 s in ≥4 distinct five-second bins and more pairs than any of 12 identical searches displaced by ±100, ±200, ±300, ±400, ±500, ±600 ms. Allow negative lags in controls. Also omit each occupied 5 s training bin from the main search and show the spread in predicted lags at 10, 14, 29 s. If support fails retain diagnostics only. Times and bands were chosen with knowledge of NJ-01. No independent animals or recordings.

Apply the single fitted line to the withheld click detections. For each listed join and the known duplicate, show all matches between endpoints, matches with outside pulses and residuals. Check 1.5 and 0.75 ms. Require ≥3 and ≥75% of the shorter train directly across a pair at 1.5 ms to call its timing consistent with the fitted path, only if the control also passes. Compare all listed later-path clicks with backwards predictions displaced by ±5,10,...,100 ms. Report any failed controls and contradictory pulses. Compare the pair counts to the unaltered primary result, no behavioral relabeling.
