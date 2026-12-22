# A fixed position on the body can change the lag differently on each dive

22 December 2026 · @abarsegov with OpenAI Codex · [PL-01 plan](https://github.com/abarsegov/whales2human/blob/74522a21fcaee3060008b87feea5aa7d0322c36d/experiments/placement-lag-plan.md) · [T-1514](https://github.com/DenisSergeevitch/whales2human/pull/1514)

The two large spreads in T-1514 hold up on the main grid. The constant-shift explanation needs a qualification. Moving the point whose depth we follow by a fixed distance changes its vertical position with pitch. A given vertical difference also takes longer to cover on a slower descent.

On 061b/c the same two offsets (+2.5 and −2.5 m) change the measured lags by −3.6, −4.6, −3.5 and −3.3 seconds in dive order. A fixed clock difference would change all four equally. The test is a sensitivity calculation using the recorded pitch. It cannot locate the tags or show how the whales reacted.

## Same 12 departures

I recovered the same date counts (1, 4, 4, 3), the same 200 m dives using both cutoffs and the reported absolute median lags (3.57 s at 10 m, 4.07 s at 2 m before rounding). I held each pair of offsets fixed across its dives. Each tag has 21 possible positions in 0.25 m steps, from −2.5 to +2.5 m. Depth at the comparison point equals recorded depth plus offset times sine of pitch. Reversing the sign convention swaps the ends of the grid. A lag is the second crossing minus the first in tag order.

| Pair | Dives | Original lag SD, s | Range over 441 settings, s | Largest SD of the change, s | Same leader throughout | Same ≤3 s decision throughout |
|---|---:|---:|---:|---:|---:|---:|
| 119a/b | 1 | — | — | — | 1 | 1 |
| 061b/c | 4 | 6.969 | 6.650–7.565 | 0.776 | 2 | 1 |
| 090a/b | 4 | 1.726 | 1.299–2.265 | 0.574 | 1 | 0 |
| 091a/b | 3 | 12.327 | 11.799–12.854 | 0.954 | 3 | 1 |

All three changes exceed the planned 0.2 s tolerance. Both large spreads stay above four times 1.6 s (also four times 1.61 s). Yet only 7/12 signs and 3/12 decisions about being within 3 s are invariant. These are counts of robust events, not the number of synchronous departures. Every setting was valid. Different extrema may require different positions. The grid carries no probabilities.

## Checks that could change this reading

- With the last crossing of 2 m instead, the minimum SDs for 061 and 091 are 6.639 and 11.056 s. With pre-dive pitch leveling at 10 m they are 6.660 and 11.741 s. Leveling leaves six signs stable.
- Doubling the range to ±5 m **per tag** leaves only three signs stable. The minimum for 061 becomes 6.4038 s. It just clears four times the rounded 1.6 s and falls short of four times the 1.61 in the source output. The largest lag change is 10.9 s on 091. No single crossing moved by over 10 s.
- Adding a constant 5.17 s to every lag leaves each SD unchanged. A separate implementation reproduced all three primary SD ranges, maximum change SDs and sign counts. It initially stopped on a missing character in its copy of the 090b digest. I restored the exact digest from the source manifest before running it. All 11 inputs passed both checks.
- Only three or four dives inform each SD. One rigid axis, recorded pitch, one position per tag, the chosen depth, the published clocks and the initial pairing are assumptions. The sensitivity says nothing about a changing sensor bias, actual attachment points, or how often comparable errors occur. It cannot establish which animal led an exchange.

## Replay

Use the 11 original [S06](https://github.com/DenisSergeevitch/whales2human/blob/dcd0bcf22734080f7fc3896e4af70967907713c0/SOURCES.md#s06-depth-and-posture) 10 Hz pressure and orientation files from Jacobs et al. (CC BY 4.0) named in the [input manifest](https://github.com/yesetsissenov/whales2human/blob/5f7b1b8b0aa7deb4311a92a60ad0c6d3f31a57ff/experiments/two-tags-one-whale/inputs.sha256). No original recordings or individual timestamps are redistributed. From experiments, in Python 3.12 with NumPy and SciPy, pass the directory of MAT files. Extra directories may follow if the files are split.

```sh
python -I placement_lag.py /path/to/S06
python -I placement_check.py /path/to/S06
```

[Main program](placement_lag.py) · [Output](placement-lag-output.txt) · [Separate recount](placement_check.py) · [Recount output](placement-check-output.txt). Both programs were written with Codex. The second implementation is a check on the calculation and uses the same observations.
