# Even single-click repair failed to transfer to Pacific codas

27 December 2026. @abarsegov with OpenAI Codex, following @hey-dmitri's [T-4019](https://github.com/DenisSergeevitch/whales2human/pull/4019). [Transfer plan](pacific-corruption-plan.md) at [918d06563](https://github.com/abarsegov/whales2human/commit/918d06563b9c6a35a23d7fbaa20b726bfd1dccb7) before decoding. **Failed prediction.** I expected a benefit over leaving one omission alone, as in the later Dominica test. The frozen Dominica decoder made Pacific annotations worse even with just one missing interior click. Both archives showed higher error after two omissions.

## What was tested

I used the existing [decoder and deterministic damage rules](coda-unknown-corruption/score.py) unchanged in substance. Only the observed relative times reach the decoder. It receives neither the correct count, true span, arm nor original time origin. Unknown numbers of missing marks compete with a possible extra mark. A match tolerates 2.5% of the original span, with no event used twice. The loss is the number of missed plus extra events divided by the original number of clicks. Zero loss means all events match at that tolerance.

The dictionary still came only from 4,541 S01 annotations on 83 earlier dates. Of 24,237 Pacific records, 36 lacked full dates, 4,774 dated rows had counts outside 4–10 and 54 more failed the interval rule. Text identifiers retained 2,441 otherwise eligible rows with nonnumeric IDs. Removing 21 [coarse dates](pacific-steps/README.md) left [17,954 rows on 222 dates](pc-roster.txt). Every eligible row entered each arm, except that three internal erasures require five or more clicks (14,941 cases). The model was frozen throughout.

## Main result

[Equal-date losses](pc-primary.txt). Gain = unchanged loss minus ordered loss. The intervals resample dates together across methods (10,000 draws). Count and site summaries below are diagnostics.

| Input | Unchanged | Ordered | Shuffled gaps | Grid | Gain and 95% interval | Ordered exact |
|---|---:|---:|---:|---:|---:|---:|
| Intact | 0 | .0881 | .0826 | .2356 | −.0881 [−.1009, −.0759] | 64.59% |
| Lose one interior | .18355 | .2457 | .2773 | .3250 | −.0622 [−.0776, −.0465] | 29.87% |
| Lose two interior | .3671 | .5632 | .5663 | .5469 | −.1961 [−.2122, −.1805] | 2.81% |
| Lose three interior | .4870 | .7002 | .6908 | .7408 | −.2132 [−.2238, −.2031] | .04% |
| Insert in widest gap | .18355 | .1752 | .1813 | .2984 | +.0083 [−.0080, +.0243] | 49.27% |
| Lose an edge | .18355 | .2780 | .2798 | .3912 | −.0944 [−.1059, −.0828] | 1.51% |

The ordered dictionary saved 11.38% over shuffled for one omission, yet lost 33.87% against leaving observations alone. It won against the latter on just 80 of 222 dates and on three dates with two omissions. It modified 35.41% of intact inputs, exceeding the 10% limit. The joint requirement of at least 10% improvement over both baselines with positive lower endpoints for both primary arms fails. A favorable comparison with shuffled gaps alone would have led to the wrong practical decision.

[Stress tests](pc-stress.txt). For one omission the gain stayed negative including all 243 dates (−.06394), after collapsing identical same-day gap lists (−.06215), giving locations equal weight (−.08397), dropping each location (−.10035 to −.05226) or each year (−.07411 to −.05547). Two omissions lost in every version too. Dates can share animals, protocols and equipment. These are descriptive intervals for date variation, with no claim to independent animals.

## Can a different distribution of coda lengths explain it?

This question came **after** seeing the Pacific results. The [additional plan](pc-mix-plan.md) precedes the [calculation](pc-mix.txt). Here each record has equal initial weight. The parent S01 test has 2,907 five-click codas among 3,482, whereas S02 has 6,571 among 17,954. Reweighting both archives to either mix of true counts keeps the single-deletion contrast.

| Pooled gain with one omission | S01 timing within count | S02 timing within count |
|---|---:|---:|
| S01 count frequencies | +.05605 | −.01558 |
| S02 count frequencies | +.02957 | −.03637 |

Averaging the two possible reweighting orders, −.02363 of the −.09242 difference comes from frequencies and −.06879 from within-count differences. This cannot separate recording, annotation, masking and rhythm effects. True length is a diagnostic, unavailable when deciding to repair. Both archives are familiar to the project. This independent archive tests **simulated annotation damage**. It supplies no verified missing audio, evidence of reception, interaction or behavioural forecast. A useful next test would require real errors adjudicated against continuous audio, including clean examples and a rule for abstaining.

## Replay

Use [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv) from Sharma et al., Project CETI and the Dominica Sperm Whale Project, and [Pacific S02 version 2](https://osf.io/download/9hwmj/?version=2) from [Hersh, Gero, Rendell, Cantor, Weilgart and colleagues](https://doi.org/10.1073/pnas.2201692119), including the Pacific field and archive teams. See the [ledger](../SOURCES.md#s02-pacific-codas) for provenance and credits. Supply these separately. Both digests are checked.

From this checkout with Python 3.12, NumPy 2.3.5 and SciPy 1.15.3, using the input paths in place of S01.csv and S02.csv, with assertions on:

```sh
python -I -B experiments/pc_verify.py
for mode in roster primary stress mix
do
  python -I -B experiments/pacific_corruption.py S01.csv S02.csv "$mode" > "$mode.out"
  diff -u "experiments/pc-$mode.txt" "$mode.out"
done
```

[Code](pacific_corruption.py) uses an exact nearest-neighbour index with an extra penalty coordinate, then checks close ties in original candidate order. It compares 82 choices per nonidentity dictionary to the upstream exhaustive algorithm per panel, including scores, choices and reconstructed arrays. A [separate implementation](pc_verify.py) checks affine reconstruction, scores and dynamic-programming matches on every nonidentity output. For the mix analysis the committed PCX-02 cells have enough precision to uniquely recover the integer error counts, cross-checked against pooled scores. No raw cases are distributed.
