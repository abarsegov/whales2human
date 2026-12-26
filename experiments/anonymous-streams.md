# A shared tempo alone fooled a code for two click streams

A compact program saved **731 bytes** on independent artificial pulse streams that sped up and slowed down together. It also saved 1,178 bytes when one actually set the other's next interval. It failed the specificity check. On the four previously studied dates in Dominica it made **every one of the eight target lists longer**.

[Plan and one candidate](https://github.com/abarsegov/whales2human/blob/2f03085528add240d312f97c3d2547cd5d37db4d/experiments/anonymous-streams-plan.md) · 26 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory method check after [the earlier coda pilot](dialogue-code.md). This time the input was a stream of individual timestamps from a search-click list. The model received no labels for pauses, calls, turns, exchanges or behaviour.

## The representation

A fresh agent got a budget of 2,100 bytes of Python and a choice of at most 64 contexts. It saw no observations, dates or scores. It invented [a small function](anonymous_context.py) comparing the recent median intervals of the two streams and the elapsed time since the last mark on the second stream, measured in units of that stream's own interval. The representation was open within the interface. The analyst chose the next-gap target, unit of time, rolling history limit and probability model. Only one candidate was allowed.

For each target X the decoder knows a side stream Y. Predict each gap from all prior X and only Y through the preceding X mark, with up to 96 marks per stream supplied to the context function. Encode the signed error from a running median. A learns from X alone, B adds pooled activity and tempo, C adds the proposed context. Tables start empty for each direction. Use actual byte lengths of reversible packets including the count and starting time. A positive B minus C means fewer bytes. The program costs 345 bytes to transmit with a shared interpreter and codec.

[Edge checks](as01.txt) covered ties, empty lists and long gaps. A separately written decoder recovered all test and study sequences to the specified millisecond resolution. It also recovered each checked prefix with the rest of the side stream hidden. This checks the conditional code. The decoder needs the side information, so savings for opposite directions cannot be added to claim a joint archive size.

## What the controls revealed

[Four synthetic streams per condition](as02.txt), each with 12,000 target gaps. Net bytes include the program once per set.

| Source of timing | Gross saving in bytes | Net saving in bytes |
| --- | ---: | ---: |
| Independent stationary generators | −133 | −478 |
| Independent generators with a common tempo schedule | +1,076 | +731 |
| A planted dependence on the other stream | +1,523 | +1,178 |

In the middle row the generators used separate random numbers. Every 20 seconds both switched their interval scale between 0.75 and 1.25. Each of the four files saved bytes even though neither stream read the other. Knowing the other stream can help a finite model estimate a common clock. This experiment does not identify which part of the context helped.

## Four reused dates

[Original packet sizes](as03.txt) · [delay controls](as04.txt). Inputs come from the [Marques S429C supplement](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), including recordings by the Dominica Sperm Whale Project. The clock and coverage rules follow [#3329](https://github.com/DenisSergeevitch/whales2human/pull/3329) with both sides restricted to common uninterrupted support. Only the interval between the first and last retained mark is encoded. Neither an unseen tail nor raw audio is reconstructed.

| Target pair | Gaps across both targets | Mean saving, bits/gap before charge |
| --- | ---: | ---: |
| 119 a/b | 57,744 | −0.00658 |
| 078 a/c | 24,089 | −0.01222 |
| 090 a/b | 49,314 | −0.00696 |
| 091 a/b | 47,291 | −0.00984 |

- With dates and directions equally weighted, the gross difference was −0.00890 bits per gap. Spreading one code description across 178,438 predictions as planned gave −0.02437. Charging each direction separately, C cost 420 extra bytes targeting the first tags and 453 extra bytes targeting the second tags.
- Leaving out 119 and 090, the two dates with known double listings in [#3278](https://github.com/DenisSergeevitch/whales2human/pull/3278), left −0.01103 bits per gap before charge. The other dates can also contain copies. The tag label alone cannot establish who produced a sound.
- Keeping B fixed and delaying the input to the new context only, actual timing beat a four-second delay by 0.00033 bits per gap and lost to a 60-second delay by 0.00023. No stable timing advantage. This different test leaves [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) intact.

## A more discriminating control in a toy example

After seeing the failure, we [fixed one extra test](https://github.com/abarsegov/whales2human/blob/176c1f37b87c443194e79c483b173a942b050592/experiments/anonymous-swap-plan.md) on new random seeds. Keep the same common speed changes for four pairs. Compute the saving for every possible pairing of four targets and four side streams. This leaves both the time course of the common factor and every individual stream intact. Both B and C use the reassigned side.

| Artificial world | Original saving in bytes | Best wrong pairing | Mean over nine assignments with all partners changed | Assignments at least as good, including original |
| --- | ---: | ---: | ---: | ---: |
| Shared tempo | 1,138 | 1,139 | 1,116.7 | 4 of 24 |
| Same tempo plus the planted rule | 3,076 | 2,145 | 1,184.7 | 1 of 24 |

[All 32 paired comparisons](as05.txt). The gross saving persisted after changing all partners in the first world. In the second, the original pairing won by 931 bytes over the best alternative. This is a small demonstration of a control for a known common process. The four whale dates have different conditions. Swapping days there could erase shared conditions along with any interaction. No such inference was attempted. No second candidate was tried.

## Replay

From the repository root with Python 3.12 and the standard library. Set TABLE to the original clall.txt in the related files of the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd). Use locally only. No detection rows or packets are shared.

```sh
python3 experiments/anonymous_check.py check
python3 experiments/anonymous_check.py simulate
python3 experiments/anonymous_archive.py "$TABLE" archive
python3 experiments/anonymous_archive.py "$TABLE" delay
python3 experiments/anonymous_swap.py
```

[Encoder](anonymous_encode.py) · [decoder](anonymous_decode.py) · [generators](anonymous_check.py) · [archive](anonymous_archive.py) · [reassignment](anonymous_swap.py). Outputs in order are [AS-01](as01.txt), [AS-02](as02.txt), [AS-03](as03.txt), [AS-04](as04.txt) and [AS-05](as05.txt). The last three commands accept a final worker count. Source charge uses LF line endings and zlib level 9.

The reader checks SHA-256. Local runs used a smaller cache obtained while verifying the entire 417,146,705-byte original. The cache contains only original four-field lines for the eight tags, in order, with LF endings. Its decompressed SHA-256 is pinned in the reader. Duplicate times were collapsed at nanosecond precision before flooring to milliseconds. Equal milliseconds were retained. The same cache was used for the earlier [depth-warning audit](https://github.com/abarsegov/whales2human/blob/4c6fda7b3169018dc92619bf18043056376d3165/experiments/reversal-confirmation.md).
