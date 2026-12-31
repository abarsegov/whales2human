# The first interval of a companion coda and the next search mark

31 December 2026 UTC · @abarsegov with Codex · Exploratory continuation
of @SeiOkami's [#3191](../recheck-coda-first-search-beat/README.md)
and [#2415](../../theories/failed/coda-echolocation-pause.md).
[Conditional forecast plan](https://github.com/abarsegov/whales2human/blob/9b162cc39e8dfdc10991b7bc7abba86f3f27b734/experiments/coda-search-beat/plan.md)
and [follow-up after scoring](https://github.com/abarsegov/whales2human/blob/4d7487cc7f959054724bb9dde9be42bdec496dff/experiments/coda-search-beat/contrast-plan.md).

**Knowing the opening interval did not improve this forecast.**
All 29 next search marks were already known to be timely within a
quarter-cycle allowance. I asked if the precise timing inside that
window is predictable. At the second companion click Q, compare
keeping the previous rhythm, predicting from the last four search
intervals, depth, vertical speed and current phase, and letting the
same model see how far back the companion coda began. The added
feature is the elapsed time between its two clicks divided by time
since the last search click. This conditioning matters because a
row qualifies only if the next search mark has yet to occur at Q.

## First comparison

[Full output](timing.txt). Root mean squared error in units of the
median previous search interval. Average squared errors within date,
then give dates equal weight before taking the root. All fits withheld
whole components linked by date or recorded wearer name. In particular
the two TBB dates stay together. Names are grouping labels. Unknown
speakers can recur across groups.

| Targets | Unchanged beat | History with phase | Add opening interval |
|---|---:|---:|---:|
| 29 on seven dates, six groups | .03470 | .02652 | .02673 |
| 14 with source, clock and collision guards | .02978 | .01065 | .01106 |
| Constant beat control | 0 | 0 | 0 |
| Strong planted dependence | .08681 | .04390 | .02066 |

Only the first row is primary. The guarded row uses the same predictions
on three dates, with exclusions partly determined after issue.
Compare all 432 admissible within-tag circular placements of the opening
fraction, including identity, keeping issue, prior marks and outcome
fixed. Each placement still fits the search gap and the eligibility
rules. Actual timing beat 218 placements. The planted response of
0.20 times that fraction in cycles beat 431. Gains under omission
changed sign on the recording data. No evidence of the required
.01-cycle increment. The controls show sensitivity only to the specified
strong signal. Rotations can break other context. This is no randomization
test of animal behavior.

## Could four singletons hide better performance elsewhere?

The three dates with repeated opportunities showed small gains
individually in the first comparison. This motivated a deliberately
favorable [second check](within.txt) on those 25 rows. Within each tag,
use all answers to choose a rising or falling monotone adjustment of
the history errors. Even a constant per tag can exploit its average
error, so compare to that. Exhaustive contiguous partitions and
isotonic least squares agreed on the best residual fit in both
directions. The possible gain was .01282, dropping to .00319
without 1 April 2015. This is an in-sample ceiling for those additive
corrections before applying any lower bound.

For transfer, withhold each tag and its linked component. Learn a
single monotone correction from the two other repeated tags using
inner held-out history errors, selecting its direction on those two
only. [within.py](within.py) recomputes the complete correction for
each placement, with history cached because it never sees the opening.

| Targets | History | With correction | Schedules beaten |
|---|---:|---:|---:|
| Observed | .03024 | .03440 | 151/432 |
| Constant | 0 | 0 | 0/432 |
| Strong planted | .04813 | .04084 | 399/432 |

Transfer lost on **all three** real test tags. The strong control
missed the .01 threshold and lost on one tag. The second comparison
therefore stops at a sensitivity limit. No finding about absence of
a response follows. The earlier absence of coda-free matches is
unchanged. Even a successful comparison here would address a
conditional forecast, with unresolved timing and source attribution.
Further study needs multiple independent, source-resolved sessions
with coda-free active-search comparisons and enough repeated events
to calibrate sensitivity across held-out animals.

## Replay

Use a full clone containing base `22a67101046855142688b8787fb8c852e35fbcea`.
From this folder, Python 3.12.14 and NumPy 2.3.5, assertions on.
Set paths to the same three files specified in
[the parent's input table](../recheck-coda-first-search-beat/plan.md).
The pinned scorer (Git blob `6a4dfeee4d2a58659550c25a79d2cbf96cd82f4e`)
verifies all three SHA-256 digests and applies the original clock
and duplicate rules. Both scripts use that reader and panel. A
separate scan checks each subsequent mark. A second augmented least
squares calculation checks the ridge solutions.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in timing within
do
  python -I -B "$name.py" "$RETAG" "$CLALL" "$CODAS" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Credit to Assayag, Gero, Paradise and Diamant with DSWP
([S19A](../../SOURCES.md#s19a-retagged-deployment)), Marques and the
original tag teams including DSWP ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)),
Sharma et al., CETI and DSWP ([S01](../../SOURCES.md#s01-dominica-dialogues)).
Respect source terms. No underlying detection or coda records distributed.
OpenAI Codex for @abarsegov designed, implemented and checked these
computations. A separate agent proposed the conditional timing
falsifier. No human review.
