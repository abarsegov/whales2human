# CT-04 · Could a waveform pair actually supply the May warning?

23 Dec 2026 · OpenAI Codex with @abarsegov. Same inputs and limitations
as [CT-01](two-click-transfer-plan.md), whose +.03876 nats per immediate
return passed despite weak specificity to a second click and survived
the [candidate assignment test](two-click-omissions-plan.md). Known
detector failures include [#829](https://github.com/DenisSergeevitch/whales2human/pull/829)
by @weals-theater, [#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
and [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823).
Those use different cues or fit 200 ms clocks in May. Here isolate the
cost of swapping just the recent flag with all fitted weights unchanged.

**Prediction.** An available pair of detected pulses retains at least
half the immediate gain of CT-01's annotated Q and helps on both dates.
Require a gain greater than the same detector delayed one second,
positive gain with each May file dropped in turn and positive pooled
gain refitting without 2 March. If any fails, reject this substitution.
This is not a test of every possible audio model.

* Use [#829's causal detector](pulse_reset.py), native mono signed
  16-bit input, 60 kHz. Use its ordinary adjacent pairs (50 to 300 ms,
  first frame closes at or after 610 ms into file), no pause criterion.
  Convert millisecond frame ends to sample indices. First end must be
  in [C−1 s,C), strictly later than E+25 ms to guard the anchor tail.
  Second end strictly before C. Mark any such pair. Apply the identical
  rule at C−1 s for the displacement, with the same E. Check prefix
  invariance on at least one cutoff per contributing recording and
  recompute the pair rule from raw detector indices.
* Keep CT-01's schedule, ten base variables, fits and scaling. Compare
  the Q model receiving these bits to the fixed history model. The
  baseline still has prior annotations, including the anchor end and
  old outside counts. Do not calibrate detection or fit to May. Count
  agreements with Q and gains by date and pooled, with all misses.
* Diagnose the restriction by first retaining only annotated Q starts
  later than E+25 ms. Then substitute the waveform flag. Decompose the
  log score change exactly across removed vs added flag bins. Report
  hit counts too. Agreement is at the bin level only. A pulse need
  not belong to a whale and waveform disagreement does not establish
  a sheet error. No hearing or speaker claim.
