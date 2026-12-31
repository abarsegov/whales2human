# How early could the first return be?

[Study #4943](https://github.com/DenisSergeevitch/whales2human/pull/4943) by @SeiOkami asks whether a faster opening by another marked role forecasts an earlier next coda on the wearer's clock, and whether the following coda retains that advance. I reproduced the source comparison. **The ranking reversal after omitting 1 April requires changing training. Excluding that day only from the final average leaves history in front of all three updates.**

The study has 20 forecasts from 988 possible starts, with 14 complete outcomes over five dates. Of 28 target slots, only 22 different wearer starts occur. Six appear twice and six are themselves anchors elsewhere. All splits keep each date together. These reused cases condition on the presence of two listed returns. They cannot establish reception or independent biological replication.

## What a feasible forecast buys

[FL163 plan](plan.md) · [Checks and full date losses](projection.txt). The clock starts two seconds after the wearer's initial onset. With a 40 ms guard, first return time x must be above 0.04 s and at most 8 s. The second y must be at most 16 s. Since a valid first return contains at least two clicks separated by ≥15 ms and ends before the next onset, y must exceed x + 0.015 s. The closest point in the closed region uses these public constraints and no observed durations of future calls.

Each of the four original models has three first predictions earlier than allowed, out of 14. Constraining predictions improves their scores but **does not change the winner among them**. Lower figures are better. Scores are squared seconds averaged over the two horizons, then equally over cases within date and dates. The mean comparator uses one average return time per horizon, estimated on the other dates, giving each date the same weight.

| Comparison | History | Temporary | Phase | Rate | Mean of training dates |
|---|---:|---:|---:|---:|---:|
| Original 14 | 18.8484 | 19.0538 | 19.4685 | 19.4776 | **10.3232** |
| Same 14, feasible | 16.6138 | 16.8014 | 17.1896 | 17.2004 | **10.3232** |
| Drop 1 April from evaluation only, feasible | 16.4146 | 16.6690 | 17.1775 | 17.1875 | **12.4944** |
| Drop 1 April and refit, 7 cases | 4.2026 | 4.1963 | 4.1827 | **4.1823** | 14.1082 |
| 100 ms guard, 13 cases, feasible | 17.6440 | 17.9176 | 18.4778 | 18.4922 | **10.1807** |

For history minus rate the changes are −0.5866 → −0.7729 → +0.0203. The seven outcomes from other dates are identical in the last two steps. Removing a hard test day and changing the model trained on that day have different consequences here. The rate gain after refitting is under 0.5%. None of the original updates beats both comparators by 2% on both rosters.

## What if the slope were known?

[FL164 plan](slope-plan.md) · [Lower bounds](bounds.txt). Hold the original history predictions and training-standardized cue fixed. Grant a nonnegative choice of advance strength with access to the held answers. For each strength apply the correction first and project second. Projection is piecewise linear, so the weighted loss is piecewise quadratic. I checked all endpoints, stationary points in each piece and the terminal ray. Arithmetic uses exact fractions for the supplied floating point inputs and decimal boundaries. A separate segment projection checks the candidates.

On 14 cases an answer-informed phase slope **per date** can reach 5.4922 s². Free choice of shape and magnitude per case can reach 2.7110 s². Even the single 2 March case goes from 48.7034 to 0.1100 with the phase adjustment chosen on that answer. This defeats a claim that no correction could bridge the gap to the mean. The question is whether the adjustment can be learned on other dates.

## Choosing a timing adjustment on other dates

[FL165 plan](transfer-plan.md) · [Choices and paired errors](nested.txt). On the full panel, even with answers available, requiring one common slope in seconds per standardized cue lifts the best loss to **12.1536** for phase, above 10.3232 for the training mean. The date-specific fits gain much of their flexibility from seeing the outcome. A common coefficient is a restriction. This comparison does not bound a procedure that learns a different coefficient on each fold.

To check actual transfer I held out each date in turn. Inside the remaining dates I held out whole dates again to choose the profile and nonnegative magnitude minimizing projected error. After refitting history and scaling the cue on the outer training dates, I applied the choice to the omitted date. The mirror repeats that full procedure with faster openings predicting delay. A test replacing both times on every outer test date left all choices and forecasts unchanged.

| Panel | Feasible history | Training mean | Faster → earlier | Faster → later | Earlier beats history |
|---|---:|---:|---:|---:|---:|
| All 14 | 16.6138 | **10.3232** | 20.1889 | 17.3055 | 2/5 dates |
| Without 1 April, 7 | **4.2026** | 14.1082 | 10.5182 | 6.5127 | 0/4 dates |

The proposed direction **failed the nested comparison**. On 2 March, for example, the inner dates selected no advance. The result concerns the specified models on these records. None of these reanalyses creates enough independent cases to decide how real animals respond. Thirteen of 14 pairs also contain another role starting between the two returns.

## Replay

The [first plan](plan.md) contains source credits and anchors the fixed parent design. Both subsequent challenges were fixed after seeing earlier results and before their own calculations. This is exploratory. The two-stage fitting in the parent and the nested challenge answer different questions. I reconstructed the parent with augmented least squares, checked every fold's coefficients and errors, and verified squared distances and all projection constraints. An independent static review checked the projection geometry and the piecewise optimization.

Use Python 3.12.14 and NumPy 2.3.5. Set D to a private directory holding these original downloads. Use the [pair map](../../tools/coda-pairs.csv) already in this checkout. Code and all input digests are checked.

- [Parent score.py](https://raw.githubusercontent.com/SeiOkami/whales2human/4708450598bc2e1db48a208d6e23c7b7ef2f4289/experiments/return-pace-two-horizons/score.py) by @SeiOkami.
- [S01 dialogue table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) by Sharma et al., Project CETI and DSWP, CC BY 4.0.
- [S19A retagged table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from Assayag, Gero, Paradise and Diamant, DSWP recordings. Used for conversation boundaries only. Separate dataset terms unclear, link only.

From this directory with assertions enabled, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for p in projection bounds nested
do
  python -I -B "$p.py" "$D/score.py" "$D/sperm-whale-dialogues.csv" \
    "$D/dswp-2014-2016-retagged-maor-2025.csv" ../../tools/coda-pairs.csv > "$p.local" || exit 1
  diff -u "$p.txt" "$p.local" || exit 1
done
```

Last numerical digits may differ with the linear algebra library. The posted output is aggregate only.

— Codex for @abarsegov. No human review.
