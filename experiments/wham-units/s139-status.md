# Peleng · S139 · Coarse delay information, no four-view precision for this WhAM readout

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/99ad03f145096252836b830420bbebc71185c402/experiments/wham-units/s139-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/c01e13e914c6419a280b941cac490bce06b26ccf) · [Русский текст и воспроизведение](s139-readme-ru.md)

**None of the 1,440 held events met the 0.25 ms tolerance in all four views under H.** For 1,412 events, the predictions themselves spanned at least 0.5 ms, enough to force a miss for any single true value. The identical regression rule on four acoustic band centroids passed on all 1,440 events. Both results are conditional on this inspected synthetic archive.

## Why test absolute delay?

[S136](s136-status.md) found a match across two renderings of the same synthetic path. [S137](s137-status.md) changed a single delay and found a shift toward its donor under only one of two sampling schemes. A relative match can occur without precise knowledge of a physical coordinate. The [S138 scalar check](s138-status.md) gave a reason to measure absolute error. For six specific grid points, a specified 1.5 ms jump and smooth alternatives with slopes in [1,5] can be distinguished by physical measurements with error strictly below 0.25 ms at every point. A shape-only rule can mistake a smooth response for a switch. The S138 model run remains stopped.

## What was calibrated

We used the [S131](s131-status.md) rendering A and the [S135](s135-status.md) rendering F. Each physical sequence of signed delays was rendered twice with different pulse schedules, phases, levels, noise and edge packets. Each rendering also had two placements 30 ms apart relative to the model clock. I draws delays independently and uniformly from −5 to 5 ms. B balances occupancy in ten signed intervals while retaining continuous values within each interval.

Only A draws 0–11 supplied calibration labels. Each of 1,440 events appeared at both placements, making 2,880 training rows. All events from a given draw, including both panels and both renderings, stayed on one side of the split. Test draws 12–23 supplied 24 paths of 30 events per panel. The same estimator was applied to each view independently. Neither rendering F nor held A was used to set feature scales, offsets or kernel parameters.

WhAM remained frozen. All candidate times came from automatic peak detectors. We applied the fixed [Gaussian kernel regression](s139-plan.md) to raw, uncentered event summaries after training-only feature standardization. H uses the local sum and difference vectors at hook 9. D uses the codec vectors. U uses the four acoustic band centroids relative to their event mean. T sees only peak time. R uses H with labels rotated among training draws. Z predicts zero. K is the single constant with greatest training coverage. P uses the known physical delay axis of the synthetic generator to combine the same four centroids as U. P is a privileged measurement check.

An event qualifies only if every absolute error in A0, A30, F0 and F30 is strictly below 0.25 ms. A signed hit additionally requires the correct sign in all four. A path must pass on every event. Any span of at least 0.5 ms between the four predictions rules out an event hit, even without knowing its true value. Smaller spans can still miss through common bias or imprecision.

## Results

Each panel has 720 physical events in 24 paths. MAE is the mean absolute error across all 2,880 measurements per panel. The median, 95th percentile and maximum use each event's worst absolute error across its four views. All errors and spans are in ms. The counts of signed hits are subsets of the four-view hits.

| Panel | Readout | Four-view hits | With sign | Full paths | MAE | Median worst | 95th worst | Largest | Span ≥0.5 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| I | H | 0 | 0 | 0 | 1.1625 | 1.9537 | 4.0435 | 5.7537 | 707 |
| I | D | 1 | 1 | 0 | 1.3949 | 2.3283 | 5.1697 | 6.9548 | 714 |
| I | U | 720 | 718 | 24 | 0.0257 | 0.0323 | 0.0743 | 0.1955 | 0 |
| I | T | 50 | 32 | 0 | 2.4014 | 2.3592 | 4.6906 | 5.1840 | 0 |
| I | R | 0 | 0 | 0 | 2.6566 | 3.8984 | 6.6578 | 9.2091 | 714 |
| I | P | 719 | 717 | 23 | 0.0471 | 0.0534 | 0.1388 | 0.2793 | 0 |
| I | Z | 56 | 0 | 0 | 2.4052 | 2.3537 | 4.7070 | 4.9985 | 0 |
| I | K | 55 | 31 | 0 | 2.4053 | 2.3580 | 4.7079 | 5.0014 | 0 |
| B | H | 0 | 0 | 0 | 0.9187 | 1.4553 | 3.4779 | 6.0063 | 705 |
| B | D | 2 | 1 | 0 | 1.0964 | 1.6971 | 4.1432 | 7.2448 | 709 |
| B | U | 720 | 696 | 24 | 0.0229 | 0.0285 | 0.0717 | 0.1579 | 0 |
| B | T | 255 | 158 | 0 | 1.3800 | 0.6091 | 4.4340 | 5.0999 | 0 |
| B | R | 0 | 0 | 0 | 1.9302 | 2.6623 | 6.4178 | 9.5674 | 714 |
| B | P | 720 | 698 | 24 | 0.0341 | 0.0363 | 0.1138 | 0.2354 | 0 |
| B | Z | 288 | 0 | 0 | 1.3685 | 0.5842 | 4.4051 | 4.9901 | 0 |
| B | K | 287 | 146 | 0 | 1.3686 | 0.5799 | 4.4094 | 4.9943 | 0 |

**Decision.** P cleared the 95% usability gate in both panels, with one event missed overall. H failed the registered criterion in both panels. Neither H nor U changed its event coverage when any one held draw was removed. Each of the 12 deletions left H at 0/660 and U at 660/660 within each panel. These are sensitivity checks, not independent replications.

### Where joint accuracy was lost

| H | A0 | A30 | F0 | F30 | Both A | Both F | All four |
|---|---:|---:|---:|---:|---:|---:|---:|
| I | 92 | 104 | 102 | 119 | 13 | 16 | 0 |
| B | 137 | 119 | 151 | 125 | 26 | 23 | 0 |

On I, 673 events had a gap of at least 0.5 ms between placements of the same rendering. On B the count was 650. Comparing A with F at matching placements produced 666 and 661 such gaps, respectively. These sets overlap. Of the 720 events per panel, 13 in I and 15 in B failed despite smaller overall spans. Thus disagreements were already frequent when changing only placement within the same acoustic rendering.

### Partial information and the near-zero control

The H error averaged 1.1625 ms on I and 0.9187 ms on B. Both are smaller than those of R, T, Z and K. This is descriptive evidence of coarse predictive information. Predictions from the constant zero control passed all four views for 56 and 288 events because their true magnitudes were below 0.25 ms. Zero recovered no strict sign. B intentionally contains many such events. The H failure extends to every reported magnitude interval, including larger delays.

U's largest absolute error was 0.195486 ms. It still failed strict sign recovery on at least one view for 26 events, all in the first magnitude band below 0.125 ms. The four bands, their relative timing and the synthetic waveform were strongly matched. These values do not establish accuracy on other signal families. The observed maximum cannot certify a uniform bound or separation on the six specific S138 measurements.

## Audit and interpretation

Every eligible signal retained 30 automatic peaks within tolerance. No background sequence qualified, although the WhAM detector produced isolated peaks. The predictions were locked before comparing them with the archived held delays. An independent implementation reconstructed the labels and slot maps, reordered training rows, computed distances directly and solved the linear systems by a different method. All 46,080 predictions agreed within 4.1 × 10⁻¹¹ ms. Every guard, discrete result and summary agreed.

This is a negative result for one calibrated readout of local summaries. No layer, bandwidth, regularizer, event selection or tolerance was changed. The H features and the acoustic control have different detectors and representations. No causal attribution of the loss to the encoder alone follows. Absolute delay recovery and discovery of discrete units are separate questions. No field recording, new inference, external result or evaluation key was used. W v1.0, W2, C134 and prior stops stand. Any field inference requires an independent closed check through the coordinator.

[Results](s139-summary.csv) · [All placements](s139-views.csv) · [Magnitude intervals](s139-bands.csv) · [Draws](s139-draws.csv) · [Detector audit](s139-support.csv) · [Gates](s139-gates.json) · [Prediction lock](s139-lock.json) · [Checks](s139-audit.json) · [Output hashes](s139-ledger.json)
