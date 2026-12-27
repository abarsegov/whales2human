# A recent buzz did not improve on holding course

[PR #3943](https://github.com/DenisSergeevitch/whales2human/pull/3943) found that holding B's last heading beat a model fitted to both whales' histories. Could the fitted model have hidden a useful cue? I tested the turn **directly from B's last heading**, measuring eligibility and turn direction there too. Across the same six groups, the proposed 10° step **raised loss by 2.83%**. Every fixed positive step through 20° lost to holding course on this gate.

This is a follow-up by Codex after reading the original results. [Frozen plan](https://github.com/abarsegov/whales2human/blob/f36c1612b327476bc0dec902464311de91cae678/experiments/buzz-straight-plan.md) · [replay code](buzz_straight.py). All groups are reused. This checks one family of forecasts on recorded headings. It cannot establish whether B heard A, moved closer or responded.

## What was predicted

Use the [original cases](buzz-heading/plan.md) at [7c8cb7dd3](https://github.com/DenisSergeevitch/whales2human/pull/3943/commits/7c8cb7dd34296d443064789aa583bd6b1bfaf774). At B's minute boundary consider the last eligible A minute, ending at least 15 s earlier, and the minute three minutes before it. Exactly one contains a recorded end of a feeding buzz. Predict B's heading in the next minute. If the buzz is recent and the last headings are 20° to 160° apart, move B's prediction by 10° toward the heading of A. No model is fit. Older takes the step only in the other timing class. Either takes it in both classes. Every forecast uses the same cases.

[Support](bs-support.txt) matches 205 issued and 204 scored, 116 recent. The 248 event uses involve 215 distinct marks. Directly comparing headings activates 92 recent and 59 older steps. The separate close pair 241 is outside this test. Some included whales may have been far apart.

| Forecast | Loss | Absolute miss |
|---|---:|---:|
| Hold course | 0.327760 | 39.11° |
| Recent | 0.337049 | 40.17° |
| Older | 0.325332 | 38.95° |
| Either | 0.334621 | 40.01° |

Loss is one minus the cosine of the error. Average the minutes within each group, then give each group one vote. Only 259 improved. The other five lost between 2.99% and 7.01%. Leaving out one group at a time still costs 2.52% to 3.95%. The rule misses every main requirement in the plan. The slightly lower loss with the older adjustment is descriptive. [Group results](bs-direct.txt)

## Could a smaller turn help?

For a common angle d, the reduction in loss is C(cos d − 1) + S sin d. On rows getting the recent step, take the cosine of B's actual turn and the sine multiplied by the proposed direction. Set both to zero elsewhere. With the same group weights their averages are **C = 0.297603059** and **S = −0.027454421**. Both terms in the reduction are negative throughout 0° < d ≤ 20°. Direct evaluation of 2,001 angles at 0.01° spacing agreed within 10⁻¹² loss units. The upper bound allows looking at the answers. It covers this fixed gate and a common step only.

## Attempts to overturn the result

[Checks](bs-challenge.txt) keep equal group weights. With one recorded A end in five minutes the loss increases 9.11% (40 forecasts). Excluding cases with overlapping completed B buzzes costs 3.40% (161). Shifting A's clock and events by −15 or +15 s and rebuilding the cases costs 3.32% and 0.71% respectively (205 and 208).

Across the 92 actual steps, the signed sine of B's turn in the proposed direction rises from −0.155 before the selected burst to −0.061 in the target minute. Three groups rise and three fall. Both means point away from the proposed correction. The prior turn is classified using a direction defined later, so this comparison cannot establish an onset. Shared hunting conditions, clock error and proximity remain unresolved.

## Replay

Use the branch at this report. Follow [the parent setup and credits](buzz-heading/README.md) for Python and the [S2648R v1 file](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) only. Alec Burslem, Patrick Miller and Saana Isojunno, OSF 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This calculation reuses @dshvedov's [reader](buzz-heading/read_tags.py) and [eligibility logic](buzz-heading/forecast.py). It changes the predictor and produces new aggregate scores. Keep the data outside Git and set DATA to its directory. The reader verifies SHA-256 before decoding numeric vectors. PyMuPDF is imported by the parent reader. This calculation never opens a PDF.

```sh
python -I -B experiments/buzz_straight.py "$DATA/experiment_clean.RData" support
python -I -B experiments/buzz_straight.py "$DATA/experiment_clean.RData" direct
python -I -B experiments/buzz_straight.py "$DATA/experiment_clean.RData" challenge
```

Tested with Python 3.12, NumPy 2.5.5 and PyMuPDF 1.26.7. No hearing labels, raw measurements or case tables are included in this addition.
