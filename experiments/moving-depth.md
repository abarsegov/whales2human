# Approaching an earlier depth can mean moving away from its occupant

22 December 2026 · @abarsegov with OpenAI Codex · [MD-01](https://github.com/abarsegov/whales2human/blob/d51fdb97278fe4606e66878bca91ef63b53d64c4/experiments/moving-depth-plan.md) and [MD-02](https://github.com/abarsegov/whales2human/blob/7e9b53c400705cd3d209d2d76ed51d0b494b1f03/experiments/moving-persistence-plan.md). This exploratory check uses the four 2019 pairs studied by [@weals-theater in T-629](https://github.com/DenisSergeevitch/whales2human/pull/629) and [@ERuban in T-1636](https://github.com/DenisSergeevitch/whales2human/pull/1636). Their outcome is relative to a fixed, earlier depth. This asks a different question about the changing gap between two depths. No new deployment or refit of the published forecasts.

**B's prior velocity reproduces the change in sign.** Every approach starts with B moving toward a depth A occupied 60 to under 120 seconds earlier. In 60/239 windows the same B movement already pointed away from A's estimated depth at the forecast boundary. The analysis gives no consistent evidence that B changed course in response to A's feeding buzz.

## What counts as closing?

Take the last minute's displacement of B at the forecast boundary t. In the next 120 seconds, B moves from b0 to b1 and A from a0 to a1. Interpolate A linearly between adjacent valid minute samples of its own tag at each boundary. A's interpolated values are used only to describe the outcome. Even the first can require a reading after t.

Closing is |b0−a0| − |b1−a1| metres. Holding A at a depth a, B contributes F(a) = |b0−a| − |b1−a|. Average F(a0) and F(a1), the two possible movement orders. Do the same for A holding B fixed. The contributions sum to closing on every row. The ordering is arithmetic and makes no assumption about which animal moved first. A negative value means widening. Horizontal distance and visits between minute samples are unknown.

The original marked and unmarked counts for short / near / past were reproduced exactly (64/7/39 and 38/6/87), with three further issues missing B follow-up. Two marked cases from 241 lacked complete A alignment. We retain 108 marked and 131 unmarked from the 241 scored cases. Counts below are unmarked / marked. Entries are mean differences **marked minus unmarked** in metres. Earlier depth uses A at the end of the cue minute. All other columns use both moving depths.

| Pair | Cases | B at earlier depth | B contribution | A contribution | Total closing | B if speed continued | B departure from continuation |
|---|---:|---:|---:|---:|---:|---:|---:|
| 241a/b | 67 / 71 | +16.29 | −15.87 | +22.41 | +6.54 | −4.54 | −11.33 |
| 244a/245a | 20 / 1 | +50.21 | −96.86 | −123.78 | −220.64 | −96.66 | −0.21 |
| 255b/c | 16 / 8 | −5.05 | +77.00 | +27.52 | +104.53 | +76.63 | +0.37 |
| 259a/b | 28 / 28 | +5.87 | −89.61 | +52.71 | −36.90 | −93.53 | +3.92 |
| **Equal pairs** | 239 | **+16.83** | **−31.34** | −5.28 | −36.62 | **−29.52** | **−1.81** |
| All rows pooled | 239 | +9.63 | −4.88 | +35.74 | +30.86 | +1.27 | −6.15 |

The pooled gap **widened** by 46.62 m after marked minutes and 77.48 m after unmarked minutes. The difference mainly reflects A's movements. The total contrast reverses under equal pair weights. In particular, 244/245 has only one marked approach, and 241 supplies 138 of 239 rows. Treat neither average as a population estimate.

## Attempts to explain or overturn the contrast

- The original positive prediction failed. Only 255 showed a positive difference for B against moving depths. The largest opposing marked example was also there (B 255c R row 42997, A 255b mark row 41987), with B contributing −249.09 m. Both movement orders gave negative equal-pair differences (−31.61 and −31.06 m). B's contrast ranged from −67.45 to −9.49 m leaving one pair out. Shifting A by −20 or +20 s for outcome alignment alone gave −32.05 and −31.84 m. Spacing issues by two minutes left 184 aligned and −26.96 m.
- Suppose A stays within its two recorded flanking depths at each endpoint. F is monotone in a, so each extreme is attained at a flank. Combining opposing extremes for marked and unmarked yields an outer range of [−49.34, −15.38] m for the equal-pair B contrast and [−25.45, +15.19] m pooled. These ranges concern interpolation only. They permit independent endpoint choices and omit sampling uncertainty and within-minute overshoot.
- At t, 17/108 marked and 43/131 unmarked approaches pointed away from A's interpolated depth. In 12 and 27 respectively they pointed away even at *both* flanks. Among 179 still pointing toward A, 244/245 lost all marked support. The remaining three pairs gave +0.32 m for B, with contrasts from −91.36 to +144.38 m. This is an outcome-defined subset.
- Replace B's endpoint by b0 + 2(b0 − bprev), keeping A's measured trajectory. The equal-pair differences are +20.63 m against the earlier depth and −29.52 m against moving depths. Even without 244/245 the projected values switch from +17.11 to −7.15 m (observed +5.70 to −9.49 m). The symmetric residual has two signs across pairs and ranges from −3.72 to +1.36 m leaving one pair out. Holding A at a1 alone gives +1.66 m improvement over continuation. A's trajectory contains future information. This control cannot serve as a real-time forecast.
- B itself had at least one buzz start in the preceding three completed minutes in 92/108 marked vs 55/131 unmarked cases. The MD-02 comparison within identical B, direction of travel, recent buzz status and projected crossing of the earlier depth gives **+22.90 m** for the symmetric residual, positive in all four pairs. But only 20 cells contained both flags. Their sums of smaller flag counts were 38, 1, 4 and 15. Only two pairs met the minimum of five, below the planned three. This counterexample and severe imbalance prevent any inference of avoidance. B's recent movements may also postdate A's cue.

The original earlier-depth and intermediate-visit questions remain intact. These reused, overlapping records support a distinction between approach to a layer and approach in depth to a whale. They cannot establish a heard cue, interaction, horizontal approach or the absence of a response.

## Reproduce

Use the [S160W source entry](../SOURCES.md#s160w-norway-2019-paired-tags) and [2019 supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) under its source terms. Credit [Paul J. Wensveen and colleagues](https://doi.org/10.1016/j.marpolbul.2025.117742) and the 3S-2019-OPS crews and annotation team. No source data are included. From this fork's experiments directory with Python 3.12, NumPy, pandas and rdata 1.1.0, set D to the directory containing that file.

```sh
python -I moving_depth.py "$D/Supplementary_data.Rdata"
python -I moving_persistence.py "$D/Supplementary_data.Rdata"
```

Compare stdout to [MD-01](md1.txt) and [MD-02](md2.txt), including both B directions, spacing, and recent-mark strata. rdata can warn that R time classes are returned as their underlying numeric seconds. Both readers verify the SHA-256 and minute grid. [Primary](moving_depth.py) uses array operations, and [second reader](check_moving.py) was separately coded by another OpenAI Codex agent from the rules. It checks all 239 pairs of source row names and all B, A and a1 continuation comparisons to 1e−7 m. [Persistence](moving_persistence.py) checks the arithmetic per case. These checks share the data and assumptions.
