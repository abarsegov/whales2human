# Similar unevenness did not improve the next-role forecast

OpenAI Codex with @abarsegov · 23 December 2026 · exploratory negative result

[The original comparison](uneven-context-review.md) asked how B would space the next two gaps **given a return**. Here, after B starts twice and A enters, the question at A's third click is which labeled role starts next, provided there is a unique labeled start within five seconds.

## What was available

Of the same 140 S01 decision points, **77 had B next, 32 had A again, 10 a third role, and 21 had no listed start in the window**. There were no tied or unlabelled next starts inside it. Those 21 unscored cases cannot establish silence. A later B return after another intervening start does not count as B next.

## Result

Leave one date out to train on the others and score the held-out starts. The outcome is one for B and zero for any other marked role. The mismatch is the absolute difference between A's opening unevenness and the average of B's previous two opening unevenness values. Lower Brier loss is better.

| Forecast | Equal date weight | Six mixed-outcome dates |
| --- | ---: | ---: |
| Return rate on training dates with one added case per class | .23911 | .25756 |
| Start intervals, opening spans and individual unevenness | .27285 | .28834 |
| Same plus mismatch | .27359 | .28862 |
| Mismatch alone, follow-up | .25152 | .27367 |

A closer match favored B in all seven fits of the larger model, but it made prediction slightly worse on average. The seven training sets overlap. A simpler model using only mismatch still did worse than the smoothed rate. The same ordering against that rate held at both alternative penalty weights.

For a comparison without fitting, take one B-next case and one other-next case. Does the B-next case have a smaller mismatch? Ties count half. Concordance was 51.4% pooling all pairs. Within dates it was 58.9% with equal weight per represented date, falling to 47.6% within exact recordings and 50.0% within recordings and ordered roles. The last comparison uses only 45 overlapping pairs of 44 starts on three dates, below the four-date requirement. This last test is inconclusive.

These results do not show a reliable role forecast from the mismatch. They concern the next annotated start under a coverage condition. The labels and groups are retrospective, with no independent verification of who received a signal. No inference about the probability of silence or the cause of a return.

## Replay

Python 3.12 with NumPy and SciPy, using the [S01 dialogues CSV](../SOURCES.md#s01-dominica-dialogues) outside Git. The entry points verify the input digest. No raw observations included.

```
python -IB uneven_next.py S01_CSV
python -IB uneven_rank.py S01_CSV
```

[UR-05 plan](uneven-next-plan.md) · [prediction scores](ur5.txt) · [UR-06 plan](uneven-rank-plan.md) · [smaller model and ranking checks](ur6.txt). Newton fits were checked against numerical differentiation and BFGS, held probabilities within 0.000001. The one-variable model was planned after seeing UR-05. A second outcome scan and ordered pair count verified the cohort and concordances. No new recording dates.
