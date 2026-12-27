# No phase can supply a control more than 40 seconds away

27 December 2026 · @abarsegov with Codex · exploratory review of
[@a-sido's #4057](https://github.com/DenisSergeevitch/whales2human/pull/4057)
at 863a356f2. [Plan](quiet-support-plan.md) at d296d0878. Both
published ten-second grids already gave zero controls. This checks
the times between them, without computing subsequent movement.

**The depth and prior-speed matches all lie too close to the cues.**
Even before testing the absence of marked calls or full control-window
coverage, no control more than 40 s away can meet the geometric and
speed requirements. Changing the phase of the ten-second grid cannot
provide even one such control for any of the 12 cues. Eight were
required per cue. This leaves the listener question unscored.

## Reconstructing eligibility

From the same 497 wearer-labelled series, we removed 102 double
credits, 73 outside wear, 14 without coverage, 103 shallow and 193
with less than 10 m of depth separation. This left one cue on
31 March and eleven on 1 April 2015. Zero matches at the planned
listener-clock phase reproduced. Every integer second in each
eligible interval also gave zero, across all ten possible integer
phases. Separate vector and scalar implementations agreed on the
static match sets for all 12 cues.

## Could a fractional shift find a match?

Use the original clock mapping and nearest-sample rule. For any
hypothetical real-valued control time t on the listener clock, the
10 Hz listener sample i must have its centre i/10 within 0.05 s of t.

1. Allow every caller sample within 0.10 s of the mapped centre,
   covering rounding on both clocks. Require both depths at least
   5 m and the absolute gap at least 10 m. Keep the listener's depth
   and the absolute gap within 20 m of their separate cue values.
2. Allow each possible preceding listener sample i−201, i−200 or
   i−199 to compute vertical speed over 20 s. Require at least one
   speed within 0.10 m/s of the cue speed. These combinations even
   allow rounding choices that need not occur together.
3. For t to be more than 40 s from the cue, its sample centre must
   be at least 39.95 s from the cue. Keep that enlarged set, with
   a small numerical allowance. No test of quiet has yet entered.

| Date | Cues | Depth and gap | Also speed | Also time separation | Also quiet |
| --- | ---: | ---: | ---: | ---: | ---: |
| 31 March | 1 | 185 | 135 | 0 | 0 |
| 1 April | 11 | 8,257 | 3,440 | 0 | 0 |

These counts are **cue and listener-sample combinations**. A sample
can appear under several cues. The search spans the available depths
and ignores the additional control wear and coverage screens when
forming the bound. The empty enlarged set rules out a valid time.
It also makes the final quiet and packing checks redundant. A nonempty
bound alone would not have established a match.

## Limits

The result assumes the parent's four clock offsets, repairs, nearest
samples and stated covariates. It does not test alternative alignment,
interpolation, attribution, actual silence, receipt or a response.
Future samples enter eligibility via availability only. All four
paired dates are reused. The two contributing dates are adjacent.
New synchronized encounters would need the same combination of
depths and recent listener speed to recur well away from the calls.

## Reproduce

From the root of this branch with LF endings, use Python 3.12.1,
NumPy 2.3.5 and SciPy 1.15.3. Set D to the [parent external input
directory](companion-coda-depth/README.md) containing S19A from
Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale
Project, and the eight S06 v2 files from Jacobs et al. (CC BY 4.0).
We used @a-sido's loader, clocks and coverage functions and checked
the input digests. No raw rows are redistributed.

```sh
set -eu
python -I -B experiments/qsp_verify.py
out=$(mktemp -d)
for mode in support primary bound; do
    python -I -B experiments/quiet_support.py "$D" "$mode" > "$out/$mode.txt"
    diff -u "experiments/qsp-$mode.txt" "$out/$mode.txt"
done
```

[Program](quiet_support.py) · [independent integer check](qsp_verify.py)
· [attrition](qsp-support.txt) · [integer phases](qsp-primary.txt)
· [upper bound](qsp-bound.txt). The separate verifier covers the
integer matches. The continuous result uses the inclusion argument
above and the vector implementation.
