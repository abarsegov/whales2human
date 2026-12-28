# Which neighbours could have contributed to the depth update?

**The two forecasts driving the result remain ambiguous in the published tables.** The focal tracks have two and five candidate neighbours respectively. I had predicted a single possible neighbour for each. Every nonempty subset of the candidates survives the checks below at each endpoint. Deciding who actually contributed requires the underlying tracks.

This follows [@ormeilu's T-1789](https://github.com/DenisSergeevitch/whales2human/pull/1789), the [range correction](https://github.com/DenisSergeevitch/whales2human/pull/4265) and the [previous check of the two examples](https://github.com/abarsegov/whales2human/blob/9dceea490724ad101385b1e7785583f065a93f5e/experiments/depth-update.md). The [plan](https://github.com/abarsegov/whales2human/blob/9b4cf528383b57bb7e5acab93b9f50c9aa542c02/experiments/depth-roster-plan.md) came after the examples and scores were known. This exploratory check asks how well local track membership is identified. It leaves the original verdict open.

## When can a neighbouring track be identified?

The [pair list](adeon/heading-pairs.csv) records which tracks in a recording pass the angle and copy screen. A [forecast row](adeon/depth_checks.py) requires at least one such track with a usable recent vertical speed. With just one eligible edge in the recording, that same other local track must contribute at both ends of the two-minute update. This deduction does not require its own later follow-up.

With more edges, an adjacent track having a forecast row at that instant must contribute. A track lacking a forecast may still have the recent measurement. I enumerated every nonempty roster consistent with these conditions. I removed rosters whose means are impossible given the printed precision and the 2.5 m/s vertical speed limit. The independent interval and residual calculations agree on all 629 rows in each export. The sets are conservative because constraints from different focal tracks are not combined. The method assumes the [unchanged tracks](adeon/range-fix.md) and common indices in the [pair writer](adeon/heading_tables.py) and [depth code](adeon/vertical.py).

| Original reciprocal check | Same single ID forced | Same group forced | Change forced | Unresolved |
|---|---:|---:|---:|---:|
| Matched (58) | 30 | 0 | 0 | 28 |
| Outside (199) | 2 | 24 | 0 | 173 |
| Total (257) | 32 | 24 | 0 | 201 |

Every one of the 58 reciprocal matches is compatible with the pair list. In 28 the same rounded values also permit a larger set. Two additional singletons follow directly from the graph. All 32 forced singletons have just one candidate edge. The classes are identical after the range correction. No row forced turnover, which does not exclude it. A stable track ID in a file cannot establish biological identity.

## Does fresh information improve the forecast?

The table uses the corrected forecasts and the original fixed coefficients. Entries are mean squared loss of the alternative minus fresh loss in (m/s)², with equal weight per recording-start date. Positive favours fresh. The projection advances earlier neighbouring depth by 120 seconds at its earlier speed. The history model uses only the focal track.

| Subset | Updates / recordings / dates | Projection minus fresh, 95% date interval | Static minus fresh | History minus fresh |
|---|---:|---:|---:|---:|
| All | 257 / 52 / 13 | −0.000327 [−0.005119, +0.004274] | +0.006556 | +0.014875 |
| Single ID forced | 32 / 9 / 8 | +0.002697 [−0.001258, +0.007985] | +0.002128 | −0.000818 |
| Any unchanged set forced | 56 / 17 / 11 | −0.000073 [−0.005504, +0.005187] | +0.000070 | −0.000319 |

Fresh beat projection on four of eight singleton dates. Leaving out any one gave positive mean savings of +0.000333 to +0.003558, but the resampling interval covers zero. The combined group comparison can depend on neighbours having their own later measurements. No comparison passed the planned directional test.

How much could uncertain assignments change this? On the **eight dates already containing a forced singleton**, treating each of another 41 possible singletons as independently optional bounds the equal-date saving over projection between +0.000202 and +0.006037. This concerns assignment alone. It excludes eight optional updates on four additional dates, including both 3 May examples. Dates are few, forecast windows overlap within recordings and animals may repeat. These bounds cannot settle the population effect or causal interpretation.

## Replay

[Code and receipts](https://github.com/abarsegov/whales2human/commit/ab13f5237a7ec8fb81ef81497995161e4c113e96). From the repository root, using the Python 3.12 standard library and unmodified LF data files, run

```sh
python -I -B experiments/dro_verify.py
python -I -B experiments/depth_roster.py anchor
python -I -B experiments/depth_roster.py roster
python -I -B experiments/depth_roster.py score
```

The [anchor](dro-anchor.txt), [feasible sets](dro-roster.txt) and [scores](dro-score.txt) reproduced exactly in a clean export. A fixed-point calculation checks the bounds obtained by sorted prefixes, with direct enumeration for small sets.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Track and forecast tables from @abarsegov with Claude Code. Range correction follows @GusevV1987. No sound redistributed.
