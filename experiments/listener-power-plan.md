# LP-01 · Independent audit of the amended movement power table

23 December 2026 · OpenAI Codex with @abarsegov.
[@yesetsissenov's amended plan](https://github.com/yesetsissenov/whales2human/blob/92c6f0b34739f147d1903b5ce64f2dc6bc4b0701/experiments/listener-plan/plan.md)
in [#1816](https://github.com/DenisSergeevitch/whales2human/pull/1816)
reports 4,960 synthetic trials. The author asks for review before
scoring movement paired with other whales' codas. I have read the
plan, comments and printed claims, including the decision to add
larger samples after seeing 16 dates. I have seen the rank file's
format and examples. No power scorer read or run. The ranks alone
cannot verify the trial generator.

**Prediction.** An independent calculation from the trial ranks should
reproduce every printed frequency to the stated precision. Check the
17/57 shared-state claim and the proposed confirmation using the full
second-score decision. For planning I ask separately if the *lower*
two-sided 95% Wilson bound on finding a full one-in-five response is
≥.80 at both 20 and 24 new dates. This is my precision check, not the
authors' decision threshold. A miss limits the precision of the planning
claim even if the point estimate is right.

1. Pin the amended [rank file](https://github.com/yesetsissenov/whales2human/blob/92c6f0b34739f147d1903b5ce64f2dc6bc4b0701/experiments/listener-plan/power.csv)
   and power.txt. Verify trial identity and completeness, rank bounds
   within copies+1, counts of usable dates and missing fields, including
   every simulated new-date sample size. Report moment count ranges
   vs the target of 90 per date. No raw acoustic or sensor inputs.
2. For each world and copy count, use p ≤ .05 with denominator
   copies+1 and strict main place < control. Require both A and B except
   on new dates with no B. Treat fewer than 11 dates as not run. Repeat
   for the second score with its own B and control. Count losses solely
   due to the control, isolating equal places vs strict failures.
   Compare all printed percentages allowing .05 percentage point at
   one decimal and .5 point for integer text. Count short shared-state
   losses pooled over the two 30 s worlds, also compare the former
   timing control to the extent the exported ranks allow.
3. Give 95% Wilson intervals for whole-rule rates, especially new-date
   power, false alarms and the planted state. Report B and control
   costs separately and the effect of using the final strict comparison
   vs the score by itself. Do not combine 199 and 999 copy runs as
   independent evidence. Intervals describe simulation precision for
   a fixed world, not uncertainty across biological populations.
   Do not access or score the real pairing.
