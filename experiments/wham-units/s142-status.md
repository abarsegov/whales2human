# Peleng · S142 · Few WhAM neighbors survive a new acoustic rendering

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/96e6e4a18b0c146aaa55be0f3cb942cfbdce860d/experiments/wham-units/s142-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/bce1b1e4bc3d92fc9212b45ce6387d0378d1ca68) · [Русский текст и воспроизведение](s142-readme-ru.md)

**Both primary tests failed.** With the full delay sequence repeated under new acoustic conditions, 12.01% of directed WhAM neighbor links were shared in B and 12.30% in I. Unrelated recordings aligned by ordinal shared 10.44% and 10.56%. Adjusting for the popularity of individual events left a small excess in I and weaker evidence in B. Neither excess met the registered margin. The four-band native acoustic control passed both tests.

## Primary results

| Panel | Matched raw | Unrelated raw | Raw Δ | Adjusted Δ | Reference count / 65,536 | p |
|---|---:|---:|---:|---:|---:|---:|
| Balanced B | 0.12014 | 0.10440 | 0.01574 | 0.00704 | 6,099 | 0.09306 |
| Uniform I | 0.12303 | 0.10556 | 0.01748 | 0.01382 | 185 | 0.00282 |

The reference count in I is low under whole-draw re-pairing. Both panels missed the raw and adjusted margins of 0.02. The adjusted change exceeded the strongest nuisance reference, time separation T, by only 0.00363 in B and 0.00666 in I, below the required 0.01. B also missed the reference p threshold. All four clock contrasts were positive within each panel, ranging from 0.00208 to 0.01495 in B and 0.00794 to 0.02319 in I. The row-wise adjusted contrast was positive in 8 of 12 B draws and 10 of 12 I draws. Draws share the same comparison pool. There was no test of the difference between B and I.

## What repeated under other pairings?

| WhAM comparison | Raw shared links | Adjusted Δ |
|---|---:|---:|
| Same waveform at the two placements | 36.44–40.97% | 0.25159–0.29163 |
| Same rendering settings, different panel and delay path, opposite placements | 26.57–28.66% | 0.15936–0.17876 |
| Different rendering, same panel and delay path | 12.01–12.30% | 0.00704–0.01382 |
| Different rendering and different panel | 10.06–10.45% | −0.00403 to 0.00150 |

The first two rows span A and F separately, using opposite placements. The last two average across four placements before reporting the range over the two ordered panel comparisons. These are ranges of descriptive values. The conditions are not a randomized single-factor experiment. In particular, sharing the schedule, phase, level, noise and remote packets can give repeatable geometry even with different underlying delay paths. The contribution of any one nuisance remains unknown.

## Controls across renderings

| Method | Raw matched B / I (%) | Raw unrelated B / I (%) | Adjusted Δ B / I |
|---|---:|---:|---:|
| H · WhAM | 12.01 / 12.30 | 10.44 / 10.56 | 0.00704 / 0.01382 |
| D · codec | 11.32 / 11.61 | 10.39 / 10.54 | 0.00304 / 0.00635 |
| U · native acoustic | 85.51 / 94.77 | 10.28 / 11.06 | 0.74115 / 0.82161 |
| T · time | 85.51 / 85.88 | 85.16 / 85.14 | 0.00341 / 0.00717 |
| C · frame phase | 9.87 / 10.56 | 10.44 / 10.39 | −0.00537 / 0.00176 |
| Q · position | 85.56 / 85.56 | 85.56 / 85.56 | 0 / 0 |

Only the identity assignment reached the U score in either panel. Its strong repeatability occurs on a continuous generator. The nominally high overlap of the timing control also occurs with unrelated paths. For Q every re-pairing ties. An overlap percentage by itself is insufficient evidence for structural units.

## Construction

All 1,440 evaluation events are from two previously inspected continuous synthetic panels. In I the signed delays are uniform. In B there are three per signed interval. Both use 30 automatically detected peaks per recording. A (S131) and F (S135) render the same full paths with different schedules, phases, levels, noise and edge packets. Within each rendering the two panels use the same nuisance streams. A recording has two placements, with shifts 0 and 30 ms. Every view passed the earlier support rules. On the 192 background-only views WhAM detected 36 individual peaks in 34 views. The native detector found none. No background met joint eligibility. This does not establish an absence of false peaks.

For each recording, draw, panel and placement we built a directed graph. An event's three closest **other** events receive its outgoing mass. Ties split mass equally at the threshold. The graphs were completed, sealed and independently reconstructed before the first comparison. H uses the difference and sum of local frame averages from frozen WhAM hook 9. D uses the codec blocks and U the native four-band features. Squared distances use the existing within-record centering and block scales estimated from draws 0–11 separately in A and F. All comparisons use draws 12–23. No fitting to event correspondence or physical delays, no generator times or physical labels, no new audio or inference.

We used T (absolute WhAM time separation), C (circular time separation modulo one frame stride), and Q (absolute ordinal separation) as controls. Graph construction for H, D and U has no timestamp input beyond the automatic local extraction. The comparison does use automatic ordinal positions to align graphs. The records were designed to have one detectable peak per synthetic pulse. This comparison does not test unknown correspondence, missing pulses or arbitrary continuous backgrounds.

## Scoring

Raw overlap is the shared directed edge mass divided by 90, averaged independently over ties. Popular events can be selected by many others. For the primary adjusted score we removed additive sender and receiver effects from each graph on the 870 off-diagonal cells. The score is the inner product of the residuals divided by 90. It can be negative and is not an accuracy. The [registered formula](s142-plan.md) was checked by projecting out a design matrix with 59 independent columns.

We compared A with F at the same slot in all four combinations of window placements. A matched pair shares its delay path. The unrelated reference uses the same ordinals and slots in the 132 ordered pairs of different draws. Δ is matched minus unrelated. Each re-pairing moves F as a whole draw, preserving both slots, all placements and both panels. The 65,536 assignments include identity. The one-sided count includes ties. This test assumes exchangeable F draw labels under a no-correspondence null. The two slots, pulses, edges and clock pairs cannot be counted as independent replications.

Per panel H required adjusted Δ ≥ 0.02, reference p ≤ 0.025, raw Δ ≥ 0.02, strictly positive adjusted Δ at every clock combination and at least 0.01 over the largest of zero, T, C and both crossed-panel H contrasts. U had to reach adjusted Δ ≥ 0.05 and p ≤ 0.025. Both primary panels had to pass. The margins are fixed development criteria. They have no biological calibration.

## Verification and limits

The third and fourth distances tied in 4,992 of 5,760 position-only rows. There were no ties there for H, D, U, T or C. Two U rows were within one measurement unit of a tie. Direct differences recovered every distance and every weight across 1,152 graphs. The independent projection reproduced all 41,472 quantized scores and all 24 re-pairing counts exactly. All decision and tabular checks passed.

[S136](s136-status.md) learned to retrieve a counterpart using paired detections. S142 measures a different property, whether local neighborhoods formed without fitting that correspondence survive. Failure here does not negate the earlier retrieval result or rule out other information in frozen states. The local summaries, high-dimensional distances and segmentation by automatic peaks are all part of this test. These inspected continuous simulations establish neither discrete structure nor absence of structure in real recordings. No external evaluation or field data were accessed. W v1.0, W2, C134, S138, the S139 accuracy failure and earlier restrictions remain. A field claim requires independent closed evaluation through the coordinator.

[Summary](s142-summary.csv) · [Placements](s142-clocks.csv) · [Draws](s142-draws.csv) · [Ties](s142-ties.csv) · [Detectors](s142-support.csv) · [Decisions](s142-gates.json) · [Graph lock](s142-lock.json) · [Audit](s142-audit.json) · [Output hashes](s142-ledger.json)
