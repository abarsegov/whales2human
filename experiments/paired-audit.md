# A quarter audit missed the direction about one time in three

PGA-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [Plan before scoring](https://github.com/abarsegov/whales2human/blob/b89531c65cbdc0464b5ce5d562a2ad80b46c39e3/experiments/paired-audit-plan.md)

**Estimating a total well did not ensure a reliable answer to which role tends to come next.** With two uniformly drawn slots in each group of eight gaps, a corrected estimate has exactly the right mean over all draws. Its sign agreed with the complete catalogue in only 62.62% and 65.35% of simulated audits on two artificial loss patterns. Even before deleting marks, leaving out one date reversed the direction in three of 14 cases.

This is a failure of a proposed measurement procedure on a known list. No audio was reviewed. A credit outside the tag wearer can represent multiple animals. Missing annotations, uncertain callers, repeated animals and dates, changes of activity and different sensors all matter. These pooled fractions do not establish an individual response, a causal effect or a prediction on new encounters.

## What the answer key says

Use [the same 221 fixed blocks and 2,888 marks](gap-quartets.md) as [T-3813](https://github.com/DenisSergeevitch/whales2human/pull/3813). Count consecutive retained credits only within each block. For the full list, 0 denotes an outside credit and 1 a wearer credit.

| Current credit | Next 0 | Next 1 | Fraction next 1 |
|---|---:|---:|---:|
| 0 | 994 | 643 | 39.2792% |
| 1 | 635 | 395 | 38.3495% |

The difference is +0.9297 percentage points. Write the table as T = (00, 01, 10, 11) in row order. Multiplying the difference by the two positive row totals gives Q(T) = T01 T10 − T00 T11 = 15,675. Only the direction of the association is tested here. The count of equal neighbors is E = T00 + T11 = 1,389. The artificial masks hide interior switches or interior repeats relative to the previous **full** mark, always retaining both block endpoints.

## What a second pass recovered

| Quantity | Hide switches | Hide repeats |
|---|---:|---:|
| Visible Q before audit | −277,766 | +403,631 |
| Bias of Q from multiplying estimated counts | +1,144.29 | +4,339.71 |
| Bias after covariance correction | 0 | 0 |
| Exact SD of corrected Q | 44,143.83 | 42,899.59 |
| Absolute target divided by SD, required ≥2 | 0.355 | 0.365 |
| Corrected sign hits / 50,000 | 31,308 | 32,674 |
| 95% Wilson interval for simulation hit rate | 62.19–63.04% | 64.93–65.76% |
| Uncorrected sign hits / 50,000 | 31,734 | 34,676 |
| Nominal 95% interval coverage for E | 93.344% | 87.812% |
| Variance of E, independent quarter review | 594 | 41,982 |
| Variance of E, one slot in four | 120 | 5,418 |
| Variance of E, two slots in eight | 122.57 | 8,064.86 |
| Worst seconds among 7,813.79 | 2,046.67 | 2,097.85 |
| Worst fraction with two seconds per real assignment | 25.89% | 26.39% |

Both sign gates failed. The positive bias of the uncorrected statistic happened to favor the full-list sign here. Choosing it after seeing the truth would be misleading. The Wilson limits measure Monte Carlo error conditional on one catalogue. The E interval is the estimate plus or minus 1.96 estimated standard deviations. The second mask failed even the planned 93% coverage floor. Neither interval describes a population of whales.

Expected review was 1,953.45 recording seconds per mask. The maximum is the sum of the two most expensive slots per group. Both masks passed the budget test at both setup costs. The paired method paid some variance relative to [one slot in four](gap-quartets.md) to make the covariance estimable. Real effort, gaps outside the anchors, overlaps, missed marks on review and wrong first-pass labels are outside this calculation.

## Why two draws matter

Split visible gaps by whether their endpoint credits agree. Within each class order by decreasing duration, breaking ties in fixed input order. Partition into sets of eight and pad the last with dummy slots. Draw one of the 28 distinct pairs uniformly and independently in each set. A real gap needs a verified full interior, even when it is empty. Its correction d is the transition table of the entire anchored path minus its one visible edge. A dummy contributes zero at no cost.

Each slot has inclusion probability 1/4. Add four times the sampled corrections to the visible table to get U. Within each group the 28 possible increments are 4(d_i+d_j). Averaging their centered outer products gives (24/7) times the sum of centered slot outer products. Averaging 12(d_i−d_j)(d_i−d_j)ᵀ gives the same matrix by the sum-of-pairwise-differences identity. Sum the observed matrices across groups to get V. Therefore

- Q(U) − V[01,10] + V[00,11] is unbiased for Q(T).
- The sum of 12 times the squared difference of the two equal-count corrections in each pair is unbiased for the variance of E(U).

For one slot in four this is generally impossible. Consider a quartet with gaps 00 and 11 and two dummies. In each real gap its own label can be inserted once or omitted, independently as a possible completion. Across the four completions the alternating sum f(1,1) − f(1,0) − f(0,1) + f(0,0) is −1 for Q and −2 for the design variance of estimated E. Any expected statistic from seeing at most one of those interiors has alternating sum zero. Observing pairs resolves this particular obstruction. The same proof does not supply an unbiased variance estimate of the corrected quadratic statistic from a single paired audit.

## Checks that challenged the result

- **Exact calculations.** The [main program](pga_benchmark.py) accumulates variance as independent groups enter. If the previous centered count error is S and the new centered error is x, the new Q error adds h = Q(T+x) − Q(T) − the sampled bias correction, plus the bilinear interaction Q(S+x) − Q(S) − Q(x). The old error, h and the interaction are uncorrelated by centering and independence. The interaction variance uses the accumulated covariance of S. For fixed endpoints the 01 and 10 increments coincide. The [separate calculation](pga_reference.py) uses a different parser, all four cells and a sum over pairs of groups. Both use the hidden key to evaluate precision, unavailable in a real single audit.
- **Date deletion.** Both methods matched for all 28 deletions and the mixed mask. Dropping 061b, 085a or 091a made the full-list Q negative. All 28 budgets passed. No deletion met the precision gate. With different masks on odd and even blocks the target was only 0.206 SD from zero.
- **Sparse errors.** Let eight gaps all have endpoints 00. Just one contains an extra 0. With probability 3/4 the estimated variance is zero and the interval misses the full equal count. True design variance is 3. The mean estimated variance is also 3. Coverage is only 7/28.
- **One unreadable selected gap.** With 00 and 11 plus six dummies, suppose both real gaps were selected, 11 is verified empty and 00 is unreadable. At most three hidden marks allow 15 completions. True Q spans −4 to +4 and the corrected audit statistic spans −13 to +19. With no cap, k interior zeros give audit Q = −1−4k. An alternating path from 0 through k ones back to 0 gives 3+4k². No finite two-sided limit follows from the endpoints alone.
- **Exhaustive tests.** [2,116,296 short outcomes and 784 two-group outcomes](paired-audit.txt) exercise the means, variance and padding. [Full output](pga-benchmark.txt) and [stress output](pga-stress.txt) include the frozen simulations and exact checks.

## Reproduce

Python 3.10+ standard library, assertions enabled. Set CSV to the unmodified [S19A input at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). The benchmark checks its SHA-256. From this revision run

```sh
python3 -E -B experiments/paired_audit.py
python3 -E -B experiments/pga_benchmark.py "$CSV"
python3 -E -B experiments/pga_stress.py "$CSV"
```

[Sampling, scoring and conditional bounds](paired_audit.py) take a visible frame and separately supplied review results. Store the draw before review. Do not substitute an empty string for an unknown interior. **Stop this design for sign determination at this budget.** A future field audit would need a stronger review protocol and independent data.

[S19A](../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Artificial masks by @weals-theater. No raw rows or recordings included.
