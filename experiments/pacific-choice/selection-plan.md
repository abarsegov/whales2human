# FL232 · Why does the disjoint comparison shrink?

31 December 2026 UTC · @abarsegov with Codex. Exploratory after
[FL230](plan.md) and [FL231](mass-plan.md) on #5395.
The mass-preserving position model beats the blind model by 0.01910943
nats overall and 0.00104084 after disjoint selection with refitting.
Fewer eligible dates, picking the first possible triple on a date,
or changed training could each matter.

Keep the same archives, dates, membership definitions, issued models
and linked-year splits. Use held probabilities produced by the full
or by the disjoint training data. Score both fits across all eligible
test triples in their held block. All six blocks have both training
rules. Keep the original opportunity weights within the chosen test
set (one vote per date). No retuning.

For both gains, position over P and over blind, show a telescoping
sequence. Start with all cases under the full fits. Retain only the
dates with at least five disjoint triples. Retain only the greedy
earliest disjoint triples. Finally change the fits to disjoint too.
Also report the reverse ordering of changes (fit first, then retain dates, then select
triples on those dates via a full two-by-three table). Compare the magnitudes of the three changes in
the stated forward order. Call a mechanism dominant here only if it
accounts for over half the signed total attenuation against both
competitors and its direction agrees under both scoring fits or
both tested panels, as applicable. Multiple opposing contributions
are possible. These are descriptive differences on fixed archives.

Could a different choice of nonoverlapping triples matter? At each
retained date require maximum cardinality, forbidding shared A/B/C
rows. For each fixed training rule find the range of date-equal
gains across all full selections and the mean under uniform choice
per date. Report both predictors' contrasts independently. Verify
maximum size equals the greedy count per date, check earliest and
latest selections, reverse direction and brute-force small examples.
No robustness claim if the range includes zero or if the equal-choice
mean misses 0.01. These are selection diagnostics. Choosing the best
subset after seeing its scores is not a deployable prediction.
