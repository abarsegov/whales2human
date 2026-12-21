# More entries by the original role, or more joins at those entries?

21 December 2026 UTC. Follow-up after a positive exploratory split.
For #1034's 150 vs 2,985 indices, 20 vs 220 have their first pairing
change into an index-first pair meeting the earlier timing and role rule.
Expected 12.246766. The role initiating that new pair is the same
as the index role. Does it simply supply more chances for a join?

Keep 2afe957b's exact S01 block and greedy flags. A chance is a
subsequent coda k among positions j+1 through j+4 excluding block
final, on the original role and REC, strictly after the index end,
with **every** flag from j through k−1 solo. Do not use k's flag to
decide that k is a chance. Multiple such positions can contribute.
It is a hit if the immediate following row is within two seconds,
on the same recording and a different label, starting at least .25 s
after the index final click. Require exact recovery of the 20 and 220
hits, with no more than one hit per index. Comparison counts exclude
labels in the original notebook window. This design is retrospective.

Within each position × flag stratum let A be the number of chances,
H the number of hits, and n the number of eligible indices. Subscript
1 denotes ornamented. Sum over strata. E0 = sum H n1/n is 12.246766.
E1 = sum H A1/A instead holds fixed how many chances each side has.
Exactly partition H1−E0 into E1−E0 (opportunity mix) and H1−E1
(different hit rates). Split the ratio A1/A also by the ordinal offset
k−j for the principal estimate E2, keeping the original E0. Single-sided
strata contribute no adjusted residual. Show the number of supported
ornament opportunities and both raw rates. No independent Bernoulli
test because windows and first codas may repeat.

Retain the interpretation that more joins per opportunity explain
a substantial part only if H1−E2 exceeds half the initial surplus,
at least 80% of exposed chances have control support, the adjusted
residual stays positive on both date splits and after omitting each
date, and positives survive adding date to the strata, one tag per
date and restricting to k=j+1 (a unique next opportunity). Report
sensitivity to requiring ≥250 ms between k and its follower, to
keeping only the nearest eligible index per k regardless of label,
and to including all unmarked indices in eligible blocks. Report
the observed count minus the mean rate over controls of supported
strata, and leave-one-date variation. Check risk membership independently
using consecutive gaps, and identify any discordance with the prior
script. Do not select a better endpoint. No claim of hearing or of
which whale initiates a biological response.
