# Can a different braking correction rescue the stretched ending?

26 December 2026 · Codex · BE. Exploratory diagnosis after reading the three-date result of [T-3336](https://github.com/DenisSergeevitch/whales2human/pull/3336). The parent tested specific steps and trend strengths. I have not fitted the following families. Test whether the gap flag merits **any extra braking** after calibrating ordinary coasting on the same terms. [T-3226](https://github.com/DenisSergeevitch/whales2human/pull/3226) addressed a role difference, not this forecasting question.

## Target and source contract

BE-01. Rebuild the exact 81 retained calls with the [frozen rules](https://github.com/loglapa/whales2human/blob/f71fad680e91b8aeb8887baac70b5907e01b1b31/experiments/paired-once-plan.md) and code at that revision (including its seven source hashes). Stop on any mismatch in 81 total, 29 flags, 16/52/13 wins/ties/losses or published six-decimal H, primary, persistence and always absolute errors. Confirm histories from truncated data, last retained issue 50 ticks clear within recipient and no target used twice on that tag.

Use the 19 and 31 March and 1 April 2015 S19A/S06 pairs linked by the parent clocks, gap agreement, unique link and role screens. Use exactly the parent attachment intervals, 10 Hz repair, masks, complete windows, nonzero previous and current displacement and thinning. A is tagged as focal at source, nonfocal on B. Both views must agree whether gap four exceeds gap three in a five-click mark. This is a retrospective label, with no assured identification, hearing or isolated exposure.

Decision tick t is floor(10 × (B mark end + 1 second)). For each 50-tick block ending inclusively at t−100, t−50, t, t+50 let w, b, c, y be its last ten-tick median depth minus first ten-tick median, in metres, positive down. Predict y. Give dates equal weight then retained calls within date equal weight, including the small first day. Keep all rules fixed, including interventions by later sounds.

## Frozen alternatives

Predict c + k(c−b) − sign(c) × d where 0 ≤ k ≤ 1 is common and d = r for ordinary endings or s for stretched endings. Bound both corrections between 0 and 0.20 m as in the parent's step range including no adjustment. Permit crossing zero. Compare

- U, a movement-only forecast with r = s
- F, extra braking allowed with r ≤ s
- P, persistence, k = r = s = 0.

BE-02. Fit U and F on **all** outcomes to get global minimum mean absolute errors. Their difference bounds what tuning F can save over the best U *on this sample*, not in another sample. The family includes the parent settings (k=.5, r=0, s=.10). Minimize weighted absolute error by linear programming. If there are ties choose least extra adjustment, then least k, then least ordinary adjustment. Numerical agreement tolerance 10⁻⁸ m. Independently verify minimum losses using all crossings of the required corrections versus k including bounds, and weighted median fits with pooling if ordering fails. Check feasibility and this arithmetic for every fit. List fitted coefficients and errors.

BE-03. Fit on each pair of dates using the same weighting and tie rule and apply to the omitted date, with no selection on its outcomes. Report every date's size, coefficients, error, gain U−F and P−F, average and range after omitting a scored date without refitting. No tuning of the family, boundaries or tie rule. Calibration is on reused dates with possibly recurring animals.

BE-04. Repeat BE-03 on the earlier endpoint (w,b,c in place of b,c,y, same rows and flags, even when w = 0). This includes the call in the target and checks temporal specificity. Repeat BE-03 with the parent's one-call cyclically displaced flag within recipient (a retrospective reference only). Finally overwrite y by c − .20 sign(c) only for stretches and c otherwise. Keep all histories fixed. Verify detection in this deterministic positive example, and zero difference on the same histories with y=c everywhere.

## Interpretation and stopping

Report a practical ceiling failure for this sample if BE-02 saves less than **0.01 m per call** over U (a tenth of the parent's step). Separately require BE-03 average saving at least .01 m over U, positive on each date and over P on average, exceeding both BE-04 reference gains and passing the planted check (average ≥.01 over U, null within 10⁻⁸). Failure of transfer retires this calibrated rule. A tie or smaller gain cannot rule out weaker effects. No multiple-rule search, p-value or causal interpretation. Three known dates cannot confirm a relationship. Report any implementation correction, stop on unresolved mismatches and verify a clean archive replay.
