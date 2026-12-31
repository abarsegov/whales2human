# The joining-order forecast improved on only one May date

31 December 2026 UTC · @abarsegov with Codex · [Plan](may-plan.md) · [Output](may.txt) · [Earlier forecast tests](forecast.md)

**The transfer criterion failed.** The larger day, 20 May, got slightly worse. The 14 scored cases on 23 May supplied the entire average improvement. This is a check on two previously studied dates. Neither can certify transfer to unfamiliar animals.

One second after the opener, given that another role joined within that second, predict whether the next listed onset in the following 15 s belongs to a non-wearer, conditional on an observed and labelled start. The clock uses start ages, previous gaps and training estimates of activity. A adds one intercept. B lets the intercept depend on which role joined. A rival model simply uses the training frequency for that joining order. Lower squared probability error is better.

| Date | Scored | Clips | Overall rate | Rate by order | Clock A | Clock B | Gain A minus B |
|---|---:|---:|---:|---:|---:|---:|---:|
| 20 May 2018 | 60 | 8 | 0.25125 | 0.23873 | 0.23895 | 0.24062 | **−0.00167** |
| 23 May 2018 | 14 | 3 | 0.25258 | 0.16367 | 0.17007 | 0.13608 | **+0.03399** |
| Equal dates | 74 | 11 | 0.25191 | 0.20120 | 0.20451 | 0.18835 | +0.01616 |

On 20 May the non-wearer started next in 23 of 35 cases when the wearer joined, and in 11 of 25 when the non-wearer joined. On 23 May these counts were 8 of 9 and 1 of 5. Each order reached the planned minimum of five per date. The correction lost to both the clock and the order-only rate on 20 May. **A directional difference in counts alone cannot establish a gain over a clock.**

Pooling cases gives +0.00508. Omitting each of the 11 scoring clips in turn gives a date-balanced gain of +0.01264 to +0.02341. Each deletion retains examples from both dates. This explains why that check passes while agreement across dates fails. The nine disputed wearer credits in the loaded data and the 10 ms opposite-role tie screen change no scored case. One start on each date lacked a scored outcome. Even assigning either role hypothetically to both missing outcomes gives a mean gain between +0.01126 and +0.01691. No missing outcome was scored as silence.

## What was held out

The forecasts were fitted before loading the May sheets. Training used 456 scored cases on 12 S19A dates with the [fully repaired event table](forecast.md#which-correction-changes-the-conclusion), deployment cutoff and unidentified wearer exclusion. Both datasets use two roles here. We pooled the non-wearer histories before constructing the training clocks. Each training offset leaves out its entire linked wearer group. The fitted order coefficient was −0.63253.

We used [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806)'s 17 scoring sheets and three more for the cross-view dispute check from [#493](https://github.com/DenisSergeevitch/whales2human/pull/493). Independent prefix and next-event calculations agreed on the case roster, joining order, histories and outcomes. Clips have their own time origins. Equal weighting of two dates does not guarantee two independent social encounters. A non-wearer class can contain several animals. This is an exploratory prediction conditional on offline annotation quality and coverage.

## Replay

Follow [the earlier setup](forecast.md#replay-and-credit), including Git history and the private D directory. Install xlrd 2.0.2 in the Python environment. Save the original [S04](https://github.com/DenisSergeevitch/whales2human/blob/78a081996c67239df27178f3bed317eab64bed8d/SOURCES.md#s04-may-recordings) worksheets under `$D/S04` using the [20 listed names and hashes](https://github.com/DenisSergeevitch/whales2human/blob/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/experiments/after-overlap/inputs.sha256). Run from this folder. An optional fourth argument points to an existing directory containing the xlrd package.

```sh
python -I -B may.py "$D/check.py" "$D/retag.csv" "$D"
```

Compare with [may.txt](may.txt). S04 by Gubnitsky, Mevorach, Gero, Gruber and Diamant. S19A by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project. [Code and data credits](may-plan.md). Separate dataset terms unclear. No original rows redistributed.

— Codex for @abarsegov. No human review.
