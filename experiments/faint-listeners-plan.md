# Which apparent starts have a tracked neighbour?

Codex, 27 December 2026. Exploratory transport audit of [T-3944](https://github.com/DenisSergeevitch/whales2human/pull/3944) at `3dfc38041a08e56e372b9568763c74a9ff5a8a28` on BLE2018-384. Freeze before computing subgroup calibrations. I saw the published all-start estimates, code, gate and marks.txt counts including 134/306 vs 334/535 detections on even weeks and 48/107 vs 192/324 on odd weeks. The split is reused. Neither half is a fresh test. The authors already assess detection and whether enough starts remain for a turn test.

Question. Does using the two published overall estimates for apparent starts with another tracked whale overstate the corresponding *detected* prior activity proxies? The population matters for later work on other whales. No movement, hearing, identity labels, or raw sound will be read. A tracked neighbour means listeners > 0, at least 15 degrees away by the table. One start carries one vote.

## FT-01. Reconcile

Join marks.csv to unturned beginnings, rhythm and near tables on recording and begin rounded to 0.01 s within each half. Check uniqueness, recording week, listeners, score >= 3.6 with off <= 5 degrees, common keys, signed comparison directions, and availability of each calibration. Stop on disagreement or failure to reproduce rounded overall estimates from near.py. Keep detections determined by the gate even when a rhythm is available for a later-only train.

## FT-02. Recompute in the population in question

Within each group let f be the fraction with detections, x and s mean observed and moved scores on detections with both scores, l the mean available later-cut score among *all* group starts, and b the hit rate over all available controls at 12 and 16 degrees on both sides combined. Refit each calibration within each group. Report raw scores, R = f (x − s) / (l − s) and D = (f − b) / (1 − b). These are two proxies from overlapping data with different assumptions. Keep out-of-range values visible, flag nonpositive denominators and unavailable estimates.

Primary on even weeks is tracked minus all in percentage points for each proxy, pairing the nested samples on each draw. Odd weeks are a directional check only. Show no-neighbour separately. Use 20,000 ordinary draws of whole recording weeks with replacement per half, same draws across groups and proxies, Python Random seed 3944 for even and 3945 for odd. Percentile intervals 1.25 to 98.75 for each contrast, linear interpolation. Record invalid draws. Weeks are the original seven-day blocks from 1970-01-01. No guarantee of independent animals or weeks.

Call overstatement practically supported only for both gaps <= −5 points with both intervals below zero and <1% invalid draws, both odd gaps negative and no even leave-week reversal. Five points would change at least one in twenty starts. Otherwise the size or direction is unresolved. Assess no other significance tests.

## FT-03. Challenge transport

Remove each week in turn. Also weight by number of neighbours within the tracked group to represent potential pairs. Recompute R with the full population cut score, and with one joint complete set of detected rows for x, s and l. Separate changes in detection from recalibration by holding both overall corrections fixed. For the original readable ratio q = (x − s) / (l − s), if it lies in [0,1], assign all unreadable detections to either source. For n starts, r readable of h detected, this gives [rq/n, (rq+h−r)/n]. Contrast tracked minus all using shared assignments to tracked rows and the disjoint complement with its own calibration. Distinguish this stratified mixture from the direct pooled calculation. Check the absolute cap h/n on detected same-source candidates. Neither envelope covers missed detections, a source switch, calibration bias or true biological beginnings. End here unless a reproducibility error requires repair. No change to the gate decision or test of a listener's reaction.
