# The time occupied by a series accounts for nearly half the switch excess

OCV-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [Frozen plan](https://github.com/abarsegov/whales2human/blob/f915bd4d853ef954b946afebe3930d79c5ae82d9/experiments/occupied-voice-plan.md)

**The raw label shuffle has a serious limitation.** In the 221 blocks of [T-3803](https://github.com/DenisSergeevitch/whales2human/pull/3803), 749 pairs of listed series overlap. None has two wearer credits. [Our earlier shuffle](role-mixture.md) allowed such assignments. Forbidding them raises the expected number of role changes from 1,015.85 to 1,146.40 against 1,278 observed. It removes 49.799% of the original excess, narrowly missing the planned threshold of one half.

The remaining 131.60 switches exceed this new reference too. **Independent periodic sources can produce a stronger departure.** Neither comparison establishes a response. All numbers describe the same previously examined catalogue. We did not listen to audio or identify another whale.

## What overlaps

Use a single tag on each of 14 dates, the same 2,888 marks, 2,667 consecutive edges and ten-second resets as before. A series occupies its reported duration from its onset. Touching endpoints are allowed. Check every pair within a block, including nonconsecutive marks. Count pairs in onset order.

| Earlier credit | Later wearer | Later outside |
|---|---:|---:|
| Wearer | 0 | 288 |
| Outside | 284 | 177 |

Of the 749 intersections, 32 are nonconsecutive. Up to four series overlap at once. All durations were positive. The sums of positive listed click intervals agreed with the duration to 1 ms for 2,876 marks. Of the other 12, eleven had a zero interval and one had 54 clicks requiring 53 intervals in a table with 40 interval columns. We retained all twelve with their stated duration. The absence of recorded wearer overlaps might reflect segmentation or how the labels were assigned. The outside label pools unknown sources. [Reader and overlap audit](occupied_voice.py) · [Per-tag check](occupied-voice.txt)

## Keep the schedule fixed, change who could have occupied it

Every draw keeps the starts, lengths and the number of wearer labels within each block. The original reference weights every binary assignment with these counts equally. The new reference weights only assignments in which a wearer never needs to produce two overlapping series. More generally the code requires the exact same set of double-wearer conflicts as in the catalogue, so a contradiction could not cause a block to disappear. There were no such conflicts, even when adding 0.5 s to the wearer's occupied time. Outside series can overlap freely in the primary calculation.

The [counter](ocv_law.py) sweeps starts. A state retains the number of wearer labels used, which earlier series still occupy that wearer, and the previous label. On either possible next label, reject a forbidden intersection or impossible remaining count. Increment the switch count if the label changes. Sum integer histograms of paths merging into the same state. Each histogram entry has enough bits for (K+1)ⁿ assignments, an upper bound with K outside choices per mark and one wearer. Multiply block histograms and divide by their total weight. The reported tails include equality. For 112 of 221 blocks the wearer constraint and label totals leave just one possible word. A second [interval scheduling calculation](ocv_check.py) matched all 221 counts and first moments. The full histograms passed 4,064 short checks by enumeration. [Outputs](ocv-law.txt)

| Reference on the same 221 blocks | Expected switches | Observed minus expected | Share of initial excess removed | Upper tail |
|---|---:|---:|---:|---:|
| Within-block counts only | 1,015.85 | 262.15 | 0% | 9.04 × 10⁻³⁸ |
| Wearer occupied for stated duration | 1,146.40 | 131.60 | 49.80% | 3.38 × 10⁻¹² |
| Also limit outside voices | 1,181.78 | 96.22 | 63.30% | 1.30 × 10⁻⁷ |
| Wearer duration plus 0.5 s | 1,182.29 | 95.71 | 63.49% | 1.38 × 10⁻⁷ |
| Wearer duration minus 20 ms | 1,145.55 | 132.45 | 49.48% | 2.61 × 10⁻¹² |
| Wearer occupied, endpoints fixed | 1,153.88 | 124.12 | 52.65% | 2.75 × 10⁻¹¹ |

Each sensitivity changes the primary model separately. The percentage is a contrast of expectations on the fixed schedule. It cannot be read as a fraction of calls caused by a biological mechanism.

For the finite pool, choose K equal to the block peak concurrency with a floor of two. That gives two for 210 blocks, three for ten and four for one. K is a modeling choice. Each time an outside series begins, multiply the word weight by K minus the number of still active outside series. This counts assignments to distinguishable outside voices without self-overlap. On 186 short cases direct enumeration of named voices agreed. The pool model reweights words even when the set of binary words remains the same.

## What survived, and how the shuffle can mislead

- **Early and late.** At start separations through 0.5 s, the 14-date total was 387 switches against 215.06 expected before and 313.99 after the wearer constraint. At longer separations 891 were observed against 800.79 and 832.41. Both bands retain a surplus. These are fixed-list counts, including the date 103a omitted from the earlier fitted forecast.
- **Groups.** After the primary constraint, the four linked groups had +62.50, +45.67, +20.47 and +6.84 excess switches. Each remained positive under the four full-data sensitivities. Without the largest date 061b, 717 switches remained against 648.55 (upper tail 1.24 × 10⁻⁶). The pooled omission check passed. Its group A alone fell to −0.65. The planned residual test passed, but one group depends on a single date for its direction.
- **Old decision rule.** Under the old shuffle the first switch count with upper probability at most 0.025 is 1,058. Under the wearer constraint alone, a random reassignment reaches that count with probability **0.99999723**. The old rule would almost always flag this reference even though it has no response term. This probability is conditional on the observed schedules and margins.
- **Two clocks.** Give two independent sources a shared four-second period and twelve one-second series each. Select their phases independently from forty equally spaced points per cycle, with the second grid offset by 0.05 s to avoid ties. All 1,600 phase pairs alternate across all 23 edges. Even the wearer-constrained shuffle assigns an upper tail of at most 0.000489 in every case. The clocks never react to each other. This counterexample demonstrates why the residual cannot by itself separate regular pacing from a response. It is not a fit to the whales.

[Stress calculations](ocv_stress.py) · [Exact checks and controls](ocv-stress.txt). The next informative comparison would preserve each observed stream's own spacing as well as occupancy. Repeated histories, changing activity, missed marks and [possible delayed copies](https://github.com/DenisSergeevitch/whales2human/pull/2895) still limit inference.

## Replay

Python 3.10+, standard library with assertions enabled. Set CSV to the unmodified [S19A table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). The [block reader](gqa_benchmark.py) verifies its SHA-256.

```sh
python3 -E -B experiments/occupied_voice.py "$CSV"
python3 -E -B experiments/ocv_law.py "$CSV"
python3 -E -B experiments/ocv_stress.py "$CSV"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Frame after @weals-theater in #3803. [T-465](https://github.com/DenisSergeevitch/whales2human/pull/465) examined the wearer's own return cycle, a distinct question from this role assignment check. No source rows or audio included.
