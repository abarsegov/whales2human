# At most 28 of the 143 comparisons can use separate outcome starts

SX · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Frozen design](https://github.com/abarsegov/whales2human/blob/55dc54ace0599ba462a01ca5cf671a4d3aa28245/experiments/six-starts-plan.md) · [Counts, bounds and checks](six-starts.txt).

In [dKosarevsky's #3664](https://github.com/DenisSergeevitch/whales2human/pull/3664) a return by one local role sets a direction, slower or faster. Each other role needs three later coda starts to tell whether its next two intervals change in that direction. A hit means both match. The author noted that successive comparisons can reuse one start. How much support remains if every outcome start can be used only once?

**On 2 March 2015, ten comparisons of each sign can coexist if only the six future starts must be distinct. If the nine starts setting up each comparison also count, even that day falls short.** No second date has the required support. This is a limit on the available comparisons. It does not recover the failed pace prediction.

## Reproduction and overlap

I recovered all 143 complete cases, both signs and all named before/after comparison rows from the [pinned analysis](https://github.com/dKosarevsky/whales2human/tree/5b9ec6cc84a5513b79972fa0d32a7d43cc4e1580/experiments/pace-directions). The slow count was 20 of 73 against 21.1368 expected under the parent's within-excerpt, within-role rotations. The fast count was 17 of 70 against 16.8059. An additional 77 slow and 69 fast cues met the history rules but lacked usable follow-up. Of 858 outcome positions, only **246 distinct CSV starts** occur. One start serves 13 comparisons. All 37 hits occur on 2 March.

| Events that must be distinct | Date | Complete cases | Largest selection | Most support available for the scarcer sign | Hits in any largest selection |
| --- | --- | ---: | ---: | ---: | ---: |
| Six later starts | 2 March | 124 | 23 | 11 | 2–11 |
| Six later starts | 19 March | 12 | 3 | 1 | 0 |
| Six later starts | 26 March | 7 | 2 | 0 | 0 |
| Six later starts | All | 143 | 28 | 14 | 2–11 |
| All 15 starts | 2 March | 124 | 14 | 7 | 2–10 |
| All 15 starts | 19 March | 12 | 2 | 1 | 0 |
| All 15 starts | 26 March | 7 | 1 | 0 | 0 |
| All 15 starts | All | 143 | 17 | 8 | 2–10 |

The fifth column maximizes the smaller of the two sign counts over selections of **any** size. The last column concerns only largest selections. There are 513,990,400 largest selections under the six-start rule. Even if an analyst discards all misses first, at most 14 of the 37 hits can coexist under this rule, or 11 under the stricter one. These are optimization bounds. Choosing the highest hit count and comparing it against an unselected null would introduce bias.

## Select before observing follow-up

At the first eligible cue in each excerpt, reserve the entire next 30 seconds. Resume strictly after the reservation, even if either role failed to supply three usable starts. In the second check reserve 60 seconds so the histories cannot reuse the preceding outcomes. Both use the same 30-second outcome definition.

| Reservation | Eligible slow / fast taken | Scorable slow / fast | Hits slow / fast | Scorable on 2 March |
| --- | ---: | ---: | ---: | ---: |
| 30 s | 14 / 12 | 8 / 5 | 2 / 1 | 6 / 4 |
| 60 s | 9 / 10 | 5 / 4 | 2 / 1 | 4 / 3 |

This chronological choice avoids optimizing against the outcomes. It still relies on retrospective labels. Incomplete annotation cannot establish silence. Separate starts can come from the same animals, encounter or common activity. No estimate of independent sample size, caller identity, hearing or causal influence follows.

## Exact checks and replay

The main solver visits cues in excerpt and time order. It tracks selected rows that can still appear in a later comparison. Given the same live rows and slow count, fewer fast cases cannot improve either optimum. On tied paths it preserves multiplicity and extrema of hit counts. A separate conflict graph solver splits connected components and enumerates nondominated count pairs. A further include/exclude recurrence checks the number of largest selections and all reported extrema among them. They share the parsed rows. The graph solver also passes 250 small artificial comparisons against exhaustive enumeration.

Use [S01](../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, Project CETI and the Dominica Sperm Whale Project. Collection and original annotation by Gero and the DSWP team. [Paper](https://doi.org/10.1038/s41467-024-47221-8) · [Source revision](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e). Keep the dialogues CSV outside the checkout. No separate CSV license identified, no raw records redistributed. Of 462 dialogue links in the [duplicate map](../tools/coda-pairs.md), none has both ends retained. As in the parent, use one view for each of seven previously studied dates. Treat distinct starts as CSV rows. Unmapped duplicate detections remain possible.

From this branch's root, Python 3.10.10, standard library only, assertions enabled.

```sh
python -I -B experiments/six_starts_check.py
python -I -B experiments/six_starts.py /path/to/sperm-whale-dialogues.csv tools/coda-pairs.csv
```

The reader checks SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` and the map digest after normalizing CRLF. For a separate parent check, sort all stdout lines beginning with `case ` from the pinned run.py lexically, join with LF and no terminal newline and hash the ASCII bytes. The result must be `b27e483bcb9fecd88d29bf5918348b30420249f274c8f0ab7954bce770b75232`. Compare our output with [six-starts.txt](six-starts.txt). The printed codes 061b, 078a and 085a refer to 2, 19 and 26 March respectively.
