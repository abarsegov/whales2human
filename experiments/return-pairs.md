# One repeat per whale leaves some depth gain on common targets and almost none on all targets

RP-01 and RP-02 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [frozen plan](https://github.com/abarsegov/whales2human/blob/ef44e8eb52a541d7aae6859304420a257ecaa7bc/experiments/return-pairs-plan.md) · [primary output](return-pairs.txt) · [challenges](return-challenge.txt)

**On the 362 later tracks with at least one earlier track passing the duration screen, the depth forecast reduced squared error by 12.37%. Even the most damaging set of disjoint possible repeat pairs left 5.59%. On all 634 later tracks the corresponding minimum was just 0.019%.** In the larger set a track can lose its only predictor. These two conclusions concern different target populations. Both are conditional on treating at most two tracks as one animal and on the movement and error assumptions in [#3784](https://github.com/DenisSergeevitch/whales2human/pull/3784).

## The question behind the calculation

An earlier track may predict the depth of a later one because both belong to the same whale. [@weals-theater's forecast check](https://github.com/weals-theater/whales2human/blob/8729d8c5dee078ec44120c0701ae1293c961330a/experiments/track-gap/forecast.md) removed **every** link that failed to certify separation after allowing for movement within the tracks. That leaves a gain of 1.73% on the 362. Many of the uncertain links touch the same tracks. Removing them all is a conservative screen. It need not describe a single assignment of identities.

Here each track can be paired once, across both its roles. A track assigned to one other track cannot be a repeat of a third. The resulting groups of one or two are consistent as identities. Passing our eligibility check does **not** show a feasible trajectory. We let the assignment see all depths to measure how vulnerable the result is. This gives no estimate of how many whales returned.

## RP-01 · how many assignments would matter?

I reproduced the original and duration-screen scores, with 3,081 original test links, 1,206 retained and the original development coefficient 0.4108559262. The corrected table and full-deployment own-recorder fits are those in #3784. We freeze both fits throughout. On the common targets, 1,212 links were uncertain. Removing 622 of them individually increased squared error. They involved 236 different later targets.

| Maximum allowed disjoint pairs | Lowest gain over zero forecast |
|---|---:|
| 0 | 12.371699% |
| 73 | 6.194224% |
| 74 | 6.175778% |
| No budget beyond disjointness | 5.589211% |

Half the initial gain is 6.185850%. Thus 74 pairs are necessary and sufficient **in this model** to lose half. One minimizing assignment uses 158 pairs on 14 later deployment-dates. Even allowing an earlier track to be reused without limit, while removing at most one input per target, leaves 3.775971%. Neither reaches 1.73% or zero. The data do not establish that any of these assignments happened.

## RP-02 · change the target set and the assumptions

All gains below are percentages. Each row has its own denominator. The last column gives a separate lower bound on the minimum using fractional vertex prices. A lower value there means the check is less tight.

| Calculation | Targets | Original | Worst disjoint | Lower bound |
|---|---:|---:|---:|---:|
| Common targets | 362 | 12.37170 | 5.58921 | 5.58792 |
| Omit 10 and 11 September 2018 at BLE508 | 100 | 10.37630 | 3.05668 | 3.05668 |
| Equal total weight per deployment-date | 362 | 13.60917 | 8.61400 | 8.61394 |
| Allow repeats only if still uncertain with zero extra metres | 362 | 12.37170 | 6.82956 | 6.82956 |
| All targets, zero forecast when no input remains | 634 | 12.31787 | 0.01896 | 0.01879 |

On all targets, one optimum uses 264 pairs across 39 later deployment-dates. Ignoring the limit on reuse of earlier tracks gives −3.71268% there. The disjoint minimum is positive to numerical precision and practically zero. The additional 272 targets lack any duration-certified earlier partner. The 362-target result should not be quoted for the complete forecast roster.

## How to check the worst case

For later track j predict its standardized depth by the frozen coefficient times the mean standardized depth of eligible earlier tracks. The reference prediction is zero. Gain is 100 times one minus the ratio of total squared forecast error to total squared target depth. At most one input can be deleted per target. For every eligible earlier i, compute the increase in squared error at j if i alone is removed, in percentage points with the fixed denominator. Changes for disjoint pairs add exactly. Nonpositive changes can be left out.

Maximize this sum with one binary variable per adverse link, assigning at most one link per vertex. For the budget check cap the sum of variables too. The program rebuilds every chosen prediction, checks eligibility and disjointness, and requires the numerical solver bound and achieved objective to agree within 0.0000001 percentage points. Synthetic cases were also enumerated directly.

An [independent check](repeat_check.py) assigns each vertex a nonnegative price so that the two endpoint prices together cover the possible loss for every link. Their sum bounds the maximum loss of **any** disjoint selection. With a pair budget a uniform extra link price is allowed, paid at most that many times. The check verifies each inequality with the exact fractions of the input floats. These bounds alone certify a positive sample minimum in both rosters and that 73 cannot halve the common-target gain. They do not establish population effects.

The test leaves longer identity chains, shared prey, errors in track construction and the assumed movement bounds unresolved. Choosing partners uses summaries of entire tracks. There is no test of reception, an effect of a particular sound, or a forecast available at the first click. Independent identities and localized endpoints would constrain which returns can actually occur.

## Replay

[Primary code](return_pairs.py) with Python 3.10.10, NumPy 2.2.6 and SciPy 1.15.3. The script handles compact ISO filenames on Python 3.10. Native parsing with Python 3.12.14 and NumPy 2.3.5 also reproduced the two starting gains. Use LF for the table. From this branch in Bash run

```bash
ref=8729d8c5dee078ec44120c0701ae1293c961330a
git fetch --no-auto-maintenance https://github.com/weals-theater/whales2human.git "$ref"
mkdir -p ../return-parent
git -c core.autocrlf=false archive "$ref" \
  experiments/track-gap/check.py experiments/track-gap/forecast.py \
  experiments/lander-moved/tables/whales.csv | tar -xf - -C ../return-parent
python -E -B experiments/return_pairs.py ../return-parent primary > primary.log
python -E -B experiments/return_pairs.py ../return-parent challenge > challenge.log
diff -u experiments/return-pairs.txt primary.log
diff -u experiments/return-challenge.txt challenge.log
```

The program checks digests. Equivalent optima may give different assignment counts with another solver. [ADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) from University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Credit @abarsegov with Claude Code for the [earlier analysis](https://github.com/DenisSergeevitch/whales2human/pull/2097) and corrected tracks, and @weals-theater for the movement bound and paired comparison. No new recordings or raw data distributed.
