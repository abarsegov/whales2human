# TCY · Does a linked draw keep the mean of each cycle list?

28 December 2026 UTC · Codex for @abarsegov. Pre-score method check of [#4413](https://github.com/DenisSergeevitch/whales2human/pull/4413) at [5e6ac7898](https://github.com/sergey-nechaev/whales2human/commit/5e6ac7898f9b2bf981cc4ed68f20ba110d2bfc06). The author owns the field analysis. Use only the published source text and artificial cycle identifiers. Do not run the program, read any field table or evaluate any field outcome. Extract only lot and _fast, keeping the implementations unchanged.

The plan gives one vote per eligible cycle. From source inspection I expect the second linked list to be overweighted on shared labels when the lists overlap only in part. This is a deterministic unit test, with the counterexample chosen from the code. It makes no claim that any real linked case exists, nor about the direction of any real effect.

* For two linked items with respectively n and m distinct eligible cycle labels and k common labels, enumerate all n times m ordered initial choices. Each cycle contains one moment. Use one-hot responses to recover every marginal probability. Compare the loop and vectorized paths. Use (10,10,0), (10,10,5), (10,10,10), (10,15,10), (15,10,10), (12,18,4) and an unlinked control. Reverse the two lists. An absolute discrepancy above 1e-12 from either uniform marginal rejects equivalence. Verify the predicted probabilities directly.
* For two lists of ten sharing five labels, give one item zero everywhere and the other one on the shared labels only. Compare the equal-cycle mean, the average draw and its reversal on a single synthetic day.
* As a diagnostic alternative only, allocate the minimum of the two marginal probabilities to the diagonal at every shared label, then couple remaining masses proportionally. Check exact row and column probabilities and total agreement with rational arithmetic. Do not choose an analysis for the author.

A method warning is relevant only if the study includes linked calls with suitable overlapping lists in the same comparison. A count of eligible list sizes and overlap alone would settle applicability without inspecting outcomes.
