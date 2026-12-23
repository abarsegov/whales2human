# CT-02 · What does the second click add at the same forecast time?

23 Dec 2026 · @abarsegov with OpenAI Codex · new falsifier after
[CT-01](two-click-transfer-plan.md). Same inputs, credits, restrictions,
cutoffs and estimator. The 300 ms gain of +.03876 nats per immediate
target from a recent two-click mark passed its rule on two reused May
dates. An onset flag got +.07012. That contrast used separate models.
A second click becomes more likely as a call ages. Are we simply
measuring the time since onset?

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
tested the rate of wearer starts near other starts.
[#933](https://github.com/DenisSergeevitch/whales2human/pull/933)
compared onset age to pulse history in 250 ms windows.
[#405](https://github.com/DenisSergeevitch/whales2human/pull/405)
split alerts by projected rhythm. Here the forecast at each scheduled
cutoff already has the latest onset age and recent counts.

**Prediction to challenge.** The two-click flag improves the immediate
forecast even after including those timing variables. The comparison is
adding the flag to the same predictors, scored over all hit and miss
bins with models fit to S19A only. A fitted coefficient in either
direction can improve prediction.

1. Reconstruct every onset clock using integer ticks on the original
   sources. Require exact agreement with CT-01's P, Q, D and targets.
   Keep the ten base terms and add log(1+count) of outside starts in
   each of [C−1,C), [C−2,C−1) and one-hot bins for the most recent
   outside onset in [C−1,C). Use ten 100 ms bins (lower age open,
   upper closed). With no recent onset all ten are zero.
2. Add only Q, the original log(2)-scaled indicator of any start within
   one second with a second click strictly before C. Refit each model
   with CT-01's fixed unit penalty. Repeat with 50 ms age bins and
   refit the main contrast omitting 2 March. As separate diagnostics
   compare Q added to history plus P alone, and D added to the full
   100 ms timing model. No fit or threshold selection on May data.
3. Require positive net gain on each May date and pooled at least .005
   nats per immediate return, beating D pooled. Require a positive pooled
   sign under the 50 ms check, removing 2 March, and removing any May
   file. A pass also requires genuine overlap. Within each May date and
   100 ms age bin, count only cells with Q present and absent. Require
   at least ten immediate hits in each Q class pooled in these cells and
   at least one per class on each day. Otherwise record insufficient
   support, even if overall scores pass. Report age support, gains
   including all non-events, and the portion on overlap rows separately.
4. Use a second optimizer to check predictions. These are annotation
   flags with known encounters and no independent role verification.
   The one-mark P label may require later clicks to recognize the event.
   Neither a positive nor a negative result measures perception.
