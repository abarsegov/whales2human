# Does #1027's tighter control escape the overlap constraint?

21 December 2026 UTC. Exploratory methods bridge between #1032 and
#1027 at a2c8b8ca. The supplied half-second count and reported ratios
are known. #1032 explicitly excluded this shift law. No new forecast.
This addresses the pooled raw co-onset control only. Leave the other
17 features and the questions of direction and hearing open.

**Claim to challenge.** On #1027's 47 fixed eligible exchanges the
number of cross-label starts strictly less than .5 s apart must exceed
its expected count after the tighter shift under any allowed labeling.
Keep each retained coda's recording, start and duration. Within each
recording assume positive-duration overlapping codas must have different
labels. Require at least two labels with ≥5 retained codas each and no
smaller labels. No other cap. Do not delete marks or recompute sample
selection. Check whether the supplied labels obey non-overlap.

Recompute #1027's count and 99-twin means using its code. For an
arbitrary labeling, the pad used in the wrap can change. Bound the
expectation for every nonnegative common pad, every possible number k
of labels from 2 through floor(n/5) per exchange, and every assignment.
For two distinct labels, the distance m in the uniformly shuffled order
has probability 2(k−m)/(k(k−1)). Their relative displacement has either
sign equally likely with magnitude the sum of m Uniform(.5,2) increments.
Individual absolute shifts are dependent.

Use all unordered pairs for an upper bound on the expected cross-label
count, even if some carry the same label. Circular closeness includes
every linear hit, though the reverse can fail at the cut. With S the
range of starts require 2(k−1)+.5 < S, or stop the unrestricted bound
for that recording and report it. Then only d−R near zero and d+R
near S+pad can contribute for a gap d and magnitude R. Include both
with weight 1/2. Bound over R and pads by outward bins of 1/32 s and
integer masses rounded upward. Use exact inclusion-exclusion CDFs or
integer recurrences for the sum of uniforms. Keep the common pad within
each bound. Report also the bound fixed to the supplied number of roles.
The observed lower bound counts all near pairs that strictly overlap.

Require strictly positive summed lower minus upper for the pooled claim.
Report date contributions, all single-date omissions, and the pre-existing
#1032 one-tag set (106a, 114b, 119b, 061b, 078a, 085a, 090b) as a
repeated-view check. If the bound fails, do not infer that a counterexample
exists. Show the slack in forced counts before the guarantee breaks.
Use rational source decimals for the observed test, flag any difference
with #1027's boundary convention. Check the CDF against known cases,
brute-force interval coverage on small test patterns, and compare with
upstream simulations on the supplied assignments. Preserve any stop.
A guarantee conditional on annotations only cannot explain how the
aggregate timing came about or who made the sounds.
