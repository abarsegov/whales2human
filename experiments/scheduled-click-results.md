# Is timing the individual clicks more useful than timing the start?

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory extension
to [the fixed-pause comparison](first-coda-end-results.md). The earlier
test chose a time using the other voice. Here the wearer alone sets the
schedule. Related work includes [#866](https://github.com/DenisSergeevitch/whales2human/pull/866)
on timing and call form, [#464](https://github.com/DenisSergeevitch/whales2human/pull/464)
on second clicks, and [#949](https://github.com/DenisSergeevitch/whales2human/pull/949)
on the clock since another call ended. The same recordings have been
studied many times.

**Generic pulse timing placed at the true call starts did about as well
as the measured clicks.** Using both gave the lowest pooled Brier error,
but helped on only eight of sixteen dates compared with generic timing
alone. The comparison fails the prespecified gate. There is no stable
evidence here for an advantage specific to the measured click pattern.

## Issue whether or not another voice calls

[Plan 0ebd6c91](scheduled-click-plan.md) · [code](scheduled_click.py).
Predict the next wearer start in the following half-second while the
pause is observed, at .25, .75, …, 7.75 s from the wearer's last coda
end. Include incomplete other codas up to their last available pulse.
Use only listed onsets and clicks strictly before the cutoff, set half
a second before each forecast. Do not use the other call's eventual
ending, length or ongoing status. Wearer end, observation, call grouping
and voice assignments are still retrospective annotations.

The 1,246 source pauses yield 10,273 forecasts in 1,243 pauses. Of 1,193
starts, 1,066 are inside the grid, none before and 127 after. Twenty
forecast outcomes are uncertain because observation ended. Each appears
in a different pause. Fit on known outcomes on other dates only. Count
no recorded return as zero in the observed score and allow either outcome
in each unknown window for bounds on the loss difference, holding the
fits fixed. Use one vote per forecast and binary squared error.

| Model | Pooled loss | S19A | S04 | Train S19A, test S04 |
| --- | ---: | ---: | ---: | ---: |
| History | .083706 | .082789 | .087501 | .087371 |
| Also latest onset | .083118 | .082252 | .086705 | .086558 |
| Also latest individual click | .082922 | .082019 | .086656 | .086406 |

The two recency codes differ on 2,490 forecasts. The observed gain over
onsets is .000197, range .000187 to .000216 over uncertain outcomes, and
.000152 transferring to May. It is .000033 weighting dates equally.
Nine dates gain. The delete-one-scored-date interval on the lower pooled
gain is −.000237 to .000611. Removing the input guard gives .000187 gain
and the same nine-of-sixteen count. Both fail the stability criterion.

## Are the onset bins too coarse?

[Follow-up plan 2d99a4d1](projected-click-plan.md) ·
[code](projected_click.py). An onset followed by a typical train can
subdivide the coarse onset bins even if the particular train adds
nothing. On the original guarded schedule keep all observed onsets,
including earlier calls that could continue into a pause. Assign each
an independent draw from the empirical distribution of listed pulse
offsets. The library contains 2,554 rows before fold exclusions. Omit
all held dates and each training example's own date. Compute the
probabilities of the four latest-click bins exactly, then refit the
same classifier using these four probabilities.

| Features beyond history and onsets | Held-out date Brier loss | S19A → S04 loss |
| --- | ---: | ---: |
| None | .08311834 | .08655804 |
| Projected probabilities | .08291416 | .08637324 |
| Actual click bins | .08292173 | .08640562 |
| Both | .08278523 | .08613108 |

Actual instead of projected timing **lost .00000757** pooled and .00003238
on transfer. Six dates gained, and the equal-date gain was +.00007549.
The pooled difference ranges from −.00003890 to −.00000279 over missing
outcomes, but the date interval for the lower difference spans −.000371
to +.000293. The additional gain using both over projected only was
.00012893 pooled, .00004770 equal-date and .00024216 on transfer.
This secondary contrast is tentative. It adds four features, and only
half the dates gain. The primary fails even before the date uncertainty check.

## Checks and replay

Both fits check Newton solutions against BFGS and keep each pause on
one side of a split. The initial analysis tests exact cutoff boundaries,
future invariance and start accounting. The projection checks synthetic
multi-call enumeration, 17 real interval queries against direct counting,
date exclusions, probability constraints and both original gains.
The date intervals delete scores without refitting. None account for
earlier selection of the questions. The alternative pulse patterns
are a diagnostic, without an assumption that unrelated calls would be
interchangeable in nature.

Use the [same packages and pinned inputs](first-coda-end-results.md#inputs-credit-and-replay)
and keep the earlier Python files together in experiments. Respect the
terms of S19A (Assayag, Gero, Paradise and Diamant, DSWP), S01 dates
(Sharma et al.) and S04 (Gubnitsky et al.). No data redistributed.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/scheduled_click.py P929 P738 P465 EARLY MAY
python -I experiments/projected_click.py P929 P738 P465 EARLY MAY
```

## What changes if we remove every interior click on held-out calls?

[Follow-up plan 0310c609](interior-clock-plan.md) · [script](interior_clock.py).
After the primary comparison failed, I challenged the small secondary
gain of the combined model over the projected model. Freeze all training
and every decision. Keep the first and last listed pulse of each
nonwearer row on the test date. Either remove everything in between or
reverse the gap order while preserving duration. These edits require
knowing the endpoints. They diagnose a fitted model and cannot be used
to issue a forecast.

| Gain over projected only | Original | Delete interior | Reverse gaps |
| --- | ---: | ---: | ---: |
| All decisions | .00012893 | .00010821 | .00015536 |
| Dates weighted equally | .00004770 | .00000985 | .00010183 |
| S19A | .00012209 | .00009102 | .00015959 |
| S04 | .00015725 | .00017937 | .00013786 |
| Train S19A, test S04 | .00024216 | .00025429 | .00022463 |

**The positive pooled and transfer scores do not require test-time
interior clicks.** On deletion their lower gains over unknown follow-up
are .00010309 and .00025429. Only 8/16 dates improve on the observed
tally and the equal-date lower gain is −.00000948. Both original scores
reproduced to within 0.0000001. The deletion changes the click-age code
on 453/10,273 decisions, reversal on 198. In transfer these counts are
64 and 30 out of 1,999.

For a broader limit, allow any interior timing or deletion within each
original train with three or more pulses. Each decision can keep the
latest available endpoint or add an interior pulse later than that endpoint
but before cutoff. Intersect those possible times with the age bins.
For 9,674 of 10,273 decisions the input code **cannot change**. For each
other decision give the edit and any missing outcome their most favorable
or unfavorable values independently. This can allow incompatible choices
across decisions, so the range is conservative. The code checks small
exhaustive examples and inclusion of both coherent edits.

The pooled gain is bounded by −.00001727 to .00028408. In transfer,
only 98 decisions can change and even this wider range is positive,
.00008790 to .00041995. This says little about an individual whale's
response. The fitted weights still reflect real training clicks, and
the endpoints preserve timing and activity. The main result remains
unstable across dates.

```sh
python -I experiments/interior_clock.py P929 P738 P465 EARLY MAY
```
