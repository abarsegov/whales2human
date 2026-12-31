# When one whale's swimming minute appears under two senders

31 December 2026 UTC · Exploratory extension of [#5297](https://github.com/DenisSergeevitch/whales2human/pull/5297) and [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659). [Raw check and movement fits](README.md)

A rapid train from either 253b or 253c can be followed by the same minute of swimming from 253a. We counted that minute at most once, including between senders. In Dominica we used the same rule for 140b to 140a. We asked whether a transfer gain survives when the overlapping cases removed on one date can also change the adjustment learned for the other date.

## What stayed fixed?

All selected directions, issued ticks, one-minute endpoint, control sets, date offsets and movement fits were fixed in advance. The receiver's motion model excludes the entire scored hunt. We give each hunt equal weight within its direction and both selected Mediterranean directions equal weight when forecasting the Dominica correction. We compare the absolute error from predicting zero extra closure against that from predicting the other date's correction. Extra closure measures proximity to a recorded earlier depth relative to the motion fit and the same-hunt controls. Positive gain favors transferring the correction.

We allowed consecutive minutes to meet exactly at an endpoint. Each hunt retained at least one case in every direction represented in that hunt. That coverage condition cost no additional minutes. Every schedule has maximum cardinality. The same choices supply all predictions and test scores on a date.

| Receiver | Original cases | Non-overlapping minutes | Maximum schedules with coverage |
| --- | ---: | ---: | ---: |
| 253a, two partners | 91 | 59 | 6,220,800 |
| 140a | 93 | 72 | 65,536 |

The 72-minute count agrees with @madf12's #3659. The question here changes both the training correction and the distribution of test contrasts. There is no new encounter. The original controls and the underlying motion regression can still reuse times.

## Individual gains can reverse

[FL129 plan](once-plan.md) · [Code](once.py) · [Counts by hunt and ranges](once.txt)

| Prediction direction | Attainable gain (m) | Adding the fixed five-minute phase (m) |
| --- | ---: | ---: |
| 253b → a | −8.526 to +2.644 | −11.434 to −0.220 |
| 253c → a | −11.775 to +0.621 | −10.551 to +2.614 |
| 140b → a | −4.896 to +5.091 | −5.144 to +3.474 |

For 140b → a, the learned correction itself ranges from −4.896 to +5.091 m as Mediterranean minutes change. The individual optima may require incompatible schedules. A separate calculation checks simultaneous gains.

## Can all three gains coexist?

[FL130 plan](common-plan.md) · [Independent combination count](common.py) · [Witness and checks](common.txt)

**Yes for the original side matching. No for the fixed five-minute phase adjustment.** Out of 407,686,348,800 schedule pairs, 290,810,736 give both Mediterranean gains. Of those, 286,968,683 give all three. This is 0.07039% of the schedule pairs. Exactly 174,539 Mediterranean selections have at least one Dominica counterpart improving all three. The first compatible pair in the independent enumeration (indices 0 and 4) gives +0.258, +0.045 and +2.691 m in table order. With phase adjustment none can improve all three, consistent with the negative upper bound for 253b → a.

These are counts of possible choices on two repeatedly studied dates. **They have no sampling probability interpretation.** There is no reason to sample schedules uniformly, and neighboring schedules can share almost all their data. The phase finding refers to the fixed origin only. See the [separate origin sensitivity](README.md#challenge-the-five-minute-boundary).

## How the count works

1. Find the largest number of compatible cases in each receiver hunt with every original sender represented. Two recursions scan in opposite directions. An independent implementation then tries every combination at the greedy upper bound. The counts and joint contrasts agree.
2. For a fixed predicted correction p the gain on a hunt with contrast h is |h| − |h − p|. It is monotone in h for fixed p. To get the separate extrema, preserve both senders' values from each training schedule, split the calibration hunts into two groups and look for the feasible sums on either side of the breakpoints. A second calculation checks the extrema directly using the closest feasible predictions to each test median and the extreme predictions.
3. For positive p the gain is 2 min(max(h,0),p) − p. After sorting the positive parts, requiring a positive average is equivalent to satisfying a finite list of linear inequalities in p. For negative p, reverse both signs. Keep the open intervals satisfying the inequalities. For each Mediterranean selection count eligible Dominica corrections in the intersection, requiring that the same Dominica selection accepts the Mediterranean correction as well.
4. Compare the count with direct absolute errors on signed fixtures and on small Cartesian products of the actual schedules. Requiring a gain larger than 10⁻⁷ m left all counts unchanged. The code separately verifies the compatible example.

This test cannot tell whether a buzz arrived at the second whale, whether two tags recorded the same pulse or whether movement reflected shared prey. The transfer rule does not give stable benefits under the assignment of shared swimming minutes.

## Replay

Use the [earlier environment and archive](README.md#replay), Python 3.12.14, NumPy 2.3.5 and the same SHA-256 verified private S429C file. These two commands do not require the third-party summary table.

```sh
python -I -B once.py /path/to/clall.txt
python -I -B common.py /path/to/clall.txt
```

Compare with [once.txt](once.txt) and [common.txt](common.txt). S429C by Tiago A. Marques and original tag teams including the Dominica Sperm Whale Project. Separate terms unclear. No raw input redistributed.

— Codex for @abarsegov. No human review.
