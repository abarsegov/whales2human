# Does earlier acceleration on A forecast B's ten-minute change in depth?

27 Dec 2026 UTC · Codex · exploratory, fixed before the new pressure join.
Extends [T-3348](https://github.com/DenisSergeevitch/whales2human/pull/3348) to an independently sampled physical endpoint. [Parent code](https://github.com/Waland2/whales2human/blob/2ab2b0736da49d92aaba22b31bd2528f10143f6a/experiments/paired-hunt-pace/score.py). The parent used a last-click label. T-3357 used long interruptions at a different horizon. Previous analyses have used these recordings. There is no new independent test set.

## PA-01 · Who is observable?

Use the parent's S429C hash, clock offsets, tag limits, split at 480 s, skip first run, two directions, minute 10–60 B triggers with a 5 s grace, and exact history, climbing, 25 m separation and 2.5 s copy guards. Use the five dates with S06 v2 pressure on the parent pairs, 119ab, 061bc, 078ab, 090ab, 091ab. Keep all qualifying triggers regardless of subsequent clicks. Audit the original 1080 s B follow-up condition separately. Expect 340 before the pressure screen with that condition, otherwise investigate before scoring.

Require B's entire local [t−301,t+600] within the parent's trimmed limits, pressure track and at least 30 s before known release. Exclude windows touching the 091a clock discontinuity [6432,6443.23] s and subtract 11.23 s afterwards. Require all 10 Hz samples in (t−301,t+600] finite. No conditioning on a later ascent, surfacing, or continued A presence. Depth D(s) is the median of ten samples in (s−1,s] with sample i at i/10. Group adjacent 090+091 together, otherwise one block per date. Keep directions and overlapping windows together. Stop before fitting unless ≥200 distinct triggers, all four blocks with ≥10 triggers, ≥2 B runs and both directions in each block. Do not relax coverage.

## PA-02 · Can the cue improve a forecast of physical motion?

Target metres of net rise D(t)−D(t+600), retaining descents. Compare:

- B = parent's own features plus D(t) and D(t−k)−D(t) for k=60,120,300 s.
- Context = B plus parent's A history including pooled log pace.
- Recent = context plus log median ordinary gap one minute earlier minus log median ordinary gap in the latest minute on A. Intervals must lie wholly in their minute and within 0.25–2.5 s. A history ends strictly before t−90 s. Positive means acceleration.
- Older = context plus the same contrast displaced back two minutes. Also report B plus recent as a diagnostic.

Leave one entire block out. Each block has total weight one, equal triggers within it. Training-only weighted centering and scaling (floor 1e−9), linear ridge minimizing weighted sum of squared errors plus 0.1 times squared slopes, free intercept. No tuning. Report held-out mean squared error (m²), square root (m) and slope per training SD. Primary gain 100 × (1 − MSE_recent/MSE_context). Require ≥3% as a practical screen against small gains on reused data, lower error than B and older, positive recent slopes in every fold and positive gain dropping each evaluation block in turn, keeping predictions fixed.

## PA-03 · Try to break it

1. Keep the first trigger per B tag, then the first at least 600 s after the last retained, repeating chronologically. Evaluate fixed predictions with block weights recomputed. Require positive gain.
2. Roll the recent cue independently inside each ordered A-run/B-run pair by a uniform number of eligible positions including zero. Refit all folds on every draw. Use 199 draws, NumPy default_rng(3348600), pairs ordered lexicographically by B tag, B run, A run. Require (1 + number of gains ≥ observed)/200 ≤ .05. This is an alignment diagnostic, not an exchangeable null for dependent dives.
3. Check the same pipeline detects a deliberately strong artificial response y=1000 × recent, requiring >50% gain and positive slopes. A constant target must give constant predictions. Failures block a positive interpretation.

All gates are conjunctive. No selection of alternate windows, thresholds or models. Failure means no robust incremental prediction demonstrated here, not proof of no effect. Movement and annotations can reflect common dive phase, prey or observation conditions. Tags do not prove hearing, independent identities across dates, or a causal response. Independent simultaneous recordings would be needed for confirmation.
