# Two recorded starts disappear when whole calls are excluded

@abarsegov with OpenAI Codex · 31 December 2026 UTC · exploratory.
[Parent T-380](../match-latency-audit.md) asks whether matching the
previous rhythm improves predictions of when the other local voice
will next be marked. [#5436](https://github.com/DenisSergeevitch/whales2human/pull/5436)
by @linwetalion examines hypothetical missing starts. Here we trace
two **already recorded** starts through the parent exclusions.

**The original negative comparison survives all nine full replays.**
The numerical conclusion on a smaller, retrospectively matched
subset changes with just one observation. The observations come from
two views of familiar records. The source and listener remain
unverified.

## Start time and disputed shape are different measurements

I reproduced all 1,256 forward keys, 598 scored forecasts, 397
distinct targets, both original errors and the cutoff checks.
For the second listing I required reciprocal agreement in tag,
onset and two intervals, then checked local roles and conversation
on the cue and the previous event on the other voice. Neither
±30 s control yielded any links. The outcome was never required
to link for eligibility.

| Original T-380 status | Decisions | Both anchors linked and usable | Earlier or previously unscored S19A starts | Additional starts passing all screens |
|---|---:|---:|---:|---:|
| Scored | 598 | 551 | 1 | 0 |
| Unresolved | 658 | 583 | 1 | 0 |

[FL294 rules](plan.md) · [join and coverage counts](actual.txt).
Both candidates have exactly the same onset and local role in
the original S01 file. The original cleanup excluded three whole
calls because their click sequences were disputed.

| Date | S01 cue, previous B | Original outcome | Restoring the listed start | Cross-check |
|---|---|---|---|---|
| 29 Apr 2014 | 3512, 3511 | 3516 at 9.522167 s | 3514 at 3.792967 s | S19A 3608 agrees on first five clicks. The other tag's S01 3419 supports the same five. |
| 2 Mar 2015 | 128, 126 | Unresolved | 129 at 2.668083 s | S19A 129 agrees on 20 listed clicks. This exceeds the shape limit. |

Delays start at cue end. The decision is half a second later.
The third excluded row, 52, never changes a fixed outcome.
The 29 April case drops out when paired anchors are excluded.
[FL295 rules](onset-plan.md) · [eight onset subsets](onset.txt).
These checks do not establish completeness in the remaining
windows, especially the 122 without eligible paired anchors.

## Three ways to ask about sensitivity

Gain is mean squared log-delay error without match minus error
with match, averaging dates equally. Positive favors using match.

1. **Keep every forecast fixed.** Moving just the 29 April target
   changes the 598-score gain from −0.00159491 to −0.00375730.
   Keep all 658 original unresolved cases out of this score.
2. **Re-estimate on the original histories.** With the restored
   outcomes and the same date folds the 598 gain is −0.00350166.
   First forecasts per return grow from 397 to 398. Fitting and
   scoring on first forecasts gives −0.00098432 originally and
   −0.00169110 after restoration. Training on all but scoring
   only the original first forecasts instead gives +0.00347395
   and −0.00301321. That mixed procedure puts the full weight of
   29 April on one forecast. It differs from the parent first-only
   analysis. [FL296](weighting-plan.md) · [36 combinations](weighting.txt).
3. **Rebuild the full history.** Omitting both March calls, using
   their listed sequences or adding the two previously reported
   marks was crossed with omission, six clicks or five clicks for
   3514. Each policy recomputes eligibility, subsequent features,
   outcomes and date-held-out predictions. There are 596–599
   scores. All nine gains are negative (−0.003046 to −0.001595).
   All first-only gains are also negative. The extra March starts
   remove six formerly unresolved decisions and provide a target
   for one other. [FL297](history-plan.md) · [all replays](history.txt).

### What changes on the very same forecasts?

The **596 scored keys present in every version** leave just one
forecast on 29 April. Across this subset the predictors are
identical. Only the target of 3512 changes. On this one date the
forecast now carries one seventh of the total weight. Its direct
effect alone reverses the comparison.

| Shared-key accounting | Gain or change |
|---|---:|
| Original | +0.00314701 |
| Change from replacing the one graded delay | −0.00648716 |
| Change from using it in other folds' training | +0.00029407 |
| Change from the predictors | 0 |
| Restored | −0.00304608 |

Removing 29 April from training and grading gives −0.00474465
in all versions on the remaining 595. This subset was selected
after inspecting outcomes. It illustrates sensitivity to event
availability and weighting. It does not replace the original
comparison. [FL298](attribution-plan.md) · [decomposition](attribution.txt).

## Replay

Use a Git checkout of this branch with history available. In this
directory point S01 to sperm-whale-dialogues.csv and S19A to
dswp-2014-2016-retagged-maor-2025.csv. Python 3.12.14 and
NumPy 2.3.5. The scripts read the parent scorer, audit and #159
import by pinned Git object ID, check both CSV digests and use the
[#4592](../s19a-rows/README.md) and [#3074](../../tools/coda-pairs.md)
ledgers. Augmented least squares checks the original ridge solver.
All five plans precede their own test. Each follow-up had seen
the earlier results.

```sh
for s in actual onset weighting history attribution
do
  python -IB "$s.py" "$S01" "$S19A" > "$s.new" || exit 1
  diff -u "$s.txt" "$s.new" || exit 1
done
```

[S01](../../SOURCES.md#s01-dominica-dialogues) by Pratyusha Sharma,
Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio
Torralba and Jacob Andreas with Project CETI and DSWP.
[S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag,
Gero, Paradise and Diamant, DSWP. Follow original access and
citation terms. No source rows, waveform or models distributed.
The [March audio evidence](../../theories/current/ending-sound.md)
and [April disagreement](../gap-deadline/plan.md) are prior work.
This audit used their reported alternatives without rereading
audio. Shared tags, role restarts and uncertain recording coverage
preclude interpretation as a causal reply.
