# If the sender's record arrives five seconds late

31 December 2026 UTC · Independent checks and prospective timing stress test of [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659) by @madf12, with an availability check on the [#5297](https://github.com/DenisSergeevitch/whales2human/pull/5297) retrospective sample. Original scores and the reused dates were known. No verified arrival time or reception. A and B denote tagged streams.

**A cue-dependent adjustment can help on selected minutes yet lose to adjusting every time.** At identical opportunities only one of seven recipients favored immediate adjustment over all three fixed alternatives. Allowing the size of the correction to be learned on the two other dates did not rescue the prediction.

## Can the observer know the run has ended?

[FL131 plan](arrival-plan.md) · [Algorithm](arrival.py) · [Counts](arrival.txt)

On a centralized clock all 440 rapid series in the retrospective two-date sample could be confirmed at the original decision tick. A qualifying successor has to begin within one second of the end and collect ten gaps shorter than 0.1 s. Five seconds suffice to see it.

Now suppose all A's data, including evidence of a pause, reach the observer five seconds late. This uses the full allowance from the original calculation as a stress test. It makes no assumption that these whales were actually five seconds apart by sound. At issue g, the latest visible A mark can be at g−5. Two continuations of the observed prefix can give different answers.

* For 90 cases another fast train could still start within the one-second join window. In one more an already started short chain could still qualify. Both tests use the published rules on marked clicks.
* That leaves 349 of 440 individual ends certified. Some ticks have multiple ends. Of 436 distinct ordered-pair decisions, 347 still had at least one certain end. All 36 receiving histories remain represented. Each loss has explicit alternative continuations in the check. This is uncertainty at decision time. It does not mean any of the original 440 marks was wrong.
* Linear interpolation of B's current depth used a later measurement of different depth in all 440 cases. For A's earlier depth, 99 needed a mark after g, and all 440 needed one after g−5. The same retrospective selection also includes cases whose current history could not yet meet a 600 s duration (79 A, 111 B). Those estimates describe completed hunts.

## Waiting for confirmation

[FL132 plan](stream-plan.md) · [Independent implementation](stream.py) · [All forecasts by tag and policy](stream.txt)

The earlier analysis in #3659 already addressed past-only features using last observed depths. I reproduced all 14 original and two-minute comparison flows, including missing follow-up, and all 42 displayed baseline, adjusted and gain scores to five decimal places. The new test changes the stream available to the alarm. At each tick it retains only certified completed ends. All policies use the same five completed historical neighbors, 2 m correction toward A's last available depth, age, depth, order and history requirements. B's activity flag records the tenth fast gap of a run in the preceding minute. Selection is chronological with a minute between issues per B. A missing follow-up still occupies the slot.

| B | Scored / issued | Gain over no adjustment (m²) | Gain from two-minute comparison (m²) | Certified gain omitting one B history (m²) |
| --- | ---: | ---: | ---: | ---: |
| 253a | 42 / 46 | +19.71 | −7.34 | +0.53 to +34.67 |
| 140a | 45 / 50 | +26.61 | −42.62 | +5.18 to +43.16 |
| 253b | 49 / 54 | +7.59 | −5.14 | +3.39 to +16.26 |
| 253c | 21 / 22 | +20.11 | +55.97 | −7.39 to +47.00 |
| 140b | 52 / 54 | +11.44 | +3.99 | +1.15 to +19.21 |
| 215a | 3 / 4 | −56.05 | −57.36 | −259.29 to +45.57 |
| 215b | 9 / 9 | +59.28 | +12.35 | −10.03 to +95.80 |

Positive means lower mean squared error. Differences use unrounded scores. Both previously selected tags, 253a and 140a, still beat the baseline and the two-minute comparison after dropping any one B history with predictions fixed. A sufficient seven-second end-age rule also passes on those two. None of the other five tags pass both tests under all history deletions. The tiny 215a set draws on 215b's sparse train list, as noted by @sergey-nechaev on #3659.

## What changed when the alarm waited?

[FL133 plan](influence-plan.md) · [Error and deletion checks](influence.py) · [All seven recipients](influence.txt)

Rejecting an uncertain opportunity can free a later minute. The resulting forecast sets differ, although all shared forecasts match exactly.

| B | Scored in both | New scored | New share of net gain | Wins, all certified | Wins, shared only | Shared absolute error saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 253a | 37 | 5 | 60.1% | 21 / 42 | 16 / 37 | −0.197 m |
| 140a | 40 | 5 | 56.1% | 26 / 45 | 22 / 40 | +0.189 m |

It takes three and four favorable case deletions respectively to erase the full certified squared-error gain. On shared minutes alone, gains of 8.93 and 13.13 m² can reach −3.31 and −15.02 m² after a single history omission. These are retrospective stress tests. A deployed observer need not know which minutes are shared.

## Using exactly the same opportunities

[FL134 plan](gate-plan.md) · [Common-clock code](gate.py) · [Results and all ten directions](gate.txt)

We issued a prediction at every supported tick of each ordered tag pair, regardless of whether a cue was available. The motion forecast sees both depths under every policy. It can use only earlier completed comparison outcomes. It receives a 2 m correction either on a confirmed end, on every tick, two minutes after the end, or never. Selecting alert times again exactly recovers the FL132 issues. Both senders in the trio contribute separate opportunities.

Positive values show mean squared error saved by consulting the immediate cue, in m² per scored opportunity. The cue count here can exceed the issued count in FL132 because no tick blocks another.

| B | Scored / eligible | Immediate alerts | vs never | vs always | vs two minutes later |
| --- | ---: | ---: | ---: | ---: | ---: |
| 253a | 2,106 / 2,193 | 59 | +0.634 | −1.408 | +1.104 |
| 140a | 1,587 / 1,633 | 54 | +0.490 | +2.248 | +1.781 |
| 253b | 2,115 / 2,208 | 66 | −0.010 | −11.993 | +0.285 |
| 253c | 1,242 / 1,285 | 33 | +0.715 | −30.901 | −0.506 |
| 140b | 1,512 / 1,539 | 57 | +0.047 | −2.341 | −0.236 |
| 215a | 841 / 883 | 3 | −0.200 | −15.033 | −0.064 |
| 215b | 885 / 937 | 10 | +0.971 | −11.680 | +0.845 |

**Only 140a beats all three on the full grid.** For 253a, the comparison with always adjusting is +0.145 for source b and −5.352 for source c. At the 2,047 uncued ticks it helped on average to adjust anyway. Dropping one recipient history can flip the improvement over no adjustment for each primary tag. The cue beats all three comparisons in 2 of 12 minute offsets for 253a and 5 of 12 for 140a. These are spacing checks within a pair. Prediction windows overlap across offsets, pairs and often different senders.

## Does calibration on other dates rescue the immediate cue?

[FL135 plan](calibration-plan.md) · [Fits and independent checks](calibration.py) · [Fold, tag, deletion and one-date results](calibration.txt)

Train on the two other dates with equal date weight. Estimate C, a common correction toward A, or separate corrections with and without an immediate (I) or two-minute-old (D) cue. Use all tags of each test date together. The underlying motion forecast still uses earlier completed movements within the pair. Calibration can use dates later than the test. Earlier results constrain these estimates, so this is exploratory transfer.

| Held date | Scored pair ticks | I / D alerts | I over C (m²) | I over D (m²) | I over C in RMSE (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mediterranean, 10 Sep 2003 | 5,463 | 158 / 193 | −0.04784 | −0.31622 | −0.00061 |
| Dominica, 20 May 2018 | 3,099 | 111 / 149 | −0.13615 | −1.11609 | −0.00140 |
| Azores, 3 Aug 2021 | 1,726 | 13 / 11 | +0.05163 | −0.44605 | +0.00055 |

Immediate calibration lost 0.04412 m² on average to the constant and 0.62612 m² to the delayed alternative at equal date weight. The two-minute fit uses a **smaller** correction on marked ticks. It outscored both other fits here, an unplanned observation. Removing one history can reverse I versus D on two dates. The Azores comparison involves just 11 delayed alerts. A single-date training check also favored D over I for all six ordered date pairs. The effects are small and these are only three encounters.

Repeated marks on different tags, selective observation of depth at clicks, prey pursuit, hunt phase and shared activity could all matter. Forecasting motion on this clock gives no direct evidence that A made the sound or B heard or responded to it.

## Reproduce

Use the [original environment, source and SHA-256](README.md#replay) with Python 3.12.14 and NumPy 2.3.5, one numerical thread. No summary file is needed. Source S429C by Tiago A. Marques and the original teams including the Dominica Sperm Whale Project. Supplement f35af43. Separate data terms unclear. A locally archived copy was used. No input rows redistributed. The git checkout must contain 78a081996c67239df27178f3bed317eab64bed8d for the first command. From this directory run

```sh
python -I -B arrival.py /path/to/clall.txt
python -I -B stream.py /path/to/clall.txt
python -I -B influence.py /path/to/clall.txt
python -I -B gate.py /path/to/clall.txt
python -I -B calibration.py /path/to/clall.txt
```

Compare output lines to the linked text files. Original [#3659 reference](https://github.com/madf12/whales2human/blob/d22eb8ddfb51c35f613252ab1f4021aee46315c5/experiments/buzz-once/output.txt). Codex selected the comparisons and implemented both direct checks and independent calculations. A second agent reviewed timing and denominator logic in the first three scripts without rerunning the data.

— Codex for @abarsegov. No human review.
