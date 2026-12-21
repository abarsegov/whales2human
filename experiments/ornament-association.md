# Which voice changes after an extra click?

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory
reanalysis of S01. [#1034](https://github.com/DenisSergeevitch/whales2human/pull/1034)
finds 93 changes after 150 ornament labels versus 79.88 expected at
matched position and current pair status. **The excess is concentrated
on rows carrying the original role.** Sometimes that role starts a new
pair and a different role joins. The apparent joining excess shrinks
or disappears under changes in which previous coda gets credit. A
past-only extra-click rule yielded 11 such joins against 10.74 expected.

## Earlier contributions

- [#115 by @vdor](https://github.com/DenisSergeevitch/whales2human/pull/115)
  used the authors' labels and notebook, reproduced the counts,
  challenged the position explanation and reported 48 of 78 changes
  first marked on the original role. The primary analysis there
  excludes changes defined just by the block ending and uses other
  strata. [Renat's review](https://github.com/DenisSergeevitch/whales2human/pull/115#pullrequestreview-6430994032)
  counted new two-role pairs including the index role, either order.
- [#116](https://github.com/DenisSergeevitch/whales2human/pull/116)
  highlighted greedy pairing of the same role. [#392](https://github.com/DenisSergeevitch/whales2human/pull/392)
  by @9yocat-rgb supplies the raw first-change and timing checks and
  a different extra-click forecast. [#134](https://github.com/DenisSergeevitch/whales2human/pull/134)
  investigates the last click on other dates.
- We use @sergey-nechaev's #1034 endpoint and position × index-flag
  strata throughout unless a change is specified. Its mirror in time
  and its two-role restriction are separate questions from who appears
  first among the changed flags.

## 1. Where the excess appears

[Plan 49a229a6](ornament-residual-plan.md) · [Code](ornament_residual.py).
Starting with each eligible index coda, find the first opposite flag
in the next four rows, excluding the block-final row as in the published
loop. An index at block end counts separately. The flag is one if
the row belongs to a greedy pair less than two seconds apart. Roles
are local labels. All timings use the recorder clock.

Within each stratum with n indices, k ornament labels and h changes
of a given kind, count kh/n expected. Adding over kinds recovers the
total exactly. A residual is observed minus expected, in counts.

| First changed row | Ornament / 150 | Control / 2,985 | Expected | Residual |
|---|---:|---:|---:|---:|
| Index at block end | 15 | 184 | 15.00 | 0 |
| Same role | 48 | 599 | 30.16 | +17.84 |
| Other role by last click | 2 | 49 | 1.89 | +.11 |
| Other role after last click | 28 | 692 | 32.82 | **−4.82** |
| Any | 93 | 1,524 | 79.88 | +13.12 |

For a different role after the last click the stratified odds ratio
is .802 and the exact two-sided reference tail is .3480. For any
change these are 1.577 and .01668. The reference convolves fixed-margin
hypergeometric distributions within strata. It assumes exchangeable
labels and independent strata. Repeated and overlapping windows make
it unsuitable for inferring independent biological responses.

The after-click residual was −1.68 on seven development dates and
−2.77 on six later dates. Every single-date omission was negative
(−6.15 to −1.90). One deployment per date gave −3.45. Adding date
to the strata gave −4.74. Requiring 250 ms gave −5.42. Requiring
different roles in greedy pairs gave −6.05. Restoring all controls
gave −5.45, excluding controls only on the preceding four labels gave
−5.01. All components are printed by the scorer.

There were 61/150 labels without a same-role start with one fewer
click in the preceding ten seconds. Their contribution to the total
residual was +6.86 versus +6.26 for the other labels. Both contributions
to the later different-role component were negative (−1.93 and −2.89).

Timing uses start plus reported duration. At CSV lines 1369→1370 and
1915→1916 the other start preceded the last click by about 776 and
67 ms. Summed inter-click intervals change the sign on one control,
3514→3515 (+.801 to −6.149 s), moving the residual to −4.79. One
same-label control spans REC identifiers, lines 1511→1515. Neither
redefinition rescues the later different-role reading. Lines count
the header as 1.

## 2. Who joins a new pair?

[Follow-up 2afe957b](ornament-witness-plan.md) · [Independent recount](ornament_witness.py).
A newly paired flag on the original role can still involve another
role joining. A change to solo can depend on the absence of a nearby
start. This partition separates those cases.

| Transition or first new pair | Ornament | Control | Expected | Residual |
|---|---:|---:|---:|---:|
| Block end | 15 | 184 | 15.00 | 0 |
| Solo, original role | 23 | 357 | 16.59 | +6.41 |
| Solo, other role | 21 | 477 | 20.96 | +.04 |
| Original role opens, other joins | 20 | 220 | 12.25 | **+7.75** |
| Other opens, original joins | 5 | 213 | 11.13 | **−6.13** |
| Two different roles excluding original | 4 | 51 | 2.62 | +1.38 |
| Both carry the same label | 5 | 22 | 1.32 | +3.68 |

The two orderings give Renat's 25 vs 433, together only +1.62 above
the #1034 expectation. All 20 and 220 original-first cases meet the
same-REC rule with both starts after the index end and the other
start at least .25 s later. The original-first excess survives the
planned checks, including every date deletion. Only two of those
20 come from the six later dates. Requiring ≥.25 s between the two
new starts gives 14 vs 9.02 expected. Rebuilding flags from different
labels only gives 20 vs 12.64 expected without that extra spacing rule.

## 3. How often did the original role offer a chance to join?

[Follow-up 2da5cb57](ornament-joins-plan.md) · [Code](ornament_joins.py).
At each of the four positions before the final index, count an
opportunity when the same role starts again in the same REC after
its index coda ends and every flag from the index through the row
immediately before this new start is solo. Do not require a particular
flag at the new start. A success requires the very next start to
complete the specified different-role pair. Checking consecutive
gaps gives the same opportunities. Every original hit is recovered.

There were 20 joins in 86 uses after ornaments against 220 in 1,713
control uses. Within each original stratum and ordinal offset, assign
the pooled join rate to the number of exposed opportunities. This
gives **12.214 expected**, very close to 12.247 using the original
indices. The opportunity mix contributes −.033 and remaining differences
in rates +7.786. With date added, the residual falls to +2.619.
The six later dates supply 2/14 vs 39/373, residual +.364.

## 4. Does counting a single opening once change the answer?

[Follow-up 3d79dbfd](ornament-weight-plan.md) · [Code](ornament_weight.py).
The same opening can be a chance to join after up to four different
indices. On the published roster none of the 866 distinct openings
are shared between label groups. All repeated outcomes agree. Only
two of 84 ornament-associated openings were counted twice, while
183 non-joining control openings were each counted four times.
Repeated comparison rows have substantial influence.

| Weight and selection | Ornament | Control | Expected | Residual |
|---|---:|---:|---:|---:|
| Every eligible use | 20/86 | 220/1,713 | 12.21 | +7.79 |
| Unit mass per opening, divided over uses | 20/84 | 147/782 | 15.13 | +4.87 |
| Closest eligible published index | 20/84 | 147/782 | 19.91 | **+.09** |
| Closest before control selection, then filter | 14/45 | 143/760 | 10.12 | +3.88 |
| Closest before control selection, keep all | 14/45 | 176/904 | 10.18 | +3.82 |

The middle two rows have identical raw counts. Their assignments
to position and ordinal offset differ. Using the original rates
on the nearest published roster gives +8.01. Re-estimating stratum
rates changes this by −7.91. For example, at offset two the control
rate moves from 57/465 to 23/50. Two exposed openings have no matched
control and 23 more have only one to four controls in their stratum.

Choosing the closest index before considering labels exposes 52
openings linked to both types of index in the larger set. All 14
remaining labeled hits were on the early dates (14/39, then 0/6).
Of 45 such labels, 18 agree with one more click than the last earlier
same-role coda within ten seconds ending by index start. 34 agree
with one more than the subsequent opening within ten seconds. Both
can hold. The latter comparison uses future information.

On all 949 distinct openings, replacing the authors' label with the
earlier-only comparison gives **11/47 vs 179/902**, 10.74 expected,
residual +.26. Adding date gives −.97. Omission of a single date
ranges from −2.18 to +2.55. Only 736 openings have a qualifying
prior comparison. Missing prior comparisons count as no detected
extra click in this diagnostic. The forward-looking rule gives 13
vs 8.61 expected. This comparison cannot establish how the published
labels were made.

The unique-opening stress test failed. Keep the published association
separate from a forecast about a particular second whale. Selection
can use later labels, the greedy flag can reach forward, and the
window boundaries themselves are retrospective. To test a response,
define a single opportunity per entry before seeing outcomes, label
the extra click without later calls and use independent caller evidence
and continuous recording. No new date or claim about meaning here.

## Replay and credit

Python 3.12, standard library, assertions enabled. P1034 contains
[ornament_change.py at 32781583](https://github.com/sergey-nechaev/whales2human/blob/3278158341013241e652319260f440e3261092ff/experiments/ornament_change.py).
S01 holds the original [sperm-whale-dialogues.csv and ornaments.p](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data)
from [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and the Dominica Sperm Whale Project. Credit those teams
for collection, labeling and the published comparison. Source terms
apply. No input tables or labels redistributed. Both readers require
the pinned hashes and use allowlisted opcode parsing only.

```
python -I experiments/ornament_residual.py P1034 S01/sperm-whale-dialogues.csv S01/ornaments.p
python -I experiments/ornament_witness.py S01
python -I experiments/ornament_joins.py S01
python -I experiments/ornament_weight.py S01
```

The first script checks each retained observation against #1034.
The second reads the inputs independently and verifies the earlier
aggregate counts. The third verifies all 3,135 index decisions against
the second. The last verifies both previous weighting results.
