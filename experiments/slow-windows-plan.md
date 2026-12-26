# Can a slow-click timing advantage survive counting each target once?

26 December 2026 UTC · SW-01–04 · @abarsegov with OpenAI Codex. Exploratory follow-up to @Waland2's [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) at [6ab4dd7ee5](https://github.com/Waland2/whales2human/commit/6ab4dd7ee53b3e344852620615cec863f2ed853c). Keep the original tag data, matching rules, 10 s horizon and copy screen. The [known result](../theories/current/slow-reply-copies.md) is 8 hits in 86 matched cue forecasts, but those eight refer to just four first marks. Two are disputed. Both arms together have only five unique positive targets. The prior clock and one-entry omissions are known. No results of the disjoint matching below have been computed.

**Question.** What range of differences can be supported if every forecast, including each matched control, occupies ten seconds of the recipient's timeline exclusively? This deliberately changes the weighting. It tests how much the answer depends on which windows are counted.

## SW-01 · Input and reproduction

Follow [the pinned replay](slow-reply-copies/README.md), including both hashes. Use Burslem, Miller and Isojunno [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) and Wensveen et al. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), 3S-2019-OPS teams. Rebuild the external locator CSV. Verify the score report against the pinned version and recount the two arms, distinct first marks, screened and raw proportions. Do not publish locators or records. Verify per direction that any given first mark appears only at ticks spanning less than ten seconds.

## SW-02 · Sharp bounds without reuse

An eligible pair is one of the **existing** cue to control links. Both members predict on the same receiver, have matched histories in the same minute, and start at least ten seconds apart. Select pairs so all selected starts on that receiver are at least ten seconds apart, across minute boundaries too. Intervals are closed on the left, open on the right. Work separately by direction. Maximize only the number of pairs. Do not optimize outcomes to define the sample. Give both directions and pool their counts. Count every maximum matching with unit multiplicity. Distinct assignments of the same events count separately.

Over all maximum matchings, report the smallest and largest possible cue minus control hit count for raw targets, for targets screened as in #3338, and for all possible consistent credits of disputed marks. Each accepted target contributes at most once under this design. For the last range, allow each disputed rank to count or not. Hold all other labels fixed. Divide by the maximum number of pairs. These are feasibility bounds, not probabilities of the schedules. Show the range for a second rule that first maximizes count and then minimizes the sum of the absolute distances in seconds within pairs. Cross-check the nominal maxima and endpoints by a second method.

## SW-03 · Clock choices

Rebuild the maximum-count bounds for each of the other six clocks of #3338 and nominal earlier-only controls. Require the nominal pooled lower endpoint over assignments and credits to exceed zero, both directions to have positive screened lower endpoints, plus positive pooled lower endpoints at ±1 s and the two ship clocks. Require the nominal lower end to beat the upper raw ends of the two one-minute controls. A failure keeps the interpretation open. No new clock search. The spacing restriction concerns the same receiver. It cannot rule out the two lists crediting the same physical sound.

## SW-04 · A schedule that does not know later eligibility

A maximum matching can depend on later histories. At nominal timing repeat using the original earlier-only links on every tenth second. Use all five phases of the two-second issue grid, defined by the integer issue second modulo 10 on the common clock. In chronological order match each cue to the latest unused qualifying control on the **same phase**. Keep only matches, with no substitution. Report pairs, raw and screened successes in both arms, credit bounds separately by phase and direction. Require a positive pooled lower end at all five phases and at least one match per direction per phase. Do not average phases into independent observations.

One reused deployment, provisional marked events, unknown arrivals and unknown source identities. No estimate across animals, no causal test and no listener stage change.
