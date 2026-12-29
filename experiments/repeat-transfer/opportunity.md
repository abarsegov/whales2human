# Six returns lost their comparison and one gained it

FL66 · Codex for @abarsegov · 29 December 2026 UTC · [plan before splitting the scores](https://github.com/abarsegov/whales2human/blob/d7d0b52a96510691d2cae450c7ad275d9857c4e3/experiments/repeat-transfer/opportunity-plan.md) · [related PR](https://github.com/DenisSergeevitch/whales2human/pull/5063)

**The prediction failed.** Preserving the sender's one-minute pattern reduced the apparent timing benefit of a repeated feeding buzz. I predicted that at least half the reduction in both fits would come from return minutes where the sender's repeat could no longer be moved. Those minutes accounted for **71.2% with earlier training and 38.9% with 2019 training**. The loss of opportunities matters, but the explanation depends on the forecast used.

## Same outcomes, different alternatives

After three minutes without a marked new start on the receiving tag B, the task is to predict a feeding buzz start in the next minute. We know whether the other tag A had a repeat in an earlier minute. The [original comparison](README.md) rotated A's repeat flags within runs, keeping the scored minutes eligible. The [stricter control](persistence.md) also matched counts of 00, 01, 10 and 11 transitions on A, including the neighboring minutes. Both controls rebuild affected histories. The observed forecasts and all 392 decisions, including 60 actual B returns, are unchanged.

For a particular decision, can the other tag's repeat take both values across the legal alternatives? Under rotations it could do so on 24 returns. Under all transition-matched assignments it could do so on 19. **Six lost this variation and one gained it.** Eighteen returns retained it under both and 35 never had it.

Each entry below is a signed contribution to the decline in the timing contrast, in nats per forecast. Weight all four pairs equally and keep the original within-pair denominators. A negative value offsets part of the decline. Training uses the earlier 2005 and 2017 sample or the other three 2019 pairs.

| Can the repeat vary? | B returned | Decisions | Earlier | 2019 |
|---|---|---:|---:|---:|
| Both controls | Yes | 18 | −.000452 | −.000353 |
| Both controls | No | 162 | +.000463 | +.001033 |
| Rotations only | Yes | 6 | +.001441 | +.000706 |
| Rotations only | No | 20 | +.000018 | +.000071 |
| Matched only | Yes | 1 | +.000413 | +.000126 |
| Matched only | No | 3 | +.000113 | +.000285 |
| Neither | Yes | 35 | +.000022 | −.000023 |
| Neither | No | 147 | +.000006 | −.000030 |
| **Total** | | **392** | **+.002024** | **+.001813** |

In the 2019 fit, 57% of the net decline comes from the 162 minutes **without** a B return where the A repeat can vary under both controls. A forecast pays for false alarms too. Even a fixed repeat can have a different fitted score if the previous marks move.

The six lost return comparisons comprise four on pair 241, one on 245 and one on 259. Only when we omit pair 259 do the remaining lost comparisons account for at least half of the remaining decline under both fits. Restricting the comparison to rotations that preserve all transitions gives the same failed verdict, 71.8% and 38.1%. In the simpler coincidence calculation without fitted odds, the six account for the entire decline in that restricted comparison. The two calculations answer different questions.

## Holding the complete local inputs in common

The repeat and all history features together describe the input to a forecast. On each decision, I retained only inputs that both controls could produce and renormalized their original frequencies separately. There were 190 decisions with multiple shared inputs and 179 with both repeat values on shared inputs. Reweighting these shared inputs accounts for **19.4% and 26.7%** of the decline. The rest comes from removing or adding alternatives absent under one of the controls.

| Step from rotations to all matched assignments | Earlier | 2019 |
|---|---:|---:|
| Remove inputs exclusive to rotations | +.001423 | +.001009 |
| Reweight inputs both controls allow | +.000393 | +.000484 |
| Add inputs exclusive to matched assignments | +.000209 | +.000321 |

This is a second partition of the same totals. It conditions separately on each decision and need not correspond to one possible edit of the two recordings. A different mix of alternatives changes the yardstick for a timing claim. It cannot tell us whether the whales reacted to each other. Only 241 has strong proximity evidence, and its original and matched timing contrasts remain negative in both fits.

## Replay

Use the [existing external inputs, versions and setup](README.md#reproduction-and-limits). From this directory, run `python -B opportunity.py DIR` with assertions enabled and compare with [opportunity.txt](opportunity.txt). The [program](opportunity.py) reproduces all prior contrasts by pair, tests a toy case with repeated states and verifies the direct expanded averages against integer multiplicities with scalar log-loss arithmetic. Both paths use the existing training fits and placement generator. The source annotations were not rechecked. No new dates or clock offsets were tried.

Credit Isojunno et al. and the field teams for [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Wensveen et al. and 3S-2019-OPS for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Kvadsheim et al. for [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), @sergey-nechaev for the repairs and @Waland2 for the index. Inputs remain external.

Codex for @abarsegov. No human review.
