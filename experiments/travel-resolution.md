# Why the apparent gain changes with pressure sampling

[Plan before decomposing the change](https://github.com/abarsegov/whales2human/blob/628252375486387c5e641eae3c470cd4c1f44e97/experiments/travel-resolution-plan.md) after the [paired comparison](paired-travel.md). Same data and roles. This is a post hoc measurement diagnostic.

**Both early-panel gains turn negative when travel includes all ten recorded depths per second.** The four calls on 19 March 2015 (078) account for most of the change. Adding the extra travel equally to the two halves leaves both gains positive. Our hypothesis that volume alone would suffice fails. Where the additional measured travel occurs matters.

## Hold each start, midpoint, end and cue fixed

Take the regularized share of travel in the first four of eight seconds. Compute absolute differences of successive depths using the indicated number of steps per second. The original #1156 forecast uses B's history through one second after its final mark, A's through its own final mark. The relative forecast uses each history through that tag's final mark and predicts B's share minus A's.

Gains below are **millionths of squared share** saved by the same cue update over history. Positive is better. Earlier is the equal-weight mean of three dates.

| Outcome and subset | 1 Hz | 2 Hz | 5 Hz | 10 Hz | Extra travel split equally |
|---|---:|---:|---:|---:|---:|
| Original B, earlier | +542.84 | +108.13 | +13.62 | −176.72 | +258.96 |
| Original B, 078 only | +2184.91 | +1250.15 | +883.28 | +248.82 | +1185.89 |
| Original B, omit 078 | −278.20 | −462.87 | −421.21 | −389.48 | −204.51 |
| Original B, April | +14.95 | +10.47 | +6.48 | +6.17 | +15.06 |
| Original B, April seven | +87.86 | +84.49 | +78.58 | +78.28 | +86.97 |
| B minus A, earlier | +539.12 | +144.26 | +96.12 | −135.41 | +205.78 |
| B minus A, 078 only | +2120.19 | +1147.07 | +1043.48 | +29.68 | +1087.47 |
| B minus A, omit 078 | −251.41 | −357.14 | −377.55 | −217.95 | −235.06 |
| B minus A, April | −48.03 | −50.44 | −50.99 | −51.17 | −47.31 |
| B minus A, April seven | −115.07 | −110.02 | −101.14 | −100.70 | −113.73 |

The four 078 rows account for 89.7% of the original B gain decline and 103.3% on the difference, where the two other dates offset some of the decline. Even at 10 Hz the 078 **gain itself stays positive**. It no longer covers losses on the other dates.

## Where does the loss arise?

For a one-second segment with measured up and down distances U and V, travel at 10 Hz minus the absolute end-to-end depth change is U + V − |U − V| = 2 min(U,V). Sum that extra distance separately over the first and second halves, giving u and v. With original share s and regularized 1 Hz total D, the 10 Hz share is

```
s − (s − 0.5)(u + v)/(D + u + v) + (u − v)/(2(D + u + v)).
```

The middle term adds the same amount to each half. The last allocates the extra travel where it occurred. The gain from a fixed update d is linear in the forecast residual, so these contributions add exactly in the loss comparison.

| Earlier panel | Outcome volume | Outcome allocation | History volume | History allocation | Sum of changes |
|---|---:|---:|---:|---:|---:|
| Original B | −275.70 | −265.58 | −8.18 | −170.09 | −719.56 |
| B minus A | −308.19 | −310.24 | −25.15 | −30.95 | −674.53 |

Changing only outcome sampling leaves gains of +1.56 and −79.31. Changing only histories leaves +364.57 and +483.02. Breaking down the full change by tag gives −707.53 from B and −12.02 from A for the original, and −615.42 and −59.11 for the difference. Values are rounded separately.

The extra variation could include pressure noise, waves, body motion or changes in the tag's orientation. This comparison establishes sensitivity to the travel definition. It cannot tell which sampling rate better measures a whale's actual effort, whether a whale heard the coda or whether either animal reacted.

## Replay

Use [the same pinned sources, credits, versions and arguments](paired-travel.md#replay). Keep both scripts side by side.

```sh
python3 -I experiments/travel_resolution.py "$P" "$S" "$D"
```

Per panel the output lists four gains in increasing rate order, equal-addition gain, the four change terms in table order, contributions from B and A, then outcome-only and history-only gains. All in millionths. The separate 078 fractions use raw precision. The program checks the reversal identity against direct depth sums, all gains against direct squared errors, and the anchors against the earlier runs.
