# A more recent rapid train did not improve the next-minute forecast on 241

21 December 2026 UTC · @abarsegov with OpenAI Codex. One reused
Norwegian encounter. [#547](https://github.com/DenisSergeevitch/whales2human/pull/547)
used a caller minute ending 35–85 seconds before the decision. Here I
tested timing in the last 5–65 seconds, holding the train count fixed.
[#1006](https://github.com/DenisSergeevitch/whales2human/pull/1006)
asks about order across two later minutes. These targets differ.

## Can we use both rapid lists?

[Gate plan](close-rapid-plan.md) · [Code](close_rapid.py). On 29 August
2019, [#401](https://github.com/DenisSergeevitch/whales2human/pull/401)
reports sustained proximity for 241a/b. I used the pressure alignment
from [#505](https://github.com/DenisSergeevitch/whales2human/pull/505),
1.40 s after the reported tag-on times. On the common five-shift sets
after 19:30 UTC I reproduced its 289/258 minutes and median depth errors
.00430/.00469 m. Swapping the other tag's record gave 145.86/150.65 m
on 182/154 supported rows. This checks agreement of two processed
products. It leaves the physical offset open and does not change
[#300](https://github.com/DenisSergeevitch/whales2human/pull/300)'s
separate coverage exclusion.

Take 20 successive detections with gaps ≤100 ms and group qualifying
windows separated by less than 5 s. Place each bout by the first click
for this check alone. Compare with BUZZ_pres in S160W, a binary mark
for one or more buzz starts in a minute under the
[study definition, p. 4](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1#page=4).
Neither a positive minute nor a detected bout supplies a verified
acoustic arrival or an exact ground-truth start time.

| Tag | Bouts | In marked minutes¹ | In zero minutes¹ | Precision | Recall | F1 | Best shifted F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 241a | 442 | 360/372 | 9/1,028 | .976 | .968 | .972 | .596 |
| 241b | 178 | 153/333 | 6/920 | .962 | .459 | .622 | .314 |

¹ Counts of **minutes** with any bout. Six flags on A and one on B
were unavailable. Shifts were ±1 and ±2 minutes. Before 15:00, from
15:00 to 19:30 and later, recall was 20/23, 90/92 and 250/257 on A
versus 5/17, 36/86 and 112/230 on B. The smallest precision/recall
over hour deletions was .974/.965 on A and .958/.439 on B. Counting
all sliding windows located just 154/333 on B. Moving the B list ±2 s
gave 152/333 each way, omitting the 1.4 s adjustment gave 152/333 and
adding .11 s gave 154/333. Moving A ±2 s gave 356/372 both ways and
omitting 1.4 s gave 355/372. Only A met the planned precision and
recall threshold of .80 and F1 margin of .10. A first import stopped
before scoring because microseconds were too coarse. Nanosecond time,
a floating gap check, separate sequential scan and minute indexing
agreed. The source of the unequal coverage is unknown.

## Forecast using A only for timing

[Follow-up plan fixed after the gate](within-minute-241-plan.md) ·
[Code](within_minute_241.py). Use the **twentieth** click of each
qualifying first window, so detection is possible by the specified
time. At a B minute boundary at depth ≥20 m predict B's BUZZ_pres in
the next minute. Fit before 19:30 UTC (318 rows), omit the one
straddling minute and test later through the night (533 rows).
The B model uses B's depth, prior changes and five previous flags.
Context adds six A counts in adjacent minutes ending 5 s before the
decision. Score timing where the most recent such minute has exactly
one A detection. Multiply the context odds by √1.5 for the recent
half and divide by √1.5 for the earlier half. The times are relative
to the boundary on B, with no use of B's rapid list for prediction.

| A detected before decision | B marked, previous minute | B marked, next minute | Next rate |
|---|---:|---:|---:|
| >35 to 65 s | 33/72 | 32/72 | .444 |
| >5 to 35 s | 40/87 | 36/87 | .414 |

| Mean log loss, nats | B alone | Context | More recent | Reversed |
|---|---:|---:|---:|---:|
| One train, 159 rows | .521216 | .508649 | .514609 | .508713 |
| All 533, unchanged context elsewhere | .592471 | .601037 | .602815 | .601056 |

**Retire the increase for recent detections.** It cost .005960 nat
against context. The derivative of mean log loss at zero for the
signed log-odds increment is +.014522. Convexity rules out any positive
size improving on these fixed context predictions. On original B row
30034, a train 54.7645 s earlier lowered .06325 to .05225 before a
positive mark. This cost .19106 nat.

- Omitting each of 12 UTC hours in turn gave gains from −.00893 to
  −.00289. Of 158 nonidentity circular shifts of the early/late signs,
  113 did at least as well. This is an ordering control only.
- Moving A by −2 and +2 s and rebuilding both fits gave gains of
  −.006430 (158 decisions) and −.005622 (164). A second solver and
  direct probability losses agreed. Direct age comparisons matched all
  count and half-window assignments.
- The context fit beats B alone on the selected 159 rows but loses
  over all 533. A-count selection changes the evaluation population.
  A move within the minute is a different question from the value
  of knowing whether there was a train.

This is a later period of one already studied pair. The proxy gate
used both periods. Detection completeness, shared prey, ongoing
buzzes, processing and phase of the dive remain possible influences.
No within-minute resolution for B, verified path, causal response or
population accuracy follows.

## Replay

Python 3.12, NumPy 2.3.5, pandas 3.0.1, SciPy 1.16.3, rdata 1.1.0
and xarray 2025.12.0. Keep assertions enabled and original bytes.
D holds [clall.txt from Marques et al.](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
and [Supplementary_data.Rdata from Wensveen et al.](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata).
Credit the 3S field, DTAG and annotation teams, Kvadsheim et al. for
the deployment log, #300 for its transcription and @weals-theater
for the #505 alignment. Both inputs are hash-checked. Respect the
original data terms. No recordings, lists or tables redistributed.

```
export OPENBLAS_NUM_THREADS=1
python -I experiments/close_rapid.py D
python -I experiments/within_minute_241.py D
```
