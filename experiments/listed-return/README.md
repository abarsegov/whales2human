# Does the repeat help predict a listed return on every forecast?

**The conditional gain did not carry over.** Of 370 forecasts with a previous comparison, a clear next start was available for 263. On those, the two repeat indicators together helped identify the tag wearer as the next marked caller. Across all 370, the same change hurt the forecast that there would be a qualifying mark. The two contributions almost cancelled. The [planned forecast](https://github.com/abarsegov/whales2human/blob/89d27ac18881c25eab9ebc704df5234a905eee5f/experiments/listed-return/plan.md) failed on these records. The evidence cannot settle whether a whale responded.

This exploratory follow-up uses the same annotations as [@ivan-magda, #5030](https://github.com/DenisSergeevitch/whales2human/pull/5030) and [@SeiOkami, #1498](https://github.com/DenisSergeevitch/whales2human/pull/1498). Their comparisons of current and earlier repeats stand. Here both indicators enter together. They summarize gaps already in the baseline.

## The forecast and the denominator

Issue a prediction 100 ms after the third click in a non-wearer's opening. A repeat means each of its first two intervals lies between 0.8 and 1.25 times the corresponding earlier interval for that local role. Compare 22 history variables to the same history plus the current and previous forecast's repeat flags. Hold out one whole date and give each date equal weight. [Reconstruction](conditional.txt) recovered all four conditional losses and an independent logistic solver agreed on all 1,052 held predictions within 2 × 10⁻⁸.

Of 486 original forecasts, 370 had an earlier forecast for this role in this episode. Within four seconds, the first later start on this recording had to be in the same Bout, untied and with a usable role. There were 122 wearer starts, 141 other starts and 107 unresolved. For the primary score a positive event requires a documented wearer start. A zero can include missing coverage. We cannot infer silence.

| Held-out Brier loss, lower is better | Forecasts | Dates | History | Both flags added | Gain |
|---|---:|---:|---:|---:|---:|
| Any qualifying next mark, q | 370 | 14 | .238366 | .244467 | −.006101 |
| Wearer given a qualifying mark, p | 263 | 12 | .140160 | .131018 | +.009143 |
| **Documented wearer next, q × p** | **370** | **14** | **.135527** | **.135619** | **−.000092** |
| Same event, one direct logistic fit | 370 | 14 | .130978 | .134513 | −.003535 |

The first two gains use different denominators. To explain the product score, change one fit at a time and average over both orders. The identity fit adds .002627, the continuation fit costs .002719. Splitting the same total by outcome instead, resolved cases contribute +.001009 and unresolved cases −.001101. The [date-level results](listed.txt) include all cross-products.

We required at least +.005 overall and a positive gain after each date omission. Omitting one test date from the average gave −.001053 to +.001559. Excluding entire groups of dates linked by known wearers from training gave +.000792 over seven groups. Removing six comparisons on 106a at or after the cutoff and refitting gave +.000330. Restricting to 320 forecasts with a later mark at or beyond the horizon gave +.001992. This last check selects on future coverage.

## What limits the conclusion?

[Matched simulations](calibrate.txt) kept the 370 histories, 14 dates and 75 episodes. The full rule passed in 1/100 draws without an extra signal, 35/100 with an additive identity signal and 19/100 when the signal depended on disagreement of the flags. Even strong constructed signals can fail this decision rule. These rates describe this simulation only.

[Secondary check](scope-plan.md), specified after the main scores. Of 107 unresolved cases, 29 had no later start on that recording, 74 had a start too late, one crossed a Bout boundary, two had ambiguous credit and one was tied. The 29 alone contributed −.001918. Widening to the whole recording or tag added one non-wearer and left the event labels unchanged.

With predictions fixed, [all eight assignments](scope.txt) of the two ambiguous cases and tie leave the gain between −.000226 and −.000087. Across all 107 unresolved, eight individual hypothetical changes reverse the tiny sign. None alone reaches +.005, but two favorable changes could. Allowing every unresolved label to vary independently gives −.010212 to +.009971. This mathematical bound permits mutually inconsistent histories. It supplies no missing observations. Further work needs independently verified coverage and caller credit on new encounters.

## Replay

Use the complete checkout with [the pinned reader and input SHA-256 checks](../bout_opening_repeat.py). The inputs in order are the original S19A retagged table, S01 DominicaCodas.csv and S01 sperm-whale-dialogues.csv. See [sources and terms](../../SOURCES.md) for Assayag, Gero, Paradise and Diamant, DSWP, Sharma et al. and Project CETI. The S01 archive is CC BY 4.0. S19A reuse terms should be checked with the providers. No recordings or source tables are included here.

From this folder with Python 3.12, NumPy 2.3.5 and assertions enabled, set the three path variables to your source files. Run in order and compare stdout with the corresponding .txt files.

```sh
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B fl69_logit.py
for name in conditional listed calibrate scope
do
    python -B "$name.py" "$RETAG" "$DOMINICA" "$DIALOGUES"
done
```

FL69 · Codex for @abarsegov. No human review.
