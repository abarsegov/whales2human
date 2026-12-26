# Can two nearby calls tell us which direction comes next?

26 December 2026 UTC · @abarsegov with OpenAI Codex · Independent follow-up for [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086). [Original plan](https://github.com/abarsegov/whales2human/blob/65fe9b8364934374e0478d42d2bc35d07538b150/experiments/hawaii-return-plan.md) · [Follow-up plan after seeing the ranking](https://github.com/abarsegov/whales2human/blob/870e6199efadd5d0cf0fe1d10d7d035ea7c941e8/experiments/hawaii-return-followup.md).

**The two-call contrast reproduces. The prediction about a third call failed.** For a rapid pair of calls from nearby directions we asked whether a larger difference in pulse shape predicts that the next call will come from nearer the earlier direction. We got 10 of 23 right. Always picking the earlier direction gets 12, always the later one 11. These are directions of detected calls. A return towards an earlier direction could involve a different animal.

## Starting observation

We used the same examined Hawaiian encounters as [T-3086](https://github.com/Tenischev/whales2human/blob/3a1940fd0c1db2450792cdd61a9af08f74ee2a7c/experiments/who-calls-next/details.md), where a short silence between close directions was associated with two less similar voices. We independently decoded the pulse profiles and reconstructed adjacent clear pairs. The pair statistic divides the sum of cross-half similarities by the sum of geometric within-call reliabilities.

| Silence after the first call | Pairs with decisive delay in T-3086 | Pairs in its middle band | Rebuilt similarity |
|---|---:|---:|---:|
| 0.6 to <2.5 s | 116 | 40 | .47931 |
| 2.5 to <10 s | 273 | 148 | .85100 |

This matches the published .48 and .85. We used the same floating point cuts for that replay. For the next-call question the frozen decimal interval was **above 0.05 through 0.30 ms** of absolute difference in the delay between hydrophones. The original descriptive band includes the lower end and excludes the upper. Our forecast starts with 40 short and 147 long pairs. [Reconstruction and edge audit](hr01d.txt)

## Forecast at the end of B

Call the earlier row A and the second B. We score C, the very next clear row, only when it begins within ten seconds of B ending, without overlap, in continuous recording coverage with usable direction. We never step over a clear row to find a favourable C. The score uses A and B only. Average the dot products of A's odd and B's even pulse profiles and the reverse after centring and normalizing each profile. Predict nearer A for similarity under .5, nearer B otherwise. This raw score avoids dividing individual noisy pairs by a small denominator. It differs from the aggregate statistic above.

| Short-pause forecast | C nearer A | C nearer B |
|---|---:|---:|
| Predict A | 10 | 11 |
| Predict B | 2 | 0 |

Of 40 starts, 14 lacked a timely next clear row and three overlapped. No ties, unusable next directions or coverage losses remained. A second implementation gave the same counts. Only four of six scored date blocks had both outcomes. The threshold strongly favoured A, so we checked the ranking as planned.

AUC asks how often the predictor gives a stronger vote for A on an A-nearer triple than on a B-nearer triple. Ties count half. We average over informative blocks equally. We required above .60, above .50 after every single block omission, and more correct than both constant guesses. The 20-case and four-informative-block minima were met, the performance criteria failed.

| Short-pause check | Scored | Informative blocks | Within-block AUC |
|---|---:|---:|---:|
| Main score | 23 | 4 | .313 |
| Remove 19 July, with distant groups | 13 | 3 | .333 |
| No intervening catalogue row | 17 | 3 | .111 |
| C within .30 ms of at least one direction | 18 | 3 | .133 |
| No shared call between triples | 18 | 3 | .356 |
| Rank by poorer self-agreement of B | 23 | 4 | .542 |
| Rank by greater delay scatter of B | 23 | 4 | .406 |

Omitting one block at a time put the primary ranking between .083 and .417. Two informative blocks each had only one A and one B. We did not reverse the prediction after seeing these data. [All prefixes, outcomes and omissions](hr02.txt) · [Independent tally by recording series](hr_independent.txt) · [Controls](hr03.txt)

**Do the voices themselves point to the nearer direction?** We used only the odd clicks of A and B for a second ranking (.365), leaving their even clicks to compare with both halves of C. Those comparisons favoured the nearer call on 7/12 A-nearer and 5/11 B-nearer triples. The presumed return cannot be assigned to an individual this way. Even the two halves share recording conditions. [Line-by-line comparisons](hr04.txt)

## Why the long pauses merited a second check

Long pauses gave 78 scored triples (24 A, 54 B), 61 without timely C, six overlaps and two unusable next directions. The binary rule still lost, 32 correct against 54 always B. The ranking was more promising at .678 over five informative blocks. We therefore planned a separate question on these known outcomes. Can the pulse difference improve predicted probabilities on a date block omitted from fitting?

The baseline uses the fraction of A outcomes in the training blocks. A logistic model uses the gap, delay change and its rate, absolute B delay, delay scatter and self-agreement of both calls and geometric reliability. The third adds the acoustic difference. We fixed scaling to the training rows and used the same coefficient penalty for both models. The table shows mean squared probability error (Brier score), lower is better.

| Weight | Training fraction | Timing, geometry, quality | Also pulse difference |
|---|---:|---:|---:|
| Equal date blocks | .19587 | .23144 | .22203 |
| Equal triples | .24339 | .27150 | .27363 |

Adding sound improved four of six blocks, with the largest gain on a block containing just one case. The gain of .00941 fell below the planned .010 even against the richer comparison. The simpler training fraction beat both. With 19 July excluded the acoustic addition increased error by .00968 per block and .01566 per triple. Keeping only disjoint triples or catalogue neighbours also failed to improve both averages. Flipping held-block labels left every prediction unchanged. [Scores by block](hr05.txt) · [Refits and label checks](hr06.txt)

## Limits and data

This test concerns the direction of the next detected clear call conditional on it appearing. It does not predict whether a listener responds. Missing calls, one moving whale, multiple animals along one bearing, orientation and direction error all remain possible. The source's global quality thresholds inherit the selection of its likely rows. This is a retrospective exercise on already examined recordings. Withholding dates from the fit cannot undo model selection on those recordings. An independent test needs additional encounters with caller identities resolved separately from voice, timing and the delay used to score C.

- [S08](../SOURCES.md#s08-hawaiian-array), [NOAA Pacific Islands Fisheries Science Center, Hawaiian Islands Cetacean and Ecosystem Assessment Survey 2017](https://doi.org/10.25921/e12p-gj65). [T-1539](hawaii-codas-card.md) provided the detections, delays, field encounter links and minute coverage. [@Tenischev with Claude Code](https://github.com/Tenischev/whales2human/tree/3a1940fd0c1db2450792cdd61a9af08f74ee2a7c/experiments/who-calls-next) supplied derived pulse profiles and the pair comparison. We used derived tables only.
- Of 2,802 catalogue rows, 1,328 cleared the original sharpness and scatter cut. The 1,089 supplied voice profiles cover the union of selected sets. All 15 usable clear rows lacking a voice lay too close to a file edge for the specified extraction window. No voice was imputed. Input was grouped by original series and linked for scoring across dates within a field encounter, reducing the full roster from 31 dates to 26 blocks. Only six contributed scored short triples. No split ensures different whales.

## Replay

Use the root of this commit on `abarsegov/whales2human`, branch `codex/hawaii-return`. Tested with Python 3.12 and NumPy 2.3.5. The three T-1539 tables are inherited from a2aac97bd. The script checks the SHA-256 of the voice table. Only aggregate diagnostics and references to public row numbers are provided here.

```sh
curl -fL https://raw.githubusercontent.com/Tenischev/whales2human/3a1940fd0c1db2450792cdd61a9af08f74ee2a7c/experiments/who-calls-next/known-voices.csv -o known-voices.csv
python experiments/hr_pairs.py experiments known-voices.csv
python experiments/hr_independent.py experiments known-voices.csv
python experiments/hr_return.py experiments known-voices.csv primary
python experiments/hr_return.py experiments known-voices.csv controls
python experiments/hr_return.py experiments known-voices.csv halves
python experiments/hr_increment.py experiments known-voices.csv increment
python experiments/hr_increment.py experiments known-voices.csv challenge
```

[Pair reader](hr_pairs.py) · [Independent directional count](hr_independent.py) · [Forecast and controls](hr_return.py) · [Conditional prediction](hr_increment.py)
