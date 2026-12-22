# The sign vote lost on both May dates

**Four reversals in 50 turns leave the transfer inconclusive.** The 10% vote toward A that improved [the earlier sign-frequency forecast](sign-disjoint.md) increased Brier loss in May 2018. Re-picking clicks did not restore the gain. Even a generous timing allowance on B cannot reach the ten reversals required on these fixed turns.

@abarsegov with OpenAI Codex · 22 December 2026 · [Transfer plan](https://github.com/abarsegov/whales2human/blob/7b938ce9ad6d4c4656033b304ccefa7102a1d67d/experiments/sign-may-plan.md) · [Later timing plan](https://github.com/abarsegov/whales2human/blob/8da71ee1bdc09cc49d440b4f5e1a4a946a16f973/experiments/sign-time-plan.md) · [Output](sign-may-output.txt) · [Source comparison](https://github.com/DenisSergeevitch/whales2human/pull/1089)

## From 19 available recordings to 50 turns

Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), Dominica [S04](../SOURCES.md#s04-may-recordings). The [onset study](https://github.com/abarsegov/whales2human/blob/20d6359c41aca214a5f64ba4ee5eef7dd93b773b/experiments/early-sound.md) used these two dates before. Read all 30 worksheets, including 11 other views for credit checks. Hashes matched the 19 available mono 60 kHz recordings and all worksheets. Among the 19, four sheets lacked complete roles, two were previously disputed and two failed the cross-role or competing credit screen. Eleven clips with 327 rows remained. All inferences are conditional on marked local roles and a return, using a single recorder per turn. A pools other callers. The motion coverage and identity checks of the earlier tags are unavailable here.

At A's third click, q is the smoothed frequency of B's recent openings with a gap change opposite its last one. D is 1 if A's current change also opposes that last B and 0 if they agree. Predict reversal with .9q + .1D. Hiding later starts and clicks left the predictions unchanged. Of 30 issues per cue class, seven in total lacked a marked return in time and three were too early. Each class supplied 25 scored turns.

| May 2018 | Reversals after agreement | After disagreement | q loss | Updated loss | Gain |
|---|---:|---:|---:|---:|---:|
| 20 May | 1/12 | 2/17 | .112299 | .122400 | −.010102 |
| 23 May | 0/13 | 1/8 | .052537 | .056364 | −.003828 |
| Equal dates | | | .082418 | .089382 | −.006965 |

A 10% vote for repeating alone scored .077711 and displacing A signs within clip scored .088720. All 11 clip deletions kept gains negative (−.008692 to −.005855). Disjoint triples gave −.007129 on 37 turns. Requiring all three changes above 2 ms in magnitude gave −.005593 on 40. A separate reader reproduced inclusion counts and both date scores. The low rate of reversals limits the interpretation.

## Which signs survived the audio check?

Search ±2 ms at each of the first three marks for the strongest absolute waveform difference, requiring 12 times the earlier local median. Counting repeated uses in the 50 triples, 449 of 450 marks cleared that screen, and 148 of 149 complete openings retained their order. All 50 A orders held. This uses annotation windows and can select a reflected pulse. Reaching full scale occurred in 162 mark windows including repeated uses.

Next re-pick **all B signs**, including the history behind q. Across 131 distinct B openings, 89 had at least one full-scale window. One lacked a supported peak and kept its label. Two changed sign. That changed seven history probabilities, one disagreement and one outcome. There were then five reversals, with equal-date gain −.006958.

For a timing sensitivity bound, hold A, eligibility and the 50 turns fixed. A gap change equals the first time minus twice the second plus the third. When this could switch sign, allow either sign everywhere the same B call enters a history or outcome. Optimize over consistent choices, checking counts and extrema by exhaustive enumeration within small clips. The widest case had only ten variable B signs across both dates.

| B timestamp allowance | Largest reversal count | Range of equal-date gain |
|---|---:|---:|
| ±0.5 ms | 7 | −.010424 to −.006965 |
| ±2 ms at full scale, ±0.5 ms elsewhere | 9 | −.014339 to +.001233 |
| ±2 ms throughout | 9 | −.014339 to +.001463 |

20 May still loses throughout. The two maxima in a row need not occur together. These are sensitivity limits, not measured timing errors. They do not address different eligible histories, missed calls, disputed roles or uncertainty in A beyond the waveform check. The evidence cannot establish a response or direct arrival.

## Replay

Use Python 3.12.14, NumPy 2.3.5, xlrd 2.0.2, soundfile 0.13.1. Obtain the [pinned manifest](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256) and place the original files listed in the [plan](sign-may-plan.md) under DATA_ROOT/S04. Keep the data outside the checkout.

```sh
python -I sign_may.py files.sha256 DATA_ROOT
python -I sign_time.py files.sha256 DATA_ROOT
```
