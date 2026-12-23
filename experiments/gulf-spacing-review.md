# Why both pulse-spacing readings are reproducible on 9 July

23 December 2026 · @abarsegov with OpenAI Codex · one selected S6 passage

[Denis's observation](https://github.com/DenisSergeevitch/whales2human/pull/1765#pullrequestreview-6472816733) and [the published table](https://github.com/DenisSergeevitch/whales2human/blob/82f1bb490a7552829c16278469c91eac434238bd/experiments/gulf-codas.csv) can both be reproduced. At file second **279.8733** the strongest envelope recurrence changes from about 3.2 to 3.0 ms within the five-click call. The detector combines two measurements of spectral ripple with an envelope measurement after aligning waveforms. It gives **2.98 ms** on the full group. I would keep the table entry and leave the first pair's caller identity open.

## The same clicks measured two ways

| Click | Native envelope, 3–16 kHz | Native envelope, 5–20 kHz | Detector on single click |
| ---: | ---: | ---: | ---: |
| 1 | 3.20 | 3.20 | 2.96 |
| 2 | 3.18 | 3.23 | 3.17 |
| 3 | 3.01 | 3.03 | 2.98 |
| 4 | 3.02 | 3.04 | 2.99 |
| 5 | 3.03 | 3.05 | 3.01 |

Values in milliseconds. Native analysis uses 197,368 samples/s and 0.05 ms smoothing. The pattern survived moving the 3–16 kHz windows 0.5 ms earlier or later. Neither later five-click group met this pattern. All 26 clean copies were recovered at each test delay in each band.

For clicks 1–2 together, the wide spectral band favors the short spacing, while the narrower band and envelope favor the long one. **The wider band carries enough weight to produce a short combined estimate.** For clicks 3–5 all three measures favor short. The scores below compare the best reading from 3.10 to 3.25 ms against the best from 2.90 to 3.05 ms. Positive favors long. Each column maximizes its own curve, so component differences need not sum to the combined difference.

| Clicks | Wide ripple | Narrow ripple | Envelope | Combined difference | Detector peak, ms | Lead |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–2 | −1.842 | +0.089 | +0.677 | −0.739 | 2.97 | 0.74 |
| 3–5 | −1.046 | −2.131 | −0.248 | −2.788 | 2.99 | 3.56 |
| 1–5 | −1.305 | −1.687 | −0.102 | −2.950 | 2.98 | 3.22 |

The detector's lead compares the winner against the strongest competitor at least 0.15 ms away. It is a score difference. It has no probability interpretation. Subsets with fewer than three clicks are diagnostic uses of the spacing function, outside call detection.

## Could the two recurrences coexist?

With finer 0.02 ms smoothing and a required valley of 0.01 normalized units, the first two clicks each had both peaks in both frequency bands. At 3–16 kHz these were 2.97 and 3.19 ms, then 2.98 and 3.17 ms. Clicks 3 and 4 met the valley rule only at 3–16 kHz. With 0.05 ms smoothing only click 2 retained both across bands. None of the 21 clicks in the five other groups met the two-band rule.

**Failure of the proposed persistent double peak** — 2 of 5 against 4 required. The clean double-copy controls with 0.40 ms pulses passed 26/26 in each band with 0/52 spurious doubles per band. Widening the pulse to 0.80 ms cut recovery to 18 and 20 of 26. Absence of a resolved second peak has limited meaning. Multiple maxima on an autocorrelation curve do not identify physical paths or whales.

## What this changes for the proposed exchange

The published code recovered all six rounded onsets, counts, gaps and aggregate spacings from the [verified 48 s excerpt](gulf-repeats.md). Its local noise reference differs from the original minute. For each five-click group I recalculated the spacing in all 120 alignment orders and with each click separately omitted. The following group was fixed.

| Pair | Five clicks, ms | Following group, ms | Difference, ms | Orders with difference ≥0.20 | Omissions with difference ≥0.20 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 2.98 | 2.93 | 0.05 | 0/120 | 0/5 |
| 2 | 3.18 | 2.92 | 0.26 | 120/120 | 5/5 |
| 3 | 3.17 | 2.91 | 0.26 | 120/120 | 5/5 |

These are deterministic perturbations of the same data. The table's separation flags survive them. The near-repeat of the 0.85 s onset delay still cannot establish three replies by a different animal. The last follower has three listed clicks and was not judged. No change to the project scores or to the need for expert listening.

## Reproduce

Work from this fork revision's experiments directory. Follow the [GF-00 source checks and environment](gulf-repeats.md) with the same public NOAA file and a private cache outside Git. Obtain the unmodified [detector](https://github.com/DenisSergeevitch/whales2human/blob/82f1bb490a7552829c16278469c91eac434238bd/experiments/gulf_codas.py) and [table](https://github.com/DenisSergeevitch/whales2human/blob/82f1bb490a7552829c16278469c91eac434238bd/experiments/gulf-codas.csv) in TABLE_DIR with LF line endings. The code checks both Git blob IDs before import and the excerpt SHA256 before analysis.

```
python -IB gulf_access.py PRIVATE_CACHE
python -IB gulf_combination.py TABLE_DIR PRIVATE_CACHE/s6.npy
python -IB gulf_views.py TABLE_DIR PRIVATE_CACHE/s6.npy
python -IB gulf_peaks.py PRIVATE_CACHE/s6.npy
```

[GF-04 plan](gulf-combination-plan.md) · [six matches and sensitivity](gf4.txt) · [GF-05 plan](gulf-views-plan.md) · [38 component checks and native estimates](gf5.txt) · [GF-06 plan](gulf-peaks-plan.md) · [peak locations, valley depths and controls](gf6.txt). GF-06 positions are in hundredths of a millisecond. No recording is redistributed.
