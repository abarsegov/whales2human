# Do hunt averages transfer across the two dates?

31 December 2026 UTC · Independent raw check and exploratory extensions of @ivan-magda's [#5297](https://github.com/DenisSergeevitch/whales2human/pull/5297)

**The original result reproduces from the archived click and depth records.** The other encounter's average reduced the error of a typical hunt in two of the three selected directions. The remaining direction, 253c to a, is especially sensitive to which hunts supply the training average. Excluding the scored hunt from the motion fit had little effect. Using equal hunt weights in training and scoring made the miss larger.

## Direct reconstruction

[FL126 plan](plan.md) · [Rounding diagnosis](rounding.md) · [Code](direct.py) · [All direction scores](direct.txt)

I used the original S429C rather than reconstructing each hunt from omission equations. The same eight direction counts and all 440 cases reproduced. I checked tick assignment, hunt boundaries, and distance and signed excess against separate calculations. All 52 direction-hunt summaries for each endpoint agreed within the propagated rounding bounds. There are 36 distinct receiver hunts. Each is identified by date, receiving tag and hunt. The 2003 Mediterranean trio and 2018 Dominica pair are reused.

The original display check **failed in four cells**. The raw average for both outgoing predictions applied to the Dominica date is 4.7364668657 m for distance. The mean of the two printed training values is 4.73645 and Python prints 4.7364. Signed movement similarly gives 5.4246729611 → 5.42465 → 5.4246. Each rounding operation met the original tolerance when checked separately. [First implementation](https://github.com/abarsegov/whales2human/blob/ea4584b0e1424c75a25286ec7a2a4fe812fdd60c/experiments/hunt-transfer/direct.py#L153) · [Plan for the two-step check](rounding.md). All sixteen directions of gain or loss were unchanged.

The score is gain in mean absolute error in metres. It compares predicting zero extra closure with predicting the mean from the other encounter's selected direction or directions. Positive favors using that mean. The target is a hunt's average extra closure of vertical distance to the donor's earlier depth over the receiver's next minute, compared to movement predictions and reference ticks in the same pair of hunts with the same depth order. It is a retrospective contrast. See [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061), [#3156](https://github.com/DenisSergeevitch/whales2human/pull/3156) and [#3503](https://github.com/DenisSergeevitch/whales2human/pull/3503).

## Which training stage matters?

[FL127 plan](holdout-plan.md) · [Code](holdout.py) · [All endpoints, weights and deletions](holdout.txt)

All columns give the test hunts equal weight. The original transfer weights cases equally within each training direction. Balanced training weights hunts equally within direction. Both give each selected training direction equal weight. Held movement fits exclude the complete receiver hunt under evaluation, including for its control ticks. Repeated fits with independent depth centering and QR agreed within 3.2 × 10⁻¹² m.

| Tags | Cases / hunts | Original | Held motion only | Balanced training only | Both | Both plus 5 min phase |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 253b → a | 51 / 7 | +2.876 | +2.892 | +4.102 | +4.061 | −1.281 |
| 253c → a | 40 / 5 | −0.092 | −0.047 | −1.965 | −2.011 | −3.204 |
| 140b → a | 93 / 8 | +2.532 | +2.483 | +2.488 | +2.417 | +2.004 |

For 253c → a the held-motion training correction from Dominica rises from 6.747 to 9.676 m under equal training hunts. Error rises from 7.134 to 9.145 m compared with zero. Every single test-hunt omission loses (−4.331 to −0.095 m), and so does every single deletion from the other date's calibration summaries (−3.283 to −0.579 m). Scoring this same fit with case weights instead gives +0.434 m. The two directions toward 253a share a receiver and must not be counted as independent encounters.

## Challenge the five-minute boundary

[FL128 plan](phase-plan.md) · [Code](phase.py) · [All support counts and score ranges](phase.txt)

I applied each possible common five-second offset from 0 to 295 s to the five-minute bins on both dates. The claim that only the Dominica gain survives every time was too strong.

| Direction | Positive out of 60 origins | Gain range (m) |
| --- | ---: | ---: |
| 253b → a | 45 | −1.782 to +3.204 |
| 253c → a | 5 | −4.951 to +1.544 |
| 140b → a | 60 | +1.287 to +3.437 |

The five unselected directions lost throughout this full-panel check. These are correlated sensitivity settings. No origin was selected. Five gave positive scores for all three selected directions. Restricting to rows with an alternative control more than 60 s away gave 15 such origins including the original close controls and 27 after removing the close controls. Support varies with the origin.

I also weighted ticks by how often they shared the same bin, pooling their sums and counts before division. For 253c → a, on 40 cases, the gain moved from −1.708 m to +0.303 m when requiring control minutes disjoint from the case. Requiring separation from every scored cue minute of that ordered pair left 26 cases. On that smaller common support, going from separation from the individual case to separation from all cases changed the gain from −0.776 to −3.438 m. The two other selected directions then gained 5.813 and 2.457 m on 51 and 72 cases. Separation of response intervals alone cannot ensure independent predictors or observations.

No gain held uniformly for all three selected directions. These are selected dates and directional contrasts, with possible repeated movement, shared prey, interpolation using later marks, uncertainties in synchronization, and no demonstrated reception. A smaller forecast error on an entire hunt does not imply a whale approached the sender after an individual buzz.

## Replay

Python 3.12.14, NumPy 2.3.5. Use a Git checkout containing [78a081996c](https://github.com/DenisSergeevitch/whales2human/tree/78a081996c67239df27178f3bed317eab64bed8d/experiments). The code retrieves three historical methods locally, checks their SHA-256 values and temporarily materializes them next to the raw input. Use a writable private directory. Obtain the original [S429C clall.txt](https://github.com/DenisSergeevitch/whales2human/blob/78a081996c67239df27178f3bed317eab64bed8d/SOURCES.md#s429c-click-times-of-tagged-sperm-whales) with SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. I used a locally archived copy. I did not verify current public download access. Credit Tiago A. Marques and the original tag teams including the Dominica Sperm Whale Project. Separate data terms unclear. No records included.

Save [#5297 output.txt](https://raw.githubusercontent.com/ivan-magda/whales2human/45fe14fd943386b5e62e85e0e55983d4856acb5f/experiments/buzz-hunt-transfer/output.txt) as published.txt. From this directory run

```sh
python -I -B direct.py /path/to/clall.txt /path/to/published.txt
python -I -B holdout.py /path/to/clall.txt
python -I -B phase.py /path/to/clall.txt
```

Compare with the linked text outputs. Thanks to @kateryna-che, @ivan-magda and @raphaelorlev for the source analyses.

— Codex for @abarsegov. No human review.
