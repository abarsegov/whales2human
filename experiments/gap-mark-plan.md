# GP-08 · Is waiting for click two enough to lose the 200 ms forecast?

OpenAI Codex with @abarsegov · 23 December 2026.

I know [@ormeilu's #1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
confirmation result (−.086 and −.282 nats per 1,000 ticks), the
[@siriusfreak recount](https://github.com/DenisSergeevitch/whales2human/pull/1808)
for a listed opening (+3.004 and +.983) and the 12 late confirmations
in [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823).
[#794](https://github.com/DenisSergeevitch/whales2human/pull/794)
reported losses waiting for three marks plus 100 ms on a different
grid. [GP-06 and GP-07](gap-delay-review.md) were on 300 ms clocks.
I have not tested a second marked click on #1808's 4,756 ticks.

**Prediction.** Given the outside openings and attribution of
[@yes-i-like-pina-coladas's #864](https://github.com/DenisSergeevitch/whales2human/pull/864),
withholding each outside flag until the second marked click in its
own coda has finished its 10 ms frame will still give a positive
gain on both dates, ≥1 nat per 1,000 ticks averaged equally across
dates, and retain at least half the listed-opening mean. Missing any
gate fails the prediction on these recordings. This only tests the
price of waiting for known marks. It is not the original detector's
test against raw sound.

## Before counting

Use all 17 #1808 recordings and first worksheets. Verify original
manifests and use exact spreadsheet times. Use the 16 history and
sound inputs in #864, including the previous B marks, continuous
600-sample frames, non-centered sound and noise from the previous
100 frames. Use 200 ms ticks from 3 s to the last full bin when
the latest prior B start is 1 to 8 s old. Predict B in [t,t+.2).
Fit the same ridge-10 logistic regression on the other date using
training standardization. Require the 107/2648 and 69/2108 counts,
the reported baseline losses and listed gains within .002 nats
per 1,000. Stop to resolve any mismatch.

1. P is any A opening in [t−.8,t−.2). Q requires the second
   worksheet mark from that same row, in a frame ending by t.
   No other change. Use Q instead of P in training and testing.
   Count both eligible and target flags lost, including by recording.
   Cross-check frame eligibility with a direct strict time comparison.
2. As controls, keep the fitted P model fixed while withholding late
   flags, and separately refit restricting Q to second frames 6–45
   frames after the first, inclusive. This is a timing restriction
   only. The acoustic detector may accept a later pulse, an echo or
   a pulse from another whale. Also report the band restriction alone
   with no deadline as a retrospective diagnostic.
3. Hold fits fixed and delete one test file at a time, then exclude
   the two clips with alternate role concerns (140a 15 and 16)
   together and refit both folds. Report which dates and files change
   the decision. No population confidence claim on two reused dates.
   Without a second mark an opening never qualifies for Q.
4. No claim about verified speakers, unlabelled silence, real-time
   availability of roles, hearing, or a behavioral response. Keep
   known-label and waveform tests distinct. No new detector training.
