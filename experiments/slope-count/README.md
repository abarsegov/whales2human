# Does the latest contour beat an earlier one?

31 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory S01
follow-up to [@hstlx's #4998](https://github.com/DenisSergeevitch/whales2human/pull/4998).
The [other construction in #5007](https://github.com/DenisSergeevitch/whales2human/pull/5007)
and the maintainer's reviews were known. Earlier work on overlapping
dates includes [T-2434](https://github.com/DenisSergeevitch/whales2human/pull/2434)
and its [failed May transfer](https://github.com/DenisSergeevitch/whales2human/pull/2441).
Each later plan uses the previous results.

[FL218](https://github.com/abarsegov/whales2human/blob/17cfacd655d13be47762ddeb9c7fca72f7590b99/experiments/slope-count/plan.md) · [FL219](https://github.com/abarsegov/whales2human/blob/08db380ad8b56df9e56380b0badcbeda18164a76/experiments/slope-count/counts-plan.md) · [FL220](https://github.com/abarsegov/whales2human/blob/7d2ec82c6130ac0fdbb6bb5aa5a86d96ce4055b6/experiments/slope-count/history-plan.md) · [FL221](https://github.com/abarsegov/whales2human/blob/6055e9040bf3885f7421d79f07e44071ab014fb2/experiments/slope-count/verify-plan.md)

**On 841 matched returns, the latest outside slope reduced error by
2.114% over the prior focal slope alone. Replacing it with an earlier
slope from the same local role and click count cost just 0.00384%.
Giving each date equal weight reversed the advantage.**

## The comparison uses only earlier series

At the first marked click of T, forecast its change in contour from
the previous series P of that local role. O is the intervening outside
series. H is the latest series of O's role with the same click count
as O, ending strictly before P starts and within 30 seconds of it in
the same REC. Pick H by completion time before checking linked views
or affected endings. Such a control could retain the local repertoire
or pace even if O itself made no difference.

[FL220](history.txt) fits the two simple #4998 regressions on all
eligible training triples in the panel, holding out the entire test
date prefix. On test quadruples only, replace the slope of O by H
in the second regression, retaining every coefficient and target.

| Panel | N | Prior P only MSE | Latest O | Earlier H | O gain over H | Equal-date gain |
|---|---:|---:|---:|---:|---:|---:|
| Screened | 841 | .2281159 | .2232939 | .2233025 | +.00384% | −.9813% |
| Screened, disjoint | 319 | .2733794 | .2672610 | .2662353 | −.3853% | −1.1583% |
| Strict | 552 | .2807082 | .2762633 | .2765632 | +.1084% | −.6541% |
| Strict, disjoint | 240 | .3362323 | .3285383 | .3285202 | −.0055% | −.7293% |

The disjoint check greedily retains quadruples by target time within
REC, with no reused row. With screened training restricted to matches
and controlling prior counts, durations and timing, adding the recent
slope after the earlier one **increased** error by 0.235%. Adding the
earlier one last saved 0.156%. The planned local forecast test failed.

[FL221](verify.txt) reconstructed every screened triple and quadruple
and all three predictions independently. In 428 cases the current
slope saved 3.812438 units of squared error. In 413 it cost 3.805224.
One favorable observation can erase the entire net saving of .007214
when withheld. Completely removing one date at a time and refitting
each remaining fold left gains over P alone from +1.675% to +2.544%
on all 11 deletions. Against H, the range was −.596% to +.461%, with
five positive. This is descriptive sensitivity to these dates.

## Where did the published gain occur?

[FL218](counts.txt) independently recovers the original 1,415 triples
and MSEs .20890315 and .20193370. Sum baseline squared error minus
augmented squared error **without refitting** after splitting targets.
Use the same total baseline squared error of 295.597957 throughout.

| Retrospective partition | Cases | Saving | Percentage points | Share of net saving |
|---|---:|---:|---:|---:|
| T kept P's count | 1,151 | 2.147576 | .72652 | 21.78% |
| T changed to O's count | 74 | 4.918660 | 1.66397 | 49.88% |
| T changed to a different count from O | 190 | 2.795535 | .94572 | 28.35% |
| Total | 1,415 | 9.861770 | 3.33621 | 100% |

The two change rows together account for 78.22% of the net saving.
Dropping each date's test errors gives 25.30–92.94%. This allocates
the observed loss difference and cannot identify what produced it.
Using the unchanged-count subset's own denominator instead gives
2.61069% on the original fits. **Refitting** on the subset gives
1.08284%. The count of T was unknown at the forecast cutoff.

## Could the two already known counts suffice?

[FL219](increment.txt) keeps T's count out of the regression. On
1,077 screened triples, adding O slope to P slope plus the P and O
count categories reduced MSE from .23179047 to .22454598 (3.125%,
nine of 11 groups positive). But that augmented error still exceeded
the simpler P-only error .22173712. Adding duration and gap controls
to both count models left a slope increment of .617% and six positive
groups. The count criterion passed. The weaker timing result motivated
the matched earlier-series test above. Partial regression of the two
training residuals verified the joint fit.

## Reproduction and limits

[Plan and rules](plan.md) · [Timing controls](counts-plan.md) ·
[Earlier history](history-plan.md) · [Independent audit](verify-plan.md).
For a series with at least four clicks, regress log positive gaps on
positions scaled from zero to one. Use #4998's most recently completed
outside series starting after P starts and ending within 10 seconds
before T. P must end in the 30 seconds before T. Use original REC
order by start and line, group by the first five REC characters and
keep groups with at least five original triples.

Screening drops triples touching **either** side of any linked
dialogue view, known faults on lines 52, 129 and 3514 or tags sw106a,
sw133a or sw133b. Keep all rows in the original ordering. Strict also
requires at least .5 seconds from O end to T start and exactly one role
numbered 1. This conservative sensitivity differs from keeping a single
copy. [Known faults](../../tools/known-faults.csv) and
[linked views](../../tools/coda-pairs.md) apply. No S05 analysis,
shuffle calibration or revision of either original PR is claimed.

Use Python 3.12.14 and NumPy 2.3.5 in a full clone with base
78a081996c67239df27178f3bed317eab64bed8d. Set CSV to the original
[S01 dialogue table](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).
From this folder run

```sh
for name in counts increment history verify
do
  python -I -B "$name.py" "$CSV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Both file digests are checked. Credit for S01 goes to Sharma, Gero,
Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica
Sperm Whale Project. Gero and DSWP collected and originally annotated
the calls. T-3074 links are by @lemonleks with Claude Code. Table
redistribution terms are unclear. Only aggregate results are included.
Codex implemented the tests. A separate agent received the rules
without observed scores and wrote [independent.py](independent.py)
with a separate reader and centered sums. All predictions agreed
within 1e-9. This is a code check on the same recordings.

The data condition on an annotated return and a retained history.
Role numbers are local. Cross-talk, echoes, unresolved sources,
shared changes in repertoire and the need for a previous series of
the same count limit interpretation. Weak incremental forecasting
does not rule out interaction. Testing specificity needs independent
source tracks and verified arrivals, ideally where the two prior
contours make distinct forecasts.
