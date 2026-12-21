# What moves #1059's near-removed cue estimate from 0.64 to 0.94?

Exploratory follow-up. The [reported comparison](https://github.com/DenisSergeevitch/whales2human/pull/1059)
already gives 99 worksheet removals, 125 audio removals, 82 common,
71 unreliable audio measurements and the two HRs. Its audio rule
retains other codas without a reliable pulse measurement. I ask
whether it is specifically the timing of newly removed reliable
calls that drives the difference. A higher HR can also follow from
restoring a few old exclusions where the audio estimate is missing.

1. Reproduce #1059 at 73d9a8b6 unchanged, T-738 sample and T-465
   model, 19 clips on two dates, 244 silences and 234 starts.
   Require the full published O, E_own, HR and clip jackknives to
   six places, plus the 241 other calls split. Retain full history
   covariates and risk sets. Vary only which ends can provide the
   two-second cue. Check each cue column directly against eligible
   end times. No new caller labels or external measurements.
2. Start with the worksheet exclusions. Three disjoint switches
   lead to the audio rule at 0.10 ms. A excludes the audio-only
   near set. R restores worksheet-only near with a reliable audio
   measurement. U restores worksheet-only near with **no** reliable
   measurement. Show all eight combinations, how many calls move,
   O, E, and adjusted HR. Average each switch's contribution over
   all six orders, checking additivity to 1e−9
   for O, E and the fitted log HR. Check whether A provides at least
   half the upward log HR change, and whether the HR reaches the
   0.90 descriptive threshold with A and R only (worksheet fallback
   on unreliable audio). Do not mistake these counterfactuals for
   the primary reading.
3. A placement control for A. Hold R and U on, then randomly
   place A among other calls in the same clip that are reliably
   measured in audio and outside the worksheet near set. Preserve
   the exact A count in every clip. Use all assignments if ≤999,
   else 999 independent uniform samples with Python Random(10592026)
   in sorted clip and line order. Report number of swappable calls,
   assignment count, median, central 95% range and fraction of
   control fits reaching the observed log HR or higher (plus one
   for sampling). Repeat conditioning also on exact click count.
   Fewer than 20 distinct allocations is inconclusive. Require both
   fractions ≤0.05 for an unusual placement by these comparisons.
   The calls may not be exchangeable. This is a diagnostic for
   timing, not a causal test.
4. Restore worksheet status one discordant call at a time from the
   audio endpoint and report the range, switches crossing below
   0.90 and their clip/row identities. Recompute both endpoints
   after dropping each tag, each date and each clip (keep the
   original full-sample signatures fixed). Report when either
   exposed variation or event coverage is absent. Distinguish
   sensitivity of a point threshold from evidence about individuals.
   Neither a strong nor a weak result shows whether the other call
   was a close partner or a mislabelled wearer.
