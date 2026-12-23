# CT-05 · Can recalibration rescue the waveform flag?

23 Dec 2026 · OpenAI Codex with @abarsegov. After
[CT-04](two-click-sound-plan.md) on the same reused May data,
following [#829](https://github.com/DenisSergeevitch/whales2human/pull/829)
and [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808).
The direct swap worsened log loss by .25342 nats per immediate target.
It flagged 2,600 bins where the annotation rule flagged only 220.
The weight learned on marked pairs may be too strong for these common
waveform detections. The overlap counts, hits and separate date results
of the direct swap are already known. No recalibration scores seen.

**Rescue rule.** Learn one intercept for each detector value on the
other May date. Require an incremental gain of at least half the
original .038762508 nats per target over a single intercept learned on
the same training date. Require positive gain on both held-out dates,
positive pooled gain after each single test-file deletion at fixed fits
and a pooled gain greater than for the same one-second-older flag
calibrated identically. Any failure rejects this calibration rescue.

1. Keep CT-04's clocks and detected pair, same assumptions and credits.
   Primary offset is the S19A Q model's logit with its Q term removed.
   Recompute the comparison on the S19A history-only logits as a
   sensitivity check. For each training stratum solve for a logit
   shift such that the sum of probabilities equals the observed number
   of returns. Require both outcomes for each fitted stratum or report
   that contrast unsupported. No tuning. Score all held-out bins.
2. Compare with an optimistic same-day calculation. On each test date
   separately maximize log likelihood over a single constant shift
   and over one shift per bit value. Compare the two maxima. The
   second is a ceiling for the fit of this binary correction with
   fixed offsets. The difference bounds improvement over the **best**
   single shift. It need not bound a comparison with a poorly calibrated
   transferred single shift.
3. For each date also bound the gain over the original unmodified S19A
   history score using the optimally shifted pair. Report the same
   calculation with the original annotation flag. Check the maxima by
   matching gradients and a separate numerical solver. Neither a fitted
   ceiling nor transfer across two reused days estimates performance in
   a new encounter. No claim about other detectors or receipt.
