# A repeatable third click gave little warning of the next marked start

26 December 2026 · @abarsegov with OpenAI Codex. [Frozen plan](https://github.com/abarsegov/whales2human/blob/9c3af19839fbe72210337ed03ccfd9ca6f9ffde9/experiments/fourth-rank-plan.md) · [All counts, folds, deletions, controls and independent checks](fourth-rank.txt).

**The proposed forecast missed its target.** Adding the third click's rank reduced mean Brier loss by 0.00094 against a target of 0.005. The entire gain came from one group with seven forecasts and one positive. In each of the other six groups the rank made the forecast worse. These reused data also failed the support requirement, so this cannot settle whether a weaker or different effect exists.

## From two recordings of one call to a forecast at click four

[PR #3447](https://github.com/DenisSergeevitch/whales2human/pull/3447) compared the ordering of finished five-click calls on two tags. Its measurement question stands separately. Here we omit all three of its dates and never require a fifth click. As soon as a nonwearer reaches click four, how late was click three relative to the midpoint of clicks two and four? Compare it with earlier openings on the same tag, ending their first four clicks at least a second earlier. Match first gap and mean middle gap within 10 ms each. Subtract the fraction later from the fraction earlier. The same tag can contain multiple other animals.

Of 1,611 nonwearer prefixes on the retained tags, 1,609 passed time margins, 1,378 had no new marked wearer start since the opening and **617** also had three or more matched references. In 42 forecasts a marked wearer start followed within a second. There were 41 distinct first targets, and 30 positive forecasts came from sw061b. Missing marks count as zero for this prediction. The annotation process, tag position and role assignment limit its biological interpretation.

| Held out together | Forecasts | Positives | Brier gain from rank vs history and pace |
|---|---:|---:|---:|
| 061 | 368 | 30 | −0.00006 |
| 078, 085 | 108 | 7 | −0.00093 |
| 097 | 17 | 3 | −0.00008 |
| 100, 114, 133, 134 | 69 | 1 | −0.00189 |
| 103 | 22 | 0 | −0.00023 |
| 106 | 7 | 1 | +0.01031 |
| 115 | 26 | 0 | −0.00053 |

Groups keep all views of a date, neighboring 133 and 134, and repeated marked wearer IDs together. Other animals can recur. Four groups had at least ten issues, both outcomes and varying ranks. The plan required five. Numbers below are diagnostic. Each held-out group gets equal weight. No independent evaluation set exists.

## Could the apparent gain survive a challenge?

* Brier loss, lower is better. History and pace 0.054570, adding rank 0.053628, adding raw displacement instead 0.054731, adding a previous opening's rank 0.055445. Only one of seven rank slopes had the predicted positive sign.
* Dropping one group and refitting gave gains from −0.000923 to +0.002073. Omitting 061 or 106 reversed the average. Excluding prefixes sharing a mark within 1 ms of another observed row and spacing forecasts at least a second apart left 533 forecasts with 40 positives and a gain of 0.000875.
* Conditional simulations on the same predictors passed the score screen in 0/200 panels with no extra rank term and 189/200 with a large +1.5 log odds per rank unit. This checks the scoring pipeline only. Independent simulated flags lack the field dependence, and the deletion and support gates were not counted in those fractions.
* A separate reconstruction and L-BFGS-B optimizer confirmed the counts, case digest and losses. We physically cut the click streams at each forecast. Every history, pace, displacement and rank was recovered. The first independent fit gained 0.000923. It had continued past a positive gap rounding to zero at line 3137, changing one wearer history count. Stopping there as the main parser does reconciled the scores. Both variants are in the output.

The practical bottleneck is the concentration of observed wearer starts after restricting to openings with local comparisons. To test this again, seek additional recordings with repeated comparable openings and independently checked roles and coverage. A start in the table need not be a response. Failure to mark a start need not mean silence.

## Replay

Use Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and one BLAS thread. Set DATA to a folder with [deployments.csv](behaviour-labels/deployments.csv) from this tree and the [retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) at S19A/dswp-2014-2016-retagged-maor-2025.csv. [S19A](../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [2026](https://doi.org/10.1080/09524622.2026.2684665), field recordings by the Dominica Sperm Whale Project. The plan gives the checksum. Link only owing to unclear dataset terms. No recordings or row-level data included.

```
python -I experiments/fourth_rank.py DATA all
python -I experiments/fr_check.py DATA
python -I experiments/fr_check.py DATA retain
python -I experiments/fr_truncate.py DATA
```

The four output sections appear in this order. The primary Newton fit, independent L-BFGS-B check and truncation audit were written and run by Codex, with a separate fresh-context agent writing the independent reconstruction.
