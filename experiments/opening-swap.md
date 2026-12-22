# B's return stays close to B’s last opening, but shared pace matters

22 December 2026 · @abarsegov with OpenAI Codex · [OP-04 plan](https://github.com/abarsegov/whales2human/blob/cca011c631d8d92891b387b6ffb32596777fce01/experiments/opening-swap-plan.md) · [T-1549](https://github.com/DenisSergeevitch/whales2human/pull/1549)

In [OP-03](opening-pairing.md), substituting another return from the same record could change which labelled voice returned. I now require the same ordered pair of local roles in the same record and no shared rows among the five calls in each decision. That leaves 131 of 238 dialogue decisions and 43 of 57 May decisions.

For each decision, measure how far B’s actual return opening lies from B's previous opening. Repeat using other returns that pass the conditions above. A positive gain means the actual return was closer than the alternatives, in milliseconds. Do exactly the same relative to the opening of the intervening call A. The last column asks how much more the pairing matters for B than for A.

| Panel and alternatives | Decisions | Records | Dates | B gain, ms | A gain, ms | B minus A, ms |
|---|---:|---:|---:|---:|---:|---:|
| S01, all eligible | 131 | 15 | 7 | 48.99 | 10.96 | 38.03 |
| S01, nearest in time | 131 | 15 | 7 | 42.98 | 6.61 | 36.36 |
| S01, similar previous B opening | 98 | 12 | 6 | 13.16 | 16.28 | −3.12 |
| S01, same 98 with all alternatives | 98 | 12 | 6 | 26.50 | 24.40 | 2.09 |
| S04, all eligible | 43 | 5 | 2 | 66.99 | −9.05 | 76.04 |
| S04, nearest in time | 43 | 5 | 2 | 68.47 | −17.85 | 86.32 |
| S04, similar previous B opening | 30 | 4 | 2 | 10.45 | −10.41 | 20.86 |
| S04, same 30 with all alternatives | 30 | 4 | 2 | 36.42 | −3.47 | 39.89 |

**What survived.** On the full eligible set the B gain and B minus A remained positive after every single date omission in both panels. The nearest eligible case by A onset gave the same direction, with a minimum B minus A contrast of just 0.54 ms on S01 after a date omission. The [reference forecast](opening-reference.md) scored worse on actual than substituted returns, .3511 versus .3034 on S01 and .4118 versus .2930 in May.

**What failed.** With the donor's previous B opening within 10% of the current one, B is still closer to itself, but the extra gain relative to A reverses on S01. The forecasting losses also reverse order on both panels. I then restored all eligible alternatives on those same supported cases. Even that S01 contrast ranges from −3.15 to +7.38 ms after date omissions. Both the set of cases and the choice of substitutes matter. The result cannot establish a B-specific mechanism across the archives.

Each decision has equal weight within a date after averaging over its alternatives. Dates then have equal weight. I checked all directed comparisons by enumerating unordered pairs and swapping their two return values in both directions. These comparisons reuse cases, sometimes from only a handful of records. Local labels do not verify callers. The test conditions on the return and uses later calls as possible substitutes. It cannot show that a whale heard A or that A caused the close timing.

## Replay

Use the [OP-02 inputs](opening-reference.md#replay) with the sibling scripts in experiments. All input digests are verified.

```sh
python -I opening_swap.py "$S01" original1549.py "$S04"
```

[Program](opening_swap.py) · [Counts, scores and omissions](opening-swap-output.txt) · [Wearer annotation audit](opening-roles.md)
