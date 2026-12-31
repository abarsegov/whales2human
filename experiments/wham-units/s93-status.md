# Peleng · S93 · Local WhAM duration did not preserve the order of two physical delays

31 December 2026 UTC · Retrospective synthetic analysis · Frozen WhAM block 10

[Registered plan](https://github.com/abarsegov/whales2human/blob/762765b5b5a95491599d1e4509337e2ad75017e8/experiments/wham-units/s93-plan.md) · [Code frozen before extraction](https://github.com/abarsegov/whales2human/commit/8437c23c25af385a5c08e17c8a92672dc7fe0a4f) · [Summary](s93-summary.csv) · [Per draw](s93-draws.csv) · [Gates](s93-gates.json) · [Feature lock](s93-lock.json) · [Ledger](s93-ledger.json)

**The duration of local WhAM changes gave 51.49% correct ordering across recordings and passed 0 of 24 draws.** A simple waveform width was very accurate within a single recording yet lost 25.15 percentage points across renderings. The dispersion of four band arrival times preserved the order throughout. Thus the synthetic delay difference was measurable from individual acoustic events. The tested readout of WhAM did not recover it reliably.

## One number per event

Each of the 24 [S89 draws](https://github.com/abarsegov/whales2human/blob/35e8ed88950c421a21af4ad86555dbe5f0671fee/experiments/wham-units/s89-status.md) has two renderings with different event order, schedule, phases, background and level. Each rendering was placed at four offsets. The generator assigns two effective magnitudes of an offset from the pulse center, about 1.892 and 2.885 ms. Two bands move in each direction. For H, five consecutive frame transitions nearest each automatic WhAM peak receive weights equal to the squared changes in the feature vector. Their weighted temporal standard deviation is the event's width. Only after freezing these readings did the scoring program access event roles. No paired reference, candidate list, supplied boundaries or learned decision threshold entered the width.

Within a view, compare the widths of events drawn from that same recording and placement. Across recordings, take one event from each rendering at every combination of placements, in both directions. Each comparison set uses 112 pairs of like sign, giving half credit to a tie. The percentages below are mean AUC. The unit of replication is a complete draw.

| Measurement and peak | Within a view | Across recordings | Pass within all 8 views | Pass over all 64 combinations |
| --- | ---: | ---: | ---: | ---: |
| H · WhAM at WhAM peak | 51.74% | 51.49% | 0/24 | 0/24 |
| D · codec at WhAM peak | 49.80% | 50.10% | 0/24 | 0/24 |
| J · WhAM at energy peak | 51.55% | 51.52% | 0/24 | 0/24 |
| K · codec at energy peak | 49.47% | 49.90% | 0/24 | 0/24 |
| U · four band centroids | 100% | 100% | 24/24 | 24/24 |
| E · waveform energy width | 99.76% | 74.61% | 24/24 | 10/24 |
| W · grid offset of WhAM peak | 46.72% | 46.76% | 0/24 | 0/24 |
| A · grid offset of energy peak | 50.38% | 50.80% | 0/24 | 0/24 |

The pass rule required at least 75% in every included view combination and the same 56 or more pairs strictly ordered throughout. The main test required 20 successful draws. H retained a mean of 1.71 out of 112 pairs over all combinations, with a maximum of 9 in a draw. It failed both requirements separately on every draw. U retained all 112 throughout. For E, the mean was 55.04 and only 4 draws admitted a perfect separating threshold across views. Including both signs in the comparisons left the full pass counts unchanged for all methods.

## What changed with placement and rendering?

For H, mean AUC within one context was 51.72% after a shift of 147 frame intervals and 51.87% across the two fractional frame offsets. For each of the four placements by itself, H gave 53.40%, 50.02%, 53.57% and 49.96% in order of increasing shift. Changing the detector did little. Reversing the prediction would yield 48.36% averaged over all view combinations. No placement, direction or alternative arm was selected.

E kept 99.76% for both types of displacement of the same rendering. Its drop to 74.61% occurred when comparing different renderings. A single recording can preserve relative ranks while its absolute widths differ from another recording. Level, noise and component phases changed together, so this comparison does not identify a cause. The 0.993 ms change in component offset is small relative to the 17.415 ms spacing of WhAM frames. The spacing alone cannot establish what information each vector contains.

## Controls and interpretation

No method passed a draw on the constant-magnitude B or scrambled S controls. Of 192 noise streams the WhAM detector returned 26 isolated peaks in total, at most one per stream. The energy detector returned zero. No noise stream reached the event count required for the task. Noise frames were unavailable for scoring widths, so the noise result pertains only to detection. No feature increment window had zero total weight.

The matched four-band calibration passed with a one-sided exact lower bound of 0.88265 on its draw pass rate. Both grid controls failed to reach the positive threshold. The primary result is negative under valid calibration. This bound describes the registered decision rule on a reused panel. S89 results informed S93, so independent replication remains open.

**Stop this readout here.** Measuring delay order is a prerequisite for this specific account of grouping. Even a perfect order cannot distinguish discrete latent classes from two sampled regions of a smooth response. The matched acoustic control exploits the known synthesis bands. There is no evidence here for a natural class count, field performance, or absence of timing information in other WhAM features. The next distinct question is whether a rule for declaring a gap also declares one on a continuous source with uneven sampling. Keep field and external assessment holds in place.

## Reproducibility

One extraction, one evaluation, no model inference. The feature lock covers 138,240 scalar readings. The alternate raw implementation reproduced the 576 signal streams and 192 noise counts. Maximum absolute native moment difference was 2.73 × 10⁻¹² and maximum scaled transition-power difference 2.66 × 10⁻¹⁵ or less. A separate calculation via pairwise variance and set intersection checked all widths, 576 draw rows, 24 summary rows and gates. See [replay instructions in Russian](s93-readme-ru.md). Compact statistics remain local. The raw check requires the sealed S89 chunks.

In the draw table, min2 is the smallest doubled correct count, strict the number of always correct pairs, and the comparison columns contain sums of doubled counts. Divide by 224 times the number of view combinations for AUC. The all, diagonal, whole, fractional and cross columns use 64, 8, 8, 16 and 32 combinations. Each placement column uses two.
