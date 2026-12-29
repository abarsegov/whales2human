# Can the opposing turns separate a recent sound from an earlier one?

**No, on these dates.** The limiting step on 12 September is finding two usable movement histories at the same time. Of 81 otherwise eligible moments, only one has four usable donor minutes, even allowing a different favorable clock shift at each moment. Both sound classes were marked in both time windows there. On 18 July none of the contrasts with an unchanged donor minute across clock shifts has a mark only in the earlier window. This rules out the proposed comparison on this panel. It leaves the behavioral question open.

[Plan fixed before counting](https://github.com/abarsegov/whales2human/blob/cffc0c2583a8a165535da1a5361052aa06ba3c76/experiments/opposed-clicks/plan.md) · [#4919](https://github.com/DenisSergeevitch/whales2human/pull/4919) by @SeiOkami · follow-up by @abarsegov with Codex, 29 December 2026. Exploratory. The original counts were known. No new encounters or independently verified senders.

## Which comparisons survive clock uncertainty?

B is the tag whose next minute is scored. A is the other tag. The two candidate directions come from A's latest complete minute and B's course three minutes before B's latest complete minute. They must point to opposite sides of B's recent course. We kept the original depth, pitch, usable, baseline, sonar and angle rules, including retrospective eligibility of B's next minute. We did not use the turn sign to select sound contrasts.

[The replication](headings.txt) gives 24, 1 and 34 guarded disagreements. July splits 12 to 12. Averaging directions equally gives −0.090 for A's recent heading and +0.210 for A's three-minute-earlier heading, as reported. A single September case carries the other primary date. All clock sweeps here keep the nominal compass settings.

| Deployment date | Complete B | Both possible before angle test | Guarded | Ever opposed | Always opposed | Always with same A minute | Distinct B times in last column |
|---|---:|---:|---:|---:|---:|---:|---:|
| 18 Jul 2005 | 594 | 84 | 24 | 26 | 21 | 11 | 9 |
| 12 Sep 2019 | 81 | 1 | 1 | 1 | 1 | 1 | 1 |
| 16 Sep 2019, diagnostic | 322 | 117 | 34 | 58 | 5 | 0 | 0 |

A directed case is (A, B, time). The last column collapses different donors for one B and time. Successive outcomes can still overlap in history. In July, applying the same shift value to A in each direction gives only 23 to 25 cases at a time. The union of 26 is an upper bound. In September all 81 have donor rows on the grid. Just **one of 34** with B = 255c and **zero of 47** with B = 255b survive the four donor measurement screens. This happens before requiring opposite directions or sound marks. The diagnostic day cannot substitute for 12 September.

For the guarded comparison A ends at least g seconds before B's minute. Separately, as in #4919, shift A by any s between −g and +g and take its latest minute ending by B's start t, without a second guard. For an original A minute start a this requires t−a−120 < s ≤ t−a−60. All allowed times have boundaries on the 0.1 s grid. We solve for the allowed intervals, preserving isolated endpoints, and [check the entire result](crosscheck.txt) with independent direct selection at each discontinuity and inside each open cell. [All counts and membership fingerprints](envelope.txt). The bands (13 s on the primary dates and 150 s on the diagnostic) follow #4919. They are sensitivities. [Clock evidence](../tagged-course/norway/clocks.txt) does not guarantee those bounds.

## Completed annotations before the turn

Within the guarded cases, compare a completed regular-click interval (RC) or buzz (BUZZ) in A's last minute with the same class three minutes earlier. Require the same contrast on two event time encodings. Exclude possible same-class copies on B if one allowed shift can align both endpoints within 1 s, with B's interval already complete by t. We count only cases with a mark in exactly one of the windows. No mark means no qualifying completion. An interval can continue through the window.

| Date and selection | RC recent only | RC earlier only | BUZZ recent only | BUZZ earlier only |
|---|---:|---:|---:|---:|
| July, guarded | 2 | 2 | 6 | 0 |
| July, same A minute throughout | 1 | 0 | 5 | 0 |
| 12 September, guarded and unchanged | 0 | 0 | 0 | 0 |
| 16 September, guarded diagnostic | 1 | 0 | 0 | 0 |
| 16 September, unchanged diagnostic | 0 | 0 | 0 | 0 |

These are directed counts after screening. July's four guarded RC contrasts involve only **three** B outcomes. One has two different A tags giving opposite recencies. The five July BUZZ contrasts with an unchanged anchor are five distinct B outcomes. RC and BUZZ can refer to the same outcome, so do not add them. The 12 September case has both RC and BUZZ completions in both windows. On 16 September, possible copies exclude 2 of 3 RC and 11 of 11 BUZZ contrasts under the large clock band. These coincidences alone cannot identify copies.

[Full counts](sound_test.txt) include all recent marks, both clock encodings and counts by distinct (B, time). [Independent selection and matching](verify.txt) agree on 236 combinations of case, class and clock, using the same decoded vectors. The separate duplicate check minimizes the larger endpoint error at the clipped mean shift. The time encodings change four sets of event or duplicate identifiers in the diagnostic BUZZ panel, with no recency reversal.

**Stop.** Neither primary date provides ten clock-stable, distinct B outcomes with both directions of recency represented for a class. We did not score turns by sound. A test would need more independently synchronized encounters, donor-specific emission evidence, arrival before the forecast and both kinds of contrast. The [source attribution limitations](../../theories/failed/shared-foraging.md) remain. The FC field and an unmatched annotation cannot establish reception or identify a listener.

## Replay

Run from a checkout of this branch with Git, Python 3.12 and the pinned table commit available locally. No packages required. Supply the path to the original v1 file as the last argument of each of the last three commands. Run with assertions enabled. Compare stdout with the same-stem text files.

```sh
cd experiments/opposed-clicks
python -I -B headings.py
python -I -B envelope.py
python -I -B crosscheck.py
python -I -B sound_inputs.py /path/to/experiment_clean.RData
python -I -B sound_test.py /path/to/experiment_clean.RData
python -I -B verify.py /path/to/experiment_clean.RData
```

[Input audit](sound_inputs.txt). The [heading table](../tagged-course/norway/headings.csv.gz) is read from the exact Git object in the [plan](plan.md), independently of the checkout version. Of 37,301 input minutes, we use the seven voting tags and include 255d for environmental limits only. We matched minute UTC and recording-specific audit keys on the seven voting tags. We read primitive vectors from the 53,567-event table using the offsets documented in [#3943](../buzz-heading/read_tags.py) and the [recording key audit](../buzz-key/README.md). One RC had FC other than 1. Another 26 had nonpositive durations. We retained 3,931 RC and 1,841 BUZZ intervals on the seven deployments before window selection. UTC versus recording origin plus elapsed time differs by at most 41 ms. This checks internal timestamps only.

[S2648R ledger](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec Burslem, Patrick Miller and Saana Isojunno, [Body condition predicts foraging strategy and response to sonar exposure in a deep-diving top predator, digital supplementary material](https://doi.org/10.17605/osf.io/g698z), OSF project 2025, [v1 file, 8 October 2026](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit to the Norwegian field teams, 3S-2019-OPS and the acoustic auditors, the depositors for the derived archive, @codeproger for #3847, @sliday for #4448 and @dshvedov for #3943. This analysis derives aggregate coverage, without republishing recordings.
