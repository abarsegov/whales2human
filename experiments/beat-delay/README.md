# How much does the second click slip?

31 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory methods
follow-up to @TeaOwl's [#5387](https://github.com/DenisSergeevitch/whales2human/pull/5387)
on the same seven Norwegian groups as
[T-3652](../../theories/current/slow-depth-controls.md).
Each plan precedes its own scoring and uses the earlier results.

[FL210](https://github.com/abarsegov/whales2human/blob/05de8fec904210ef9e3a43bf6befa011c65a9ddd/experiments/beat-delay/plan.md) · [FL211](https://github.com/abarsegov/whales2human/blob/320ec4af77ab8c0d3f3cff6beab2981aae711955/experiments/beat-delay/scale-plan.md) · [FL212](https://github.com/abarsegov/whales2human/blob/859b39827c9f185af038ba2d3699b676dfdd72db/experiments/beat-delay/clock-plan.md) · [FL213](https://github.com/abarsegov/whales2human/blob/ea362c337a885571cee8916b3bdfa79903c7dfb5/experiments/beat-delay/order-plan.md) · [FL214](https://github.com/abarsegov/whales2human/blob/51ba2932c3cdd4d1db7669305ea44d7c9b4b17cf/experiments/beat-delay/links-plan.md)

## A one-period delay scale

On the original movement graph, B is in a regular run when A has a
listed slow mark after a minute without one. Match earlier B runs of
the same elapsed age with similar depth histories on both tags. The
22 movement matches fall to 15 after applying #5387's click-history
and coverage rules. A large apparent gap in one group and a barely
late second detection in another cancel on the binary score.

Use B's last six in-run detections strictly before issue. Require five
gaps of 0.3 to 2 seconds and no more than one median period p elapsed
since the last detection. Require two subsequent marks and coverage
past the second deadline. Give zero if the first comes later than
1.5 periods from the last prior detection. Otherwise measure D, the
time from that prior mark to the second subsequent mark divided by p.
The parent gives a point above D = 2.5. The graded score clips D − 2
to [0,1]. It cannot count a missing stretch as hundreds of beats.

[FL210 output](delay.txt) reproduces all four binary timing checks.
Each interval below spans every maximum-cardinality assignment with
no repeated control run. Values are mean case minus control scores.

| Timing or subset | Pairs | Minimum | Maximum |
|---|---:|---:|---:|
| As printed | 15 | +.01871 | +.06960 |
| Trio | 4 | +.25158 | +.29592 |
| Outside trio | 11 | −.06597 | −.01270 |
| Omit pivotal case and rematch | 14 | −.04833 | +.00619 |
| Five seconds earlier | 15 | +.00339 | +.13311 |
| Half a second early | 15 | −.01043 | +.05856 |
| Half a second late | 14 | −.06868 | +.00793 |

The minimum missed the .05 requirement. Every non-trio assignment
gave the opposite sign. The earlier score can be larger. Each shift
recomputes click history and matching on the fixed movement graph.
For the five-second lead both deadlines precede nominal issue.

## Could a different delay scale work?

[FL211](scale.txt) grants hindsight. For timely first detections use
any one nondecreasing score between zero and one, zero at D ≤ 2. On
the observed values this is a mixture of steps, with each jump equal
to its mixing weight and leftover mass on zero. The score must be
shared across groups, controls and issue times.

Maximize the smallest gain across the full panel, outside the trio
and without the pivotal case. Then include nominal minus the earlier
comparison. Finally include the two half-second shifts. The best
guaranteed margins fell from 2/11 to 1/15 to **1/71**. The last fit
put 14/71 on step 14 and 57/71 on step 78 of the original 78 ordered
positive delay levels. Even the most favorable score has little room
on those clock checks. This fit uses all the answers.

## A counterexample between the three clock settings

[FL212](clock.txt) admits every integer millisecond from −500 through
+500. The 1,001 common offsets yield 91 distinct graphs with their
delay values. Letting the three deployments have separate offsets
gives 30 × 53 × 13 = 20,670 distinct combinations. The rule fitted
above has a worst clock margin of zero for a common shift and −70/923
for separate shifts. **Even after refitting, the best joint margin is
zero in both scenarios.** Pooling all D ≥ 3 gives the same bounds.

[FL213](order.txt) finds a direct reason. At **+482 through +499 ms**
one can choose a full assignment where the sorted case delays never
exceed the sorted controls. Use zero delay for a late first mark or
D ≤ 2. At +482 ms, ten sorted case values are smaller and five equal.
There are nine positive case delays and ten positive controls. At
every larger cutoff the case count stays at or below the control count.
Every allowed score is a nonnegative combination of such upper-tail
indicators. This one assignment blocks a strictly positive guarantee
for all of them, even if the rule is selected after examining the data.

The assignment retains the pivotal case. All 16 eligible cases and
31 nominal links remain available at +482 ms. One link is added,
and 14 of the 15 selected links were available at nominal issue.
An initial fixture check stopped on an isolated artificial case.
Allowing an empty neighborhood left the real eligibility rules intact.
All 64 small graphs then passed against exhaustive matching. The
separate time check agreed at all 1,001 grid points.

## What depends on the extra link?

[FL214](links.txt) separates two changes. At +482 ms the pivotal
199c detection is already in the history. The first subsequent
detection fails the timely condition. At +500 ms the regular run has
already ended and this case leaves the roster. The extra eligible
control at +482 ms belongs to **group 182**, a different deployment.

| Score at +482 ms, 15 matches | Allow the extra link | Keep only original links |
|---|---:|---:|
| Binary gain | −1/15 | −1/15 |
| Graded gain | −.06693 to +.00457 | −.04953 to +.00457 |
| Single dominating assignment | Yes | No |

With the extra link removed at +482 ms, a fitted step can achieve
+1/15 on the weakest of the required contrasts. More broadly, at
each common offset retain only links also available at nominal issue
and rematch. The fitted joint margin is then **+1/15 across all 1,001
offsets** and no single dominating assignment remains. It is also
+1/15 on the 364 offsets retaining every original link and on the
457 retaining the original maximum sizes in all three groups.

Thus the zero bound depends on allowing new controls as eligibility
changes. The binary reversal at +482 ms does not. Hindsight success
after restricting controls cannot validate a forecast. The grid is a
sensitivity exercise with no estimate of the true timing error.

## How to verify the bound

* [delay.py](delay.py) keeps prior marks fixed at a given issue time.
  One matcher processes controls and tracks the cases used. The other
  processes cases and retains only controls relevant to later choices.
  Both maximize pair count before bounding total score.
* [scale.py](scale.py) solves a rational linear program for a finite
  set of matching constraints. It finds the worst **entire** matching
  at the candidate score and adds that constraint, repeating to equality.
  A mixture of complete constraints upper-bounds every pure step and
  therefore every mixture. A feasible rule reaching that value proves
  equality. The earlier contrast uses the worst nominal assignment
  and the best earlier assignment.
* [clock.py](clock.py) checks changes in the pre-cue history and which
  two detections follow the shifted decision. For separate clocks it
  minimizes sums at each attainable group size before taking pooled
  ratios. Exhausting all 20,670 combinations of the distinct graphs
  checks the final evaluations. [order.py](order.py) rechecks timing
  decisions from prior counts and inclusive integer deadlines and
  looks for direct dominance, independently of the linear program. [links.py](links.py) repeats
  the check using only edges eligible at both times.

### Reproduction and sources

From a full clone containing base
`78a081996c67239df27178f3bed317eab64bed8d`, in this folder run with
Python 3.12.14, NumPy 2.3.5 and assertions on. Point ARCHIVE to the
original experiment_clean.RData and CLICKS to the original clall.txt.

```sh
for name in delay scale clock order
do
  python -I -B "$name.py" "$ARCHIVE" "$CLICKS" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The code reads @TeaOwl's [matching graph](../slow-depth-controls/audit.py)
and the [reader](../transit-dive-boundaries/score.py) from verified Git
blobs 3c89fcf83 and 104911eb2. It omits the former's SciPy matching step.
The readers validate both original SHA-256 digests. Credit also to
@gulldan for the earlier interval reader and to the #5387 authors
for the two deadlines. OpenAI Codex designed and ran these staged
audits for @abarsegov and checked the exact arithmetic and assignments.

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) is OSF g698z
v1 from Burslem, Miller and Isojunno with 3S field and audit teams,
CC BY 4.0. [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
is the Marques supplement f35af43 and original Norwegian tag teams.
Its separate terms are unclear. Only aggregate calculations are shared.

A mark is a detection assigned to a recorder. An unmarked stretch can
have several causes. These tests cannot establish source, reception,
silence, true tag offsets, or an animal response. Earlier controls
and timing challenges reuse the same observations. Resolving order
requires independently synchronized source and arrival measurements.
