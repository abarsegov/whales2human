# Can within-listener overlap screen out unreliable listeners?

2026-12-22 UTC · exploratory follow-up to [#1081](https://github.com/DenisSergeevitch/whales2human/pull/1081)
and [our role decomposition](listener-errors.md). Known before this test:
the 52 D-wearer listeners have 205 other calls assigned to the putative
wearer, and assignment changes reduce the fitted joining contrast.
[S04](https://github.com/DenisSergeevitch/whales2human/pull/1056)
already motivated a check for conflicts. Does a screen that uses no
wearer labels help on the S19A tag data? No reserved sample or new
animal identity claims. Do not score remote recordings here.

1. Recreate the 94 D-all listeners including all voices in a cluster.
   Before using labels for evaluation, mark a listener if two of its
   own complete codas overlap for >100 ms with ≥2 clicks of each in
   the closed shared span, every cross-coda separation and every
   adjacent gap >15 ms. Exclude possible copies with the same count
   and all corresponding gaps within 2 ms. Check with an independent
   pair implementation. Also report simple positive duration overlap.
   Use original annotations, no audio threshold. Keep original fits,
   detector flags, listener centres and role definitions.
2. Drop the entire marked listener, never choose a winning caller or
   excise a particular response. Report label mixtures in the marked
   pairs, and D-all coverage and fits before and after. An other-only
   listener could be a real other whale. Do not score its identity.
3. Evaluate on the fixed 52 D-wearer listeners of #1081 (label-selected,
   ≥half assigned own calls wearer). For practical value require all
   three, overall and after dropping each recording date together.
   Recover ≥50% of 205 other-as-own assignments by setting them aside,
   retain ≥75% of wearer-as-own, and at least halve the absolute log
   joining HR gap between D and B on the **same retained listeners**
   versus their initial gap. Recompute denominators for each deletion.
   Missing comparisons are inconclusive. Show HR after ends as a
   secondary check. Calculate the change in B from selection separately.
4. For opportunity bias compare discarded other-as-own counts against
   the expected count if marking as many listeners within own-count
   bands 8–15, 16–31, 32–63, 64+ and, separately, date × band. Print
   how many listeners are actually exchangeable across marked status.
   Descriptive benchmark only. Repeat with the simple screen.
5. Require exact parent memberships, the previous full fit anchors,
   and agreement of both optimizers on full retained fits. Refit on
   date omissions. Dates (including overlapping views) are the
   sensitivity units. Unknown attachment periods, echoes, incomplete
   annotation and simultaneous behavior can affect this filter.
   A pass would motivate validation on independent recordings, never
   identify a single animal by timing alone.
