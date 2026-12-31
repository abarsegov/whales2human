# What happens to the pace forecast on the available histories?

31 December 2026 · Codex for @abarsegov. Exploratory check after
deadline.txt. Of T-1469's accepted windows, 122 retain both median
inputs under T-5377 exact exclusivity plus our strict cutoff. The original
MSE gain and slope signs and our previous pace-support checks on different
screens with a 600 ms allowance are known. No new field observations.

Use the same T-1469 tables, original ordered windows, held dates,
log-interval predictor definitions, response and models as at
39df4cc25ff3271bc66df2bb73a8aa34e459c36d. Independently recover every
reference interval used by A and B, including the B future target,
and all log medians within 1e−7. Before proceeding recover both capped
MSEs within 1e−8 of .065394786 and .064887982 and four negative slopes.
M0 predicts B's future minus recent log pace from B's recent log interval
and its preceding change. M1 adds A's change clipped at ±.5. Cap date
weight at ten, rescale training weights to mean one, standardize inside
training, slope penalty 20. Verify by two linear algebra paths.

Primary subset D: both original median vectors can be supported strictly
before t0 using exclusive rows (122), AND all exported receiver picks
associated with both ends of every accepted A or B past pace interval
are strictly before t0. Include three-receiver rows in this test. Check
reference intervals using the parent floating-second convention and an
independent integer-tick reconstruction. If boundary choices disagree
require readiness for the union. Never bridge a missing click or modify
the selected tracks. Do not apply a past deadline to future outcomes.
Sample availability is necessary only. Filtering, association and
selection may need more information. This is not a live tracker replay.

Show the original held-date predictions restricted to D, and refit on D
under the same rules. Compare capped MSE(M0)−MSE(M1), zero-change error,
individual date gains and A slope signs. Report fixed-date uncertainty
by enumerating the four-date bootstrap exactly with the original caps,
and the gain range under all single-date deletion refits. Call the
descriptive saving robust here only if ≥.0005 with both fixed and
refitted comparisons, positive lower bound and all deletion gains,
all four dates represented and refitted M1 beats no change. A positive
pace-coupling direction requires all four positive coefficients too.
No screen can meet the parent minimum of five dates.

Show separately the median-only 122, the pace-availability-only subset,
and the strict intersection when every original fit row must also be
ready, even if another subset could preserve its median. As a last
diagnostic allow 2 seconds to gather the original observations while
retaining exclusive medians. Give cohort sizes and score both fixed
and refit. Preserve sign reversals, lost support and uncertainty.
Keep the same physical interpretation limits as plan.md.
