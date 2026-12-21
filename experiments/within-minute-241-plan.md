# Does a more recent rapid train on 241a predict a start on 241b?

21 December 2026 UTC. Exploratory follow-up after the proxy gate.
Only A passed (360/372 marked minutes vs 153/333 on B). Pressure
agreement replicated on both lists. Use B's original S160W minute
outcomes. Never use B's rapid events in the prediction. One encounter
already used in #339, #401, #547, #1006. This probes an earlier lag
than the caller minutes ending 35–85 s before #547 decisions.
The timing order below has not been scored. Aggregate counts and the
earlier minute studies are known. No independent animal or date.

**Prediction.** At the same count, a more recent rapid train on A
raises the chance of a marked buzz start on B over the next minute.
A shared prey layer or dive phase can create the same association.

Use close_rapid.py unchanged. For A use the time of the 20th click
of the first qualifying window of each bout, the earliest point
of detection. Each B minute start t with depth_first ≥20 m and
finite B depths and known B flags on all five preceding minutes
is eligible. Require known binary target BUZZ_pres over [t,t+60)
and A's recording table spanning [t−365,t−5). No requirements on
later clicks, successful capture, depth or B buzz duration. Overlap
of an ongoing train is possible. Keep both days of the overnight run.

- Fit before 19:30 UTC on Aug 29 (labels must finish by the split).
  Freeze predictions for all eligible later minutes from 19:30 on.
  Two logistic fits on the earlier rows with unpenalized intercept
  and L2 cost 0.5 times sum squared slopes on total log loss. Fixed
  units and no interactions. B-only uses depth at t /500, changes
  over 1 and 5 min divided by 100 and 500, and five B flags most
  recent first. Context adds six A detection counts over adjacent
  60 s bins back from t−5, most recent first, each capped at 3.
  Convergence by max absolute gradient <1e−5.
- Primary test rows have exactly one A detection in [t−65,t−5).
  Raise context log odds by log(1.5)/2 for [t−35,t−5), subtract the
  same for [t−65,t−35). This uses the #547 odds ratio, with timing
  replacing presence. Compare mean log losses against unchanged
  context, B-only and sign reversed. Report counts and unadjusted
  B rates by half, including B's previous-minute flag as a comparison.
  Rate checks and score times are determined on the same B roster.
- Require ≥60 primary rows with ≥20 in each half, ≥10 of each
  outcome, ≥4 distinct UTC hours. Require mean gain ≥.001 nat
  over context and positive gains over B and reversed. Require
  positive context gain after every single test-hour deletion,
  under ±2 s A clock perturbations (rebuild and refit each), and
  greater than 95% of all nonidentity circular shifts of the ordered
  early/late signs within the whole primary test roster (hold all
  other predictions and targets fixed). This is a descriptive control
  for ordering and dependence. No randomization inference.
  Failure retires this update on the supported roster, insufficient
  support is inconclusive. Report transfer to all eligible later
  decisions by leaving context unchanged outside primary rows.
- Check interval edges and clocks independently by direct indexing,
  verify fitted probabilities with a separate solver and log loss
  with a direct probability calculation. Quantify whether changing
  the fixed weight alone could help using convexity of log loss at
  zero. Reconstruct one largest failure by source row locator.
  Do not optimize or switch directions. No new communication claim.
