# Combining J1 and C3 would reuse 30 peaks

**Eight of the 18 J1 groups share samples with eight of the 25 C3 groups.** They form eight separate pairs in four recordings. Both searches start from identical peak positions. Each published analysis inserted its own groups separately. This matters if a future analysis combines them.

I noticed one matching time at display precision and another close pair before [fixing the sample comparison](https://github.com/abarsegov/whales2human/blob/c71c4298e03241f704fc54ff1d6a74649cde7b9b/experiments/join-crosswalk-plan.md). The two filters can retain the same peak between 50 and 500 ms after the last marked click. J1 includes this region in its enlarged span and C3 permits it if no other widened span covers the peak.

## Match by recording and sample index

The detectors agreed on all 7,852 peak positions across 16 files. I compared indices in the original WAV, before rounding the displayed times. Within each pair the inferred listener centre agreed. The lag is C3 minus J1 onset.

| File | J1 start (s) | C3 start (s) | Lag (ms) | J1 picks | C3 picks | Identical |
|---|---:|---:|---:|---:|---:|---:|
| CETI23-222 | 17.495 | 18.073 | 577.83 | 6 | 5 | 4 |
| CETI23-222 | 29.426 | 29.426 | 0.00 | 4 | 5 | 4 |
| CETI23-222 | 147.256 | 147.337 | 81.35 | 6 | 4 | 4 |
| CETI23-222 | 152.260 | 152.551 | 291.28 | 7 | 7 | 5 |
| CETI23-223 | 8.593 | 9.184 | 590.78 | 6 | 4 | 3 |
| CETI23-223 | 16.548 | 17.514 | 965.73 | 6 | 5 | 3 |
| CETI23-224 | 75.984 | 76.026 | 42.14 | 5 | 5 | 4 |
| CETI23-225 | 32.714 | 32.886 | 171.66 | 5 | 4 | 3 |

Only one pair shares its first pick. For example, all four C3 picks at 147.337 s also occur in the longer J1 group that starts 81 ms earlier. The two candidate sets contain 107 and 141 peak assignments but only **218 distinct sample locations** in total.

Of 18 J1 groups, 15 begin between a marked first and last click (seven recent cue onsets, four within 0.2 s). Three start in the extra half second alone, and two of these have no pick inside any original span. Rebuilding groups with the extra half second removed yields ten listener-like groups, including five within 0.2 s. Changing the mask changes the groups themselves.

## Joining sensitivity

Each row uses #1068's original listener centres and model. Assign inserted groups to every listener using the original role rule. Check that no selected group shares a peak with another. Score the onset term against the remaining predictors on held-out encounters. Counts and risk sets change between analyses. The C3 row uses those candidates with **#1068's joining outcome**.

| Insert rule | Groups | Starts | Exposed / expected | HR (profile 95%) | Gain (nats/start) |
|---|---:|---:|---:|---:|---:|
| None | 0 | 192 | 26 / 25.43 | 1.114 (0.686–1.764) | −0.01004 |
| Original J1 | 18 | 200 | 30 / 28.96 | 1.184 (0.746–1.839) | −0.00871 |
| J1 starting inside original spans | 15 | 198 | 30 / 28.25 | 1.213 (0.763–1.888) | −0.00798 |
| J1 regrouped without extension | 10 | 196 | 29 / 28.07 | 1.170 (0.736–1.818) | −0.00605 |
| C3 | 25 | 212 | 31 / 27.47 | 1.261 (0.807–1.929) | −0.00472 |
| Keep J1 on collisions | 35 | 213 | 33 / 29.79 | 1.257 (0.813–1.907) | −0.00596 |
| Keep C3 on collisions | 35 | 215 | 34 / 29.75 | 1.322 (0.858–2.000) | −0.00178 |
| Drop both on collisions | 27 | 208 | 32 / 28.61 | 1.272 (0.817–1.940) | −0.00291 |

All point estimates are below 1.5, and every interval includes both 1 and 1.5. The same physical call might generate distinct peaks, or one group might mix multiple sources. These exploratory checks establish exact reuse only. They leave the original verdict inconclusive. No new rotations. See also [timing corroboration](join-peaks.md) and [recovery of known starts](join-recovery.md).

## Replay

Use the [pinned J1 inputs and software](join-recovery.md#reproduce) with openpyxl installed. Include [remote_shortage_posthoc.py](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/experiments/remote_shortage_posthoc.py) and remote_shortage_check.py from the same commit in P1056. The [script](join_crosswalk.py) prints shared sample indices, membership and fitted estimates.

```sh
python -I experiments/join_crosswalk.py P1068 P737 P1056 DATA
```

Credit to Project CETI, the Dominica Sperm Whale Project and University of Haifa via Gubnitsky and Diamant, and to @lemonleks and @Takexito for their methods. No recordings or worksheets redistributed.
