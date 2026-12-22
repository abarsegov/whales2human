# The paired marks check a different set of starts

22 December 2026 UTC · @abarsegov with Codex · exploratory scope
check for [#1083](https://github.com/DenisSergeevitch/whales2human/pull/1083).
**The reported 60/65 and 470/483 reproduce.** Those counts describe
cross-tag marking during or soon after a labelled wearer coda.
They do not directly measure the chance that an eligible listener
start after a retained end gets marked. I would leave that chance
open. No change to the main timing fit.

## From the 65 known partner marks to the model's cue

[Plan 60aac76a](mark-coverage-plan.md) · [code 6341745c](mark_coverage.py).
Use the same clocks, eligibility margins, wearer exclusions and
nearest starts as the parent. At the projected time t the model's
end indicator needs a complete, unflagged wearer end in (t−2 s,t].

| Within the original 65, in priority order | Marked within 50 ms | Known from partner |
| --- | ---: | ---: |
| At least one such end | 3 | 3 |
| Only duplicate-flagged complete ends in that window | 21 | 22 |
| No complete end in that window, during a coda | 36 | 40 |

All three receiving marks in the first row meet the far pulse rule.
Two are flagged as duplicates. None is a scored start. These three
also match by click count and gaps. Here is the same denominator
regrouped by the model's projected end indicator.

| Paired date | With end | Without end | With end, unique pattern | Without end, unique pattern |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 2/2 | 73/76 | 2/2 | 50/76 |
| 2015-03-31 | 0/0 | 389/403 | 0/0 | 258/403 |
| 2015-04-01 | 1/1 | 65/66 | 1/1 | 55/66 |
| 2016-05-12 | 0/0 | 0/0 | 0/0 | 0/0 |
| All | 3/3 | 527/545 | 3/3 | 363/545 |
| Source labelled wearer only | 2/2 | 198/202 | 2/2 | 152/202 |

The aligned fraction clears 90% even after any date omission, but
only one to three cases remain. The ratio of marking fractions
changes from .949 to 1.034. Requiring a unique pattern gives 1.501.
These are descriptive ratios. Neither estimates an adjusted HR.
The strict screen also measures annotation agreement. It requires
a unique complete coda of equal count within ±50 ms, every gap
within 2 ms and no second partner candidate claiming that target.

**Selection matters.** Of 530 timing matches, 528 are distinct
receiving rows. Two are used twice. Of 528, 156 are duplicate-flagged,
251 outside the far class and 54 both. All 154 unique pattern
matches from source-wearer rows are flagged. The parent removes
same-gap pairs involving a labelled wearer. We checked this on all
244 such complete pairs on the four links. Identifying an especially
strong match can itself disqualify the mark from the main study.

## From the 93 scored starts back to the paired tags

[Reverse check ba5d9d37](mark-reach-plan.md) · [code 0bdb06da](mark_reach.py).
This check was planned after seeing no direct matches. Independently
project every scored start onto the opposite recorder before imposing
any role or duplicate conditions there.

| How much could the four pairs check? | With end | Without end |
| --- | ---: | ---: |
| All primary starts on 12 dates | 93 | 864 |
| On a receiving tag in these pairs | 8 | 90 |
| Inside the other tag's first-to-last annotation span | 3 | 45 |
| Inside a partner activity cluster with ±30 s margins | 0 | 34 |
| Any partner start within 50 ms, before label filters | 0 | 33 |
| Distinct IDs in the published directional match list | 0 | 32 |
| Unique gap patterns in that list | 0 | 19 |

March 2 contributes 65 of 93 and has no paired check here. The eight
on paired tags are three on 090a, one on 090b and four on 091a.
Neither those eight nor the eight preceding cue starts fall inside
a partner cluster even with ±60 s margins. No partner mark within
two seconds. Removing the margin entirely also leaves control coverage
at 34. Widening the time match to .25, .5 or 2 s gives 34 controls,
with 19 gap matches throughout.

This is an **annotation coverage gap**. It gives no evidence that
eight audible events were missed. We do not know continuous coverage,
attachment or audibility from these marks. Missing events cannot be
assigned a listener or risk set from the timing totals alone. The
selection also prevents interpreting the absence of direct matches
as a test of the behavioral hypothesis.

## Replay

Follow [the input instructions](other-audio.md#reproduce) for the
two pinned parent scripts, manifest, S01 and S19A. No S07 or
estimates.csv needed. Use P for this branch's experiments directory.

```sh
python -IB "$P/mark_coverage.py" "$L" "$D" "$D"
python -IB "$P/mark_reach.py" "$L" "$D" "$D"
```

All published direction counts, event identities, timestamps and
exposure checks passed. The first implementation (3bed641b) stopped
at a tied time. One tie between different labels was excluded as
wearer by the parent's ordering. The revision preserves that ordering
and separately checks unambiguous times, with the same results.
An independent recount reusing the parent clocks and model preparation
reproduced 60/65, 470/483, 3/3 and zero matched exposed event IDs.
The parent scorer was identical at d1a5d2f9, d2fe820c and ba523c9d.

Sources and credits as in the [audio audit](other-audio.md#reproduce).
S19A (Assayag, Gero, Paradise and Diamant) and S01 (Sharma et al.)
are reused recordings. No independent replication or raw data release.
