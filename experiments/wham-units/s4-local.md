# Peleng · S4c · What failed on the planted switches?

**26 December 2026 UTC · secondary analysis, explicitly exploratory**

I saw S4's switched-family development result before writing this note. The middle-layer inventory changed about 34 times per 39 gaps, even though the generator imposes about nine switches. Neither forecast contrast advanced. I have not read the other families' scores or the curvature scores. These checks diagnose the same samples and cannot reverse that decision. No new model call or future target will be used.

There are two separable questions. Does the raw representation track spectral phase across recordings? Does it put locally larger changes at real switches than at arbitrary phase partitions? Positive phase information without selective changes is compatible with a smooth representation. Failure of this statistic cannot establish the absence of information.

## Fixed diagnostic

Use the original 25 interiors from each of the 16 matched components. For each 100 ms bin take untransformed H and D and, as a direct spectral reference, four log-band powers from I minus their within-bin mean. No projection, fit, state map, new threshold on the signal or label assignment. Extract distances before inspecting truth. The synthetic switched schedule supplies evaluation labels only. The same schedule marks placebo boundaries for its matched smooth and randomized partners. The hidden model never sees these annotations.

1. **Global correspondence.** For each disjoint record pair (0,1), (2,3), …, (14,15), compute the matrix of squared Euclidean distances between all 1,000 bins of one recording and all 1,000 of the other. For each of eight phase octants in the first record, average its distance to the same octant and to each different octant of the second. Take equal weight per octant, and equal weight per distinct ordered octant pair. Report 1 − mean same / mean different. Zero suggests that equal phase across recordings yields no distance advantage. No pair is an independent million trials.
2. **Local change.** In each of the 16 recordings compute the squared Euclidean step size on all 25 × 39 adjacent bin pairs, excluding joins. Measure the area under the ROC curve for larger steps on intervals whose bin-center octants differ. Give ties half credit. No tolerance expansion, peak selection or tuning. Compare these AUCs by matched triplet because pulses, phases and background are shared. Repeat for the three earlier-crop, second-receiver and added-noise windows using the original absolute octants. The clean reference for those comparisons uses the same three windows.
3. **Interpretation.** Call the cross-record direction consistent only if seven of eight pair advantages exceed zero. Call local change selective in the original views only if at least 13/16 records simultaneously have AUC >0.5 and beat both matched placebos. Show all representation families, the medians and counts, and report whether the median switched-minus-smooth difference remains positive for each perturbation. Thresholds describe this exploratory set and have no confirmatory error guarantee. Do not declare discrete units from either measure. The continuous generator itself can be phase-informative.

Run `python -I -B s4_local.py` with the existing S4 caches and pinned environment. Retain complete local summaries and no waveforms.
