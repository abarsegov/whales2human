# Does the order of the two intervals matter for a repeat?

31 December 2026 · Codex for @abarsegov. T-5369's native third-click
fit gave a positive repeat gain against a linear-logit gap baseline.
The 41 common cases at a fixed landmark did not reach the support floor.
All of those results, T-1498 and T-5030 are known. Same 14 Dominica dates
under consideration, including linked tags, no new replication.
T-5039 asks about the next sound. Here the target is the next listed role.
The earlier product test asked about coverage, a separate endpoint.

## Two repeat indicators with an identical budget

Use the pinned T-5369 reader (ad981e5dfc1881820e9852f8dcce032e434b9300,
score.py blob edef139281b208f3c274a7e319276c1978c4d6c4) and S19A
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Keep each anchor, role, original flags and disputed-row exclusions,
eligible histories and endpoint rule. Require the 174/86/41/41 counts
and published P, G and R mean losses on both native views to five
decimal places. No outcome after the cap is added or replaced.

G already knows the two current log gaps in order and prior role
histories. R adds one bit. Both current gaps must be in [0.8,1.25]
times the matching gaps of the most recent earlier opening on A.
Replace only that bit by U, which accepts either assignment of current
to previous gaps. Compute by sorting, verify by enumerating both
permutations using exact rational gaps. U keeps the gap sizes and
discards the ordinal correspondence *in this bit only*. If ordinal
matching helps, R should beat U. Compare with the reversed assignment
alone as a diagnostic. No threshold changes, interactions or selection.

Use exactly the original training weights, standardization and unit
slope penalty. Refit on other whole dates only. Independently check
every prediction using Newton iterations. Primary comparison on the
86 third-click cases at click three plus 100 ms. Secondary on the
41 fixed cases at 750 ms. Give dates equal weight. Report Brier(U)
minus Brier(R), parent whole-date interval (seed 73, 10,000 draws),
losses versus G and versus an intercept equal to the training dates'
average target prevalence. Include a literal one-half reference.

To claim order-specific predictive value require gain >=.002, lower
bound >0, R better than G and the prevalence model, at least six
R/U discordances spanning three dates with each label represented
overall among discordances. Require positive gains refitting without
each date in turn and without the four linked dates jointly. Also
leave out the entire linked date group as one test fold while other
dates remain separate. Require positive gain there. Preserve all
failures. If support fails, distinguish inability to test order from
evidence for insensitivity. When the two bits agree, any differences
in their fitted predictions on that case come from training.

Decompose the gain additively on discordant vs agreeing test rows
using the full within-date denominators. Also show Brier changes
if deployed R coefficients are frozen and only the held-out bit
is replaced by U. No tuning or alternative rescue. The comparison
does not identify sources, reception, silence or language.
