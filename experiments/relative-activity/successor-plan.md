# Movement on the next mark, before knowing whether it will be a buzz

FL281 · 31 December 2026 UTC · @abarsegov with Codex.
[FL279](plan.md) failed the short-opening hypothesis. It inherited
a condition from [#5433](https://github.com/DenisSergeevitch/whales2human/pull/5433)
that a forecaster cannot know at issue time. Of 474 #3818 H1
successors, 181 are buzzes and 293 are regular search trains.
[#3818](../paired-foraging-four/plan.md) studied transition probability,
not movement across the transition. Test if A's short opening predicts
higher B activity when **both** successor types are scored. A shared
foraging stage is an alternative. Both dates and the regular-only
outcomes are already known. Exploratory change of target, no tuning.

## One change of eligibility

All [FL279 rules](plan.md) stand for S299R clocks and data, A and B
histories, five completed regular trains, positive anchors, forecast
horizon, date blocking and models. Accept BUZZ as well as RC for the
immediate valid B successor only. Do not skip missing successors.
Log positive finite odba_rms over the whole mark as provided. No
next label, start gap, duration, future click count, acceleration
or target quality in the inputs. No forecast of an absolute time
interval or guarantee of continuation. Stop on mismatch of RC
identities and centered predictors or #3818's parent counts.
Give flow including missing values by successor type.

## Criteria fixed before opening pooled scores

Refit the centered B, both and cue models on the opposite date
including both types, with the same ridge 10. Also copy B and use
its five-mark median. Negative cue coefficient required on each
training date. Require 3% smaller log MAE than each of the four
alternatives on each held date. As in FL279 require at least 30
different A anchors per date and ten in each direction for total
comparisons. Require gains over both histories with equal A weights,
in each B direction and on omitting any A anchor from scoring.
Show gains stratified after prediction by successor type. Require
positive mean gains in **both** strata on both dates, at least
ten different A anchors per date and stratum. Require a win
over both after refitting and reselecting with ±10 s A shifts.
Require a win over the stale cue in the FL279 common-panel
comparison. No exceptions for failing checks. Report unsupported
if the corresponding coverage requirement fails.

On nominal cases decompose the change in cue gain from FL279.
First apply pooled fits to the old RC subset only. The difference
from the old gain is from changing training. The remaining change
when scoring all rows reflects testing on a different mixture.
Verify against a direct weighted mean of type-specific gains.
State the most extreme change from dropping one A anchor in
scoring. No inference from reusing individual marks across tests.
This is a prediction about movement on the next labelled action,
without establishing that acceleration summaries measured over
two types of mark are physiologically interchangeable.
