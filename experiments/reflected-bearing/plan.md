# A geometric decoy with identical pre-run separation and drift

FL284 · 31 December 2026 UTC · @abarsegov with Codex.
Exploratory on reused recordings. [#5430](https://github.com/DenisSergeevitch/whales2human/pull/5430)
by @TeaOwl found a second direction closer than projected at Jordan
Basin but slightly farther at Savannah Deep. Holding the last
separation beat extrapolating at both sites. Is the endpoint
systematically closer to the proposed rapid run than to a direction
with exactly the same last two separations? A shared drift,
momentary tracking error, echoes, reflection off a boundary and a
change of source are alternatives. No animal turn or hearing claim.

## Inputs and reconstruction

Use the [#4066 roster](../whale-buzzes/buzzes.csv) and
[archive manifest](../whale-buzzes/recordings.csv) at 7047a0e071.
Read only Jordan and Savannah representatives with counts=yes,
empty set_up, both reader labels B, duration and level present,
start ≥65 s. No later selection by date or success. Expect 87 and
39 candidates, 67 distinct files. Validate bytes, MD5 and four
channels at 16000 Hz. If incomplete, do not count unavailable
files as failures. Require complete site coverage to score it.
All directions and reader labels were selected retrospectively.
This is a diagnostic on acoustic bearings conditional on detection,
not a prospective test of other animals.

Follow [#5430's selection](https://github.com/TeaOwl/whales2human/blob/167268eab4ecfdaf704b2c935983f6e8761bfe61/experiments/buzz-bearing/measure.py)
at 20 degrees. A is the normalized negative transpose of VERT
times late1_us through late4_us. Use [lander.py](../adeon/lander.py)
6ad2a8028f27278e81b8277195685e7857de9a3b with its default detect
and usable on independent 15 s float32 four-channel bins (round
start seconds ×16000), norm 0.7–1.3 inclusive and centroid <4.6.
Normalize accepted vectors. Use four contiguous bins ending at
onset and two beginning ten seconds after the listed end.
In the last pre bin find the most populated six-degree cap with
center on a pick between 20 and 160 degrees from A inclusive,
earliest tie, counting all vectors. Take the normalized vector sum
in that cap. Track backwards, centering on the last mean retained,
then forward starting again from the last pre mean. Require five
picks over a span of ≥5 s in each bin, with every pre mean between
20 and 160 degrees from A. Stop on missing coverage. There must
be 23/31 graded rows on 6/5 dates, matching #5430 change and
extrapolation excess within .001° at each site before interpretation.
Excess is last pre separation plus its last one-bin difference
times (listed duration + 40)/15 minus final separation.

## Matched directions

Let u1 through u6 be those means in time order. At issue (listed
end +10 s), reflect unit beam A through the plane spanned by u3
and u4. With n the normalized cross product, A' = A − 2n(n·A).
Abstain if the u3,u4 angle is <0.25° or the reflected and actual
beams are <30° apart. Verify their two separations agree to 10⁻⁷°
at u3,u4. Use exactly the same B track for both. A' need not be a
physically occupied direction. This contrast retains only the
component distinguishing the two beams. It cannot test a turn
within the plane. Changing the orientation of the entire array
must not change the answer.

At uk take half the angular distance to A' minus half the distance
to A, in degrees. Positive favors the observed beam. Primary
endpoint u6. Also compute u5 for continuity and u1 as an earlier
placebo measured with the same plane. The latter is retrospective
and has a different lag. Report u6 minus u1. For a stability
check replace u3 by u2 to construct the plane, applying the same
two screens anew. As a signal-path check drop cases with ≥50%
of pre-run B picks within 0.4 s either way of any pick in the
six-degree A cap in its bin. Keep the main tracks and plane.
No selection by which side wins. Verify scores via cross-track
projections and a common axis swap.

## How the direction claim fails

Use equal issue weights within UTC recording start date then
equal dates, separately at each site. Never split a file into
independent dates. Require ≥3 dates per site and panel, otherwise
mark that comparison unsupported. For support require at least
0.5° on the primary endpoint per site, positive u5 and u6−u1
at each site, positive u6 after omitting each date in turn,
and positive u6 in both stability checks at each site. Failure
on either site rejects transferable evidence under these rules.
Show the range across dates, counts, pre and post exclusions
and a counterexample. These sites were already examined. A hit
would require direct-path validation and independent arrays.
