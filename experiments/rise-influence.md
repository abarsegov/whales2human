# Both directions on March 2 contributed to the pause forecast loss

22 December 2026 UTC · @abarsegov with Codex · post hoc audit of
[the paired-rise forecast](paired-rise.md). [Plan 5ec615e9](rise-influence-plan.md)
and [code 5ea319b0](rise_influence.py). **No single direction explains
the loss.** This is a prediction about records with unknown caller
identity. It cannot show that one whale reacted to another.

## Where the update cost accuracy

Predict B's net rise in the next 60 seconds. The extra feature flags
a gap of 15 s in A's marked clicks after a regular train. Positive
entries below mean **more** squared error with that feature. Each
entry includes its share of the full equal-date weighting.

| A → B | Forecasts | Paused | Excess on paused (m²) | Excess elsewhere (m²) | Total (m²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119a → 119b | 61 | 2 | -0.0496 | 0.0177 | -0.0319 |
| 119b → 119a | 56 | 3 | -0.0403 | 0.0125 | -0.0278 |
| 061b → 061c | 118 | 5 | 1.8454 | -0.3557 | 1.4898 |
| 061c → 061b | 130 | 4 | 0.6421 | 0.6677 | 1.3098 |
| 078a → 078b | 38 | 6 | -0.2068 | 0.0471 | -0.1597 |
| 078a → 078c | 32 | 3 | 0.0687 | 0.0375 | 0.1061 |
| 078b → 078a | 33 | 2 | 0.0899 | 0.0629 | 0.1529 |
| 078b → 078c | 28 | 1 | 0.0007 | 0.0815 | 0.0822 |
| 078c → 078a | 24 | 0 | 0.0000 | 0.0649 | 0.0649 |
| 078c → 078b | 20 | 0 | 0.0000 | 0.0113 | 0.0113 |
| 090a → 090b | 166 | 0 | 0.0000 | -0.0894 | -0.0894 |
| 090b → 090a | 163 | 5 | 0.0878 | 0.2804 | 0.3682 |
| 091a → 091b | 143 | 6 | -0.1153 | 0.0117 | -0.1036 |
| 091b → 091a | 149 | 6 | -0.0417 | 0.0251 | -0.0165 |
| Total | 1,161 | 43 | 2.2810 | 0.8752 | 3.1562 |

Pauses carry 4.08% of the weight and 72.3% of the extra error. A
new predictor changes the other fitted coefficients, so it can also
affect unpaused rows. The largest absolute single paused contribution
was +.6751 m² (061b → 061c). Together both March 2 directions account
for 88.7% of the excess. Neither exceeds the full loss. After removing
061b → 061c and refitting, the saving was −.340%. Removing the reverse
instead gave −.450%. Neither reverses the sign. Removing the whole
date previously gave +.149%.

**Movement already differed.** Equal-date weighted B net rises in the
15 s before the gap window averaged −1.52 m on paused rows and
−3.48 m on the others. During the gap window those means were
+.09 and −3.10 m. Negative means downward. These are unadjusted
contrasts in the selected histories. Only 3/43 paused rows, versus
59/1,118 others, put the two tags within 10 m of one another in
depth. Horizontal distance, approach and audibility remain unknown.

## Source and clock checks

All 22 views (S06 v2 and S429C f35af43 on each tag) are previously
analyzed. The [plan](rise-influence-plan.md) groups simultaneous
views by date with the clocks and cuts. No independent test dates.
The application writes a private view inventory including intervals
and file hashes. Do not share it. These checks do not infer different
animals from the timing being tested.

How many issued-history annotations have a listed depth within 2 m
of the corresponding pressure sample? Count each input row once.
The ±11.23 s checks move the pressure lookup. All values were finite.

| Tag | Rows | Forecast clock | Earlier | Later | Uncorrected |
| --- | ---: | ---: | ---: | ---: | ---: |
| 119a | 9983 | 9983 | 1491 | 1395 | 9983 |
| 119b | 10560 | 10560 | 1923 | 2394 | 10560 |
| 061b | 12780 | 12780 | 2236 | 2223 | 12780 |
| 061c | 15958 | 15958 | 3974 | 3891 | 15958 |
| 078a | 8624 | 8618 | 1352 | 1587 | 8618 |
| 078b | 6708 | 6708 | 1833 | 1884 | 6708 |
| 078c | 8291 | 8291 | 1487 | 1533 | 8291 |
| 090a | 18625 | 18625 | 2917 | 2867 | 18625 |
| 090b | 20155 | 20155 | 3788 | 3569 | 20155 |
| 091a | 15298 | 2212 | 1025 | 15298 | 15298 |
| 091b | 14135 | 14135 | 1674 | 1602 | 14135 |

Both 061 histories agree on all 28,738 marks. Six 078a discrepancies
remain. On 091a the field matches the late lookup, as documented in
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429).
The source field can use the same pressure trace. This is a file
consistency check, no independent test of the clock. Keep the
predeclared correction and report the disagreement.

Replacing each tag's future marks at each decision by four artificial
marks beginning one nanosecond later changed zero of 3,681 enrolled
rows and zero of 1,161 screened predictions. The coverage requirement
looks forward for data availability. No incomplete pressure windows or
missing outcomes removed paused or unpaused rows after history selection.

## Roster sensitivity

The same B issue grid is used for all checks. Triples give original rows
lost, other rows gained and changes to the pause bit among common rows.
An asterisk means the first eligible time on the date changed.

| Date | A 2 s earlier | A 2 s later | Without shared-train screen |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 27 / 27 / 1* | 35 / 34 / 0* | 0 / 456 / 0* |
| 2015-03-02 | 46 / 48 / 1 | 45 / 36 / 0 | 0 / 424 / 0* |
| 2015-03-19 | 42 / 44 / 1 | 58 / 52 / 1 | 0 / 648 / 0 |
| 2015-03-31 | 65 / 61 / 0 | 58 / 55 / 1 | 0 / 545 / 0 |
| 2015-04-01 | 52 / 59 / 1 | 52 / 60 / 3* | 0 / 447 / 0* |
| Total | 232 / 239 / 4 | 248 / 237 / 5 | 0 / 2,520 / 0 |

The shifts change the sample substantially. They are sensitivity
checks, neither clock bounds nor independent repeats. Reading A late
can use future information. The unshifted forecast is primary.

## Replay

In a private working directory use [the original inputs and credits](paired-rise.md#replay).
The analysis verifies all fold errors, weighting and the squared-error
identity. Both tag directions stay together. S06 by Jacobs et al.
(CC BY 4.0) and S429C by Marques et al., field and DSWP teams.
The supplement has no separate license identified. No records,
individual click times or source depths are redistributed.

```sh
OPENBLAS_NUM_THREADS=1 python -IB "$P/rise_influence.py" "$D/clall.txt" "$D"
```
