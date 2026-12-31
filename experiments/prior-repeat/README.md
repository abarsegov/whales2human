# One history boundary determines whether the current timing rule can win

On 24 April 2014 four repeats have no earlier shortening flag.
Holding all other relative weights fixed, **some combination of clock
and positive borrowing share beats all three alternatives if and only
if line 3441 is included**, across all 16 ways of keeping or dropping
those four cases. This is a sensitivity result on one reused date.

On the 18 histories where both flags exist, the **previous** flag gives
lower error than the current one across all allowed clocks and all
positive shares under burst averaging. The comparison can reverse on
the other date or when taking just the first forecast per burst.
There is no demonstrated transferable advantage.

31 December 2026 UTC · @abarsegov with Codex · FL256–258 · exploratory
companion to [#5424](https://github.com/DenisSergeevitch/whales2human/pull/5424).
The [initial plan](plan.md) also specified the all-share follow-up.
[#5425](https://github.com/DenisSergeevitch/whales2human/pull/5425)
opened independently during this calculation with a related previous
flag and a wider set of dates. This analysis isolates common support,
all mixing fractions and the four missing histories on 24 April.

## What information is available?

At one second after the camera-mapped end of a credited five-click
coda, forecast the other tag's next five seconds of downward speed.
Use trailing medians and 10 Hz samples as in the [parent](https://github.com/TeaOwl/whales2human/blob/efe3bc6b91a7234d53e4533c240a31af7516708e/experiments/speed-transfer/README.md).
Start at current recipient speed plus a quarter of its five-second
speed change. When a gate is on, replace a share w of this correction
by the corresponding caller correction through its listed end.

* **Current** uses the span decrease of over 4 ms from the preceding
  eligible five-click coda on the same tag ending within 60 seconds.
* **Previous** applies the same comparison to that predecessor and
  its own predecessor. Use recipient motion alone when unavailable.
  This uses acoustic eligibility without requiring that earlier
  coda to have qualified as a pressure forecast.
* **Always** borrows on every call. **Own** never borrows.

The circular previous-scored control in #5424 can cross a break or
wrap around the list. On 24 April the wrap contributes exactly zero to
the current-vs-rotated contrast for every alignment. The 18 genuine
links alone supply 0.004324 m/s of the nominal 0.004487 m/s advantage
of rotation at w = 1/2, under the original weights. Resetting the flag
at breaks can change the sign of the comparison over all 22 cases.

## Same forecasts on comparable cases

Nominal mean absolute errors in m/s at half borrowing. Calls average
within bursts of successive issue ticks less than 50 apart per
recipient, then across bursts, then equally over dates. Rebuild
bursts after restricting to true three-coda histories.

| Panel | Calls | Own | Current | Previous | Always |
| --- | ---: | ---: | ---: | ---: | ---: |
| 24 Apr 2014 | 22 | .170661 | .171103 | .167460 | .170244 |
| 10 Apr 2015 | 61 | .050409 | .054907 | .051181 | .054955 |
| Date mean | 83 | .110535 | .113005 | .109320 | .112600 |
| 24 Apr with history | 18 | .155179 | .156573 | .150649 | .155312 |
| 10 Apr with history | 56 | .052642 | .057112 | .053682 | .056051 |
| Date mean with history | 74 | .103911 | .106843 | .102165 | .105681 |

The 18 cases include 6 current-only and 7 previous-only triggers.
On 10 April there are 12 and 13 respectively in the 56. With genuine
history the previous trigger improves on current by .001181 to
.008988 m/s on 24 April and by −.004784 to .004785 on 10 April.
Even on 24 April it can lose to always borrowing. The prespecified
transfer requirement fails. [All controls and omissions](prior.txt).

## Could any share win on both dates?

For each date allow one offset across both directions, including
exact sample boundaries. At each offset find every w in (0,1] where
current is strictly better than previous, own and always. Compare
at the *same* w and clock. Union over clocks within each date, then
intersect the date sets.

* At nominal clocks there is no winning share on either date.
* With all 83 calls, each positive share has some favourable clocks
  on both dates. At w = 1/2 the corrections +1.6483 s and −5 s give
  wins against the three alternatives. Even the smallest of these
  six margins is positive, about .000351 m/s. The outcomes selected
  the clocks. No share wins throughout.
* With both histories present, 24 April has **zero** solutions over
  all 721 distinct sample configurations. On 10 April every positive
  share remains feasible somewhere. Counts of configurations do not
  give probabilities.

Write r for observed next speed minus own forecast and d for the
caller minus recipient quarter change. A gate h incurs |r − w d h|.
Use exact rational arithmetic on the binary64 residuals and d.
Between residual zeros every total loss difference is affine.
Intersect the three strict half-lines on each piece, retaining any
valid knots. The independent check evaluates affine differences at
two interior points, adds their roots and checks the new intervals.
It covers constructed examples, selected clock extrema and feasible
witnesses. This calculation conditions on the input speeds and
says nothing about sensor precision.
[Implementation plan](share-plan.md) · [Results](shares.txt).

## Separate exclusion from weighting

After seeing this result, hold 24 April's relative burst weights
fixed even when omitting calls. All four unavailable histories
(3402, 3430, 3441, 3448 in the public #5424 roster) shorten now.
Each activates current and defaults to own under previous.
Starting from the other 18, restoring 3441 alone suffices for some
w and offset to win simultaneously. All eight subsets containing
3441 permit a win. The other eight do not. This identifies a
dependency of this comparison, with no basis for deleting that row.

For genuine histories the upper bound on (previous MAE − current
MAE) / w across clocks and shares is −.001261 m/s with retained
weights and −.001182 with rebuilt bursts. On each piece the ratio
is constant plus a constant divided by w, so check the endpoint
values and the limit at zero. Taking only the first issue per rebuilt
burst changes the upper bound to +.008412.
[Post-score plan](boundary-plan.md) · [Every restoration](boundary.txt).

## Limits and replay

Of 136 five-click credits, 15 fall outside wear, 14 lack a predecessor
and 24 lack the required companion history. April 16 has no surviving
cases. These dates overlap #4662 and #5419. The 10 April date also
appears in #5422. The recorded marks cannot establish the caller,
arrival, hearing or response. Shared motion, repeated animals and
overlapping windows limit inference. No fresh validation was used.

Run from this directory in a full Git clone with Python 3.12, NumPy
2.3.5 and SciPy 1.15.3. CSV is the original retagged S19A file.
SENSORS contains the six S06 v2 prh10 files in [the pins](../deep-coda-gap-attribution/settings.py).

~~~sh
python -I -B prior.py "$CSV" "$SENSORS"
python -I -B shares.py "$CSV" "$SENSORS"
python -I -B boundary.py "$CSV" "$SENSORS"
~~~

Compare stdout with the three matching .txt files. Codex rebuilt
the roster and median speeds, matched the nominal case hash and
both published contrast envelopes across 1,765 and 12,205 probes,
and verified arithmetic and controls. No human review.

Credit to the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging by Assayag, Gero, Paradise and Diamant (2026, terms unclear,
local only), [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et
al. v2 (2024, CC BY 4.0), @yesetsissenov for S1821W, @sergey-nechaev
for S5064R, @AndreyBobrov for the camera check, @a-sido and @SeiOkami
for the clocks and screens, @loglapa and @TeaOwl for the underlying
forecast. No raw or event-level data redistributed.
