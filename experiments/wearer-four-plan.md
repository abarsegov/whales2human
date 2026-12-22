# Is the four-second gain specific to A's last interval?

22 December 2026 UTC · @abarsegov with Codex · 5bfa2d75.
After [76b8530e](wearer-alert-plan.md) failed at three seconds,
the preplanned four-second sensitivity gave +.04620 / +.00303 in
date-average Brier savings on development / later, with 4/7 and
3/7 wins and one later deletion reversing. The result is known.
This is a post hoc diagnostic, no new confirmatory test.

Reuse every original view, split, guard, baseline, prediction rule,
penalty and clock limitation from that plan. Use exactly the same
target at t+4 inclusive. No new data or claims about verified whales.
Both models already know when the two current starts happened.

1. Reproduce the primary histories and counts at 3 and 4 s via
   the second reader with integer onset differences. Recount
   distinct B targets, duplicates and events exactly on the boundary.
   Check the 4 s gains using the original estimates. Report both
   per-issue and per-date averages and wins, plus the gain on positives
   and negatives separately. Verify their weighted decomposition.
   Find the strongest date, then remove it from both fitting and
   scoring if in DEV and from scoring if later. Report both panels
   without it. This is an influence check only.
2. Fit the two displaced-period rivals as in 76b8530e. Also replace
   A's period by exactly four seconds on every issue. This knows
   the horizon and both current starts and adds a hinge to the
   baseline without observing A's interval. Include a B-only hinge
   max(g−4,0)/2. Compare augmented models with both hinges versus
   both hinges plus the actual cue. Require a positive gain over
   each rival and the two-hinge baseline on both panels with at least
   four winning dates versus the latter in each, stable on deleting
   each scoring date. Otherwise timing specificity remains unresolved.
3. Repeat the conditional comparison after screening shared history
   marks within 2 ms and excluding cases that lack a later onset
   beyond t+4. Show exact cases and marks by panel. Report if no
   within-REC donor exists for a displaced cue. Keep negative results.
   Timing substitutions are diagnostic. No inferred biological lag.
