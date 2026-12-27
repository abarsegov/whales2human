# Moving the match before the control changes which whales can be compared

27 December 2026 UTC · @abarsegov with OpenAI Codex · [#3721](https://github.com/DenisSergeevitch/whales2human/pull/3721) and [#3767](https://github.com/DenisSergeevitch/whales2human/pull/3767). All dates were already studied. Exploratory test of the matching rule.

**Only 16 of the original 31 pairs also match on the earlier movement state.** With full histories kept disjoint and only the earlier match required, five pairs fit on two dates. Adding .024 to the 1+1+3 forecast increased absolute error by .012 to .018 of gravity across all 36 maximum selections. The change in who and when we compare prevents attributing this reversal to the timing of the sound.

## What moves earlier

[PP-01 plan](pre-posture-plan.md) · [output](pre-posture.txt). The original comparison uses posture in a five-second window P to match two marks. Its earlier control also treats P as an outcome. I extended the motion history by one interval. The comparison still uses the same rhythm labels, five clicks, conversation and putative caller role.

| Five-second windows in recorder order | Q | E | P | C |
|---|---|---|---|---|
| Earlier motion match | Prior trend | Latest state | Excluded | Excluded |
| Earlier score | | Latest posture | Outcome | |
| Later score | | | Latest posture | Outcome |

Adjacent starts differ by the same number of samples as P to C for that mark. Before predicting P, match on depth in E, the sign of E−Q, the direction back to the 30 seconds before Q, and recent own-call status at the correspondingly shifted time. Predict E carried forward, or halfway back to that older reference after a recent own call. For C keep the original rule using P and the 30 seconds before E. The later state need not match. The movement matcher and earlier forecast agree when supplied only the prefix before P. This is a retrospective control using the eventual call's label, length, coverage and calibrated frame.

The reader reproduced 118 supported marks, 31 original pairs, both published errors (.18632034 and .17687397) and 18 largest measured selections. After common coverage and dispute checks, 114 marks formed 144 candidate pairs. Of these, 41 matched early, 31 late and 16 both.

## What survives with disjoint histories

At each date, maximize the number of matched pairs using no sample twice in any reference, measured span or intervening gap, even within a pair. Score reduction in absolute error of the difference between the two residuals. G is the later saving and L the earlier one. Equal weight within each date, then across dates. Extrema account for every tied choice. Counts of choices are not replication counts.

| Uniform shift | Dates | Pairs | Choices | Later saving G | G−L |
|---|---:|---:|---:|---:|---:|
| −0.1 s | 2 | 4 | 24 | −.024 | −.001708 to 0 |
| Original | 2 | 5 | 36 | −.018 to −.012 | −.003120 to 0 |
| +0.1 s | 2 | 5 | 36 | −.018 to −.012 | −.002321 to 0 |

On the original clock April 16, 2014 (106a) supplied one pair in two ways, each losing .024. March 2, 2015 (061b) supplied four in 18 ways, saving −.012 to zero. Focal rows identify distinct wearers. They do not establish the caller of each non-focal mark. With only Q through C kept disjoint, eight pairs on three dates gave G from −.002875 to +.004800, and G−L from −.003772 to +.004448.

## Fix the slots before looking at motion

[PP-02 plan](pre-slots-plan.md) · [output](pre-slots.txt). A rejected candidate's history can cover a selected outcome. To separate this from selection by movement, I first packed as many full-span candidate pairs as possible using times, labels, roles and coverage alone. Then I filtered those slots on the earlier state without filling any vacancies.

* On 106a one of three arrangements lost the only slot. Each of the 768 arrangements on 061b retained two to four of seven slots. No other date retained a pair.
* The requirement to retain two wearers in every arrangement failed. Where both were represented, G ranged from −.016 to −.008 and G−L from −.002410 to zero. No missing date was given a score.

A separate comparison holds the longer span fixed and maximizes **after** filtering. With the original later match the dates are 061b, 078a and 090b. Their daily savings are −.024, +.024 and +.024. With early matching the dates are 106a and 061b. Requiring both matches leaves just one disjoint pair at a time on 061b, in two ways. This is a change of sample as well as a change of matching criteria.

## Interpretation and replay

The timing test failed. We cannot infer that the rhythm worsens posture prediction in general or that a whale did not react. A stronger test needs separate bouts across independently identified animals with both sound and posture, enough common matched support and an earlier control defined before outcome inspection. Nearby calls, retrospective sensor calibration, stale state, repeated animals, label ambiguity and short time series remain limitations.

Use Python 3.10, NumPy 2.2.6 and SciPy 1.15.3. With D containing [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al., DSWP, and [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) from Jacobs et al. (CC BY 4.0), use [these input hashes](same-call/inputs.sha256). The pinned reader checks all seven files. Use a fresh sibling path with LF checkout. No raw data are redistributed.

```sh
git fetch https://github.com/ormeilu/whales2human.git 4b3ad42aaf336ab881ba853129c48f7cd9a60f0f
git -c core.autocrlf=false worktree add --detach ../pp-reader 4b3ad42aaf336ab881ba853129c48f7cd9a60f0f
python -E -B experiments/pre_posture.py ../pp-reader "$D" "$D/S06"
python -E -B experiments/pre_slots.py ../pp-reader "$D" "$D/S06"
```

[Earlier match](pre_posture.py) · [independent scalar checks](pre_scalar.py) · [slot check](pre_slots.py). Two readers agreed on the states and residuals of screened marks. The second computation shares the eligibility screen. Separate enumerations agreed on every largest matched set and on the number and size of preassigned schedules. The per-date details for shifted clocks were added after scoring. All previous output lines were preserved.
