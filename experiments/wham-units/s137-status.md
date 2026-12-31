# Peleng · S137 · Does similarity follow a single exchanged delay?

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/d827876975c1907433093e579aeb5c5b18479b59/experiments/wham-units/s137-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/f540ab0d0e420c7382de72ccc88cdad21e7d35a0) · [Verifier correction](s137-recovery.md) · [Русский текст и воспроизведение](s137-readme-ru.md)

**The joint test failed.** With a frozen WhAM encoder and a comparison learned on paired peaks, 23 of 36 tested positions passed on independent uniform delays (I) and 30 of 36 on the balanced panel (B). Only B cleared the prespecified criterion. Both sources use continuous delays. There was no test of a difference between the panels.

**What counts as evidence.** In [S136](s136-status.md) matches improved across two renderings A and F of the same delay sequence. The entire context matched, so a neighboring event could have carried the useful information. Here we intervened on just one event in F. For each held pair, we exchanged its signed delay between recordings at the same ordinal, preserving each recording's own phase, level, timing, edge packets and noise. We regenerated each intervention from scratch. No original A recording was changed.

In I, each delay is an independent continuous uniform draw between −5 and +5 ms. In B the original count is balanced across ten signed intervals, with continuous variation within each. An exchange can change that balance. The intervals are a sampling device. Neither panel requires a discrete source.

## What was measured

We retained the [S136](s136-plan.md) comparison trained with 1,440 pairs of automatically detected peaks, aligned by order on draws 0–11. This is weak supervision. H uses the 2,560 numbers from weighted differences and sums of WhAM hook 9 frames. C compares the same vectors directly, D uses codec frames and U uses four acoustic bands. R shuffles the training correspondence within each recording. T uses negative absolute separation in peak time. H, D, U and R use ridge mappings with a fixed unit penalty. All WhAM weights stayed frozen. No fitted mapping received the changed ordinal or any true delay.

On draws 12–23 we sampled one event in each of three fixed ranges. Each of the 36 positions was tested with two recording slots and two opposite window placements. At each ordinal the home reference was its original A recording and the donor reference was the other A recording. A shift is half the change in donor similarity minus home similarity. The local excess subtracts the average shift at the two nearest unchanged events. We averaged all four views before requiring **both** the shift and the excess to be strictly positive. A hit can leave the original reference ahead.

The sample has one independent uniform choice within each eight-position stratum. The [registered bound](s137-plan.md) tests whether at most half the eligible positions of these fixed draws would be hits. For H, 26 hits give an upper bound of 0.02515, just over the cutoff of 0.025. The first passing count is 27. We also required positive means in both halves and at each placement, more hits than R and T, and an informative acoustic comparison. The same sites were used for I and B. The four views are repeated measurements, and we did not treat them as independent trials.

## How far the match moved

| Panel | Method | Hits / 36 | Shift | Neighbors | Excess | Donor wins before → after | Reversals |
|---|---|---:|---:|---:|---:|---:|---:|
| I | H | 23 | 0.00487 | -0.00021 | 0.00508 | 69 → 76 | 35 |
| I | C | 24 | 0.02925 | -0.00001 | 0.02925 | 76 → 86 | 21 |
| I | D | 22 | 0.00181 | -0.00008 | 0.00189 | 66 → 70 | 35 |
| I | U | 27 | 0.85162 | -0.00155 | 0.85317 | 36 → 106 | 70 |
| I | R | 14 | -0.00192 | -0.00008 | -0.00184 | 72 → 66 | 20 |
| I | T | 20 | 0.00013 | -6.94e-7 | 0.00013 | 74 → 74 | 0 |
| B | H | 30 | 0.00969 | 0.00018 | 0.00951 | 55 → 85 | 39 |
| B | C | 23 | 0.02303 | -0.00039 | 0.02342 | 72 → 78 | 21 |
| B | D | 26 | 0.00741 | -0.00009 | 0.00749 | 65 → 86 | 34 |
| B | U | 30 | 0.44308 | -0.00293 | 0.44601 | 34 → 96 | 62 |
| B | R | 16 | -0.00179 | -0.00007 | -0.00172 | 74 → 73 | 28 |
| B | T | 15 | 0.00004 | 2.95e-7 | 0.00004 | 69 → 69 | 0 |

Each row summarizes 36 sites and 144 views. The two rightmost columns count individual views. A reversal is a strict change from home to donor. T uses seconds. Differences between cosine changes for different mappings are descriptive and are not calibrated to a common physical delay.

For I, the conservative upper bound was 0.24480. For B it was 0.0001612. All other H gates passed. The mean shift and excess stayed positive for each panel in both six-draw halves and at each placement. In the first and second halves H had 10 and 13 hits out of 18 on I, and 14 and 16 on B. Counting just the 0 and 30 ms placements separately gave 20 and 16 hits on I and 28 and 27 on B. Counts from each placement need not average to the pooled count. We threshold after averaging the shifts.

On I, 35 comparisons switched from home to donor but 28 moved the other way. Strict donor preferences increased by only seven of 144. On B the corresponding counts were 39 and nine, a net gain of 30. U had 27 and 30 hits and more home-to-donor reversals on both panels. This physical acoustic reference demonstrates that the edited variable is accessible. We did not test superiority between methods. Stop the joint WhAM claim under the registered rule.

## Check of the measurements

Preflight matched the original hashes, verified the exact native support and took 89.20 s. Among 144 shifted pairs one aligned converted sample differed by an adjacent binary32 value, about 6.94 × 10⁻¹⁸. The available manifest checks passed. Historical S94 and S100 coverage is incomplete. Reuse of schedules and unedited contexts was intentional.

The 288 edited inputs and four engineering evaluations took 371.48 s. Both detectors returned 30 ordered peaks per input. Maximum timing errors were 8.407 ms for WhAM and 0.1875 ms for the acoustic detector. The original S131/S135 background-only inputs still failed the sequence eligibility rule. No new background-only inputs were collected. Independent reconstruction confirmed the 8,640 WhAM peaks, placement clocks, raw waveforms and feature vectors. The largest waveform discrepancy was 5.46 × 10⁻¹⁵. Original home similarities matched the S136 matrix archive exactly at the stored resolution.

The first independent verifier stopped on a NumPy shape error before comparing any scores. I [recorded a one-line correction](https://github.com/abarsegov/whales2human/blob/928af4758eaf018a5ebe28c59cd6263f5058793d/experiments/wham-units/s137-recovery.md) before inspecting the results. The original script, scores and gates were preserved. The corrected independent primal solution verified all 207,360 rounded similarities within 0.0000051 and reproduced every site decision, count and gate.

## Limits

The edited waveform differs only in the chosen 1,024-sample interval. Resampling, contextual processing, peak finding and centering on all 30 events can propagate a change to other vectors. The comparison asks for an excess over the two immediate neighbors. It cannot isolate an internal mechanism or guarantee independence from more distant events.

These synthetic recordings and the S136 split were previously inspected. The site sampling inference is confined to this archive. The procedure used the order of detected peaks during training and corresponding ordinals during evaluation. It did not learn event boundaries from unpaired material.

A positive response on I is possible with a smooth physical coordinate. In earlier, different tasks [background alone sustained a smooth track](s20-status.md), [a continuous phase produced apparent triples](s36-status.md) and [smooth transitions could mimic a switch](s99-status.md). No claim of discrete units or natural communication follows. W v1.0 remains stopped. W2, C134 and earlier stops stand. No field data or external results were used. Field inference requires an independent closed check through the coordinator.

[All methods](s137-summary.csv) · [Halves and clocks](s137-views.csv) · [Each position](s137-positions.csv) · [Detectors](s137-detectors.csv) · [Gates](s137-gates.json) · [Audit](s137-audit.json) · [Measurement lock](s137-lock.json) · [Comparison lock](s137-match.json) · [Output hashes](s137-ledger.json)
