# What does the tag comparison of 2.14 measure?

**Missing pulse intervals explain very little of the early tag association.** Of 160 wearer starts in the second following a dissimilar or unmeasured non-wearer onset in 2014–16, 159 had a measured dissimilar onset. The corresponding 2018 count under an audio reliability screen is only 6 of 21. The fractions have different measurement rules.

This is a post hoc check of the [comparison in #737](https://github.com/DenisSergeevitch/whales2human/pull/737#issuecomment-7929692647) with [#1068](https://github.com/DenisSergeevitch/whales2human/pull/1068). I knew both primary estimates and [the May cue selection result](join-selection.md) before [fixing these comparisons](https://github.com/abarsegov/whales2human/blob/af21e1b36480abd4a46fd7878698b8c74699756e/experiments/known-intervals-plan.md). No new remote fits.

## How often can we tell the difference?

I retained the original #737 risk sets, other-coda start window (t−1, t], recent end indicator, earlier start and end counts and wearer history. One or more qualifying onsets give a single exposure. E is the expected exposed count under uniform choice within each matched risk set. Columns can overlap.

| Target in the last second | S19A rows | Starts / E | S04 rows | Starts / E |
|---|---:|---:|---:|---:|
| Any other onset | 2,353 | 262 / 135.90 | 241 | 53 / 28.14 |
| Similar | 862 | 108 / 48.25 | 125 | 32 / 15.45 |
| Dissimilar or unknown | 1,491 | 160 / 90.57 | 116 | 21 / 12.74 |
| Measured dissimilar | 1,487 | 159 / 90.49 | 45 | 6 / 5.04 |
| Unknown | 4 | 1 / 0.08 | 71 | 15 / 7.69 |

S19A compares each row's pulse interval with the tag median of available complete unflagged wearer values. Dissimilar means >0.10 ms. Four rows lack a value, all have a reference. Six starts follow both similar and dissimilar onsets. One of 160 pooled starts (0.625%) has only an unknown exposure. S04 uses the #1056 audio rule with a wearer reference estimated outside the current clip. Here dissimilar means reliable and ≥0.10 ms apart. All clips have references. The 15 unknown exposures (71.4% of 21) all lack a reliable comparison and none overlaps a measured exposure.

## What changes with the model?

The target HR is for the indicated onset after holding the other terms fixed. In a joint fit, all onset indicators in the second column enter together. Gain in nats per wearer start compares with deleting only the target, refitting on the other dates and scoring the held-out date. Positive means better conditional prediction. The last column gives the range across training fits omitting one date.

| Data and target | Other onset terms | HR | Approx. 95% interval | Gain | Omit one date |
|---|---|---:|---:|---:|---:|
| S19A any | none | 2.538 | 2.245–2.870 | +0.06543 | 2.482–2.661 |
| Pooled | similar | 2.135 | 1.526–2.987 | +0.02879 | 2.047–2.511 |
| Measured dissimilar | similar, unknown | 2.119 | 1.535–2.925 | +0.02829 | 2.031–2.477 |
| Measured dissimilar | none | 2.027 | 1.409–2.916 | +0.02467 | 1.945–2.431 |
| S04 any | none | 2.102 | — | +0.02746 | 1.622–2.389 |
| Pooled | similar | 1.775 | — | +0.00909 | 1.663–1.830 |
| Measured dissimilar | similar, unknown | 1.224 | — | −0.00304 | 0.896–1.562 |
| Measured dissimilar | none | 1.078 | — | −0.00435 | 0.800–1.481 |

S19A has 959 starts in 1,002 intervals from 14 dates. Both measured fits clear the planned exposure and direction checks, including the approximate log-scale delete-date jackknife interval and held-out gain. Gains were positive on 13 dates. On 24 April 2014 the single indicator lost 0.05386 nats per start. Relative to 2.14 the joint and single estimates fall by 0.021 and 0.113.

Moving the 39 exact 0.10 ms ties to dissimilar gives 163 / 91.12, HR 2.169 joint and 2.081 alone (+0.03065 and +0.02712). Requiring four clicks as well for that single indicator gives 159 / 89.48, HR 2.057 (1.400–3.022), +0.02526. These rows still use worksheet values.

S04 has 248 starts in 258 intervals. With only two dates and E = 5.04 it cannot pass the planned requirements for measured dissimilarity. The joint model lost 0.00407 and 0.00163 nats per start on 20 and 23 May. The single indicator lost 0.00546 and 0.00285. This leaves the size of the 2018 effect unresolved. The pulse screen, populations, tags, annotation procedures and opportunities for overlapping calls differ. The two results cannot establish a difference between whales or recording systems. References and labels use retrospective information. No evidence here establishes a listener's identity from a pulse interval alone, a response to hearing a click, or a live forecast.

## Checks and replay

The first run halted at a decimal check before the new split. The native pooled HR is 2.13499011, which rounds directly to 2.13. The #737 script displays 2.1350, consistent with the reported 2.14 after a second rounding. The retry checked both printed values (2.7410 and 2.1350), observed counts and expectations. No fit or decision threshold changed. I compared every original risk-set pattern and event to the source design, the fast coefficients and event log scores to native fits, including first-date holdouts of the split and reduced models, and recovered the original all-onset gains.

Use [these S04 software and input versions](join-selection.md#reproduce) with MAY in place of DATA. Also put [wearer_join.py](https://github.com/Takexito/whales2human/blob/28335894da6c8dbdbe50eab38778edda45f5e80a/experiments/wearer_join.py) and its sibling wearer-join.sha256 in P737. EARLIER must contain S01/DominicaCodas.csv and S19A/dswp-2014-2016-retagged-maor-2025.csv. The [script](known_intervals.py) verifies inputs and prints the full date table.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/known_intervals.py P737 P1056 P1059 EARLIER MAY
```

Credit to Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), Sharma et al. for [S01 dates](../../SOURCES.md#s01-dominica-dialogues), the Dominica Sperm Whale Project and Project CETI, Gubnitsky, Mevorach, Gero, Gruber and Diamant for [S04](../../SOURCES.md#s04-may-recordings), and @Takexito and @lemonleks for their analyses. No raw recordings or annotation tables included.
