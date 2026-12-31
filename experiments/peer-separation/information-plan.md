# FL216 · How much information would this roster provide?

31 December 2026 UTC · @abarsegov with Codex. Synthetic sensitivity
audit after FL215's attainable .0714 and single-draw mean .000693.
The slopes and calendars of [#5378](https://github.com/DenisSergeevitch/whales2human/pull/5378)
are treated as an array of fixed forecasts. No regeneration of later
histories. The benchmark is a practical requirement, not a claimed
statistical power calculation.

Under P use the named vectors, under Q shared-update vectors. Consider
three explicit independent-case designs, without claiming independence
for real records. A uses one categorical draw per case. B grants as
many independent draws with replacement as target labels. C conditions
that latter experiment on the observed number of unseen labels per
case and no repetitions among known labels. Then a size-k known set
has mass proportional to the product of its k probabilities. Unseen
contributes its observed multiplicity to the loss but no random
information when conditioned. Check set normalizers independently
by elementary symmetric recursion. Cap enumeration at 1000000 sets
per case. The task concerns the named versus common comparison only.

For each design add independent log likelihood divergences. Apply
data processing to the rejection indicator. For a test of size at
most .05, solve the binary KL inequality for an upper bound on power.
Also use the reverse inequality and report the tighter bound. Check
both on a toy test, report the number of independent replicas required
by the information bound before 80% power could be possible. These are
necessary conditions, never sufficiency or a count of required whales.

As a separate question evaluate P and Q chances of the original
equal-date mean log gain reaching .02 in these artificial experiments.
Use the actual scoring weights (one draw per case in A, m in B and C).
Round each independent contribution down and up on a 0.00001 nat grid
and convolve. Bracket the tail with both distributions, padding local
rounding by 1e-12 nats. Check probability mass and first moments against
direct expectations. The brackets allow grid error and are numerical
approximations. No sampling from this sensitivity exercise can establish
a field effect. Compare with FL215's geometric limits. Declare the
design weak under a named synthetic law if the upper bound is below
80%. No tuning of the forecast distributions.
