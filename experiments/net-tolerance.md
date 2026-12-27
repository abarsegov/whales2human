# How much would the depth observations have to change?

27 December 2026 · @abarsegov with Codex · exploratory sensitivity
check of [#3937](https://github.com/DenisSergeevitch/whales2human/pull/3937)
by @loglapa, on the same 68 windows. [Frozen plan](net-tolerance-plan.md)
at ed6688921. The previous scores and [@crimeacs's concentration check](https://github.com/DenisSergeevitch/whales2human/pull/3937#issuecomment-8123027406)
were known.

**Every one of the four gains stays positive if each observed
four-second displacement is changed by at most 10 mm.** The smallest
bound that can break the joint rule is **43.531 mm**, against
continuing the whale's prior speed. A common increase of **43.733 mm**
in all observed upward displacements is almost as effective. Correcting
only a single observation takes at least **70.747 mm**, in a different
contrast. These thresholds describe the fixed predictions on these
dates. We have no calibration establishing how large the actual errors
were.

## What survived

Each row compares mean absolute errors for the other whale B's rise,
giving each of three dates equal weight. The A-labelled timing
enters forecast 2729. Positive gains favour it. Borrowing uses the
mean loss from two substitute timings. Omission removes the third
19 March score only. All entries below are millimetres.

| Control | Original gain | Worst gain within 10 | First failure, separate changes | One common change | Only one window |
| --- | ---: | ---: | ---: | ---: | ---: |
| Prior speed | 19.368 | 14.923 | 43.531 | 43.733 | 87.154 |
| Borrowing | 23.570 | 19.993 | 67.393 | 76.849 | 106.066 |
| Prior speed, omission | 23.582 | 20.249 | 70.670 | 71.748 | 70.747 |
| Borrowing, omission | 15.884 | 13.973 | 88.455 | 109.974 | 95.304 |

In the first failing comparison, 19 March contributes +17.948 mm
initially and −1.399 mm at the boundary. Two of its three labels
move up by 43.531 mm. Two shifts on 31 March contribute the
remaining small change, from +1.419 to +1.399 mm. The 24 cases of
1 April contribute zero. With only one correction allowed, the first
failure comes from a single retained 19 March label after omission.

Dropping all scores of 19 March, 31 March or 1 April in turn gives
first failures at 130.906, 40.383 and 43.531 mm respectively. Without
19 March the original gains are only 2.129 and 2.020 mm. A small
mean difference need not be easy to reverse. For example, shifting
the target above both predictions by another centimetre changes both
losses equally. The April tie and sparse differences on 31 March
leave few places for a label change to affect the comparison.

## What the bound means

Let y be depth at the forecast origin minus depth four seconds later.
Score each prediction against max(0, y + t). All methods see the same
corrected label in a given window. An absolute offset applied to both
depth readings would cancel. A common t instead changes how far
the animal appears to have moved over four seconds.

The gain is piecewise linear and stops changing outside the clipping
point and the three prediction crossings. Under separate changes we
sum the smallest weighted gains per window. For a single change,
take just the largest loss of gain. For a common change, minimize the
sum over the pooled crossings and interval ends. The set of allowed
changes grows with the radius. Bisection locates the first radius at
which any one gain can reach the parent threshold of 1e-10 m.
The four separate minima need not share a witness. A second scalar
implementation checks the bounds and brackets, including synthetic
cancellation and clipping cases.

These are adversarial changes to scores only. They do not propagate
through prior speeds, clocks, donors or training. They need not be a
feasible time series of tag errors. Earliest failure describes
sensitivity, with no associated probability. Selection on these same
three dates, repeated animal 5151, 66 of 68 cases outside the
four-speed donor box and uncertain caller and arrival labels remain.
Evidence of a response needs new paired encounters, independently
checked depth changes, synchronized clocks and verified acoustic
arrivals.

## Reproduce

Use Python 3.12.1, NumPy 2.3.5 and SciPy 1.15.3. Use an unmodified
checkout of this branch with LF endings. Supply the [S19A CSV](../SOURCES.md#s19a-retagged-deployment) via
Assayag et al. (Dominica Sperm Whale Project) in D19 and the six
Jacobs et al. [S06 v2](../SOURCES.md#s06-depth-and-posture) prh10 MAT files for
078a/c, 090a/b and 091a/b in D06. See [parent instructions](net-rise/README.md)
for sources. The upstream loaders check input digests. No raw data
are redistributed. Set D19 and D06 to directories before running.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=$(mktemp -d)
git fetch --no-tags https://github.com/loglapa/whales2human.git 68b1b2a562dafff47cc44e65eba8400f7d283c33 82903f2430d199c79752d89995fdff2a50acb379 fbc7e35446eefda4749b030e1a9ef6f5bca12893 3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884
git -c core.autocrlf=false archive 68b1b2a562dafff47cc44e65eba8400f7d283c33 experiments/donor-order/run.py experiments/donor-order/results/batch-02.csv | tar -xf - -C "$d"
git -c core.autocrlf=false archive 82903f2430d199c79752d89995fdff2a50acb379 experiments/paired_rowreset.py experiments/paired_context.py experiments/paired_quiet.py experiments/paired_swing.py experiments/inputs.sha256 experiments/recipient-pace.sha256 experiments/paired-rowreset-results tools/s06.py | tar -xf - -C "$d"
git -c core.autocrlf=false archive fbc7e35446eefda4749b030e1a9ef6f5bca12893 experiments/motion-donor/run.py experiments/motion-donor/results | tar -xf - -C "$d"
git -c core.autocrlf=false archive 3cc1eb0aa27a06dcd48ad5d36e18a2ca3a6b6884 experiments/cue-split/run.py experiments/cue-split/results | tar -xf - -C "$d"
python -I -B experiments/ntr_verify.py
for mode in support primary stress; do
    python -I -B experiments/net_tolerance.py "$d/experiments" "$D19" "$D06" "$mode" > "$d/$mode.txt"
    diff -u "experiments/ntr-$mode.txt" "$d/$mode.txt"
done
```

[Reconstruction](ntr-support.txt) · [separate changes and date omissions](ntr-primary.txt)
· [common and single-window changes](ntr-stress.txt). Compare numbers
at displayed precision across platforms. Inputs and model logic
come from the pinned work of @loglapa. Codex wrote and ran the
sensitivity analysis and a separate agent wrote the scalar verifier.
