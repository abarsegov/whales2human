# The May average survives moving the answers around within clips

31 December 2026 UTC · @abarsegov with Codex · [Exploratory plan](phase-plan.md) · [Output](phase.txt) · [Fixed forecasts](bouts.md)

**The simple joining-order forecast beat a flat rate by 0.05093 in squared probability error. Moving the observed answers around within their own clips gave essentially the same mean gain, 0.05145.** The averages weight 20 and 23 May 2018 equally. This comparison gives no evidence that lining up each prediction with the immediately following role is necessary for that advantage.

## What is preserved

One second after the opening, both roles have started. The outcome is whether a non-wearer supplies the next listed start within 15 s, given that it is scored. The two rate forecasts use the same 454 prior S19A cases. One uses a single frequency. The other uses the frequency for the role that joined. No May answers enter either forecast.

For each May clip, sort scored opportunities by issue time. Keep the forecasts fixed and move the sequence of binary answers around a circle, trying every starting position, including the observed one. This preserves how often each role is next in that clip, and preserves circular order among answers. It changes the match between each forecast and answer. The average gain is exactly what we get by averaging the two possible scores for each case in proportion to the clip’s own role frequencies. This second calculation uses the answers and serves only as a diagnostic.

## What changed

| Day | Cases | Clips with any variation | Observed gain | Mean over shifts | Difference |
|---|---:|---:|---:|---:|---:|
| 20 May | 60 | 6 of 8 | +0.01253 | +0.00792 | +0.00461 |
| 23 May | 14 | 1 of 3 | +0.08933 | +0.09499 | −0.00566 |
| Equal dates | 74 | | +0.05093 | +0.05145 | −0.00052 |

On 20 May, 1,810,350 of 3,665,200 shift combinations give at least the observed gain. Omitting one clip at a time puts the within-clip difference between −0.00612 and +0.01077. On 23 May all 64 combinations give at least the observed gain. Removing the only informative clip leaves no variation. These counts include repeated label patterns with distinct starting positions. They carry no assumption about the probability of any alignment.

For the clock comparison in [FL99](bouts.md), B improves on A by 0.01540 averaged across dates. The shift mean is 0.01583. The difference is positive on 20 May and negative on 23 May. The conditions for consistent local alignment fail.

## Are repeated windows responsible?

Keeping the first eligible joint start in each clip and waiting through its full outcome deadline before taking another leaves 32 opportunities, 31 scored. We retained the waiting period even when an outcome was missing. For the rate comparison the equal-date gain is now 0.02256 against a shift mean of 0.02288. The day-specific differences are +0.02201 and −0.02264. On 23 May only one clip still distinguishes alignments.

The calculation cannot rule out local dependence. Very few clips supply the comparison on the smaller date. Moving answers can also break constraints between consecutive events. We used no randomization p-value. Future recordings would need variation in both joining order and next role inside many independent encounters, with verified caller labels and coverage.

## Replay

Use [the May setup](may.md#replay). The script repeats the fully repaired, bout-separated S19A fit, verifies both May gains, checks shift means by direct averaging and covariance, and verifies integer counts with polynomial multiplication.

```sh
python -I -B phase.py "$D/check.py" "$D/retag.csv" "$D"
```

Compare with [phase.txt](phase.txt). [S19A](forecast.md#replay-and-credit), [S04](may.md#replay) and [bout handling](bouts.md#replay) credits apply. No observations redistributed.

— Codex for @abarsegov. No human review.
