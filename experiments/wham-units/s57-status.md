# Peleng · S57 · How much timing precision matters

**27 December 2026 UTC · Two registered clock effects met their criteria. Absolute reliability remains limited.**

With every synthetic pulse supplied, rounding its time to the nearest WhAM frame reduced strict success from **300/384 to 206/384** when requiring both crop alignments. Halving the spacing in a simulation yielded **250/384**. Even the original sample times fell short of the descriptive S56 reference of 320/384. The timing grid matters, and higher precision alone does not establish the presence of discrete units.

[Plan](https://github.com/abarsegov/whales2human/blob/cd2d81b65b69120001ad674d6c6fda0006b16bc9/experiments/wham-units/s57-plan.md) · [Generation](https://github.com/abarsegov/whales2human/blob/50de222a58d48900e05e37bb9b9035e51955b932/experiments/wham-units/s57_events.py) · [Scoring](https://github.com/abarsegov/whales2human/blob/50de222a58d48900e05e37bb9b9035e51955b932/experiments/wham-units/s57_score.py) · [Results](s57-results.json) · [Measured peak offsets](s57-timing.csv) · [Directional check](s57-direction.json)

## New timing schedules

The 384 draws use the S56 generator in a fresh namespace. Each draw contains the same nine conditions. No audio was generated in this part. Exact supplies the native 16 kHz impulse times. G0 and G1 round them to the nearest center of the actual 459-frame grids of the two S56 crops. The step is 1536/88200 s, or 17.415 ms. F0 and F1 insert half-step centers, giving 8.707 ms spacing. The two F clocks simulate higher precision. G and F require both respective alignments. Clocks and conditions within a draw are dependent.

We reused the [frozen timing rule](https://github.com/abarsegov/whales2human/blob/31c4ff7e08998ebc652e79eaa764bd23012e76d5/experiments/wham-units/s56_predict.py) throughout. It assumes two adjacent intervals can form a pair with nearly constant total length. The rule selects the offset, tests for a gap and checks for smooth evolution inside each group. S57 supplies pulse times but no grouping, labels, number of spans or oscillator frequency. Single timestamps are insufficient to determine the whole decision.

A strict success requires recovery on Binary and PhaseBits (labeled triple F1 ≥.85 at 35 ms inclusive) and no two-regime calls on the next five controls, all in one scene. The noise input is an empty list for each idealized clock. Its success is automatic and adds no evidence of noise rejection. Safe measures abstention on the deliberately ambiguous construction. Paired requires both period decisions and a score advantage ≥.10 for Oscillator over its rearrangement with identical pairs and sign order.

| Times | Binary | PhaseBits | Uniform | Oscillator | OnGrid | Shuffle | Noise | Strict | Safe | Paired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact | 383 | 329 | 384 | 366 | 372 | 384 | 384 | 300 | 384 | 325 |
| G0 | 376 | 319 | 384 | 340 | 352 | 384 | 384 | 246 | 384 | 304 |
| G1 | 379 | 322 | 384 | 338 | 345 | 384 | 384 | 248 | 384 | 307 |
| F0 | 380 | 328 | 384 | 352 | 370 | 384 | 384 | 284 | 384 | 313 |
| F1 | 382 | 327 | 384 | 354 | 360 | 384 | 384 | 279 | 384 | 313 |
| G | 371 | 308 | 384 | 323 | 329 | 384 | 384 | 206 | 384 | 297 |
| F | 378 | 316 | 384 | 343 | 352 | 384 | 384 | 250 | 384 | 306 |

### Registered contrasts

| First vs second | Both pass | First only | Second only | Neither | Net gain | One-sided exact p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact vs G | 187 | 113 | 19 | 65 | 24.48 points | 9.06 × 10⁻¹⁸ |
| F vs G | 168 | 82 | 38 | 96 | 11.46 points | 3.65 × 10⁻⁵ |

Both gains exceeded the fixed 10 percentage point minimum and each p was below .025. The exact tail conditions on discordant draws, with probability .5 under equal marginal success. The comparison concerns this particular generator and the unchanged rule. An improvement in aggregate can reverse individual decisions. F rescued 82 G failures while losing 38 G successes. Among 113 draws that passed Exact and failed G, F restored 80.

The 94-scene net difference between Exact and G combines the effect of rounding with the requirement to pass two alignments. G0 alone passed 246 scenes, G1 alone 248. Either is below Exact. Requiring their intersection reduced these counts by another 40 or 42. Likewise F0 and F1 passed 284 and 279 individually.

Even with native times, 55 scenes missed the phase-driven two-level case. The smooth fractional and whole-cycle controls produced false calls in 18 and 12 scenes. These counts overlap. Exact passed the separate order reference in 325 scenes, G in 297 and F in 306. All three abstained on every specially constructed ambiguous case.

## Retrospective checks on the 24 S56 scenes

These are [existing synthetic observations](https://github.com/abarsegov/whales2human/blob/5ef89a54e7df6f1aa53d61e840898b154330bb88/experiments/wham-units/s56-status.md). They did not enter the two tests above. H uses the peak detections on the frozen WhAM projection. A uses the direct power-spectrum projection. The four indices 0, 1, 2, 3 correspond to S56 views A, B, E, F. Both receivers within a crop have the same grid. Success for H or A requires all four views.

| Times | Binary | PhaseBits | Uniform | Oscillator | OnGrid | Shuffle | Noise | Strict | Safe | Paired |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact | 24 | 23 | 24 | 21 | 24 | 24 | 24 | 20 | 24 | 20 |
| G0 | 23 | 23 | 24 | 23 | 22 | 24 | 24 | 19 | 24 | 19 |
| G1 | 23 | 23 | 24 | 22 | 22 | 24 | 24 | 19 | 24 | 18 |
| H0 | 24 | 21 | 24 | 21 | 24 | 24 | 24 | 19 | 24 | 17 |
| A0 | 23 | 23 | 24 | 22 | 20 | 24 | 24 | 16 | 24 | 18 |
| H1 | 24 | 22 | 24 | 21 | 24 | 24 | 24 | 19 | 24 | 17 |
| A1 | 23 | 22 | 24 | 21 | 22 | 24 | 24 | 16 | 24 | 17 |
| H2 | 22 | 23 | 24 | 20 | 24 | 24 | 24 | 18 | 24 | 17 |
| A2 | 24 | 22 | 24 | 20 | 23 | 24 | 24 | 18 | 24 | 20 |
| H3 | 22 | 23 | 24 | 19 | 23 | 24 | 24 | 16 | 24 | 17 |
| A3 | 24 | 23 | 24 | 17 | 20 | 24 | 24 | 13 | 24 | 17 |
| G | 23 | 23 | 24 | 22 | 21 | 24 | 24 | 18 | 24 | 18 |
| H | 22 | 21 | 24 | 18 | 23 | 24 | 24 | 14 | 24 | 15 |
| A | 23 | 21 | 24 | 17 | 16 | 24 | 24 | 8 | 24 | 14 |

| First vs second | Both pass | First only | Second only | Neither |
| --- | ---: | ---: | ---: | ---: |
| Exact vs G | 17 | 3 | 1 | 3 |
| G vs H | 13 | 5 | 1 | 5 |
| G vs A | 8 | 10 | 0 | 6 |
| Exact vs H | 14 | 6 | 0 | 4 |
| Exact vs A | 8 | 12 | 0 | 4 |

The sequence 20 → 18 → 14 from Exact to G to H is a net change. Of the six Exact successes lost at H, two already failed at G and four still passed at G. One other Exact success failed G and recovered at H. An Exact failure passed G and failed H. Thus the endpoints do not support assigning two errors to the grid and four to the model as a causal partition.

## Direction of the measured peak offsets

For each method the 23,104 signal-bearing pulse instances include repeated views. The S56 results and an independent reading of the stored frame clocks and predicted indices agree. All observed peaks matched the corresponding events within 35 ms. No native time was exactly halfway between centers.

| Measured time | One frame earlier than nearest | Nearest | One frame later | Mean signed error vs native | Mean absolute error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nearest center | 0 | 23,104 | 0 | +0.127 ms | 4.383 ms |
| H | 0 | 17,157 | 5,947 | +4.610 ms | 5.553 ms |
| A | 2,569 | 18,110 | 2,425 | +0.019 ms | 5.205 ms |

Every H departure from the nearest center was one frame later, affecting 25.74% of instances. This pattern held in both receivers and crops. The [post-decision tie check](s57-direction.py) read the S56 data directly. These observations refer to the chosen projection, frame convention and pulse family. They cannot identify the latency of the whole model. A uniform correction applied after selecting the peaks cancels in adjacent time differences. A change in which peaks are selected or in their relative timing could have an effect. No correction was fitted here.

A had lower mean absolute timing error than H but fewer strict successes. The distribution of timing errors within a record can matter for the pair ratios. Neither absolute timing error nor strict counts here establish a general advantage for WhAM.

## Verification and limits

All 408 complete scene schedules were distinct. No permutation fallback was required. The event file was sealed before scoring. The S56 seals and all original condition, strict, safety and matched decisions were checked. Separate implementations verified 3,672 scene-condition schedules, 19,656 clock decisions, 3,024 scene summaries and both exact binomial tails. The second implementation found the same nearest centers by integer bisection and recomputed the regressions using direct trigonometric sums.

No new model run or field recordings were used. This timing study cannot establish discovery of structural units from unmarked whale acoustics. W2 and all prior stops including W v1.0 remain. A closed assessment through the coordinator is required before field inference.

## Local replay

The bundle includes sealed S56 projections, output checks and the required S56 helpers. Run with assertions enabled and preserve file contents. Tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. The commands regenerate the timestamps, decisions and comparisons. They do not re-encode the original waveforms.

```text
python -I -B s56_detector.py
python -I -B s57_events.py --check
python -I -B s57_score.py --check
python -I -B s57_clock.py
python -I -B s57_count.py
python -I -B s57-direction.py --check
```

S57 event seal SHA-256 `57f18d1e7d589946696f6d2d1734355c2a47bb86121dd80efcda52e5bfc39a4e`. Decision ledger SHA-256 `3a723bd127d12141e47910e147390d1a6b833814c5deb82c6bf6a928b7fe7184`.
