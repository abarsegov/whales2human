# How large a planted rate difference could the ADEON rule detect?

21 December 2026 UTC. Companion to [the rate plan](adeon-rate-plan.md).
The direction study [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060)
and a [different pace study in Norway](https://github.com/DenisSergeevitch/whales2human/pull/1064)
raise the question of sensitivity with few dates. This plan is
additional to the original, written while extracting #1060's
acoustic tracks, before scoring the new rate forecast. It does not
change the primary rule. Retain even an unfavorable calibration.

1. Use the original selected events, histories, incident cue
   counts, ordered dates and observed B outcomes. No new recordings
   or threshold changes. If the primary coverage floor fails,
   the complete rule always fails. Still report sensitivity
   conditional on the predictive criteria alone when estimable.
2. Generate 200 synthetic assignments. Independently shift the
   binary A label series circularly within each date, using Python
   Random(10642026), replicate-major then date-major, sorted, offset
   uniform including zero. Preserve dates with no within-date
   variation. Each assignment breaks alignment but preserves
   cue frequencies and coarse ordering. Use the same assignments
   for each strength.
3. Add log(1+f) to log(1+N_B) on assigned accelerations only,
   for f = 0, 0.10, 0.25, 0.50 and 1.00. This multiplies
   one plus the count, even at zero. It is an idealized
   continuous shift of the forecast target after detection,
   not simulated whale audio, track changes or integer clicks.
4. Re-evaluate the frozen ridge comparison, sign, both site
   gains, majority of dates, all leave-one-date deletions with
   refits and the 999 alignment controls against each shifted
   response. For each assignment use the original offset stream
   from Random(10602026), applied relative to its assigned labels.
   A failed necessary condition can short-circuit later gates.
   Verify any batched ridge and rotation implementation against
   direct fits including at least one complete 999-draw comparison.
5. Record counts satisfying the gain, the non-rotation criteria
   jointly and the full prediction rule. Use 80% at f = 0.25 as
   a target for sensitivity to a substantial change, and report
   the first tested strength reaching that threshold, if any.
   Include binomial Monte Carlo uncertainty. A high rate at zero
   or low sensitivity argues for caution. These simulations
   condition on existing tracks and a single set of outcomes.
   Calibration cannot turn a failed prediction into a success.
