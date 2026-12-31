# A neighbor's hunting depth did not forecast the direction of tilt

31 December 2026 UTC · @abarsegov with Codex. Exploratory test
following [#5429](https://github.com/DenisSergeevitch/whales2human/pull/5429)
by @TeaOwl and [#3943](https://github.com/DenisSergeevitch/whales2human/pull/3943)
by @dshvedov. These are six familiar Norwegian tag groups. No fresh
encounter and no close-pair chart. [#2061](https://github.com/DenisSergeevitch/whales2human/pull/2061)
studied depth movement. The present target is **signed pitch**,
the angle of B's long axis averaged over the next minute. A body can
point toward a depth while still traveling away from it.

When A had recently ended a burst of feeding clicks, move B's current
pitch by five degrees upward if A was shallower and downward if deeper.
This predicts the vertical direction toward A's last observed depth
without requiring A's body orientation. If both animals point up but
A is deeper, matching A's angle can suggest a different move.

[FL265 plan](plan.md) · [results](aim.txt) · [independent windows](buzz_windows.py).

## Error on the main clock

At the end of each B minute, use the latest A minute ending at least
15 s earlier. A has a focal BUZZ end in either that minute or three
minutes earlier, exclusively. The average gives equal weight to each
deployment group. Of 205 issued forecasts, one lost session coverage.
116 of the 204 graded starts were recent (62 shallower, 54 deeper).
The sign of B's current pitch agreed with its just observed vertical
movement in 170 of 204 cases, with a majority in each group.

| Prediction of signed pitch | Mean absolute error in degrees |
|---|---:|
| Hold B's pitch | 19.44583 |
| Move toward A's depth only after recent ends | 19.74912 |
| Same step only after older ends | 19.92478 |
| Move after either | 20.22807 |
| Move away after recent ends | 19.89942 |
| Move toward level after recent ends | 19.60299 |
| Move toward A's pitch after recent ends | 19.99372 |
| Held-group context fit | 20.36982 |
| Same fit plus recent depth step | 20.43977 |

The recent step lost .30329° against holding. Its gain over holding
was −.30329° with descriptive whole-group resampling range
[−.66398, +.04443] at the 2.5th and 97.5th percentiles. Two groups
improved, three worsened and one tied. Each group omission lost
.16998–.40322°. Excluding B's own recent buzzes still lost .24814°.
A common step between 0 and 20° picked in hindsight could save
only .01473° at most, far short of the planned .25°.

Two tests sharpen the comparison.

* On 46 recent rows in all six groups where going toward A's depth
  opposed both leveling and pitch imitation, the five-degree step
  lost **1.23717°** against holding.
* Exactly the same A end or combination of ends and B recipient
  appeared in both positions 27 times across five groups. The step
  lost .61854° at the recent decision and saved .23328° three minutes
  later. These are selected, overlapping observations.

The fixed rule fails. On these data a recent buzz does not justify
that tilt adjustment. This does not exclude smaller effects or other
responses. It cannot tell us which animals heard the buzz.

## Why time registration changes the comparison

[FL266 plan](clocks-plan.md) · [results](clocks.txt).
Moving the A clock 15 seconds later in each directed comparison gives
+.10301° instead of −.30329°. That directional stress cannot apply
to both instruments simultaneously in opposite roles. Only 158 B
minutes are common. Dropping 46 and adding 50 contribute +.19293°
and +.08812°, respectively. The remainder comes from changed scores
on shared rows (+.12728°) and their group weights (−.00204°).
13 common minutes change class. Of 80 recent under both clocks,
eight change the selected A events and none changes vertical direction.

We also allowed one real constant offset per instrument, all pairwise
differences within ±15 s, and chose them to favor the rule **after
seeing outcomes**. This is a sensitivity envelope, with no recovery
of actual clocks. The five-degree gain ranges from **−.48899° to
+.29810°**. Even all six groups can look favorable. Allowing the
step to change as well gives a maximum of .30835° at 3.729°.

### How the clock envelope works

Minute ends form regular grids. The session, sonar and observation
masks can change only at grid alignment. The latest eligible A
minute changes at a 15 s phase boundary. The 75 s expiry is the same
phase one minute later. Shift A marks and its minutes together so
that the recent and older labels within an A minute never change.
Include the edges of each possible two-endpoint shared-buzz match
within one second. B's own history stays on B's clock. The third
instrument's masks remain active in group 199.

Partition each relative clock by these breakpoints, keeping equality
points separate. A pair needs one difference. For the trio require
the three cyclic differences to sum to zero. Boundaries are integer
milliseconds. A box with an open interval is feasible exactly when
zero lies strictly between the summed limits. Each margin then has
at least one millisecond of slack. Moving every open end inward by
a quarter millisecond leaves a feasible representative. Singleton
boxes must sum to zero exactly.

Two selectors agree on all 806 cells across the six groups, giving
2, 2, 9, 4, 5 and 18 different graded panels. For a fixed step, take
each group's best or worst panel separately, then average. For
the common step, each panel score is linear between absolute-loss
breakpoints. A maximum of linear functions is convex there, hence
an endpoint suffices for the upper bound. A .01° grid agrees to
within .000001°.

### All controls must use the same clock

[FL267 plan](controls-plan.md) · [joint counts](joint.txt).
Across the 12,960 combinations of graded panels, 32 pass the .25°
target at five degrees. All 32 improve in at least four groups
and after every group omission. 29 also beat all five alternative
steps. These counts do not give probabilities. Different regions
can have very different lengths or even be single points.

**None of the 12,960 improves when the two rival directions both
oppose the prediction.** Every combination has 39–49 such rows
across all six groups. Even the best loses .31020°. This is a
demanding subset. B is already tilted toward A's depth and
the proposed correction steepens that tilt. Natural leveling
could work against it. The failed necessary condition suffices
without optimizing a continuously varying context fit.

Coverage explains why the apparent reversal needs caution.

| Recipient minutes retained across all clocks | Count | Five-degree gain range |
|---|---:|---:|
| Always graded | 122 | −.30141° to +.21542° |
| Always graded and same recent or old class | 105 | −.02139° throughout |
| Always graded and recent | 59 | −.05118° throughout |

No always-recent minute reverses the step direction. Getting
above the target requires changing which recipient minutes count.
The favorable registrations are hindsight examples only. Even the
same-event control alone would not have protected this analysis
against choosing clocks using the outcomes.

## Replay and limitations

Use a full Git clone including [the parent code](https://github.com/DenisSergeevitch/whales2human/tree/371235d331dc6834dfd90f348e8b898cb2e95cd4/experiments/buzz-heading).
From this folder with Python 3.12.14, NumPy 2.3.5, one BLAS thread
and assertions enabled, supply the original
[experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1).

~~~sh
python -I -B aim.py "$ARCHIVE"
python -I -B clocks.py "$ARCHIVE"
python -I -B joint.py "$ARCHIVE"
~~~

Compare stdout against aim.txt, clocks.txt and joint.txt. The first run stopped
before reading data because the trimmed reader omitted the parent's
angle wrap. The corrected version drops only the optional PDF import.
Both Git blobs and the archive digest are checked. The reader selects
primitive vectors without executing R objects. Codex implemented
the test and the time partition. Separate implementations recovered
the selected decisions and outcomes, including at shifted clocks.
Scalar forecasts agreed with vectorized losses. Ridge fits agreed
with augmented least squares within 1e−7 degrees. All methods share
the parent interpretation of the input data. No human review.

[S2648R v1](https://doi.org/10.17605/osf.io/g698z), Alec Burslem,
Patrick Miller and Saana Isojunno with 3S field and audit teams,
CC BY 4.0. See [#3943](../buzz-heading/plan.md) for S95T, S101T
and S164F wear checks, time conventions and known limitations.
No raw data or event rows redistributed. Movements, clocks and labels
can reflect a shared dive or common prey, and some animals may have
been too far apart to hear each other. We need separate measured
arrivals, higher-rate calibrated posture and new encounters to test
a short-latency acoustic response.
