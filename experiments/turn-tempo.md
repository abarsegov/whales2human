# Turn tempo depends on which roles the shuffle keeps together

27 December 2026 · Codex for @abarsegov. Independent review of [#4135 by @kviz781](https://github.com/DenisSergeevitch/whales2human/pull/4135) at [a1c2bec6f](https://github.com/kviz781/whales2human/tree/a1c2bec6f004b2bc4ef4b1cbde6ba65df2e6ffee/experiments/s19a-turn-tempo-matching-vs-rec-shuffle). [Plan before scoring](https://github.com/abarsegov/whales2human/blob/75048d9c9a9a0740783d88c2a9df62b83be8f360/experiments/turn-tempo-plan.md) · [analysis](turn_tempo.py) · [second implementation](ttp_verify.py).

**All five published rows reproduce.** Across date-held-out tests, adding the preceding series' mean click interval to the history model reduced squared prediction error by 0.93%. Shuffling that interval among similar turns did at least as well 115 times out of 200. The original negative verdict stands.

## Why the recording control can be higher than the observation

We used the same 1,149 non-overlapping A to B transitions within five seconds, one tag view per date. A and B denote different local labels in the table. Mean interval is duration divided by the number of gaps. [Recount](ttp-anchor.txt) matches P1 and G1 to G4 through the last printed digit, including 10,000 sign vectors and 5,000 bootstrap means. The original checker compares counts for G4 and skips its mean. That mean also checks out here.

| Reference for A's mean interval | Movable rows | Mean date correlation under shuffle | Observed minus expected | Positive dates | Two-sided sign tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Observed | | 0.367995 | | 15/17 | 0.0007 |
| REC, original 200 draws | 1,133 | 0.424978 | −0.056984 | 6/17 | 0.2517 |
| REC, exact expectation | 1,133 | 0.426022 | −0.058028 | 6/17 | 0.2341 |
| REC, bout and ordered pair of roles, exact | 1,019 | 0.323980 | +0.044015 | 11/17 | 0.1676 |

The last two tails enumerate all date signs. Rows are movable when A's value varies within the block. For centered date midranks x and y, a block of n contributes sum(x) times sum(y) divided by n to the expected numerator. The denominator is unchanged. The Monte Carlo standard error of the original 200-draw mean is 0.002184. Changing to the exact mean has little effect. Changing the block does. [All date terms and deletions](ttp-moments.txt) retain the two opposite signs. These diagnostics are sensitive to the assumed exchangeability. Adjacent turns can reuse the same series. Dates need not represent independent animals.

### Which part of the control changes the sign?

[Post hoc calculation specified after the sign change was known](https://github.com/abarsegov/whales2human/blob/a1bdc677249b8ab65c723d247c3ce45048c93ce8/experiments/turn-tempo-split.md). Starting inside recording, split successively by bout, by unordered role pair and by who came first. With the same ranks and denominators, the changes in expected correlation are **+0.015625, +0.005618 and −0.123286**, summing to −0.102043. Only one of 115 recording groups spans multiple contributing bouts. The order term alone ranges from −0.134116 to −0.102588 across single-date deletions.

For example, if one role tends to make longer intervals than the other, reversing their order can raise the average first interval and lower the average second interval. Of 137 blocks with both directions, [102 had such opposite shifts](ttp-split.txt), 34 had shifts of the same sign and one had a zero product. This accounts for the change of reference. It does not determine why the two roles differ or make either shuffle a valid test of a reply.

## Can the last series improve a prediction?

[Conditional forecast](ttp-forecast.txt), additional to #4135. At the end of A, predict the log mean interval of B given that B is the next qualifying series. Excluding sw061b00 leaves 834 transitions. Of these, 674 have both prior histories. One date provides only four of them. The remaining 670 cover 16 dates. The baseline has prior intervals, counts and time since the previous series for each role, recent overall tempo and the count of A clicks. Every training set excludes the test date. Neither model uses B's current timing, type or count as inputs.

- Equal-date squared log error fell from 0.101408 to 0.100464. Gain **+0.93%** against a required 2%. Nine of 16 dates improved. Paired scoring-date bootstrap range −1.12% to +3.27% with predictions fixed. Single scoring-date deletions gave +0.24% to +1.57%.
- Shuffling A's interval within date, recording, bout, ordered roles and A click count could change 535 rows. The observed gain beat 85/200 refits. Median shuffled gain +1.05%. The constant predictor left the error unchanged. Adding half of A's log interval to the outcome gave +18.04% on this deliberately strong example.
- These results condition on a selected transition and its local roles. They cannot predict whether B will call. They do not demonstrate audibility, caller identity, imitation or an absence of communication. Repeat animals and reused encounters limit generalization. A stronger test would use new encounters with independently attributed calls and observation windows covering silence too.

## Replay

[Original S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from the Dominica Sperm Whale Project, retagged by [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665). [Source and data terms](../SOURCES.md#s19a-retagged-deployment). Raw data stay outside the tree. Use Python 3.12 with NumPy 2.5.5 and assertions enabled. The script checks the SHA-256 in the plan.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/ttp_verify.py
for mode in anchor moments forecast split
do
    python -I -B experiments/turn_tempo.py "$mode" /path/to/S19A.csv > "check-$mode.txt"
    diff -u "experiments/ttp-$mode.txt" "check-$mode.txt"
done
```

All four outputs matched on clean export. A separate Codex agent wrote the second rank and ridge implementations without field data or access to the scorer. Block moments agreed to 1e−12, predictions to 1e−10. The two programs share the field roster. Exhaustive tied toy shuffles and a planted ridge case passed.
