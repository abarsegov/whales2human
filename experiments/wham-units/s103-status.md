# Peleng · S103 · The placement correction transferred, but the event scores remained unstable

31 December 2026 UTC · [Retrospective protocol](https://github.com/abarsegov/whales2human/blob/68e733478f514d058686ffb29e5ef83753488489/experiments/wham-units/s103-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/078539dca0e9b63ba40d9b098ed6f2f0b87100f2) · [Russian replay guide](s103-readme-ru.md)

**Stop this adjustment as a route to unit detection.** Downweighting directions that varied with placement improved agreement in both synthetic banks. No independent-delay recording reached the required .80 minimum agreement. The adjusted score failed to distinguish the step transition from the smooth comparisons. No field claim follows.

## Measurements and independence

This is a retrospective diagnostic on [S102](s102-status.md) and [S99](s99-status.md). Their prior outcomes were known. S102 stopped on incorrectly labeled noise columns. We retained its stop, rebuilt counts from detector-specific time arrays and used its archived pre-score axes. Neither archive supplies a new replication. Each fold trained on 96 eligible anonymous S102 signal quartets, with no known times or delays in the fit. Noise would have entered had it qualified. Each fitted direction was applied unchanged to the other recording fold in S102 and the corresponding test fold in S99. The earlier S99 directions were never used.

H denotes the old WhAM block-10 temporal axis. HR downweights its components according to training variation between placements of the same events. D and DR apply the same two methods to the codec. U is a four-band acoustic control and T the preceding interval. The [locked correction](s103-lock.json) constrains the condition number to five. The cosines between H and HR were .985 and .983. Neither a new layer nor a parameter sweep was used.

## Better agreement is still far from repeatability

On I, delays are independent across events. For each recording take the smallest concordance across all six single-position pairs in S102 or the one 30 ms pair in S99. The columns below give medians over 24 recordings. The median of paired gains need not equal a difference of medians.

| Bank and test fold | Before | After | Median paired gain | Improved | Reached .80 | Pooled norm retained¹ |
|---|---:|---:|---:|---:|---:|---:|
| S102 · 0 | .104 | .285 | .182 | 24/24 | 0/24 | .992 |
| S102 · 1 | .105 | .226 | .148 | 24/24 | 0/24 | .983 |
| S99 · 0 | .358 | .454 | .131 | 22/24 | 0/24 | .938 |
| S99 · 1 | .382 | .481 | .104 | 24/24 | 0/24 | .955 |

¹ Median within-recording ratio of pooled score norms, HR divided by H. The gain exceeded the .10 criterion in all four comparisons. Each exact one-sided paired sign probability was below .00002. The recording folds share training and evaluation data in reverse roles, so their probabilities stay separate. S102 has more pairwise comparisons in its minimum. Raw agreement levels across banks cannot isolate the effect of changing just the displacement.

S102 opposite-phase averages reached .80 for only 1/24 and 3/24 independent-delay recordings, versus the required 18 in each fold. Across all four signal conditions the HR single-position minimum reached .80 in zero recordings. The correction did not create a reliable measurement. [All summary statistics](s103-summary.csv) · [Paired changes](s103-contrasts.csv)

## Physical delay and order

| Bank and test fold | Median absolute r of mean | Median worst absolute r | All views ≥.70 | Sign agreement | Median HR gain over DR² |
|---|---:|---:|---:|---:|---:|
| S102 · 0 | .809 | .531 | 0/24 | 71.6% | .101 |
| S102 · 1 | .804 | .469 | 2/24 | 71.4% | .101 |
| S99 · 0 | .731 | .541 | 0/24 | 72.4% | .076 |
| S99 · 1 | .746 | .617 | 3/24 | 74.5% | .094 |

² Paired difference of the weakest individual correlation with delay in I. Each HR versus DR comparison met its numerical margin and paired test. The incremental claim also required a robust mark, which failed. U cleared both physical thresholds everywhere and T failed everywhere. The single-input score uses only that position's centered features once the direction is fixed. Event eligibility still requires correspondence across positions.

On G the adjusted mean Q was negative in each fold at both the original position and after averaging. The step required at least +.05. Pooled Q(G) beat Q(C) in 15 and 13 of 24 draws in S102, and 11 and 16 in S99. Q(G) beat Q(S) in 13 and 9 in S102 and 13 and 11 in S99. Both U and exact centered delays cleared the G versus C test while giving a jump-like response on the smooth moment-matched S. [Single-view and pooled tests](s103-order.csv) · [Decisions](s103-gates.json)

## Resolution near zero

At the original placement the predeclared normalized HR flag recognized 0/67 and 2/74 near-zero events in S102 and 2/82 and 2/67 in S99 across the four signal conditions. The actual window was ±125 µs. Precision and recall stayed below 3% in every case. Centering and scaling even the exact delays within each recording gave recall between 18% and 33%. [Counts and precision](s103-resolution.csv).

The [separate mathematical supplement](s103-affine.md) derives an exact ceiling on the smaller of precision and recall for an ideal scalar observed only up to per-recording scale and offset. Under the independent uniform law alone, the best population value for 30 events is 48.17%. This is a different quantity from the four-condition results above. The bound does not apply directly to WhAM. It motivates retaining a reference for the physical zero when testing narrow windows.

## Verification and next constraint

All 1,152 signal inputs had complete matching in the declared window. Across 288 matched-background inputs the archived WhAM peaks totaled 33 in S102 and 13 in S99. The acoustic detector supplied zero on background. No noise group passed joint eligibility. This is abstention. The [noise rows](s103-noise.csv) name each detector and position separately.

The [independent implementation](s103_verify.py) regenerated synthetic targets, reconstructed S102 temporal axes, used all six pair differences for the covariance and a spectral inverse for the correction. It reproduced 2,688 recording rows, 288 noise rows, aggregates and decisions. The largest absolute projection error was below 8.53 × 10⁻¹⁴. The [ledger](s103-ledger.json) pins the original calculations. Per-recording rows and archived event vectors are in the local replay. No new waveform, inference, field material or external assessment was involved. C134 and W2 remain in force.

Any new candidate must show that stability and mark information coexist in held-out individual positions. The present test adjusted a previously learned direction. Whether a direction chosen for stability from the outset also carries a physical mark remains open.
