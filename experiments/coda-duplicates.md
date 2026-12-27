# Sixteen paired coda annotations, no listed pulses to identify the caller

CD241 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · One previously studied 3S encounter on 29–30 August 2019. [Register entry](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8077534054) by @sergey-nechaev. A and B below name the two **instruments**, sw19_241a and sw19_241b.

**Keep these 16 windows linked across lists and the producer unresolved.** We reproduced the close starts, found a unique maximum one-to-one assignment, and found agreement in the lengths of the annotations. But the separate S429C list of individual click times is empty in every one of these paired windows. The available times cannot show whether both tags recorded one source, several simultaneous sources, or a reply.

## What the two clocks say

[First plan](https://github.com/abarsegov/whales2human/blob/050b3af5e76bfd60388c8797db0ab4239ffa0de4/experiments/coda-duplicates-plan.md) · [Results](coda-duplicates.txt) · [Assignment plan](https://github.com/abarsegov/whales2human/blob/51af18638818841741128d7dc193d485b0fdcaf6/experiments/coda-assignment-plan.md) · [Assignment results](coda-assignment.txt)

S2648R has 37 CODA starts on A and 17 on B. **Sixteen of B's 17** have an A start within 1.5 s. Fourteen have exactly one candidate each way. Repeating the check on tag seconds with 4,230 s added to B gives the same 14. The two clocks are columns in the same table.

Across both criteria there are 17 possible links. Assigning as many links as possible with no annotation used twice gives **one solution with 16 pairs**. A second enumeration takes every combination of A choices for the 16 B starts with candidates, then discards repeated A indices. It gives the same solution. This is uniqueness under a maximum pairing rule. We do not know whether nature paired every possible start.

| Comparison | Pairs | Median absolute duration difference | Rank against cyclic shifts, including observed |
|---|---:|---:|---:|
| Mutual unique starts | 14 | 0.140 s | 1 of 14 |
| Maximum one-to-one assignment | 16 | 0.105 s | 1 of 16 |
| Plain notes on both sides, exploratory | 11 | 0.070 s | 1 of 11 |

For each comparison the pair order is chronological. Rotate the B durations by every nonzero number of places. In the first row the alternatives gave 0.205–0.555 s, and omitting any one pair kept the observed pairing first. All 14 corresponding ends also agreed within 1.5 s. In the last row the alternatives gave 0.150–0.320 s. These are descriptive ranks over dependent calls within one encounter. Durations and start times come from the same annotations. We did not try to reproduce or fit the common-delay subset of the register.

## What the individual clicks and notes can establish

On each tag's own clock we took unique S429C ticks between the annotated start and end, including the endpoints. On the 14 strict pairs, neither side had a single tick with 0, 0.10 or 0.50 s padding per edge. The full union of 16 A and 16 B candidate windows was also empty with 0.50 s padding. **Zero pairs were eligible for the four-click spacing test.** A comparison of zero hits to zero shifted hits has no evidential value. By contrast, 956 of 1,000 A and 833 of 849 B regular-click intervals at least four seconds long contained four or more ticks in the first four seconds. This checks general coverage, without assuming sensitivity to codas. The [regular-train comparison](click-imprint/intervals.md) and [#3758](https://github.com/DenisSergeevitch/whales2human/pull/3758) concern different marks on the same day.

[Post-inspection plan](https://github.com/abarsegov/whales2human/blob/52e6d9b4679b3c2929612176d40dd8f7b1b102bd/experiments/coda-notes-plan.md) · [Note check](coda-notes.txt)

The original codes all say coda. Neither of the numeric fields `number` and `many` has a positive value for these entries. The broad automated note screen in the assignment results missed a compact nf prefix attached to a coda word. Manual inspection found it, and the specific check above counted three mentions on A, none on B. **Two of the 16 pairs** contain such a reference, both in the 14 strict matches. The notes raise the possibility of an additional non-focal sound. They do not assign the annotated coda to a particular whale. Removing all notes with more than a single coda word was a diagnostic proposed after seeing the vocabulary. Even a plain note cannot guarantee an isolated source.

A decisive check would need the original paired sound or validated pulse times with independent source evidence, including any annotation layer for non-focal calls. No new contact is required to repeat these calculations.

## Replay

Use [Burslem, Miller and Isojunno S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals), [OSF version 1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and [Marques S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), clall.txt under Related Files in the [pinned supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). Credit the 3S field and annotation teams and the original tag investigators. Separate terms for clall.txt remain unclear. No source records or free-text notes are distributed here.

From this folder with Python 3.10+ and the standard library, assertions on

```sh
python -E -B coda_duplicates.py /path/to/experiment_clean.RData /path/to/clall.txt
python -E -B coda_assignment.py /path/to/experiment_clean.RData /path/to/clall.txt
python -E -B coda_notes.py /path/to/experiment_clean.RData
```

[Reader and scoring](coda_duplicates.py) · [Second reader and recount](coda_pair_check.py) · [Maximum matching](coda_assignment.py) · [Separate enumeration and notes](coda_notes.py). The original source files were verified by SHA-256. To avoid holding large duplicates, the runs and archive replays used a checksum-pinned table block and a checksum-pinned two-tag time extract from those inputs. The second reader independently reconstructs field offsets, the coda links and the interval comparison from that block. It shares the extracted tick lists. All three replays matched the saved outputs.
