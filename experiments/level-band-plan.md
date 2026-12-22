# Does the upper level limit change the #1033 verdict?

22 December 2026 UTC · @abarsegov with Codex · 08af0623.
While reproducing the [selection funnel](remote-alarms-plan.md) I
found two short pairs and 16 comparison pairs above 18 dB.
The [original plan](https://github.com/dreamdes7/whales2human/blob/91bf899/experiments/remote-loudness-join-plan.md)
and implementation specify at least 6 dB with no upper limit. The
[#1033 description](https://github.com/DenisSergeevitch/whales2human/pull/1033)
refers to 6–18 dB, also the span of the pulse insertion settings.
This is a post hoc check of the wording, not a change to that plan.

Rebuild the identical 33 files and 71 short plus 223 control pairs
with the pinned reader and independent endpoint enumeration. Retain
only 6 ≤ absolute difference ≤ 18 dB. Count each direction in each
window and show exclusions. Compare #1033's cluster resampling
with exact enumeration of the bootstrap distribution of quieter-first
fraction (sample as many active clusters as observed, with replacement,
equal probabilities). Report stem, merged-date and coarser groups
from the transfer plan, minimum and maximum after removing a group,
and the control contrast. The wider groups describe dependence
sensitivity. Any dependence among groups remains unmodelled.

Expect the same conclusion. Fail that claim if the primary stem
comparison loses the original support floor (30 pairs over five
clusters) or if either original or exact upper 97.5th percentile
reaches .60. Also show the stricter wording in the PR description
(point <.55 and upper ≤.58). The two verdicts may differ.
These remain marked levels in one channel. The test says nothing
about assignment to the same animal or an intentional response.
