# WY-09 | Do first-minute outside calls help forecast the wearer's next 5R1?

23 December 2026 · @abarsegov with OpenAI Codex · [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) and [our timing checks](outside-shared.md). The published 21/34 versus 3/112 counts use the **same** five minutes for both indicators and select deep dives by their later maximum. These are known exploratory results on reused tags. The depth-only median time to first descending 5R1 was 65 s. Here freeze a 60 s landmark and ask what is still predictable after that point. No tuning horizons, search across types or tests of new animals.

## Observation and target

Use the pinned WY-01 records and deployment limits, explicit 0 and 1 Focal credits, retaining no sw106a calls after 30625 s. Use tags with a unique numeric Focal-one wearer ID, excluding 9999 and 65535. Use raw p at index floor(second × fs) on the on-animal grid. The primary rule does not interpolate through future samples or require a future deep dive.

Let a be the first integer second deeper than 10 m after a second ≤10 m, with samples from a−60 through a+300 inside the on-tag file. The file-coverage rule ensures a complete opportunity window. Require finite past samples through a+59, all 60 samples from a through a+59 deeper than 10 m, and depth ≥30 m at a+59. Decide at a+60. Keep the earliest qualifying a, then first ≥300 s after the preceding kept a on that tag. Thin before inspecting calls. No selection on later depth, whether either role calls or the occurrence of another dive. Use 300 s after the crossing even if the wearer resurfaces. Check the raw past for overlap with the published #1927 fault intervals separately. The interpretation is conditional on annotation availability.

* Prefix [a,a+60). Use only calls starting in that minute and completed strictly before decision by positive recorded Duration. Omit occasions with any labelled coda begun in this minute still unfinished at the deadline, since the type could be unresolved. To test a new mark, exclude decisions already containing a completed wearer 5R1 in the minute. The cue is **any** completed explicit outside coda in the minute. Also compute any other wearer call in that minute.
* Target is a listed explicit wearer 5R1 by guy_coda_type starting in [a+60,a+300). Negative is no such annotation. No claim about unrecorded silence, a known listener, or how to classify signals online. Report exclusions, dates, wearers and the full cue × target table.

## Predictions

Compare three training-only probabilities for the same held-out rows. Never use a test calendar date, a day in the same encounter (090+091, 097+100 or 133+134) or the same wearer in training. Exclude the test row's wearer and entire encounter together. Use training row counts and fixed smoothing so a sparse stratum cannot force a zero probability.

1. Overall training rate with half a success and half a failure added.
2. Baseline stratified by any wearer call in the prefix and speed >0.5 m/s down over a+39 to a+59. For a cell with k positives in n rows and overall rate p from step 1, use (k+4p)/(n+4).
3. Same cell split by the outside-call indicator. Use (successes+4q)/(observations+4) in the split cell, with q from step 2.

Predict increased probability with outside calls. Use held-out Brier score averaged first within date and then over dates. Report pooled scores too, equal-date natural log loss, within-fold direction of the probability difference evaluated at the same baseline, and full delete-one-calendar-date refits. Check training exclusions and counts by an independent row scan. Keep results if failed or underpowered. Require ≥50 decisions, ≥10 positive outcomes on ≥5 dates, ≥10 exposed on ≥5 dates and training data for every fold. Otherwise insufficient. A lead requires ≥5% lower equal-date Brier than both controls, lower log loss than the baseline, positive mean forecast difference, and gains over the baseline remaining positive under every date deletion. No p-value or causal interpretation. A survivor needs a challenge for general call activity, shared motion and credit uncertainty.
