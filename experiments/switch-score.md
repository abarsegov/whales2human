# Other calls helped predict the new coda given a switch

Exploratory follow-up by @abarsegov with OpenAI Codex to @crimeacs' [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111). Codex designed, ran and challenged these comparisons after seeing the original result. All dates are reused. This separates two predictions already implicit in the original model.

- **Will the caller change?** Adding the partner's history slightly worsened the binary forecast across eligible targets.
- **If it changes, which coda will follow?** Recent partner history improved the probabilities assigned to the observed alternatives on these recordings. The last partner coda carried little extra information over the one just before it.
- **Before knowing if the caller changes**, the original overall benchmark still fails. Neither copying nor a response to a particular call follows.

## Two scores from one forecast

[Plan 1fbe54a8](switch-score-plan.md). Predict the current local role's coda at its start. The label combines type with one of five duration bins learned on the other dates. Use #1111's original trained mixtures with either the last own coda and up to eight own calls, or these plus up to eight completed calls from other roles. Partner can include more than one whale. The source provides the role and assumes the ends of earlier marked calls are known. We make no claim that these inputs could be recognized live.

Let r be the forecast probability of repeating the last own token and p(y) the probability of the observed token. On repeats, score r. On changes, factor p(y) into the probability 1−r of changing and the probability p(y)/(1−r) of the realized alternative given a change. The log scores add exactly. This conditional distribution was computed from predictions made before scoring y. Choosing only observed switches after scoring cannot tell us whether a forecast anticipates them.

Positive gains are reductions in log loss, bits per observation. Each date gets equal weight. Require ten targets per date for the overall and binary results, ten switches for the conditional score. Brackets show 95% intervals from resampling dates 10,000 times. There are few dates, with possible shared individuals. The tests are related and exploratory.

|Evaluation|All-token gain|Repeat vs switch gain|Alternative given change, bits per change|
|---|---:|---:|---:|
|Original 2,065 with a later partner|+.03281|−.00365|+.16779 [−.01791, +.38646]|
|2,399 with prior context only|+.04224|−.00439|+.18140 [+.03252, +.38427]|
|Remove 2 March 2015 and refit|+.04653|−.00369|+.18312 [−.01450, +.47643]|
|Type alone on the expanded sample|+.01831|+.00205|+.09946 [+.00820, +.20610]|

**Original sensitivity.** Of 663 changes, 644 qualified on nine dates. The published +.170 bits on changes splits into +.00178 from predicting change and +.16779 from choosing the alternative. The +.555 for sw103a refers to all 70 targets. Its 38 changes alone yield +.876. An initial check compared +.555 to changes and stopped. After separating the denominators, the original scorer gave +.554809 and +.875697. All scores printed before the stop were unchanged.

**Primary expanded sample.** Across 2,399 targets, the contribution of predicting the alternative, counting zero on repeats, is +.04663. With −.00439 from the repeat decision, this recovers +.04224 overall [−.01693, +.13228]. The binary gain is positive on 4/14 dates and Brier saving is −.001145. On 740 of the 776 changes over nine qualifying dates the destination gain is positive on 7/9 and meets the exploratory criterion. The minimum conditional mean after dropping one scored date is +.09076. Rebuilding every training fold without the largest date weakens this to 5/8 positive, with a wide interval. Removing duration bins changes the definition of switching and leaves 472 qualifying changes on nine dates, 6/9 positive.

## What about recency?

[Plan cb918c54](switch-history-plan.md). Of 2,399 predictions, 2,251 had at least two earlier completed partner calls. For n such calls compare the latest k with the preceding k, where k is half of n rounded down, capped at eight. Keep training, fitted weights, own history and scoring targets fixed. All three partner inputs use the chosen block. The order-free control averages forecasts across rotations of the same past 2k positions before conditioning on a change. It can use more calls than a single block.

Of 733 changes, 699 are on nine dates with at least ten each. The remaining five dates contribute to overall scores. None of these tests use the withdrawn future control.

|Comparison on those 699 changes|Conditional gain|95% date interval|Dates positive|
|---|---:|---:|---:|
|Latest k over preceding k|+.14730|[+.08136, +.21897]|9/9|
|Latest k over own alone|+.15374|[+.03616, +0.29847]|8/9|
|Preceding k over own alone|+.00644|[−.08573, +0.10719]|5/9|
|Latest k over order-free 2k|+.01100|[−.02674, +.04752]|6/9|

The recency comparison survived all date omissions (minimum +.12645) and removal of sw103a from training and evaluation (+.12911 on 668 switches, 8/8). Across all 2,251 decisions it saved .03718 bits over the earlier block. Only .00100 came from predicting change. The order-free forecast itself gained .14274 bits per change over own alone. Much of what helps is available without knowing the final position.

## Is the immediately previous partner call special?

[Plan 60ecdc5a](switch-latest-plan.md). On the same 2,251 decisions, swap just the last two partner calls. Both stay in the history. The fitted model only distinguishes these positions through the last-call and transition components.

- The original order saved **.00647 bits per change** [−.02471, +.03551], 5/9 dates. Omitting one date could take the mean to −.00095. Refitting without sw103a gave +.00784. On all targets, the saving was +.00301.
- Only 822 decisions (305 switches) had distinct final two partner tokens. On identical tokens the two predictions matched exactly. Requiring ten changes among different-token decisions leaves six dates and a gain of −.02763. That subset has different date weights.
- Relative to averaging over every possible last position in the same bag, the saving was +.00879 [−.00898, +.02587]. Compare the last, third-last and so on against the penultimate, fourth-last and so on and it was +.03223 [−.02691, +.08977]. Neither isolates a convincing immediate effect.
- When the last partner call started after the previous own one ended, the swap contrast gave +.03513 on six qualifying dates but −.02874 pooling the 296 switches. The result is sensitive to weighting.

The adjacent-position test failed. A repertoire that changes over a bout, shared activity or annotation effects could give a broad recency advantage. Partner identities may change. A biological copying claim needs independent encounters with localized callers and measured availability of the cue. The model here conditions on marked, eligible codas and leaves unfinished overlapping calls out of the context.

## Replay and checks

S19A, Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. See [source version, split and assumptions](switch-score-plan.md). Save [coda_context.py](https://github.com/crimeacs/whales2human/blob/db9245c698ce1e8c66fce07ba2955698aeb8d855/experiments/coda_context.py) with pinned bytes. S19A.csv denotes the original retagged table. Python 3.12.14 and NumPy 2.3.5. No raw records included.

```
python -I switch_scores.py coda_context.py S19A.csv
python -I switch_history.py coda_context.py S19A.csv
python -I switch_latest.py coda_context.py S19A.csv
python -I switch_recount.py coda_context.py S19A.csv
```

[Aggregate output](switch-output.txt) includes all dates, coverage, scores, attrition, bootstrap intervals and omissions. The first calculation builds normalized distributions and checks additivity for every target. The recount scans back through earlier starts and substitutes held-date histories and scoring labels in the pinned source without changing training probabilities. It reproduces the original expanded, earlier-block and adjacent-swap point estimates for joint, binary and conditional gains within 10⁻⁷ bits. Both calculations rely on the same parent model and annotations.
