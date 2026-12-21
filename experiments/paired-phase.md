# Knowing who began first did not reliably improve the next-start forecast

21 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory
forecast in response to [#1027](https://github.com/DenisSergeevitch/whales2human/pull/1027)'s
request for an own-cycle control with a paired-start term. Related to
[#866](https://github.com/DenisSergeevitch/whales2human/pull/866),
[#929](https://github.com/DenisSergeevitch/whales2human/pull/929)
and [#1028](https://github.com/DenisSergeevitch/whales2human/pull/1028).
This asks about a later entry by the wearer. The focal labels come
from tag annotations. All dates have been used in previous research.

**Moving the forecast halfway toward the other start lost .00168 nat
per pause** with equal date weights. The direction of the change
depended on where we put the time-bin boundaries. In a later challenge
a mixture using only earlier recordings for the size of the shift
scored better than the measured delay on 6/9 dates. Neither comparison
establishes an effect of hearing another whale.

## The prediction fixed before looking at the order split

[Plan 4037c84d](paired-phase-plan.md) · [Scorer](paired_phase.py).
Rebuild all 1,246 intervals from the first-end study. Use T for
the preceding wearer start. At its end or T + .5 s, whichever comes
later, make one forecast, using no later calls as predictors. Follow
until the next wearer start, censoring or T + 8 s. For scoring require
one marked other start A in [T−.5,T+.5]. Set Δ = A−T.

Fit a piecewise constant start rate by time since T, with separate
paired-start terms in each quarter-second and adjustments including
recent own gaps, wearer duration and click count, other activity,
absolute separation and pairing on the previous call. The candidate
moves the time origin by Δ/2. If the other voice started later we
expect the wearer to restart later. Compare with moving the other way,
or moving by the full Δ. In every case the observed exposure stays
fixed. Score log rate at an event minus integrated rate to follow-up
end, omitting the first term if censored. Positive changes favor the
new forecast. No later detection is required to keep a censored row.

Fit on 808 S19A intervals through 31 March 2015. Of 194 later S19A and
244 S04 intervals, 137 had exactly one paired start, including two ties.
These are familiar dates outside this fit. No parameter was fitted in May.

| Test sample | Pauses | Events | Event bins changed¹ | Midpoint | Reflected | Full shift |
|---|---:|---:|---:|---:|---:|---:|
| Later S19A | 92 | 79 | 40 | +.00255 | −.04976 | +.02313 |
| S04 May | 45 | 40 | 22 | −.01647 | −.03609 | −.02341 |
| Nine dates | 137 | 119 | 62 | −.00168 | −.04672 | +.01278 |
| Other first | 70 | 60 | 33 | −.03979 | +.00325 | −.06811 |
| Wearer first | 65 | 57 | 29 | +.03369 | −.08582 | +.09171 |
| Previous start paired | 71 | 56 | 27 | +.03359 | −.07289 | +.06443 |
| Previous start unpaired | 66 | 63 | 35 | −.05279 | −.03663 | −.07295 |

¹ Compared with baseline under the midpoint. Integrated exposure
can change even when the event bin stays the same.

**Retire the fixed midpoint rule.** The date jackknife interval was
−.03842 to +.03507. Leaving out a date gave −.00942 to +.00879. It
beat 560 of 999 circular shifts of Δ within tags. Requiring at least
250 ms since A gave −.00900 on 127 pauses. Removing pairing terms
from the fitted rate gave −.00034. Removing 2 March from training
left 415 intervals and changed the gain to +.01895. Two opposing
examples were on sw100b, source lines 2998 (Δ −.4407 s, loss .70725)
and 3010 (Δ +.4673 s, gain .67393). A higher pooled score for the
full shift still came with a loss on the May dates.

## Does a delay work without using the sign?

[Follow-up plan b36f4b3f](phase-delay-plan.md) · [Code](phase_delay.py).
This check followed the split by order. Move internal boundaries
earlier and refit. Compare with always delaying by |Δ|/2, and with
a 50/50 mixture of the midpoint and its reflection. Mix densities
for events and survivals for censored intervals before taking logs.

| Earlier by | Midpoint | Delay | Symmetric mixture |
|---|---:|---:|---:|
| 0 ms | −.00168 | +.02016 | −.00488 |
| 62.5 ms | +.04387 | +.05493 | +.03401 |
| 125 ms | +.00360 | +.01584 | −.00093 |
| 187.5 ms | −.00461 | +.01969 | −.01097 |
| Average | +.01030 | +.02765 | +.00431 |

Midpoint minus delay averaged −.01736 (date interval −.09718 to
+.06246). On both sources at each origin the midpoint missed at
least one comparator. The first decision check used pooled origins
and separate source averages. Adding the eight individual checks
left the failed verdict unchanged. Dropping March 2 from fitting
narrowed the average midpoint vs delay difference to −.00038.

## Does the delay need this pair's actual gap?

[Second follow-up a72db577](phase-blind-plan.md) · [Code](phase_blind.py).
Remove the absolute-gap term and refit. Keep knowledge of pairing
but replace the actual positive delay by either a constant 120.41 ms
or a mixture of the delays for 274 training pairs. Compare all three
against the same refitted baseline. Average log scores over grids.

| Sample | Actual | Training mean | Training mixture |
|---|---:|---:|---:|
| Later S19A | +.03325 | +.03535 | +.03860 |
| S04 May | +.00588 | +.00637 | +.02499 |
| All dates | +.02717 | +.02891 | +.03557 |
| Original grid only | +.01968 | +.05330 | +.04237 |
| Drop March 2 in fitting | +.01678 | +.02114 | +.02517 |

The actual gap gained .07204 nat through reduced cumulative rate but
lost .04487 in the event term. A constant shift gave a similar split
(+.07344 and −.04453). Actual minus mixture averaged −.00841 (date
interval −.02537 to +.00855). Each single-date omission was negative,
from −.01441 to −.00453. The mixture is a retrospective comparison.
These results leave simple rate calibration and shared schedules open.
They cannot rule out useful timing at other resolutions or among
identified callers. Recording order can differ from production order.

## Replay

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and xlrd 2.0.2. FIRST holds
[first_coda_end.py at 5520c2cd](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first_coda_end.py).
Use the [pinned five input folders and credits](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first-coda-end-results.md)
for @lemonleks and @Takexito's upstream code, Assayag et al. and DSWP
(S19A), Sharma et al. and Project CETI (S01 dates), and Gubnitsky
et al. (S04). No source data included.

```
export OPENBLAS_NUM_THREADS=1
python -I experiments/paired_phase.py FIRST P929 P738 P465 EARLY MAY
python -I experiments/phase_delay.py FIRST P929 P738 P465 EARLY MAY
python -I experiments/phase_blind.py FIRST P929 P738 P465 EARLY MAY
```

Direct searches checked onset flags and history windows. Integer
exposure sums, boundary tests, finite-difference gradients and a second
integration split at every shifted boundary agreed. The training-delay
mixture uses cumulative intensities also checked against the direct
integral. Approximate date intervals use the same jackknife as #929.
Retrospective cluster limits, possible missed calls and reused records
constrain interpretation.
