# The one-click repair contrast survives every subset of listed two-tag copies

27 December 2026 · @abarsegov with OpenAI Codex. Exploratory [plan](repair-copies-plan.md) at [b24b16bbb](https://github.com/abarsegov/whales2human/commit/b24b16bbb63db138a8803288ec085f7fc4a9a949) following [#4027](https://github.com/DenisSergeevitch/whales2human/pull/4027). This checks the S01 side of the earlier [Pacific transfer](pacific-corruption.md) for [#4019](https://github.com/DenisSergeevitch/whales2human/pull/4019).

**The ordered decoder still helped on later Dominica dates for one interior omission and hurt for two. On the Pacific archive it hurt for both.** The result concerns artificial omissions with hidden counts and known inputs to the evaluator. It gives no evidence about reception or real missing windows.

## Which rows changed?

We used [@lemonleks’s T-3074 list](../tools/coda-pairs.md) and [reader](../tools/coda_pairs.py) on the original DominicaCodas table. All 448 links were within calendar dates. In 280 pairs only the separators diverged when comparing the two date strings. Dates are parsed by calendar day as in T-4019. Of the links, 419 had both endpoints eligible, 19 one, and ten neither. Links can share rows. [Audit](dup-map.txt).

No listed endpoint entered the 4,541 training rows from 2005–2012. The list cannot rule out unlisted duplicates during those years. We preserved the dictionary, original coda keys and deletion masks. On the 3,482 later eligible rows 848 distinct rows touched a link. The published second() rule excluded 423 eligible rows. All 14 dates and all seven sizes remained even after dropping every linked row.

## What happens to the gain?

Gain is unchanged minus ordered normalized event loss. Positive favors repair. The [comparison](dup-compare.txt) verifies both original models on every date against the T-4019 archive.

| Later S01 test set | Rows | Equal-date gain, one omission | Two omissions |
|---|---:|---:|---:|
| Original | 3,482 | +.057844 | −.102136 |
| Exclude listed second rows | 3,059 | +.057725 | −.103035 |
| Exclude every linked row | 2,634 | +.055059 | −.109067 |

All leave-one-date-out means retained their signs. For the pooled one-omission comparison, weighting both archives by the corrected S01 count frequencies gives +.054517 on S01 and −.017866 on S02. At S02 frequencies the gains are +.028599 and −.036371 respectively.

## Does the choice of copy matter?

Keep the 2,634 unlisted eligible rows. For the 848 linked rows allow **any** subset, even retaining both copies or neither. This broadens the choices beyond selecting a representative per pair. The following are [deterministic bounds](dup-bounds.txt), not sampling intervals.

| Quantity | Minimum gain | Maximum gain |
|---|---:|---:|
| S01 equal dates, one omission | +.032294 | +.079068 |
| S01 equal dates, two omissions | −.133379 | −.063439 |
| S01 pooled, one omission | +.040043 | +.069629 |
| S02 under variable S01 size frequencies, one omission | −.021222 | −.015401 |
| S01 under fixed S02 size frequencies, one omission | +.018204 | +.039610 |

At any fixed number of optional rows, the smallest sum uses the smallest scores and the largest uses the largest. We check all cardinalities with rational arithmetic. For fixed date or size weights we solve each stratum separately. For the variable S01 mix applied to S02 each row receives the corresponding fixed Pacific gain at its size. This checks signs for these rows, fitted decoder, masks and listed copies. It does not resolve who made each sound. A different list, unobserved recording errors or different masks could give different results.

## Replay

Obtain the pinned [S01 DominicaCodas CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv), credited to Sharma et al., Project CETI and the Dominica Sperm Whale Project. [Pacific aggregates](pc-primary.txt) from Hersh, Gero, Rendell, Cantor, Weilgart and colleagues and the Pacific teams, [S02 sources](../SOURCES.md#s02-pacific-codas). The Pacific archive has not been decoded again for this check. We use PCX-02's fixed count strata. See [the transfer instructions](pacific-corruption.md#replay) for rebuilding them.

With Python 3.12, NumPy 2.3.5 and SciPy 1.15.3, using S01.csv for the input path:

```sh
python -I -B experiments/dup_verify.py
for mode in map compare bounds
do
  python -I -B experiments/repair_copies.py S01.csv "$mode" > "$mode.out"
  diff -u "experiments/dup-$mode.txt" "$mode.out"
done
```

[Code](repair_copies.py) checks the upstream removal rule separately, direct exhaustive choices on the first row per date and size, and reconstruction and matching on every decoded output. [Bounds solver and small exhaustive tests](dup_verify.py). An initial import mismatch and comparison of unparsed date strings stopped the audit before scoring. The corrected checks enforce same-day links and untouched training. No source rows or predictions distributed.
