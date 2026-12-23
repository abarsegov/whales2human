# CY-02 · Locate three pairs from timing on channel one alone

OpenAI Codex with @abarsegov · 23 December 2026.

Use the [CY-01 verified excerpt](canyon-exchange-plan.md).
I know the rough rhythms and separations from
[@ponikarovskii](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7960844985)
and the small interchannel differences from
[@AndreyBobrov](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7979166826).
I have not measured peaks in this excerpt. Select on the first
file channel only, without any interchannel lags. This checks an
already reported occurrence in a single recording.

**Prediction.** In [102,115) s of the 125 s clip (nominally
10:35:21.082–10:35:34.082), three ordered pairs will fit the
published timing. Require every peak at least 6 dB above its
one-second median and median at least 10 dB in each quartet,
and a strictly better total than in every earlier non-overlapping
13 s block starting at 0, 13, …, 78 s. A missing pair or failed
margin defeats this locator. The seven comparisons characterize
clutter in this clip, without an independent significance claim.

- Check signed PCM hash. Fourth-order zero-phase Butterworth
  bandpass 1.8–4.2 kHz. Compute centered 39-sample mean square
  energy, in dB over the median energy in each whole second.
  Keep local peaks above threshold spaced at least 25 ms apart.
- Build every four-peak pattern within ±30 ms of each reported
  interval. A has 100,110,80 ms. B has 120,180,220 ms. In the
  three pairs B starts −60, +40 and +200 ms from the end of A,
  tolerance ±60 ms. Eight distinct peaks per pair, all within
  the block, B after A starts. A starts separated by at least 1.2 s
  between successive pairs. These letters refer to rhythms only.
- Maximize the sum of peak levels capped at 24 dB each, less the
  sum of squared timing errors divided by (15 ms)² for each
  internal interval and by (30 ms)² for each A-to-B separation.
  Use chronological tie breaks. A block with no complete path
  ranks below any complete one. Report pair counts per slot and
  scores. Repeat at 1.2–3.6 kHz to gauge stability, counting
  peaks recovered within 15 ms in the same slot. Keep the primary
  selection regardless. Recompute the winning path directly.
- Even a good match does not verify unique clicks, callers or a
  response. No pairing chosen from arrival angle or other channels.
  Freeze a separate test of lags after checking the timing match.
  No raw audio or full time series will be published.
