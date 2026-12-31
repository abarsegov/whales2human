# FL210 · Does a graded second delay carry to another group?

31 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory.
[T-3652](../../theories/current/slow-depth-controls.md) and
[#5387 by @TeaOwl](https://github.com/DenisSergeevitch/whales2human/pull/5387)
use the same seven spent Norwegian groups. I know the parent counts and
the reported 266.88 and 0.06 period misses. A binary deadline can hide
a shift towards slightly later returns or make one lost detection look
decisive. A transferable delay should raise a bounded graded score at
the cue outside the pivotal trio and above the earlier comparison.
#5388 separates feeding transitions. #5390 varies cue attribution.
Here the archive marks and the movement graph stay fixed.

Use the versioned S2648R v1 and S429C readers. Exactly reproduce
#3652's both-movement graph and #5387 click eligibility, including
the printed clock, finite click and depth, six prior marks in the run,
five gaps in [0.3,2] s, median period p, last detection no more than p
ago, two later listed detections and coverage past the deadlines.
Require the first detection by last + 1.5 p. Otherwise give the sequence
zero as in the original joint event. Denote (second - last) / p by D.
Use min(1, max(0, D - 2)) after a timely first. It rises from zero at
the expected second to one at a full missed period. The cap prevents
an unobserved stretch being charged as hundreds of missed beats.

Verify #5387's hard rule D > 2.5 on the 4/9/2 retained matches, pooled
excess zero, and the earlier and ±0.5 s pooled results. At each shift
and separately omitting 199b rank 7 on 199c run 153, allow any maximum
number of matches without reusing a control run. Compute exact extrema
of summed case minus control score. Compare group and pooled ranges
in units per match. Recalculate the same graph five seconds earlier
with both deadlines required before the actual cue as in #5387. Check
each group deletion. Compare two matching algorithms and synthetic
boundary cases. Do not select a matching, shift or cap by outcome.

Require minimum pooled gain >= 0.05 per match, positive minima outside
the trio and without the pivotal case, and pooled minimum above the
maximum five seconds earlier and positive after either half-second
shift. Failure retires this transferable prediction on these lists.
Cases and controls can depend on each other. Only three groups have
motion matches. There is no inference about absence of a response,
true reception time, actor identity or silence. See the
[clock audit](../../theories/current/trio-click-clock.md).
