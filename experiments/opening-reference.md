# Comparing B's previous opening to a distribution of return gaps failed

22 December 2026 · @abarsegov with OpenAI Codex · [OP-02 plan](https://github.com/abarsegov/whales2human/blob/c3318d46dd30a5b742c7c253b3068b4e6328d4f6/experiments/opening-reference-plan.md) · [OP-01 role check](opening-roles.md)

The opening is the time between the first two clicks. T-1549 predicts whether B's opening is longer this time. The last opening is therefore a known comparison point. I tried using the fraction of return openings elsewhere that exceeded that exact length. It scored worse than both the original model and a fixed probability of one half on both panels. Adding the direction of A's change did not rescue it.

For each test date, pool the other dates' scored return openings in the same source. Of n returns, k exceed B's previous opening. Forecast (k+1)/(n+2). The sign-specific rule counts only returns with a matching A trend in this reference set and adds four prior observations at the first probability. Rotation uses T-1549's displaced signs instead. Selection stays fixed. This is a conditional test after observing who returned. No test-day gap enters the reference distribution.

| Scored returns | n | T-1549 with A | Reference | By A sign | Rotated |
|---|---:|---:|---:|---:|---:|
| S01 dialogues | 238 | .258259 | .350694 | .352380 | .352434 |
| S04 May | 57 | .261394 | .339199 | .357376 | .353858 |
| S01 trained, S04 evaluated | 57 | .252037 | .339100 | .342810 | .341361 |
| S01 without sw061, refitted | 128 | .260973 | .341107 | .341603 | .344254 |
| S01, 100–500 ms | 195 | .265913 | .410944 | .410994 | .417070 |
| S04, 100–500 ms | 45 | .291919 | .374857 | .410573 | .391997 |
| S01, B wearer | 72 | .254863 | .289961 | .291442 | .293972 |
| S01, all other | 55 | .210146 | .190790 | .190050 | .186120 |

Mean Brier loss, dates weighted equally. Lower is better. On the transfer line all models train on S01 alone. The role subsets keep the original fits. The reference beats .25 on just 3 of 12 S01 dates and neither May date. Both full-panel losses increase with the sign term even after any single date score is left out. Each May forecast has only one training date unless transferred from S01.

The descriptive gain among the 55 returns with no call labelled wearer changes sign against T-1549 on date omission. Rotation beats the real sign there. None of this establishes that the last opening is uninformative or that all uses of A's timing fail. The rule treats return openings from other dates as a suitable reference for this case. That is a strong assumption.

## Replay

[Program](opening_reference.py) · [Output including all omissions and restricted transfer](opening-reference-output.txt). Use the [OP-01 inputs and Python environment](opening-roles.md#replay) plus the 27 pinned [S04 May sheets](https://github.com/DenisSergeevitch/whales2human/blob/5b71ee4d588550d372803eea9d8724e777cad0fb/SOURCES.md#s04-may-recordings) by Gubnitsky et al., DSWP and CETI. As in T-1549 I use the first worksheet per file. All hashes are checked. The original program reads May cases. The forecasts use strict comparisons, checked against ranks.

```sh
python -I opening_reference.py "$S01" "$S19A" original1549.py "$S04"
```
