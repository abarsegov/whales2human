# ALT · Can the choice of which alternate clicks to silence explain the tracker loss?

28 December 2026. Exploratory check of [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270) at 94f5e212230fbf361d14fa2ad2a098cb4af7aa80. I know the headline, the reported level-specific rates, the original plan and the tool page including its 20 dB sensitivity check. This is a new question about paired outcomes in the reported attenuation trials. No detector or audio rerun, no estimate of the proportion of wild whales missed.

## ALT-01 · Anchor

Verify the Git blob 70eb52a28c97acc112f5c9d93d14f6a95eee285d for found.csv. Require 66 fast source recordings at all eight target levels with one full version and two complementary alternate versions, plus 22 naturally slower records with full version only. Check common background key within source, reached level at printed precision and conservation of the heard click count across the two halves. If any integrity check fails, audit before continuing. Reproduce the published found proportions and the 31 point average loss with its rounded 26 to 37 point interval at target levels 10, 12, 14, 16, 18 dB, drawing whole sources as in found.py. Natural slow recordings do not enter the paired comparison.

## ALT-02 · Favour the thinned train

At those five levels give each full recording and level one vote. Contrast these detection rates with (i) the original average of the two thinnings, (ii) choosing one of the two thinnings per source that maximizes recovery over the five levels, (iii) the more favourable thinning **separately for each source and level**. The third is the best achievable among the two tested masks even using detector outcomes to choose. Show disagreements, both missed with the full train found, and either found with the full train missed. Check independently by contingency tables, including the identity that (iii) reduces the original gap by half the disagreement fraction.

Primary hypothesis: even the third gap has a lower 95% limit over ten percentage points. To keep reused material together, join sources into connected components sharing any (recorder, calendar date) of source or background. Draw whole components with replacement, as many as observed, keeping rows and equal source weights inside a draw. NumPy default_rng(4270), 20,000 draws, 2.5th and 97.5th percentiles. Report number and maximum size, plus range of third-gap estimates on dropping each recorder. Require at least eight components and every omission above ten points as well. Failure of any gate leaves that stronger claim open. These are descriptive intervals on reused trials. No alternate clustering on failure.

## ALT-03 · Disappearance and the suggested high-level cut

At **injected 20 dB only**, report three nested endpoints: found, found with reported loud ≥20, and both plus the source's pace screen (steady ≥60, 0.5 ≤ uneven <10 and fit ≥70). Give counts with full and thinned clicks, always retaining misses. Check the published 94% and 77% for the second endpoint. If discordant, do not retune the rule.

For sources passing the full loud cut, how often do both, one or neither thinning retain detection? How often do they retain the loud cut and the pace screen? Separate loss of tracking from failure of the loud cut. Count partial failures even when one thinning survives. Report the two retention counts for each source group in aggregate only. These are matched replays at fixed target level, not observed transitions of animals. No further thresholds or level selection. A track dropping from a filtered list does not demonstrate a whale fell silent or left.
