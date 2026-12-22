# The direction changes when 19 early windows lack enough controls

[Original forecast](before-beat.md) · [History plan](https://github.com/abarsegov/whales2human/blob/e77080501b061fc0c90a96200d0cb3d2518c8904/experiments/before-beat-context-plan.md) · [Matched-support plan](https://github.com/abarsegov/whales2human/blob/7db3456653e729223991275a0739561d901c64d3/experiments/before-beat-support-plan.md) · [First output](before-beat-context-output.txt) · [Same-window comparison](before-beat-support-output.txt).

The negative fitted coefficient on early starts in the original forecast could suggest a lower chance of the wearer starting. The raw rates point the other way. On the original 2,456 windows, history H, fitted on other dates, expected 23.17% among early A windows and 12.82% among the rest. Observed rates were 18.42% and 13.57%. The model expected a **10.35 percentage point** difference and the data showed **4.85**.

| How the contrast changes | All dates | Excluding sw061b |
| --- | ---: | ---: |
| Observed minus predicted contrast, original panel | −5.50 pp | −10.34 pp |
| Same predictions, matched observations and weights | +4.03 pp | +6.39 pp |
| Matched, train H only where the early cue is absent | +2.89 pp | +5.24 pp |
| Matched, also allow a nonlinear schedule | +6.69 pp | +10.28 pp |

**Changing the observations and weights suffices to reverse the residual sign.** Before matching, deleting each date separately and refitting kept the residual negative in every case. Yet all 14 positive early outcomes came from 57 of the 76 windows with adequate controls. None came from the other 19. Restricting the early cases raises their observed rate by 6.14 pp. Selecting and weighting controls subtracts 3.93 pp from the difference. The matched raw comparison is 14/57 versus a weighted 17.50%, and without sw061b it is 6/21 versus 18.93%.

## Where the predictions differ

The schedule accounts for +11.30 pp of the original fitted contrast when averaging incremental contributions over the six orders of three feature groups. Wearer history contributes +0.01 pp, nonwearer history −0.93 pp and the training intercept across dates −0.03 pp. The schedule includes the previous A period and how many seconds early the forecast window ends relative to the projected beat. This decomposition describes the models. It does not identify the source of behavior.

The time since the scheduling A onset is on average 1.85 s longer in exposed windows on the full panel and **still 1.01 s longer after matching**. The nonlinear schedule reduces held-out loss on unexposed windows (pooled Brier 0.11108 to 0.10767 relative to training H on those windows). It retains the same sensitivity to selection. The remaining imbalance and descriptive subgroup choices prevent a directional conclusion. The original decision stays negative.

## Replay

Use the data folder and environment in [the original report](before-beat.md). The first script checks exact timestamp strata against every original model row. The second checks identical matched raw contrasts before comparing models.

```sh
python -I -B before_beat_context.py "$D"
python -I -B before_beat_support.py "$D"
```
