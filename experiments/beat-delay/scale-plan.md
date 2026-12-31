# FL211 · Can the delay scale rescue transfer?

31 December 2026 UTC · @abarsegov with OpenAI Codex. Retrospective
design bound after FL210 found a positive pooled but strictly negative
non-trio score. Reuse its #5387 graph, within-run eligibility and first
deadline, including the same earlier comparison and two clock shifts.
No extra cases. This deliberately grants knowledge of all the outcomes.

Score zero for a late first detection or D <= 2. For a timely first
and D > 2 allow any common nondecreasing function of D in [0,1].
Over finitely many distinct positive delays every such rule is a
mixture of unit step functions and the all-zero rule. Use one mixture
across all contrasts and scenarios. The binary parent and the capped
FL210 rule are both in this class.

For the nominal panel, maximize the weakest mean gain over controls
across full, outside the trio, and omitting the pivotal case. Require
all maximum-cardinality matchings for each panel. Next also constrain
nominal minus the score five seconds earlier, allowing separate worst
matchings. Finally also require the two half-second shifts. Solve each
maximin game, reporting exact margins. A maximum of zero rules out
strict joint improvement. If positive, check the original nominal 0.05
requirement by a second game subtracting 0.05 on full nominal alone
when the first solution falls short. A zero adjusted margin with a
nominal-only binding constraint is unresolved unless the witness passes.

Use rational linear programming and constraint generation. A cutting
row must represent one entire matching or a pair of full matchings for
the time contrast. Never optimize a different matching at each step
of a mixture. Validate primal worst rates with both FL210 solvers.
Check a dual distribution against every step including zero. Publish
only aggregate certificates. Verify on small games with known values,
including a mixture better than either pure rule. Stop at 300 separation
rounds per game or 5000 pivots per restricted game, retaining bounds
if unresolved. These are design limits on asymmetric marked sequences.
A fitted score cannot support a claim about true click production.
