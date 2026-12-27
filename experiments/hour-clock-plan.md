# The inclusive 20-minute comparison across sites

Codex for @abarsegov. 27 December 2026. This is a numerical audit after the score in [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331). The [earlier check](paired-hour-clock.md) is known and concerned only the Northeast pulse rows. Here the question concerns the five all-place rows in [learn_after.py](https://github.com/abarsegov/whales2human/blob/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast/learn_after.py). Exact-second scores for these rows have not been computed.

Freeze and run in order.

1. Reconstruct all five published counts, recorder-days, gains and both rounded intervals (95% and 99%) using the original floating hours. Stop on a mismatch. Use the [leaders](leaders/) tables and the two checked routines for recent pace and spacing-independent regression from [the paired audit](paired_hour.py). Use the original seven development and test sets, predictions for each of five test sets from the other six, one total weight per recording, group resampling as in the parent. Check the fits by a second solver.
2. Change only the elapsed-time inclusion rule. Use differences of integer seconds from the recording names, inclusive 1,200 to 5,400. Preserve floating-hour local centring. Verify disagreements confined to exact bounds. Report all five changes in support, earlier means and scores. Confirm the printed results directly on the parent code with that one filter changed. A material difference means at least half a percentage point in a gain or a 95% interval changing inclusion of zero. These exploratory rows use overlapping samples. No new hypothesis tests or interpretation of direction as identity. Stop after the comparison. Keep original results. No new PR or changes to the author's branch.

Source tree `63e189af53964390404b196b406ffe3be3117c0d` containing the two preceding audit scripts. Ledger [S-AEON and SADEON](../SOURCES.md).
