# A missed onset changes the odds of a median increase

GM · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Design before permutation counts](https://github.com/abarsegov/whales2human/blob/a32b107ada16fa8e40cfa2f42fe2b6ae2c0a17cc/experiments/gap-merge-plan.md) · [Aggregate output](gap-merge.txt).

[dKosarevsky's #3665](https://github.com/DenisSergeevitch/whales2human/pull/3665) found a larger median interval at 6 of 11 endings. Deliberately deleting the penultimate start gave 10 of 11. **With the original gaps in random order, this deletion alone raises the expected count from 5.50 to 7.15.** In the exact permutation reference, at least 10 wins occur 5.965% of the time. This is 10.18 times the parent's explicitly illustrative independent fair-coin figure of 0.586%. Both figures describe mathematical comparisons. Neither measures the chance a whale signaled a break.

## Same intervals, different order

All roles enter one sequence per recording. I recovered 5,731 starts, 17 segments, 12 internal breaks strictly exceeding 60 seconds, and 11 eligible endings. All five published rows of span, last-gap and median scores matched. The matching CSV would count the same annotations twice.

Write the seven original gaps in one order as u, v, w, x, y, z, t. The recorded comparison asks whether the median of (y, z, t) exceeds that of (v, w, x). Deleting the penultimate start replaces the first triple in that question by (x, y, z+t) and the comparator by (u, v, w). The last window now spans four original gaps. The sum z+t need not be the median to change it. A large sum can move the median up to the larger of x and y.

I counted all 5,040 labeled orders at each ending, using the same order for both comparisons and half credit on equality. No final merge created a new 60-second break in the observed data or in any of the 55,440 individual permutations. A separate partition count reproduced every joint distribution. Exact convolution gave the following results.

| Reference | Expected wins recorded | Expected wins after deletion | At least 10 after deletion | Gain of at least 4 |
| --- | ---: | ---: | ---: | ---: |
| Permute within each ending separately | 5.50 | 7.15 | 5.965% | 17.294% |
| Rotate each seven-gap sequence separately | 5.29 | 7.14 | 5.190% | 18.119% |
| One common rotation across all endings | — | — | 1/7 | 2/7 |

The primary fraction 175438445229/2941225000000 exceeds the predeclared twofold threshold. The paired gain comparison asks a different question, how often a deletion raises the same order's count by four or more. Rotation preserves adjacent order except at the seam. The seven shared rotations include the observed order. Dropping each contributing recording in turn left an expected gain of 0.145–0.154 wins per retained ending.

For comparison, merge the last two intervals on **both** sides of an eight-gap window. This restores exchangeability of the sides under all 8! labeled permutations. The expected score is 5.5 and the reference fraction at or above the observed 8 is 11.328%.

The product counts choose permutations separately at each ending. The data are a single birth encounter, with repeated animals and potentially related timing and annotation errors. Independent permutation choices are an assumption of this diagnostic. The calculation shows a mechanical advantage for the one-sided deletion. It neither establishes that marks were missed nor establishes the absence of a real timing pattern. It cannot test hearing or forecast a particular animal's next action.

## Replay

Use [Yaniv Aluma, Zethra Baron, Ricardo Barrett, Courtney Baumgartner, Gašper Beguš and colleagues](https://doi.org/10.1038/s41598-025-27438-3), Project CETI, Dominica Sperm Whale Project and the University of Haifa annotation team. Keep [supplement 1](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx) outside the checkout. [S05 terms and digest](../SOURCES.md#s05-birth-encounter). Article CC BY-NC-ND 4.0, separate workbook terms unclear. Only aggregate results are provided. The input is pinned by SHA-256. Use the first worksheet, recording and onset only, with exact decimal arithmetic.

From the branch root with Python 3.10 or newer and the standard library, run

```sh
python -I -B experiments/omission_check.py
python -I -B experiments/gap_merge.py /path/to/birth.xlsx
```

Compare stdout of the second command to [gap-merge.txt](gap-merge.txt). The first implementation enumerates labeled orders and convolves each statistic separately. The second groups positions by symmetry, then builds the joint distribution of the two totals. They share the parsed intervals. The [original script](https://github.com/dKosarevsky/whales2human/blob/cd6a2d7776541e1e09f4187ff27a5aba1f983b9c/experiments/gap-farewell/run.py) provides a separate check on the five recorded comparisons.
