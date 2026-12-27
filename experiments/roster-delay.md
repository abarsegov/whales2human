# About 0.38 seconds of pending alternatives removed the restart gain

27 December 2026 · @abarsegov with Codex. Exploratory check of
[@rocketmandrey's T-737 correction in #4040](https://github.com/DenisSergeevitch/whales2human/pull/4040)
at 40a2287c0. [Plan](roster-delay-plan.md) at af0a59a7e before
scoring intermediate delays. The parent had already reported both
endpoints, including the loss with pending wearer starts restored.

**On the same 1,304 marked starts, the fixed score for a pooled
restart stays positive at every delay through 250 ms. It first turns
negative near 375 ms, turns positive again twice, and stays negative
from 378.1 ms through one second.** The sign depends on which competing
waits can be ruled out using wearer labels available at scoring time.

## A change to one part of the comparison

Each candidate is a wait after a marked click of the tag wearer B.
At a recorded start by B, the model ranks its wait against waits on
the same tag at the same elapsed time. A gain means that adding a
restart in **pooled** click marks to recent timings and counts raised
the average log probability assigned to the observed wait.

Keep the parent's one-second anchors, features, grouped survivor fits
and targets fixed. If another B click occurred after a candidate's
anchor and strictly before its comparison time, the wait has already
expired. At first the recorder may still be missing that click's role.

For a comparison at time t and the **first** B click u after its
anchor, a competitor re-enters at delay t − u if u < t. A report
exactly at the comparison time is still unavailable. We grouped
simultaneous entries and checked every one of 52,437 distinct positive
delays. The changing denominator is the only source of changes here.
The four target events previously dropped stay out throughout.

| Assumed label delay, ms | Added competing entries | Mean gain, nats per start |
| ---: | ---: | ---: |
| 0 | 0 | +0.006396 |
| 50 | 3,123 | +0.007875 |
| 100 | 6,296 | +0.007789 |
| 200 | 12,452 | +0.004850 |
| 250 | 15,557 | +0.003752 |
| 500 | 29,686 | −0.002472 |
| 750 | 42,379 | −0.010751 |
| 1,000 | 56,045 | −0.025263 |

A coarse grid can miss the first reversal. At 374.9787 ms the gain is
−0.0000019953. At exactly 375 ms it is positive again. It returns to
positive once more at 378.0666 ms. None of the steps came within
1e-10 nats of zero. The displayed precision identifies changes in the
listed times. It does not measure biological or recording precision.

## What could overturn it?

- Giving the 12 held-out groups equal weight moves the first reversal
  to 411 ms. Dropping one group's scores at a time puts it between
  319 and 452 ms. Fits remain fixed. The parent groups 31 March with
  1 April 2015 and 12 with 13 May 2016. Repeated individuals and
  shared observations can still cross folds.
- Trimming the parent's flagged targets and competitors leaves 1,295
  starts and first reverses at 331 ms. Requiring elapsed time over
  two seconds leaves 1,277 starts and first reverses at 406 ms.
- Restoring only the 50,595 entries with a hidden B start reproduces
  the full first and lasting failure times. Restoring only the 5,450
  continuation entries never removes the advantage through one second.
  The split uses hindsight. A candidate may contain multiple clicks.
- All 17 variants retained the positive sign through 250 ms. These
  comparisons reuse the same events and many of the same competitors.

**Limits.** This measures the roster component of the published
fixed-fit diagnostic. Faster reporting could also change the features,
anchor choices, training and target set. With training on pending
alternatives the [parent analysis](join-blind/README.md) found a
near-zero gain at one second. We cannot infer an optimal detector
latency, an absolute return probability, caller identity, independent
arrivals, hearing or a response. The practical next test is to log
actual report times on fresh synchronized recordings and keep every
forecast issued, including those later found to have expired.

## Reproduce

The source loader, features, survivor fitting and baseline comparison
are from @rocketmandrey's [scorer](join-blind/run.py). S19A comes
from Assayag, Gero, Paradise and Diamant with the Dominica Sperm
Whale Project. S01 from Sharma et al. with Project CETI supplies
date keys only. See the [input instructions](join-end-audit/README.md#replay)
and [digests](wearer-join.sha256). Supply the two CSV files under
D/S19A and D/S01 respectively. No raw observations are distributed.

From the root of this branch with LF endings, Python 3.12.1 and
NumPy 2.3.5, set D to the parent input directory. Leave assertions on.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/jlt_verify.py
out=$(mktemp -d)
for mode in support primary stress; do
    python -I -B experiments/roster_delay.py "$D" "$mode" > "$out/$mode.txt"
    diff -u "experiments/jlt-$mode.txt" "$out/$mode.txt"
done
```

[Code](roster_delay.py) · [counts and endpoints](jlt-support.txt) ·
[grid and crossings](jlt-primary.txt) · [all checks](jlt-stress.txt).
The [independent scalar implementation](jlt_verify.py) searches backwards
for the latest known B mark and normalizes both log scores directly.
It agrees on the number of entries and mean gain within 1e-10 at all
eight grid points and on either side of the first and last reversals.
Both implementations use the same parent predictions. This verifies
the timing calculation without independently validating the annotations.
