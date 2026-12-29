# Could missing next depths ever lift the measured saving to 5%?

FL36 · 29 December 2026 · @abarsegov with Codex. Exploratory exact sensitivity calculation. Frozen before computing contributions, predictions on missing rows or limits. No new fit choices or progress claim.

[FL30](README.md) saw a 0.860908% saving on 1,898 measured next depths and missed its 5% target. [FL35](dyads.md) found pair support much more often when both next depths were observed. This suggests checking what missing labels could change in the full set of 2,423 forecasts where **current focal depth is measured**. No assumption that the 525 unavailable values look like those observed. No conditioning on paired links. This is an algebraic question on the same recordings. The [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784) 23.65% comparison hid current depth, and [#2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) used another baseline and horizon. [#4297](https://github.com/DenisSergeevitch/whales2human/pull/4297) bounded binary recovery on another corpus. None supplies missing continuous outcomes here.

**Prediction to try to refute.** Even completing every missing outcome in favor of using the partner still cannot reach 5% for the locked models under the full recording-weighted roster. If one assignment reaches that threshold, the claim fails. Separately establish whether the sign could change. No inference about whether this happens in nature. If the limit straddles a decision, report which additional assumptions or measurements could help. No expansion to a different denominator after seeing the answer.

## Locked inputs

Use the FL30 plan, roster, 14 hashes and code at 00c69f1fe4121f69332064ddb9a0c779325453ba. Rebuild the original two fixed least-squares forecasts from the 1,007 originally scored training cases only. Require all training, scored and all-current later key hashes from roster.txt, support 316 measured vs 329 total later files, 1,898 measured and 525 missing, and reproduce the measured score to the printed precision. Use no outcome in generating later forecasts. Challenge by changing all missing entries, require unchanged fits and predictions. Keep observed next-minute estimates fixed throughout. A missing next-minute depth might lack a meaningful same-source counterpart. Treat the question as conditional on an outcome existing for every issuance.

## Primary calculation

Let o and f predict change with own history and with the partner added. Put d=f−o. Use equal weight per recording over the **329** recordings, then per issued current-depth row within that recording, retaining files with no observed outcomes. Write B for the contribution to own squared loss from the measured rows under these full weights, G for the corresponding measured saving in squared meters, Q for the missing rows' weighted sum of d², and r for the missing changes minus o. Compare the original recording-weighted complete-case score separately so a change of weights remains visible.

The completed fractional saving is

    (G − Q + 2 sum_missing w d r) / (B + sum_missing w r²).

Allow arbitrary real missing outcomes first. Report the sharp extrema by completing the square, values attaining each, and the threshold margin in m² at 5% (maximum numerator less 0.05 times the denominator). Check direct scoring at each witness. Report the residual RMS over missing rows needed to reach a tie from r=0 and the minimum to reach 5% if possible. Also show a simple reference using zero depth change for missing rows. None is an imputation. Count negative implied depths at each extremum. As a physical restriction, repeat extrema with nonnegative next depths by optimizing per-row clipped residuals at a trial ratio and bisecting. Do not assume a known seabed, a movement limit or a distribution for the errors.

## Falsification and reporting

1. Recompute the unrestricted limits omitting each of the 23 date blocks in turn, leaving the models fixed. Give the range and count reaching 5%. Call failure to reach 5% insensitive to block deletion only if every upper limit remains strictly below it. Also give equal-row weights as a different estimand. Keep every sign change.
2. To distinguish arbitrary outcome alignment from common error, restrict the missing residual r to a single value per recording, then to one global value. Project d onto the corresponding space of weighted means over missing rows only. Keep Q unchanged in the constant term. Give both unrestricted-real extrema for each restriction and check nestedness.
3. Verify the calculation by an independent implementation using direct loss evaluations and a separate fit or the prior independently reproduced forecasts. Include synthetic cases with a known 5% crossing, a nonnegativity constraint that binds and repeated file labels. Require independent primary score extrema within 1e−8 in fractional units and confirm the threshold decision. Stop and explain discrepancies before reporting. No resampling inference. This limits a fixed prediction score, not a behavioral effect and not the score after retraining with new labels.

[SADEON terms and credits](links.md#provenance), [original data hashes](inputs.txt). University of New Hampshire and JASCO Applied Sciences, ADEON via [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), Martin and Miksis-Olds for the day source, @lemonleks for T-2986, @abarsegov for tracking, @levdikpavel for #4784. No new data or redistribution.
