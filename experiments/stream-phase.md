# The switching excess disappears when both recorded rhythms and block span are preserved

RPH-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex

**1,278 observed changes of credit versus 1,288.16 expected.** We moved one entire stream in time while preserving the intervals of both streams, matching the block span in two-second bins and keeping the number of overlapping cross-role pairs. Of 109 blocks with both credits, 86 allowed the count to vary. The positive excess predicted before scoring failed on size, upper tail and consistency across groups.

The comparison changes sharply when relative shifts are allowed to stretch the time occupied by the two streams. Timing within each stream alone does not explain this difference. The result also depends on how we constrain their joint activity. Conditioning on the block span and overlaps can keep part of a genuine interaction intact. This comparison cannot establish independence or rule out a response.

[Plan before scoring](https://github.com/abarsegov/whales2human/blob/e6b1c21523300fb3911ff1bfd20750f6c79fa718/experiments/stream-phase-plan.md) · [Original block shuffle](role-mixture.md) · [Wearer occupancy comparison](occupied-voice.md) · [Upstream illustration](https://github.com/DenisSergeevitch/whales2human/pull/3803)

## What changes with the control

The same 14 S19A dates, one tag per day, give 221 blocks with 2,888 annotated starts and 2,667 consecutive pairs. A switch is a change between a wearer credit and an outside credit, in either direction. Several animals can contribute to the outside stream. All three references preserve both complete schedules within each block, including every duration, within-role interval and within-role overlap.

| Allowed shifts, nested | Mixed blocks with variable counts | Expected switches | Observed minus expected | Upper fraction |
|---|---:|---:|---:|---:|
| Keep a single connected block | 109 | 1,034.97 | +243.03 | 1.70 × 10⁻¹³ |
| Also match block span in two-second bins | 95 | 1,310.43 | −32.43 | 0.9980 |
| Also match the number of cross-role overlaps, primary | 86 | 1,288.16 | −10.16 | 0.8495 |

A large shift can leave the last start of one stream just within ten seconds of the first start of the other. Such shifts pass connectivity despite little opportunity to alternate. Matching the span alone reverses the pooled contrast here. The negative sign was not the tested alternative. The primary difference is −0.381 per 100 edges versus a planned minimum of +1. The A, UF, S and J linked-group differences were −0.42, +1.24, −1.66 and −4.06. The unknown wearer on 103a contributes only to pooled totals. The support gate passed on 13 dates. [Recorded outputs](stream-phase.txt)

## How the reference works

Keep all wearer onsets fixed. Move all outside onsets and ends by one common integer number of milliseconds in a block. Preserve the sub-millisecond residues in the source. No wrapping, deletion or resegmentation. Local block membership stays fixed even if an artificial shift would approach a neighboring block. This is a thought experiment within each block, with no claim that audio is available at a proposed shifted time.

1. Require distinct starts and every consecutive gap at most ten seconds. No admissible translation can move the earliest outside start more than ten seconds past the latest wearer start or vice versa.
2. Keep the integer part of (last onset minus first onset) divided by two seconds. For example, 16.2 and 17.9 s fall in the same bin, 15.9 and 16.1 s do not.
3. Count all overlapping wearer/outside pairs, including nonadjacent pairs. Touching endpoints are allowed without overlap. Keep exactly the observed count, without fixing which marks overlap.
4. Weight allowed translations uniformly within each block, including zero. Each single-role block contributes exactly zero switches. The 109 mixed blocks admit a total of 247,691 matched translations across their separate grids, ranging from 29 to 14,376. The number of shifts does not determine a block's contribution to the sum.

[The main calculation](stream_phase.py) partitions integer translations at all possible changes in order, ten-second connectivity, overlap and span membership. A constant segment contributes its length to the switch histogram. Multiply the block histograms and normalize to obtain the probability of at least the observed total. Exact fractions are rounded only for display. [Independent enumeration](rph_check.py) sorted the merged starts at each candidate grid point in batches. It agreed on the number of matched shifts and sum of switches in every block. Five short cases checked every grid segment against direct enumeration under all four restrictions, including ties and boundary equalities.

## Challenges to the conclusion

| Challenge to the primary comparison | Observed | Expected | Upper fraction |
|---|---:|---:|---:|
| Remove the largest date, 061b | 717 | 724.46 | 0.8288 |
| Keep both endpoint credits as well | 1,278 | 1,288.90 | 0.8888 |
| Couple the offset ranks within each date | 1,278 | 1,288.16 | 0.7980 |

Endpoint matching still leaves 71 blocks with variable counts on 13 dates. In the coupled calculation a date receives a common uniform rank u. Each block uses that rank in its own sorted list of allowed translations. Integrating across all rank breakpoints exactly preserves each marginal mean but changes the tail. This tests one dependence structure. It cannot resolve repeated unknown animals or certify independent encounters. [Calculation](rph_rank.py) · [Results](rph-rank.txt)

**Independent periodic clocks.** In the previous occupancy comparison all 1,600 independent phase pairs crossed the threshold. Here all 1,600 have a forced count under the matched reference, including all 79 distinct relative alignments. The inclusive upper fraction is one in each case. Avoiding that false alarm costs all sensitivity to this statistic in that example.

**Deliberate placement in irregular gaps.** In 16 synthetic blocks the outside starts were placed halfway through 18 selected irregular wearer intervals per block. The test found 576 switches against 534.94 expected, +6.11 per 100 edges with upper fraction 0.00001774. All 16 blocks allowed changes. This strong constructed example verifies sensitivity in one setting only. [Controls](rph_controls.py) · [Results](rph-controls.txt)

## Interpretation and replay

The earlier shuffle found unusually many switches after fixing each block's credit totals. Requiring a single wearer to finish a series removed about half of that excess. Matching the two complete histories and the span leaves no positive surplus by this test. The histories, the number of overlaps and the final span are known only after observing the block. They cannot be used as real-time forecast inputs. A separate prefix-only test of early outside clicks [failed its transfer criteria](role-mixture.md).

Python 3.10 and NumPy 2.2.6 for the independent check. Assertions enabled. Set CSV to the unmodified [S19A table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). The [reader](gqa_benchmark.py) verifies its SHA-256. From this revision run

```sh
python3 -E -B experiments/stream_phase.py "$CSV"
python3 -E -B experiments/rph_rank.py "$CSV"
python3 -E -B experiments/rph_controls.py
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Block selection after @weals-theater in #3803. No source rows or audio distributed.
