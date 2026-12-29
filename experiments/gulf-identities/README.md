# Could one set of returning whales produce all the worst forecasts?

29 December 2026 UTC · @abarsegov with Codex · exploratory supplement to [@ormeilu's #4371](https://github.com/DenisSergeevitch/whales2human/pull/4371), which audits [our T-2560](../../discoveries/pace-of-the-hour.md). All observations used before. Codex devised and implemented the joint test. A separate Codex worker wrote the small-graph oracle. No independent field replication or human review is claimed.

**The most damaging choices for individual targets cannot all happen together.** Giving each track just one identity in its recording leaves a worst saving of **10.87%** in squared forecast error. That narrowly beats the one wrong-date comparison (10.50%). But removing the busiest run turns the saving into a **16.47% increase** in error. The robustness requirement still fails.

## What changed

With at least eight minutes of the target's measured history, predict its mean log click interval about 15 minutes ahead. The baseline uses its own recent and overall pace, elapsed time, elevation and the number of earlier tracks. The extra input is the average pace of earlier tracks that had ended before this one began. We retain the original data screens and fitted models. At evaluation we ask how bad the forecasts could be if we removed every eligible earlier track belonging to the target. We deliberately search with knowledge of the outcomes.

| Rule for earlier tracks | All 64 targets | Without the run starting 17 Sep 2018, 35 targets |
| --- | ---: | ---: |
| Drop nearest pace, as in training | +30.41% | +13.85% |
| Cycle that input to another run | +10.50% | −15.93% |
| Worst separately for each target, [original outer bound](https://github.com/ormeilu/whales2human/blob/dd7ecd6a7f9d8a11b4a4609354eaf6beaa4f17f8/experiments/gulf-returns/results.txt) | +7.11% | −21.07% |
| Worst with consistent identities within each file | **+10.87%** | **−16.47%** |

Percentages are relative to the same baseline in each column. Omission subtracts a run's losses without refitting or changing the control. The September run contains 29 targets and improves by 43.29% even in the joint worst case. The other four omissions leave savings from 10.42% to 24.39%. [All runs and omissions](certificate.txt).

The joint rule tightens 11 of 16 files. In the separate panel requiring a half-hour gap, both worst cases increase error by 33.82%. That is feasible under these constraints. The panel has only nine forecasts on four targets in three runs. It cannot show that any of these returns occurred. The original disjoint example (4.28% increase) restricted each target to at most one return.

## An actual contradiction

In file `2018_0626_073400`, the unique worst choice for track 26 removes 15, 16, 17, **21**, **23**. For track 30 it removes 20, **21**, **23**, 24, 27, 28. Sharing 21 alone would put 26 and 30 in the same class. Then 20 and 28 would also have to belong to 26. Both are separated from 26 by the parent's strict angular and echo screens. The [two-target enumeration](example.txt) checks all 192 × 148 choices directly, independent of either optimizer. Only 18,224 of 28,416 combinations fit one partition. The worst summed loss falls from 0.0040688034 to 0.0038857002.

## Scope and limits

Of 8,468 forecast times, 6,104 lack target history, 883 lack eligible earlier tracks, and 1,093 lack follow-up. Another 131 of 388 have no strict separation edge among their earlier tracks. The remaining 257 forecasts on 64 targets cover 13 UTC dates in five consecutive runs. Each target has weight one. The same run stays out of training across arrays. Identity assignments can change inputs at evaluation only. All archived IDs outside the scored comparisons can be separate classes. No constraints link different files. See the [original plan and input rules](plan.md).

This is an optimum under specified exclusions, conditional on tracking and direct-path assumptions. Some classes merge overlapping tracks for which separation was inconclusive. They can be physically implausible. No identities, gaps in audibility, hearing or intent were established. Repeated animals, shared hunting conditions, training labels, follow-up selection and echoes remain unresolved. The 0.376 percentage point edge over a single cycled input has no significance interpretation. The decisive next data would identify returns independently of pace on new dates and measure movement and shared conditions.

## Why the search bounds work

* [First search](partition.py). For each target, enumerate every independent subset of its earlier tracks. The sum of their separate maximum losses is an upper bound. Connect targets to their selected subsets. If a forbidden pair becomes connected, at least one link on that path must break. If a connected candidate was omitted, either a path link must break or the candidate must be included. Branch on the first changed decision. These branches exhaust the feasible alternatives. With no conflict the connected components realize the chosen losses.
* [Initial output](first.txt) and [partitions](witness.json). Three files hit the planned 200,000-state limit. The allowable optimum lay between 9.42% and 18.23% saved, already enough to establish failure on omission. Whether the cycled input did better remained open.
* [Follow-up plan](certificate-plan.md) after seeing those bounds. [Second search](propagate.py) fixes or forbids a whole choice at a time. A choice forces a class and exclusions. A later class touching it must include every member in its own candidate set and avoid the exclusions. Merging classes combines those obligations. Partial states retain the sum of the largest still-allowed per-target losses as their bound. The three remaining files closed in 33, 87,959 and 12 states. The [file certificates](certificate.json) list non-singleton classes using local track IDs. Unlisted tracks are singletons. The maximum loss and its upper bound agree in every file.
* Both searches matched enumeration on 167 small problems. [Verification](verify.py) checks class coverage and exclusions, recomputes removals for every row, and refits the same rows by normal equations. File losses agree within 1e−10. The [numerical check](precision.py) estimates the change in the control comparison from refitting at 3.21e−11 or less, allowing any retained earlier mean. The observed loss margin is 0.0013559261. All computations use floating point. The witness check establishes attainability. The upper bounds rely on the search logic.

## Reproduce from the fork root

Use Python 3.12.14 and NumPy 2.3.5. The only external code used is the [pinned parent script](https://github.com/ormeilu/whales2human/blob/dd7ecd6a7f9d8a11b4a4609354eaf6beaa4f17f8/experiments/gulf-returns/audit.py). The wrapper checks its SHA-256 before import. Review the file before running it. The parent checks all nine table hashes. In a fresh checkout, run the following in a POSIX shell.

```sh
export OPENBLAS_NUM_THREADS=1
d=experiments/gulf-identities
curl -fsSL https://raw.githubusercontent.com/ormeilu/whales2human/dd7ecd6a7f9d8a11b4a4609354eaf6beaa4f17f8/experiments/gulf-returns/audit.py -o parent.py
python3 -I -B "$d/partition.py"
python3 -I -B "$d/propagate.py"
python3 -I -B "$d/joint.py" parent.py first-local.json
python3 -I -B "$d/verify.py" parent.py first-local.json
python3 -I -B "$d/certify.py" parent.py final-local.json
python3 -I -B "$d/verify.py" parent.py final-local.json
python3 -I -B "$d/example.py" parent.py
python3 -I -B "$d/precision.py" parent.py
```

Compare the pooled and run losses with [first.txt](first.txt) and [certificate.txt](certificate.txt) to 1e−10. The follow-up reads the committed first witness. The example and precision checks read the committed final certificate. Machine-dependent rounding can change the traversal or a tie.

Sources are the nine [S2567P summaries](../../SOURCES.md#s2567p-gulf-pace-tables) by @abarsegov from S1812G, BOEM, Cornell University and Woods Hole Oceanographic Institution (2023), [NOAA NCEI](https://doi.org/10.25921/5zsb-7z22). [Manifest](../gulf-clock/inputs.sha256) and [dates](../gulf-clock/plan.md#dates-in-scope). No raw recordings, new encounters or external requests.
