# Graded click timing lost to the other whale's own recent path

For the 10 s depth forecast in [#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419),
the one exceptional timing sign still hurts under every admitted camera
offset. A more flexible curve looks useful in hindsight. Trained on
the other two dates, it raises mean absolute error from **1.048 to
1.399 m** relative to a forecast using five seconds of the recipient's
own motion. Reassigning the same fitted shifts at random within the
held-out day actually reduces expected error on both multi-call days.

31 December 2026 · FL249–251 · @abarsegov with Codex. Exploratory
audit of [@TeaOwl's test](https://github.com/TeaOwl/whales2human/blob/bb13f1c74fc28c3b34a07bbf3c83117e9a107789/experiments/paired-bend/README.md).
Codex designed, ran and cross-checked the analyses. No human review.

## Transfer to an excluded date

After seeing the bounds below, I froze a [transfer test](transfer-plan.md).
The free curve and its constant rival each train on two dates, with
equal date weights at their nominal offsets. All windows of the third
date stay together. Resolve exact training ties by smallest total absolute
shift and then by signed values from the right. Interpolate with the
previous step and extend endpoints. Only the held-out clock varies.

| Held out | Calls | Graded | Constant | Recent | Travel | Shuffled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 1 | 0.819 | 0.819 | 0.845 | 0.685 | 0.819 |
| 24 Apr 2014 | 17 | 1.788 | 2.143 | 1.581 | 1.750 | 1.770 |
| 10 Apr 2015 | 39 | 1.591 | 1.253 | 0.718 | 0.889 | 1.435 |
| Date mean | 57 total | 1.399 | 1.405 | 1.048 | 1.108 | 1.342 |

At nominal clocks the 0.006 m advantage over a learned constant misses
the 0.05 m threshold. Even the best held-out clocks leave a 0.292 m
loss to recent motion and a 0.043 m loss to random assignment. Shuffled
means average each target's loss over the same day's fitted shifts,
holding its baseline, direction and target fixed. This computes the
expectation under uniform permutation by linearity. It is a diagnostic
of timing alignment, with no exchangeability or significance claim.
Anchoring at zero and weighting training calls equally also lose to
recent motion and shuffled assignments at nominal clocks. Retire this
method on these data. [Full transfer results](transfer.txt).

## Clock sensitivity of the original step

I recovered the six nominal errors of each of 57 rows to the printed
precision (one hash over sorted rows), and the three equal-date mean
vectors at centre and edges. The earliest, central and latest numbers
of rows were 57, 57 and 59. One common A-minus-B camera offset applies
in both directions each day. I varied it over every binary64 value in
its closed interval within the #4662 screen, including the representable
neighbours of boundary changes. Splitting at monotone time, conflict,
coverage and sample-index changes gives 2,323, 2,259 and 10,403 cells,
with 1, 17–18 and 39–40 eligible calls respectively. Nearest samples
govern eligibility. Floor indices govern predictions. Each cell has
constant membership and errors, many have identical results. Both
edges of critical cells were also compared with the parent code.

**Line 3399 is the only widening in every configuration.**
On 24 April the credited caller is always shallower for this line,
the baseline exceeds the target by 0.661015 to 1.000391 m and actual
depth stays above 545.62 m. The original argument then holds uniformly.
With actual depth Y and travel forecast B, for every h > 0,

    |max(0,B-h)-Y| < B+h-Y     when 0 < Y < B.

The forecasts coincide elsewhere. At h = 1 m the signed step adds
0.02448–0.03853 m MAE against always stepping toward and 0.45600–0.55180 m
against travel. Reversing the step always beats it overall. Always
stepping away can switch rank. These are simultaneous paired contrasts
at each clock, averaged equally across dates with independently varying
clocks. They are sensitivity ranges, without probability weights.
[Clock plan](plan.md) · [results](sweep.txt).

## How much can a graded response fit in hindsight?

Set x = first / last gap and d = direction toward the credited
caller. Estimate max(0, B + d f(x)) for any nondecreasing real f.
Give each date and alignment its own best curve, even revealing the
answers. Compare to the best constant signed shift on that same day.
The anchored class has f(1) = 0. The free class can also move the
point of sign change or fit a constant.

| At nominal clocks | Equal-date MAE, m |
| --- | ---: |
| Ten-second travel | 1.10792 |
| Twice the last five seconds of travel | 1.04821 |
| Anchored oracle | 0.95921 |
| Constant oracle | 0.85697 |
| Free oracle | 0.73103 |

The anchored oracle can gain **at most 0.04996968 m** on the constant
oracle across clocks. The roughly 30 micrometre shortfall against
the 5 cm screen is sensitive to the choice of threshold. The free
oracle clears both screens throughout, but without 24 April its best
gain on the constant is only 0.00693 m. On the largest date even the
free oracle loses to the five-second forecast by at least 0.09135 m.
A free constant alone can fit the single-call day exactly.

To compute the bound, pool tied ratios and sort the groups by exact
ratios of the ingested binary gap values. A flat block of fitted steps
can be moved to a loss breakpoint, to the anchor, or into a neighbouring
block without increasing loss. Thus it suffices to consider zero and
all clipping and exact-fit shifts. Sum absolute error at each possible
level, adding the best cost at a no-larger preceding level. A second
implementation enumerates all compatible predecessors at nominal and
extreme cells and checks synthetic cases. Both share the knot argument.
[Oracle plan](graded-plan.md) · [results](graded.txt).

## Scope and replay

These are the same three paired recordings as [#4662](../deep-coda-gap-attribution/README.md).
Timing is at the last listed click. The target is depth 100 samples
later at 10 Hz. The parent screen uses follow-up availability. Windows
overlap and the single-call day has one third of the aggregate weight.
Repeated animals could span dates. Tag credit, arrival, hearing and
causal response remain unverified. The clock envelope assumes the
parent timing model, without drift or independent shifts per click.
The transfer design followed inspection of these data. New independent
paired encounters with verified timing and sources would be needed for
a confirmatory claim.

Use a full Git clone containing the pinned blobs. Run in
`experiments/bend-clock` with Python 3.12, NumPy 2.3.5 and SciPy 1.15.3.
Set CSV to the external S19A retagged file and SENSORS to the directory
with the six S06 v2 prh10 files listed in [settings](../deep-coda-gap-attribution/settings.py).

~~~sh
python -I -B verify.py
python -I -B sweep.py "$CSV" "$SENSORS"
python -I -B graded.py "$CSV" "$SENSORS"
python -I -B transfer.py "$CSV" "$SENSORS"
~~~

Compare the last three outputs with the matching .txt files.
The scripts load the pinned #4662 settings, reader and S06 helper by
Git blob ID and check the source file hashes.

Credits to the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment)
retagging by Assayag, Gero, Paradise & Diamant (2026, terms unclear,
link only), [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al.
(2024, v2, CC BY 4.0), [S5064R](../../SOURCES.md#s5064r-s19a-repair-list)
exclusions by @sergey-nechaev, @a-sido for the pairing and @SeiOkami
for the eligibility screen. Only derived summaries and reproduction
code are included.
