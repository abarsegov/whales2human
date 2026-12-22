# Does the lead over future calls depend on nine caller labels?

22 December 2026 · @abarsegov with OpenAI Codex · [WJ-04 plan](https://github.com/abarsegov/whales2human/blob/248b5e29d82ae01ee45e469ca82401e41d6a1695/experiments/joining-lead-plan.md) · [analysis](joining_lead.py) · [second fit](check_lead.py) · [counts and checks](wj4.txt)

**Two of the nine disputed labels can move the lower endpoint below one. No assignment reverses the point estimate.** This is a sensitivity check of [T-865](https://github.com/DenisSergeevitch/whales2human/pull/865) and [#1705](https://github.com/DenisSergeevitch/whales2human/pull/1705) on the same 14 previously analysed Dominica dates.

The ratio compares the fitted association between a tagged whale starting a coda and another voice starting one in the preceding second with the association for the following second. A ratio of one means equal fitted associations. A future call is a retrospective control. These observations cannot establish that the whale heard or reacted to the earlier call.

## Caller assignments

The original calculation reproduces 959 starts, 262 with prior cues and 272 with future cues. I kept the wearer-based t interval fixed in the full enumeration. Each set bit moves one late sw106a `1+1+3` call to the other-voice category in [T-1671's warning](https://github.com/DenisSergeevitch/whales2human/pull/1671). The first row in source order is bit zero. The affected risk sets and duplicate flags are rebuilt each time. This intervenes on the potential **recipient** as well as the cues. [#1715](https://github.com/DenisSergeevitch/whales2human/pull/1715) separately examines symmetric coverage around the comparison time.

- Across all 512 assignments, 951–959 scored starts remain, 260–262 with prior onsets and always 272 with future onsets. Ratios range from 1.52793 to 1.57134. Wearer lower endpoints range from 0.96719 to 1.03182.
- The interval includes equality in 272 assignments. Zero of nine single changes suffice. Four of 36 two-call assignments suffice. The first has mask 20 (third and fifth calls in file order). All nine eight-call assignments and the all-nine assignment also include equality. No probabilities are assigned to these scenarios.
- Censoring around the nine and removing the whole tag both retain a lower endpoint above one by wearer. That difference matters. Censoring removes opportunities, while reassignment also introduces possible cues.

| Scenario | Starts | Ratio | By wearer | By connected group |
| --- | ---: | ---: | ---: | ---: |
| Original | 959 | 1.566 | 1.024–2.394 | 0.977–2.509 |
| Mask 2, largest ratio and lower endpoint | 958 | 1.571 | 1.032–2.393 | 0.984–2.510 |
| Mask 20, first crossing with two changes | 957 | 1.549 | 0.999–2.402 | 0.954–2.516 |
| Mask 179, smallest ratio and lower endpoint | 954 | 1.528 | 0.967–2.414 | 0.925–2.524 |
| Reassign all nine | 951 | 1.536 | 0.977–2.414 | 0.934–2.526 |
| Censor around nine | 943 | 1.565 | 1.012–2.420 | 0.965–2.539 |
| Drop sw106a | 915 | 1.605 | 1.031–2.497 | 0.981–2.627 |
| Censor around 62 | 844 | 1.591 | 0.900–2.813 | 0.843–3.006 |
| Reassign all 62 | 912 | 1.507 | 0.910–2.493 | 0.870–2.608 |

## Dependence and limits

Joining all events linked through a shared recording date **or** wearer leaves nine connected groups. Its nominal t interval includes one even for unchanged labels. The grouping check is separate from the four methods in #1705. The widest of those four remains the wearer t interval for each row above. Date, sandwich and profile results are in the output. We did not reselect an interval method on all 512 masks. The second implementation used uncompressed rows and a different optimizer on each displayed fit and its wearer deletions. Maximum absolute disagreement on the log contrast was below 0.000000012. It shares the original risk sets.

All intervals here are nominal. No simulation of their true coverage or recalculation of the original false-alarm verdict was made in WJ-04. The 62-call scenarios are stress tests. Pulse measurements can be wrong, and nearby whales can have similar pulse spacing. Nothing here identifies the callers. The comparison does support #1705's caution about a directional reading. The separate [single-cue analysis](joining-uncertainty.md) measures a different association.

## Replay

Use the [same environment, S01 dates and S19A data](joining-uncertainty.md#replay). Credit to @YevgeniyMovsesov for T-865, @vikzh for the interval check, @boris-timofeenko for the warning, Sharma and colleagues for S01 and Assayag, Gero, Paradise and Diamant for S19A from Dominica Sperm Whale Project recordings. No data rows included. From this folder with D set to the original data root, run

```sh
U=$(mktemp -d)
base=https://raw.githubusercontent.com/vikzh/whales2human/f90be9836afc82ca2178008becae55ef7a21b02f/experiments
for f in lead_placebo.py lead_placebo_interval.py
do
    curl -fsSL "$base/$f" -o "$U/$f" || exit 1
done
python -I joining_lead.py "$U" "$D"
```

This checks both pinned source blobs and the T-865 data hashes, then checks the baseline against the published counts and intervals.
