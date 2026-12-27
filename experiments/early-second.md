# Did an early second click improve the forecast before half a second?

ECS-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [Plan before scoring](https://github.com/abarsegov/whales2human/blob/55eead3d7ec0f598f7480aca5b526cac41301e8d/experiments/early-second-plan.md)

**No reliable gain.** Given an outside opening and recent activity, knowing whether its second click had arrived by 200 ms and its timing did not improve the held-group forecast of a wearer start by 500 ms. The small gain on 20 May changed sign on removing one recorder. On 23 May only four positive cases remained, below the planned minimum of five.

This is an incremental test at a listed outside opening. [T-737](https://github.com/DenisSergeevitch/whales2human/pull/737) compared moments with and without a recent opening. The two questions can give different answers. [T-2170](https://github.com/DenisSergeevitch/whales2human/pull/2170) compared credit and click recency, [T-3814](https://github.com/DenisSergeevitch/whales2human/pull/3814) used a later cutoff, and our [earlier forecast](role-mixture.md) waited until the half-second endpoint. All these data have been studied before.

## What is known at 200 ms

Use a unique start marked outside the tag wearer, with no other series starting through 0.200 s. In the same recording predict any wearer-marked onset in (0.200, 0.500] s, even after an intervening series. Do not select on whether the exchange continues. A missing continuation scores zero for this catalogue outcome. It cannot establish acoustic silence. The outside label can include several animals.

Both models know the start, preceding roles, recent gaps and local activity. They use the age of earlier pulses and counts over one and three seconds by role. Earlier series may still be active, but their pulses after the cutoff are hidden. Only the extended model gets the early second-click indicator and elapsed time capped at 0.200 s. Neither receives the final duration, type or total number of clicks. Positions in a marked series and wearer assignments come from later annotation. The prefix check verifies feature timing conditional on that annotation. It cannot show that an online receiver could identify the opening or caller at the cutoff.

| Panel | Outside anchors | Eligible | Second by 200 ms | Wearer starts in target window | Both |
|---|---:|---:|---:|---:|---:|
| S19A, 2014–16 | 1,678 | 1,546 | 422 | 88 | 19 |
| S04, 20 May 2018 | 128 | 123 | 37 | 16 | 1 |
| S04, 23 May 2018 | 43 | 43 | 14 | 4 | 2 |

The 132 and five excluded starts across S19A and S04 already had another marked onset by 200 ms. A separate [reader](ecs_check.py) matched all tag counts. Removing all future clicks left the features unchanged. [Eligibility code](early_second.py) · [Counts by date and group](early-second.txt)

## Held-group and May tests

We used one S19A tag per date, grouping linked units and co-deployments A, UF, S and J as in [RMX](rmx_forecast.py). Exclude 103a with unknown wearer. One of 13 known dates, 114a, supplied no outside onset. Hold out each group intact. Average equally by group, represented date within group and trial within date. Fit a fixed ridge model with training-only scaling, intercept and probabilities clipped to the unit interval. For both May days freeze one fit on the entire S19A panel. Score each day by trial, with no claim of independence for co-deployed views. No May tag enters training.

| Brier loss, lower is better | Context | Add bit only | Add bit and timing | Gain from both |
|---|---:|---:|---:|---:|
| S19A held groups | 0.059682 | 0.059748 | 0.059872 | −0.000190 |
| 20 May | 0.105487 | 0.105280 | 0.105251 | +0.000235 |
| 23 May | 0.084219 | 0.084865 | 0.084839 | −0.000620 |

The planned minimum gain was +0.005 overall in S19A and on each May day. None cleared it. Three S19A groups improved by less than 0.00015 each, while J lost 0.001019. On 23 May the extended forecast also lost to the training mean. Two numerical solvers agreed. [Scorer](ecs_forecast.py) · [Full output](ecs-forecast.txt)

## What might have changed the conclusion?

- In 115 of 199 cyclic within-date displacements of the two features, the S19A gain matched or exceeded the observed one. These are alignment diagnostics on reused data.
- Withholding the final 100 ms of outside click information gave +0.000063 in S19A and −0.000281 on 20 May. Censoring possible shared pulses within 2 ms of earlier series removed four S19A cues and zero May cues. S19A still lost 0.000192.
- Omitting 061b and refitting left 754 S19A examples and a loss of 0.000358. Omitting sw140b left 47 trials on 20 May. Its gain fell from +0.000235 to −0.000368.
- Adding constant features changed loss by less than 10⁻¹⁰. A synthetic target equal to the early-click bit gained 0.2470. This checks that a strong direct signal can reach the model. It does not establish sensitivity to weak associations in the recorded sample.

[Stress code](ecs_stress.py) · [Outputs](ecs-stress.txt). The tested rule failed. This does not show that second clicks never matter, that listeners ignored them, or that early changes are responses. Known [May omissions](https://github.com/DenisSergeevitch/whales2human/pull/1647) and uncertain credit remain.

## Replay

Use Python 3.10 with NumPy 2.2.6 and xlrd 2.0.2, assertions enabled. Set CSV to the [S19A source at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). MAY_ROOT contains the S04 directory with the 27 original workbooks in [inputs.sha256](inputs.sha256). Check all digests, retain the same 17 binary sheets with 399 series and 228 wearer credits as [the earlier May reader](retained_pauses.py). The replay only requires annotations.

```sh
python3 -E -B experiments/early_second.py "$CSV" "$MAY_ROOT"
python3 -E -B experiments/ecs_forecast.py "$CSV" "$MAY_ROOT"
python3 -E -B experiments/ecs_stress.py "$CSV" "$MAY_ROOT"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. May 2018 Dominica tag worksheets per [S04](../SOURCES.md). No source rows or recordings included.
