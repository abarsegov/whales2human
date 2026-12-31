# Earlier regular-run endings and breaks in listed detections

31 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory audit
of @TeaOwl's [#5406](https://github.com/DenisSergeevitch/whales2human/pull/5406)
at 99218b638 and [T-3652](../../theories/current/slow-depth-controls.md).
Each linked plan predates its own score. Earlier results were known.

[FL222](https://github.com/abarsegov/whales2human/blob/632200cc5816432ef97975c2ce56376412b67698/experiments/pace-risk/plan.md) · [FL223](https://github.com/abarsegov/whales2human/blob/da2b94b9461c2602f854159b2ecb8cafcffebe7a/experiments/pace-risk/time-plan.md) · [FL224](https://github.com/abarsegov/whales2human/blob/7be2486e9aba35e68baf6e6595a19d49e40c09d7/experiments/pace-risk/coverage-plan.md) · [FL225](https://github.com/abarsegov/whales2human/blob/c874321f5fb4110c3f9509f6bce82ee7fe56cb54/experiments/pace-risk/bound-plan.md)

## How much of the end signal appears in the detection list?

At the same 15 closest matched pairs, the recorded regular run on B
has **1.583 s less time remaining** on average during the 15 s following
a slow mark on A. Of the total 23.75 s difference, **21.40 s comes
from one group**. The annotation assigns an end even when detections
continue or start again. I therefore counted the time during which
the latest listed detection was more than two prior periods ago,
keeping all detections through the end of follow-up.

| Deployment group | Closest pairs | Ends case vs control | Shorter remaining time, s | Extra time without a recent mark, s | Fewer marks |
|---|---:|---:|---:|---:|---:|
| 2005 day 199 | 4 | 3 vs 1 | 21.40 | 16.509 | 32 |
| 2017 day 182 | 9 | 1 vs 0 | 1.50 | 0 | −4 |
| 2019 day 255 | 2 | 2 vs 1 | 0.85 | −0.851 | −1 |
| All | 15 | 6 vs 2 | 23.75 | 15.658 | 27 |
| Outside 2005 | 11 | 3 vs 1 | 2.35 | −0.851 | −5 |

The table shows **totals**. Positive differences favor interruption.
For example, in 2019 an extra recorded ending coexists with slightly
more listed activity. The 11 pairs outside 2005 give a 0.214 s mean
shortening but 0.077 s **less** uncovered time. Even allowing all
96 full assignments outside 2005, the most favorable total uncovered
difference at two periods remains −0.851 s. The detector criterion
fails. With only 199c run 153 removed and controls refitted, the 14
remaining pairs give 0.661 s shorter time and 0.282 s extra uncovered
time per pair. Neither omission creates a new test set.

## Could the two-period definition be hiding a large break?

I gave the comparison outside 2005 every advantage within a defined
family. Pick **any real tolerance of one period or more**, the same
multiple across windows. Count time beyond that tolerance since the
last detection. Pick any full assignment, even with knowledge of the
outcome. The most favorable extra time per pair is **0.38023 s**,
well below the one-second benchmark. At the closest assignment it is
0.19930 s. Both maxima occur at one period, where ordinary jitter can
count. No assignment yields a positive difference at or above
3631333/2799952 periods (about 1.297). The exact upper bound over
tolerances of two periods and above is zero.

| Outside 2005 | Pairs | Assignments | Maximum mean, s | Last positive boundary, periods |
|---|---:|---:|---:|---:|
| Closest | 11 | 1 | 0.19930 | 1.09633 |
| Any full size | 11 | 96 | 0.38023 | 1.29693 |
| Closest with coordinate limit | 10 | 1 | 0.12926 | 1.06254 |
| Any full size with limit | 10 | 192 | 0.32828 | 1.16520 |

The boundary is the supremum of tolerances with any positive score.
Values are rounded. [Exact output](bound.txt) includes the fractions.
On a gap of length g and prior period p, the uncovered part is
max(0, g − kp) for tolerance k. This includes the gap from the last
prior detection and the truncated final gap. At issue the previous
detection is within one period, so the first gap counts no earlier
time. Each assignment has a straight line between successive g/p
ratios. Checking endpoints is sufficient for the maximum. Interpolating
every crossing gives the last positive boundary. The computation
checks 210 knots (202 under the limit) against reverse matching.
These are deterministic bounds for these windows and this score.
They cannot bound effects in other encounters or infer a minimum
biological pause.

## What was held fixed?

* [Controls](controls.py) and [output](controls.txt). Use nominal
  S2648R clocks, median UTC minus elapsed seconds per recorder and
  rounded milliseconds. Merge touching and overlapping positive
  regular intervals. At the first untied eligible A slow start after
  more than 60 s without one on A, B must already be 15 s into its run
  and strictly before its end. Both tags must span 60 s before and
  15 s after issue in the archive. Use an earlier B run at equal age,
  strictly within the run, finishing follow-up before issue. Preserve
  [#3652's](../slow-depth-controls/audit.py) group membership, including
  all three tags in 2005. Compare the last six minute samples strictly
  before each issue on each tag. Require age at most 60.1 s for the
  last, cadence 60 ± 0.1 s, finite valid depths and differences of
  at most 200 m in level and 30, 60 and 120 m in one-, two- and
  five-minute changes respectively.
* Removing the original control veto on future slow starts adds one
  movement link (83 to 84). It fails the rhythm check. Requiring
  both prior histories at cases too, or checking only A for recent
  slow starts, also leaves **the same 31 links** after that check.
  For the primary version controls have no slow start on either tag
  in the closed interval from 60 s before through issue. Use six
  distinct finite time/depth detections on B strictly before issue,
  within its run, rounded to microseconds. Require five gaps in
  [0.3, 2] s and elapsed time since last at most their median. Match
  without reusing controls, maximizing support then minimizing the
  total absolute difference across these six ordered coordinates.
  The coordinate limit caps each difference at the case median gap.
  The original 54 opportunities with age controls give 22 movement
  matches and then 15 rhythm matches from three of seven groups.
* [Duration](duration.py) and [output](duration.txt). Integrate end
  indicators at all 15,000 millisecond deadlines from zero to 14,999.
  Check against control minus case remaining time truncated at 15 s.
  At minimum cost (19,042,826 µs) the practical shortening rule passes,
  including positive deletion checks. Among all 1,440 full assignments
  it ranges from −13.45 to +23.75 s **total**, despite at least one
  excess binary end. Under the coordinate limit 14 pairs remain and
  totals range from −14.95 to +22.25 s. In both the unique closest
  match reaches the top. Each assignment is a possibility. No sampling
  probabilities were attached.
* [Coverage](coverage.py) and [output](coverage.txt). Reset the clock
  at every listed detection in [0, 15 s), even after a regular end.
  Compare summed gap tails with a union of covered intervals. The
  list brackets all 47 unique tag and issue combinations. Admitting
  finite follow-up times with missing depth leaves the results
  unchanged. Compare all maximum assignments by enumeration and by
  a control-first recursion. [Bound](bound.py) repeats on the two
  non-trio groups. All seven groups are reused, including other
  recorder views. There is no training or new validation split.
* The 54, 22 and 15 counts do not represent independent encounters.
  An archived run may end at a feeding transition, a change in marking
  or an actual interruption. Shared dive stage and exposure are open
  alternatives. See [#5388](https://github.com/DenisSergeevitch/whales2human/pull/5388)
  on buzzes, [#5394](https://github.com/DenisSergeevitch/whales2human/pull/5394)
  on source attribution and [#5408](https://github.com/DenisSergeevitch/whales2human/pull/5408)
  on exposure. Continuous synchronized audio with independently
  identified sources would distinguish these explanations.

### Reproduction and sources

From a full clone containing base
`78a081996c67239df27178f3bed317eab64bed8d`, in this folder run with
Python 3.12.14, NumPy 2.3.5 and assertions on. Point ARCHIVE to the
original experiment_clean.RData and CLICKS to the original clall.txt.

```sh
for name in controls duration coverage bound
do
  python -I -B "$name.py" "$ARCHIVE" "$CLICKS" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The code reads @TeaOwl's [matching graph](../slow-depth-controls/audit.py)
and the [reader](../transit-dive-boundaries/score.py) from verified Git
blobs 3c89fcf83 and 104911eb2. It omits the former's SciPy matching step.
The readers validate both original SHA-256 digests. Credit also to
@gulldan for the earlier interval reader and to @TeaOwl
for the preceding-rhythm comparison in #5406. OpenAI Codex designed and ran these staged
audits for @abarsegov and checked the exact arithmetic and assignments.
A separate agent inspected the clock and run definitions. No human review.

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
