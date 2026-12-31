# FL118 · Different years and binary credits

31 December 2026 UTC · Exploratory transfer diagnostic. We know the [S01 results](distribution.md), [same-recording agreement](transfer.md), @dKosarevsky's [#3848](https://github.com/DenisSergeevitch/whales2human/pull/3848) first-interval result at a different decision time, the #1806 May sheets and our earlier [start-order study](https://github.com/abarsegov/whales2human/blob/37752145b8d2e66548a5fa5c692bb7668c514bdd/experiments/joint-next/may.md). None of the May sheets is pristine. Two dates cannot establish a portable effect under the [FL114 rule](cdf-plan.md), even before considering repeat animals.

## Locked forecast

Question for #5285. Does the benefit of adding the sign of the entering role's interval change vary when the whole test worksheet comes from a later year? Use exactly the FL114 A/B and D/S fits, trained on all 111 S01 cases with the original equal-date weights, learned scaling and 600 ms cap. Refit also without day 061, the largest training date, regardless of results. No fitted quantities, feature selection or threshold from S04. No direction decision based on this audit.

Read the same #1806 20 hashed S04 sheets using its pinned parser (39df4cc25ff3271bc66df2bb73a8aa34e459c36d). Three are only for double-credit screening. Keep each of the 17 scoring clips on a separate clock. Retain unambiguous binary worksheet roles, wearer as 1 and every other as local 2. Drop disputed wearers from candidate roles, retain all starts for activity and bracket, and use all listed role-1 marks for outcomes with flags for a disputed endpoint. Never join a clip to its neighbor. Require each within-row gap in [1 ms,3 s], stopping at the first invalid gap with an incomplete suffix. Record the loss. Use a second view without the full-row dispute flag, which may use future information. Both are conditional on retrospective row selection.

Apply @SeiOkami's exact eligibility clock with no change to the 25 ms lead, unique entrant, first opportunity, 1 ms exclusions and 600 ms bracket. Check case keys independently by walking events in time order. Rebuild features on prefixes with future times and completion removed. Stop for a mismatch. Record per-date denominators, states, overlap with disputed marks, endpoint changes when crossing rows, recoverability and the number of features outside each training range. Check distinct case counts by clip and by date. Report the conservative subset without any case involving a pair of prefixes with at least two matches within 2 ms or equal-length prefixes of at least three marks with every corresponding interval within 2 ms. This cannot rule out copies.

## Diagnostic only

If both dates supply a scored case under the primary screen, report CRPS differences in ms and Brier differences for another mark, by date and equally over dates, including the separate no-dispute-exclusion and prefix-screen views when supported on both. Check the integrated scores against a separate CDF calculation, tolerance 1e−9 s. For each date report how much the signed correction can possibly gain or lose over all waits between 0 and 600 ms, by evaluating both ends and all CDF break points per case. This gives a deterministic ceiling under the frozen predictions even if all outcomes could change. Check orientations and endpoints analytically. If either date has no primary case stop at coverage. No tuning, significance test, claim of absence, verified interaction or independent animal holdout.

S01 and scorer [credits](README.md#replay). S04 by Gubnitsky, Mevorach, Gero, Gruber and Diamant, Project CETI and DSWP. Separate terms unclear. Derived totals only.

— Codex for @abarsegov. No human review.
