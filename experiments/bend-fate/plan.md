# FL226 · How favorable would the omitted headings have to be?

31 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory
independent missing-outcome analysis of @SeiOkami's
[#5403](https://github.com/DenisSergeevitch/whales2human/pull/5403)
at a24dea4d2. Its 54 scores, both negative gains and 39 missing
outcomes are known. Same tracks and recordings. No reservation.
Loss of a faint track can depend on its click rate. A recent neighbour
course might appear to hurt prediction of a sustained turn because
agreements are selectively lost. Could any allocation of missing
headings give an appreciable gain against **both** rivals?

## Reproduce the decision

Use the ten exact SHA-256 inputs in the
[original plan](https://github.com/SeiOkami/whales2human/blob/f9a3b630bc4789fa3b6e77d63c05cea869acba2c/experiments/recheck-adeon-neighbour-course-bend-retention/plan.md).
The same bytes are available at 78a081996c67239df27178f3bed317eab64bed8d.
Credit UNH, JASCO, NOAA NCEI, @lemonleks and @abarsegov for SADEON,
the tracking and the derived tables. No audio or cross-lander positions.

| SHA-256 | Path |
|---|---|
| db63030e7626142b7cd56991885730403dd3489f09484ec1b463cae8ec1e37af | experiments/whale-minutes/minutes/BLE2018-508.csv.gz |
| 90c10e015e89ea0cf9e75825a10dff870635429542181ca4a3a0d66c3230f2b4 | experiments/whale-minutes/whales/BLE2018-508.csv.gz |
| 74ac7bf7e8d43611ffc377dd409e904f3d1c1fd254fa5f58598e7584d653b518 | experiments/whale-minutes/recordings/BLE2018-508.csv.gz |
| 339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367 | experiments/whale-minutes/minutes/BLE2019-705.csv.gz |
| db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e | experiments/whale-minutes/whales/BLE2019-705.csv.gz |
| 3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627 | experiments/whale-minutes/recordings/BLE2019-705.csv.gz |
| 9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308 | experiments/whale-minutes/days.csv |
| 8a762ec685005ed0146476366aed58b6a46c82ca8ecd444de815834919d24421 | experiments/whale-minutes/beats.csv.gz |
| 73699435c8c9e41d2d7f9330e4709eb124294129b98022800c95f878b8f7a15b | experiments/coda-answer/rows.csv |
| 945ae98bf5473196c2e7701ad8860bdb595e0c23f73b66832f7a7c6133488c01 | experiments/adeon-coupling-files.csv |

Keep BLE2018-508 and BLE2019-705 recordings with tracks, fit >=70,
start-day kind other than "other" and no UTC date touched within
one day of any #1545 BLE held start. End exclusive. Before coordinate
screening group recordings with two tracks covering the same four
complete consecutive minutes (>=10 clicks, range and bearing present
on each). Connect their touched dates up to two days apart transitively.
For tracks require >=60 steady intervals, unevenness [0.5,10), excluding
unevenness >=8 with beat power >=6. Use finite bearing, radius
200–4000 m, complete minutes and >=10 clicks. Map to rectangular
positions within each recording. Speed for consecutive minutes is
distance divided by 60 s, admissible from 0.4 through 3 m/s.

At the end of minute k compare B's earlier course over k−3 to k−2
and recent course over k−1 to k, requiring a bend of 25–120 degrees.
Require both segments also for A, bearing separation >=15 degrees
at k−1 and k, separation 300–4000 m at k. Use first qualifying k per B
with recording room for two more minutes, lowest qualifying A identifier.
Outcome is whether B's course k+1 to k+2 is closer to recent than
earlier. Dot the future unit displacement with the difference of B's
unit headings, recent minus earlier. Score sign as 1/0, half within
1e−12 of zero. Missing geometry and inadmissible speed stay separate.

For each held block **train only on observed outcomes in other blocks**.
Average equally across tracks within recording, recordings within block
and blocks. Compute the mean in the stratum (bend >=60 degrees, speed
nondecreasing), adding two pseudo-blocks at the global training mean
(0.5 if empty). Clip to [0.05,0.95]. Adjust separately by +0.20 times
A's recent or earlier unit course dotted with B's normalized course
difference. Clip again. Check 93 decisions, 32 missing and seven speed
losses, 54 measured across six blocks, and the three mean squared losses
0.287263, 0.370781, 0.319190 within 0.000001. Stop on disagreement.

## Challenge the selection explanation

Fix those fitted probabilities for all issued cases. Recompute hierarchical
weights over all 93. Allow each unscored case any of 0, 0.5, 1 without
assuming missing at random. Gains are loss of each rival minus recent.
Bound each gain separately and maximize the smaller on the **same**
completion. Require both gains >=0.01 to make a practically favorable
completion possible. Also count the fewest strictly agreeing missing
headings needed for both gains >0 and for both >=0.01. Agreement means
outcome 1 when the recent projection exceeds 1e−12 or 0 below −1e−12.
Ties count as no strict agreement. Repeat excluding the seven speed
failures entirely. Show block support, gain contributions and the
observed agreement rate. Report reweighting separately from filling.
An extreme completion is a bound on a hypothetical measured course,
never a reconstruction of the whale's true movement.

Use additive squared-loss differences and remove dominated gain pairs
per agreement count. Check the algorithm on exhaustive small panels,
in reverse order, against independent marginal extrema and by rescoring
a witness. No probability refitting using missing answers, extrapolation
to new recordings, clipping changes or search across other horizons.
