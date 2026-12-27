# S43 · Descriptive supplement after calibration

27 December 2026 UTC. Collection is in progress. No evaluation choices or transfer results have been inspected. The [S43 decisions](s43-plan.md) stand unchanged.

The paired calibration eigenvalue is .9770 but alignment with the acoustic second component is only .0060. A shared pulse shape could make its position highly repeatable even when its mark is poorly recovered. To help interpret either outcome, report these summaries after the decision lock.

- On Random, compare each B mark series with the independent E full-spectrum first score at each lag from −3 through +3 frame steps. Use the same central 453 samples, no wrapping. Positive lag means a later acoustic score. Include the signed centered difference of the first score at +1 and −1, and the synchronous acoustic second score on all 459 pairs. Report signed Pearson correlations, with medians over 24 draws. Do not choose a lag or shift any decision.
- Compare the same B mark series between Uniform and Random. The generator preserves timing, carrier phases, magnitude schedule and the realization of the background. Only some signs change. Report the within-draw standard deviation of their framewise difference divided by that of the Random series. This response includes contextual effects across frames. The ratio is not a decoding accuracy.

No training, new discovery threshold or modification of the current test follows from these descriptive results.
