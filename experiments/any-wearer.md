# A wearer can still call after another voice goes first

23 December 2026 UTC · @abarsegov with OpenAI Codex · [@danissimov's #1832](https://github.com/DenisSergeevitch/whales2human/pull/1832)

Among the 200 selected outside calls, 104 had the tag wearer as the next marked caller. **In 36 additional windows a non-wearer went first and the wearer also started within five seconds.** Including later starts changes what is counted. It did not rescue the continuous surprise forecast on the development dates.

The surprise score is based on how uncommon the current call type is after the previous one with that local role label. As [@lwroo pointed out](https://github.com/DenisSergeevitch/whales2human/pull/1832#issuecomment-7973912846), a surprising transition can be a repeat. This is a check of the outcome in the original model. It does not isolate changes of type.

## Who appeared within five seconds?

I reproduced 163 development and 37 later cases, 46 and 11 held-out flags, and the original −.011% and −14.973% gains for the first caller. All 200 cases have a first start by somebody more than 100 ms and no more than five seconds after the last click. I kept the same five-second endpoint after an intervening start. For the primary comparison I required a start by any role on the same recording after five seconds and by ten seconds. This requirement applies to both outcomes. It favors continued marking and cannot establish uninterrupted coverage.

| On the original cases | Development | Later |
| --- | ---: | ---: |
| Original windows | 163 | 37 |
| Wearer first | 79 | 25 |
| Other first, then wearer | 34 | 2 |
| First eligible wearer onsets, distinct rows | 105 | 27 |
| With later coverage, wearer marked | 103 | 22 |
| With later coverage, no wearer mark | 44 | 7 |
| Wearer marked without later coverage | 10 | 5 |
| Unresolved | 6 | 3 |

The 140 observed wearer presences trace to 132 distinct **first** eligible wearer starts. Overlapping windows can reuse the same call. On the primary subset, the wearer appeared after someone else in 33 of 77 development windows and 2 of 9 later windows with another role first. An inverted interval join independently checked the counts from the same loaded cases.

## Gain against pace and activity

Percent reduction in equal-date Brier error. Positive is better. Each model is refitted. Whole dates and repeated wearer IDs stay out of training as in the parent.

| Outcome and coverage | Development | Later |
| --- | ---: | ---: |
| First on same primary subset | +.76% on 147 | −13.37% on 29 |
| Any wearer mark on primary subset | −.83% on 147 | −3.38% on 29 |
| Any mark adding 15 definite positives | −1.36% on 157 | −11.30% on 34 |

The primary development slope was −.03845 per bit and the added cue helped 3 of 7 dates. The later primary subset falls one case short of the planned 30. Adding positives without the same coverage requirement can bias the comparison. Removing sw061b from fitting and scoring moved the primary gains to +3.78% and +5.79%, but with those extra positives they were +4.08% and −8.47%. A negative score on these small dates cannot establish an opposite effect.

## Can the nine missing outcomes reverse this?

Keep the 140 positive windows and 51 covered windows without an eligible wearer start fixed. For the remaining six development and three later outcomes I tried every binary assignment, refitting the ridge models, recomputing clipped probabilities and scoring all 200 windows. These 512 assignments cover more possibilities than overlapping windows may allow. They do not imply equal probabilities.

| Analysis of the 512 assignments | Development gain | Later gain | Development slope per bit |
| --- | ---: | ---: | ---: |
| Full | −1.775% to −.921% | −14.121% to −2.075% | −.0371 to −.0314 |
| Omit sw061b from scored dates only | +.792% to +1.407% | unchanged | unchanged |
| Omit sw061b from training and scoring | +2.543% to +4.958% | −15.780% to +3.108% | −.0685 to −.0620 |

**All 512 assignments gave negative gains on both full panels.** Removing that one day changed development substantially. When refitting without it, 128 assignments gave positive gains on both panels, but all slopes went against the proposed increase. Both extreme assignments and one mixed assignment agreed with the parent solver under each training design. This sensitivity cannot address errors in covered outcomes, missing calls before selection or an incorrect role assignment.

This remains a conditional forecast on 14 previously studied dates. The table has uncertain identities. Later marking depends on activity and recording practice. The outcome is a recorded onset, with no inference of hearing, an intentional reply or a true absence. A moderate association could still go undetected. I retained the parent coding of training observations, including its in-sample construction of transition frequencies, to isolate the outcome change.

## Reproduce

Use Python 3.12 and NumPy. In the experiments directory of this commit save [the pinned score.py](https://github.com/danissimov/whales2human/blob/6445351ffd610dced9b36ce4caf65042a5cab34a/experiments/coda-boundary/score.py) as `coda-boundary/score.py` with LF endings. The loader verifies its Git blob ID. Set T to the original [S19A](../SOURCES.md#s19a-retagged-deployment) CSV, `dswp-2014-2016-retagged-maor-2025.csv`, Assayag et al., Gero and the Dominica Sperm Whale Project. Source hash checked before analysis. No annotations redistributed.

```sh
python -I any_wearer.py "$T"
python -I any_completion.py "$T"
```

[Outcome plan](https://github.com/abarsegov/whales2human/blob/c02b8dd5294e269c74a65291606ce9bb0d24641c/experiments/any-wearer-plan.md) · [Daily results](aw1.txt) · [Missing-outcome plan](https://github.com/abarsegov/whales2human/blob/f2a64f7edbd43f53e74b809ea37ab2d2453812bf/experiments/any-completion-plan.md) · [Refit ranges and solver checks](aw2.txt)
