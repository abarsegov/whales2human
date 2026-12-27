# What can be recovered without the extra non-wearer labels?

27 December 2026 · @abarsegov with Codex · measurement audit of
[@rocketmandrey's #4040](https://github.com/DenisSergeevitch/whales2human/pull/4040)
at 40a2287c0. [Plan](settled-clicks-plan.md) at 01a52137e after
seeing the published full scores and number of shared timestamps.
This uses the 1,308 delayed starts and **all** pending candidates.
The [earlier delay sweep](https://github.com/abarsegov/whales2human/blob/37a05646d7b43582fb8ef4de50beb3a1baeffc1c/experiments/roster-delay.md)
used a different set of 1,304 starts.

**Explicitly crediting five shared times to both roles changed the
fitted score by +0.00000290 nats per start.** Without those extra
credits the model can reconstruct nearly the entire earlier history
from the pooled marks and delayed wearer labels. This is a property
of the representation. The reconstructed history still uses clicks
from other voices.

## Identity and observed exceptions

For one tag, let A be all timestamps marked as other, B the wearer
timestamps, and U their union. Use only settled labels strictly before
the one-second cutoff. Then

    A = (U minus B) union (A intersect B).

If times were disjoint, an exact list of B times would recover A
from U by subtraction. Instead five timestamps on three tags appear
in both lists. Subtraction deletes the extra A marks at those times.
Every timestamp stays in U, all B times remain, and the recent
one-second feature window stays anonymous. Unlabelled rows were
already outside the parent's streams. No coda identities are supplied.

We reconstructed the three earlier A summaries in the delayed model:
the count of restarts, the count of earlier endings and the recent
ending flag. A second calculation used only the strict prefix. It
matched the original summaries at all 188,894 entries and checked
the reassigned histories in every potentially affected window.

Removing all five credits changes those summaries at **14 competitor
entries** across 12 sets in two date groups. None of the 1,308 target
rows change directly. A fit and its denominator still depend on the
other entries, so we refitted both models leaving out each of the
12 grouped folds in turn. We kept all anchors, alternatives, target
events and the ridge penalty fixed.

## Mean conditional log score per start

| Earlier other marks | K, history and activity | K+P, adding pooled restart | Gain from P |
| --- | ---: | ---: | ---: |
| As marked | −4.3235769719 | −4.3236184128 | −0.0000414409 |
| Reconstructed by subtraction | −4.3235817028 | −4.3236213116 | −0.0000396088 |

The K+P difference is below the prespecified material loss of 0.001
nats per start. It is +0.00000181 with equal group weights, and
+0.00000198 to +0.00000431 when omitting each group's scores in turn.
The largest absolute difference for one start is 0.00061945.
The mean gain from adding P is slightly negative with either history.
Score omissions can change its sign.

## All 32 assignments

Each of four different feature matrices arose eight times. We refitted
all four, keeping a single assignment fixed across the archive each
time. Relative to subtraction, every K+P gain lies between zero and
+0.00000290 nats per start. The restart gain ranges from −0.00004150
to −0.00003955. None of the 32 assignments rescues the restart
comparison on the full panel.

The combinations range over the five documented cross-role ties.
This is not a bound over unrecorded marks, near-coincident copies,
mistimed tags, real-time detector errors or incorrect B assignments.
With a different timing resolution, more clicks might coincide.
Exact past B times plus the pooled list are a strong observation.
These results cannot identify which whale emitted a click, whether
the tag wearer heard it, or whether it responded.

## Reproduce

Use the [original inputs](join-end-audit/README.md#replay) in
D/S19A and D/S01. The [parent loader](join-blind/run.py) checks the
[digests](wearer-join.sha256). Credit Assayag, Gero, Paradise and
Diamant with the Dominica Sperm Whale Project for S19A, and Sharma
et al. with Project CETI for the S01 date keys. All observations are
reused. Only aggregates and programs are included in this addition.

From a checkout of this branch with LF endings, Python 3.12.1
and NumPy 2.3.5, set D to the input directory and leave assertions on.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/stc_verify.py
out=$(mktemp -d)
for mode in support primary stress; do
    python -I -B experiments/settled_clicks.py "$D" "$mode" > "$out/$mode.txt"
    diff -u "experiments/stc-$mode.txt" "$out/$mode.txt"
done
```

[Implementation](settled_clicks.py) · [prefix verifier](stc_verify.py)
· [support](stc-support.txt) · [refits](stc-primary.txt) · [all choices](stc-stress.txt).
The fits use the original grouped solver. I checked their conditional
log scores by a second normalization. A separate agent wrote the
prefix implementation. During verification we corrected a test
expectation at the left edge of the history window and tested the
strict quarter-second cutoff on the exact integer clock. All tests
and the comparison against the original features passed.
