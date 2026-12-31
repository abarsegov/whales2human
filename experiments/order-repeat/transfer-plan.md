# Transfer a locked S19A opening rule to a different recording panel

FL260 · 31 December 2026 UTC · @abarsegov with Codex.
Earlier FL195 V estimates, #5369 and the repair comparison on
#5358 are known. Use exactly the original unperturbed model, whatever
the second-mark audit shows. No fitting or selection on May.
Earlier OP-02 predicted the direction of change of the first gap on
a listed return. Here the target is the next *role*.
[The 13 May sheets in #5358](https://github.com/wargoblin/whales2human/blob/fb718d4c7201f29011b025680a2ae1879deb1bce/experiments/form-switch/inputs.sha256)
are familiar from other work. They are outside the S19A fitting dates.
Both dates in May 2018 count as a single encounter on the project's
three-day rule. This is a panel transfer diagnostic, no replication.

## Lock models before moving to S04

First reproduce V native history plus marginal typicalities (T),
then T plus the exact local timing flag (TR). Fit both once on
all 86 V cases, equally weighting dates, unit ridge, no intercept
penalty. Use FL195's training queries excluding their own date
from typicality donors. For all May queries use all training dates
weighted equally and *only* S19A donors. Report also the training
prevalence, constant half, G and G plus the repeat bit.
No test labels used in fitting, scaling or donor retrieval.

## What is observed?

Use the 13 pinned complete binary-label worksheets in the #5358
analysis, exactly as its reader maps role 1 to Focal and the other
label to role 2. A role can pool different animals. Treat each file
as a separate stream and section. Use #5369's V eligibility, 2 ms
clearance, 15 ms gap threshold and third click plus .100 s decision.
Require an earlier opening in role 2 and two earlier series with
role 1. Score the first subsequent listed series only if after
decision and no later than anchor onset plus 4.750 s. No response
labels from silence. Use no S19A-only pressure or cross-tag masks on
May. Require a full 30 s of *bracketed* history from the first
listed start in the sheet to the anchor as primary. Report all
otherwise eligible cases separately for truncated-history sensitivity.
Count windows, labels, match variation and eligibility losses.
Independently reconstruct scored opportunities and compare training
and transfer predictions with independent ridge and direct donor
calculations at least for the main comparison.

## Decision

Report date-average Brier losses, T minus TR and the range after
omitting one sheet. Require both dates to have at least five scored
starts, both next roles, at least two matches and two mismatches
per date before interpreting the primary comparison. Require a
.002 or greater aggregate improvement, positive direction on both
dates and after each sheet omission, plus beating prevalence and
a constant half. Failing support means inconclusive even if a
comparison looks large. Do not use the relaxed panel for rescue.
[May catalogue omissions](../../theories/current/missing-codas.md)
and the [role-label warning](../../theories/current/caller-audio.md)
limit claims to annotated order. Repeated animals and missed events
remain possible. No further tuning within this panel.
