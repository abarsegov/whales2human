# Were regular codas available while the wearer was still level?

**None of the 136 regular companion codas assigned to steep descent in #539 had a documented level wearer at click five.** At the decision tick 131 met the steep-descent rule, three met neither the steep-descent nor level rule and two lacked eligible history. Just 31 of these 136 codas had a fifth click before the wearer call they were paired with. For 30 of the 31, the wearer was already in steep descent by that decision.

[Plan](https://github.com/abarsegov/whales2human/blob/c897296df9184369e37e298a429bf8aec1813cf0/experiments/descent-opportunities-plan.md) after the [zero-event result](companion-descent.md). This is a post hoc coverage and timing check, using the same annotated roles and time basis as [#539](https://github.com/DenisSergeevitch/whales2human/pull/539). A fifth click before a particular wearer call does not imply a cue before the wearer began descending.

## Two different times in the original comparison

Recreate all 977 nearest-wearer associations, including tie handling. The original group comes from the wearer's state at its own call. The last four columns give its state at the first grid point at or after the companion's fifth click. Earlier means strictly before the assigned wearer onset. All associations were matched against the pinned original routine.

| Assigned group | Regular | n | Earlier onset | Earlier fifth | Level at decision | Steep down | Neither | Excluded |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Descent | Yes | 136 | 44 | 31 | 0 | 131 | 3 | 2 |
| Descent | No | 196 | 97 | 51 | 1 | 150 | 44 | 1 |
| Level | Yes | 70 | 41 | 38 | 53 | 0 | 17 | 0 |
| Level | No | 575 | 317 | 211 | 440 | 0 | 135 | 0 |

Across the four cells 499 onsets and 331 fifth clicks precede the paired wearer onset. Waiting to the next tenth of a second gives 325 earlier decisions. The wearer call is a retrospective reference. Its timing need not correspond to any identified animal hearing or answering the companion.

## Would keeping every call restore the forecast?

Drop the 30 s spacing requirement. Use every eligible companion annotation on these tags, including records with no nearby wearer call. At 804 fifth clicks with a level wearer and full coverage, no regular call preceded three consecutive steep readings in +7 through +30 seconds. Five other calls did. All five are on one date in a single group of possible warning times. The original thresholds of 20 positives, five of each kind and four informative dates are still missed.

| Level decisions | Complete | At least one steep reading | Three consecutive | Three through +60 s |
|---|---:|---:|---:|---:|
| Regular | 70 | 1 | 0 | 4 |
| Other | 734 | 7 | 5 | 10 |

The longer window and single-reading check are descriptive. Multiple clicks and codas can precede one movement. We did not fit a new model to those labels.

| Other state at decision | Regular | n | Sustained +7 to +30 s | Sustained through +60 s |
|---|---|---:|---:|---:|
| Steep down | Yes | 234 | 233 | 233 |
| Steep down | No | 192 | 180 | 183 |
| Neither | Yes | 61 | 3 | 5 |
| Neither | No | 681 | 32 | 47 |

Four other annotations lack eligible history. All retained calls have complete follow-up. Counts refer to annotated opportunities, with neither unique sources nor independent outcomes assured.

## Start from the pressure records

At each eligible 0.1 s tick ask if the wearer is level now and meets the sustained descent criterion later. There are **111,050** such ticks on 12 dates. Group successive qualifying ticks no more than 30 s apart on a tag. These form 822 groups. One contains a companion fifth-click decision and none contains a regular one. Just 14 groups on seven dates have a covered companion fifth click within 60 s of a qualifying tick, relaxing the level requirement for that proximity check. This measures the intersection of available annotations with movement opportunities. It is not a dive count, a measure of silence or a detection rate for continuous audio.

A forward scan and a reverse calculation from every three-reading run give the same eligible ticks. Separate local checks with sliding windows and a direct nearest-wearer lookup recovered the 111,050 ticks, all group counts, 499/331/325 earlier times and 131 and 30 already descending. An independent calculation of unthinned decisions gave the same 804 calls and five positives.

## Reproduce

Same [arguments, source versions, checksums and credits](companion-descent.md#replay). Use both scripts from this branch.

```sh
python3 -I experiments/descent_opportunities.py "$P" "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
```

The all rows give state, regularity indicator, total, covered, single and sustained counts, 60 s covered and sustained. H8clock gives original group, regularity, timing rule, n, level, steep descent, neither and excluded. Opportunity columns are ticks, groups, groups hit by any call, groups hit by a regular call, groups with a nearby call, then date support in the same order.
