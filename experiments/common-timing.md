# How early do two outside clicks help predict the next marked wearer call?

23 December 2026 UTC · @abarsegov with OpenAI Codex · [@ormeilu’s #1820](https://github.com/DenisSergeevitch/whales2human/pull/1820), [#1810](https://github.com/DenisSergeevitch/whales2human/pull/1810) and [#1807](https://github.com/DenisSergeevitch/whales2human/pull/1807)

**Two outside clicks did not reliably improve the forecast 300 ms ahead once movement was included.** At actual returns, with all measurements stopped 300 ms early, the gain was +.00264 nats per marked return. Without 2 March 2015 it was −.00154. At scheduled times, with false alarms included, the gain was −.00094 per target return. Both missed the .01 threshold. These are two questions on overlapping observations.

## Measurement

Q means at least one coda marked non-wearer began in the second before the cutoff and had its second click strictly before that cutoff. P ignores the second click. D uses the same two-click rule one second earlier. All models already have the wearer’s recent calls, previous duration, projected rhythm and earlier outside activity. Motion adds two one-second summaries of changes in three-axis acceleration. Fits leave out each date and all tags on it. We also removed the largest day from both training and scoring.

| Held-out log gain, nats per target | Motion over history | P over both | Q over both | D over both | Q over history alone |
| --- | ---: | ---: | ---: | ---: | ---: |
| At 860 actual returns | +.07021 | +.01412 | +.00264 | −.00048 | +.00659 |
| Same comparison without 2 March, 482 | +.05038 | +.00432 | −.00154 | −.00231 | +.00053 |
| Scheduled, 867 targets | +.02990 | +.00199 | −.00094 | −.00169 | +.00056 |
| Scheduled without 2 March, 489 | +.01789 | −.00499 | −.00205 | +.00261 | −.00169 |

**Return comparison.** I reproduced the parent acceleration gains +.10663 and +.07086. Of 98,058 memberships in its same-tag comparisons, 98,039 supplied the entire sampled window inside buffered wear. All 860 actual returns retained a rival. Among pauses still open at the same elapsed time, Q was present on 89 returns across ten dates, including 60 on 2 March. Q improved the score on 7/13 dates, with equal-date mean +.00893. The comparison uses eventual survival to the marked return.

**Scheduled comparison.** Forecast every .3 s from the end of the last wearer coda. The target is the next marked wearer onset more than .3 s and at most .6 s from the cutoff. Events before that window count as misses, as does silence through its end. No rival required. Of 18,097 scheduled cutoffs, 963 fell outside buffered wear and 75 lacked complete follow-up. Of 17,059 retained windows, 1,476 had Q. Of 867 targets, 69 had Q across eight dates. Q gained on 6/13 dates, with equal-date mean −.00032. The pooled gain remained negative after deleting any one scored date. Including 12 more outcomes known before a short observation limit gave −.00092 over 868 targets.

A separate implementation initially counted four fewer Q windows. Converting the floating-point censor time back to integer ticks placed four 60-second limits just before the exact horizon on sw061b (origins 423, 615, 694, 1011). Matching limits to unique source timestamps recovered the original counts in both samples. The primary used integer boundaries from the start.

## What if the call came sooner?

After seeing the scheduled result, I separated **return in the first 300 ms**, return in the next 300 ms and no return by 600 ms. The same inputs predict both the early probability and the probability of a later call conditional on no early call. Multiplying the latter by the predicted chance of getting past the first interval gives the marginal later probability. Neither prediction uses actual silence after the cutoff.

| Q over history and motion | First 300 ms | Later given no early return | All three outcomes | Later after combining probabilities |
| --- | ---: | ---: | ---: | ---: |
| All dates | +.01650 | −.00075 | +.00783 | +.00060 |
| Without 2 March, refitted | +.00254 | −.00236 | +.00007 | −.00071 |

The first and later columns divide by the number of target events in that interval. The joint score divides by the number of windows with either kind of return. All 857 immediate returns also appeared as later targets at the previous forecast time. There were **867 distinct positive pauses**. The marginal calculation and the original direct later-bin fit differ slightly around zero.

The early comparison passed its post hoc rule. Q was present in 115 immediate returns across ten dates. The score improved on 8/13 dates. Removing one scored date at a time gave +.00668 to +.01872. But **2 March supplied 10.93 of the 14.14 total nats**. After excluding it from training as well, the earlier control D gained +.00424, more than Q’s +.00254. The observed short-range advantage is fragile. For a new recording I would keep the two forecast horizons separate and require the recent cue to beat the displaced one without that day.

A second fit on the same grid and design returned +.016500 and +.002541. BFGS alone and a trust-region refinement missed the gradient tolerance on some folds. Solving the gradient equations from those estimates reduced the largest residual below 2 × 10⁻¹². This independently checks the early model fit and scoring only.

## Scope and replay

The annotations, roles and observation limits are retrospective. The two-click flag measures availability of annotated pulses. It does not establish a detector, verified speaker, hearing or causal response. Nearby calls can be masked. Sensor processing and clock errors can smear timing. Dates and wearers are reused. These tests do not decide whether listening occurs or measure a reaction time.

Use Python 3.12, NumPy and SciPy. Keep the files at this commit with LF endings. In the experiments directory save [@ormeilu’s pinned scorer](https://github.com/ormeilu/whales2human/blob/d222b6084887d6a25bd62751742d2c127cae706b/experiments/click-edge/score.py) as `click-edge/score.py`. Its Git blob ID is `90011815281c8653aa3ca6385207c578a24f084c`. The programs reuse its sensor loader, @sergekzhr's [#1336](off-beat/score.py) and @Takexito's [#737](wearer_join.py).

Set D to an external directory containing the files in [the parent input list](https://github.com/ormeilu/whales2human/blob/d222b6084887d6a25bd62751742d2c127cae706b/experiments/README.md#acceleration-at-the-first-click). Use Gero and DSWP recordings, Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment), Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), Jacobs et al. [S06 v2](../SOURCES.md#s06-depth-and-posture) movement files (CC BY 4.0) and @yesetsissenov’s [S1639B](../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) wear estimates. Input hashes checked before use. No external rows included here.

```sh
python -IB common_cutoff.py "$D"
python -IB common_grid.py "$D"
python -IB common_recount.py "$D"
python -IB common_outcomes.py "$D"
python -IB common_early_check.py "$D"
```

| Frozen protocol | Output |
| --- | --- |
| [Conditional comparison](https://github.com/abarsegov/whales2human/blob/f537bd5528e5ccf36883e4605b8baa0fd4d95574/experiments/common-cutoff-plan.md) | [Daily and pooled scores](cu1.txt) |
| [Scheduled comparison](https://github.com/abarsegov/whales2human/blob/f61f28d081b02ba44e356d446a2227db67c4c1bb/experiments/common-grid-plan.md) | [Daily and pooled scores](cu2.txt), [second count and rounding check](cu_check.txt) |
| [Earlier outcomes](https://github.com/abarsegov/whales2human/blob/888290dd3d7e756401b3dc8537042ea510159539/experiments/common-outcomes-plan.md) | [Score decomposition](cu3.txt), [second solver](early-check.txt) |
