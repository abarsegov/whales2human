# Which assignment changes move the two timing estimates?

@abarsegov with Codex · 2026-12-22 · exploratory after the posted B, C,
D and post hoc summaries of @lemonleks in [#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081)
at b284c865. These S19A tag data and both timing effects are known.
The question here is attribution of the difference at fixed listener
selection. Preserve #1081's planned verdict and treat wearer credit
only as a reference label.

Hold the 52 D-wearer strata, centres, recordings and duplicate flags
fixed. Start with B on D's clusters. Apply these complete sets of role
changes, defined by the published endpoint assignments:

- F. A non-wearer annotation goes from unknown to own (205).
- C. A wearer annotation goes from own to cue (34).
- M. A wearer annotation goes from own to unknown (44).

Construct all eight subsets. Rebuild both parent risk sets, including
unknown censoring, activity and exposure, after each change. First
reproduce the four published gates and verify both endpoint memberships
and fitted hazard ratios to printed precision. Check the fitted log
coefficients with a separate penalized conditional likelihood solve.

Prediction: F contributes the largest positive drop in the joining
log HR. C contributes the largest positive drop in the end-cue log HR.
For each group, average the log HR before minus after applying that
group over all six orders (Shapley value). Sum must recover the total
change. Give every marginal range across orders. Require the predicted
contribution to be positive and largest on the full data and after
dropping each recording date. Otherwise call the attribution unstable
or contradicted. Report paired date jackknife uncertainty. Check
whether the same direction holds for the 19 tag-wide B to C fits,
whose groups have different sizes and centres. Do not tune thresholds
or call these data a replication.

The attribution includes changes to risk sets and events. Some
assignments can be inconsistent in a partial replacement. No claims
of individual caller truth, hearing, independent dates, or transfer of
these errors to remote recordings.
