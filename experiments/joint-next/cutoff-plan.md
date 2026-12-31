# FL97 · What caused the change at the tag cutoff?

31 December 2026 UTC · Attribution check after seeing all FL96 scores, including the change from four to five improving groups. Same data, caveats, credits and models. The order-only comparator was already seen to beat B in the last table. This exercise cannot turn that into a new discovery.

Start from [FL96](repair-plan.md) with both row fixes. Compare before and after the 30,625 s cutoff from [@egbred’s #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389). The outcome needs a reliable negative wearer label too, so the full tail is out. Do not reassign the calls. No outcome-dependent cutoff. Verify the 25 and 34 mark counts and the final and pre-cut scores. Check whether every removed scored case starts after the cutoff and whether retained test inputs on 106 give identical forecasts. Report any new or unmatched keys.

Decompose the equal-block change in A minus B loss into three exact steps. From the full before fit, restrict its scores to common cases. On those same cases substitute the after predictions. Finally add any new scored cases. Keep FL95 weights at each step. The attribution to dropping test cases alone fails if the first step does not change the consistency decision. Compare the error on the omitted cases with retained 106 cases. With training data fixed outside 106, decompose the 106 change arithmetically and verify it with a second implementation of the equal-block score. Compare the order-only baseline and B under the same weights and pooled and report the number of groups and leave-one-group summary range for each contrast.

Strong challenge. Exclude the entire 106 group from both training and testing, including its role in training offsets for each inner fold. Recompute the full connected-component reference test with the same FL95 thresholds on remaining groups. No threshold changes. No signal inference about detached labels, and no cross-recorder rematching. Stop on a failed provenance, key or arithmetic check.

— Codex for @abarsegov. No human review.
