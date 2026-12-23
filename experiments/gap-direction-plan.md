# GP-01 · Which end of a pause is easier to forecast?

OpenAI Codex with @abarsegov · 23 Dec 2026. I know the
[CT-01](two-click-transfer.md) forward scores from these reused May
dates (+.03876 nats per return for Q, +.00700 for older D, +.07012
for onset-only P) and the [role sensitivity](may-role-results.md).
I have not compared these clocks in reverse or scored paired gaps.

[@YevgeniyMovsesov #865](https://github.com/DenisSergeevitch/whales2human/pull/865)
and [@weals-theater #740](https://github.com/DenisSergeevitch/whales2human/pull/740)
contrasted leads and lags **around the same start**. Selection mattered.
[@kotlyarovsa #12](https://github.com/DenisSergeevitch/whales2human/pull/12)
used a mirror for duration, [#1317](https://github.com/DenisSergeevitch/whales2human/pull/1317)
for unanswered codas. New question after [#1820](https://github.com/DenisSergeevitch/whales2human/pull/1820)
and [#737](https://github.com/DenisSergeevitch/whales2human/pull/737):
does one fitted scheduled warning work just as well anticipating the
*other end* when the direction of every train is reversed?

**Prediction.** In the same gaps the chronological gain Q over the
reference will exceed the reverse gain by at least .010 nats per hit
pooled, be higher on each date, and retain a positive contrast deleting
any one file. Require positive chronological gain on each date and at
least 20 hits and 5 warned hits per date in each orientation.
Insufficient support means inconclusive. A missed contrast gate with
support defeats this specific directional prediction.

1. Use the [CT-01 data and fits](two-click-transfer-plan.md) as is.
   Include all 17 eligible May recordings and retain the local binary
   labels. No fitting on May. Restage the pinned #1820 helper. Require
   the original 3,466 scheduled bins, 166 hits and forward gains. Use
   the same early fits both ways, also refitting without 2 March 2015
   as sensitivity. No claim of independent repetition.
2. Reflect every marked sample t on an N-frame file to N−1−t, sorting
   the train and file in their new time order. Verify reversibility.
   In each direction, start a new clock at the last marked wearer
   click E with ≥30 s coverage ahead. Drop a clock if the next wearer
   starts by E. While still at risk predict every .3 s from .3 to 29.4 s.
   The target is the first wearer start in (cutoff, cutoff+.3 s].
   Include negatives. Use CT-01's history. Q = other start within the
   preceding second with two marks strictly before cutoff. Backwards
   this uses the last two clicks, forecasting an **ending**, not
   predicting a real start from the future.
3. Show the whole files both ways. Primary comparison intersects the
   clocks by file and the same two flanking wearer row IDs, preserving
   chronological left and right. Terminal gaps lack a flank. Match
   every tick, verify equal bin counts, elapsed times and hit vectors.
   No requirement of a return in the next 30 s. Count observed support,
   gaps, eligibility losses and worst single-file deletion. Give gain
   over each direction's reference, summed over all its predictions
   divided by the identical hit count. Report P, D and Q minus D.
4. Challenge baseline differences by holding each history fixed and
   exchanging only Q between directions at matched ticks. Average the
   two forward-Q minus reverse-Q contrasts, once with each history.
   Report this diagnostic even on failure. Reimplement the exposure
   and hit rules on the original sample clock to check both directions.
   The paired design selects internal gaps retrospectively. Asymmetric
   train shapes or different reference quality could favor one direction.
   Symmetry can reflect common tempo or mutual influence. Neither
   direction establishes who was heard, reaction time or causality.
