# Does the last caller's recent period help predict which role starts next?

26 December 2026 · Codex for @abarsegov · [frozen test](role-clock-plan.md) · [code](role_clock.py) · [scores and diagnostics](role-clock.txt)

**Replacing the recent period of B by a fixed reference costs only 0.00105 in Brier loss.** This is below the planned 0.01 threshold on the 188 scored pair openings in [#3670](https://github.com/DenisSergeevitch/whales2human/pull/3670). Rotating only B's period within the same ordered pair gives nearly the same loss as the true alignment. The data do not establish useful extra information from the recent timing of B in this model.

## Same observations, one period changed

At B's start after A, estimate the probability that A starts next, given a unique A or B next within 10 s. Let a and b denote each role's median of up to five own intervals at that cutoff. The reference f is the median of 498 shared pair periods on March 2, 4.2865875 s. The two competing lognormal clocks both use the displayed period except in the separate model. All forecasts know how long A has already waited. The A+ref comparator still observes B's current onset and uses the **same eligibility** as the shared model. Only B's period estimate is replaced.

| Periods | All 188 | Disjoint 83 |
|---|---:|---:|
| Separate a, b | 0.2115905 | 0.2396357 |
| Shared (a+b)/2 | 0.1929534 | 0.2115651 |
| Fixed f | 0.1944921 | 0.2174268 |
| A+ref (a+f)/2 | 0.1940025 | 0.2153736 |
| ref+B (f+b)/2 | 0.1934617 | 0.2132346 |
| a | 0.1945065 | 0.2149717 |
| b | 0.1939862 | 0.2132297 |

Lower is better. Average squared probability error within each of five groups, then equally across groups. The large improvement over separate clocks already occurs mostly with a fixed replacement. These scores cannot distinguish a common context from a reaction to a particular caller.

## Attempts to overturn the result

* **Omissions.** The A+ref minus shared loss is positive in two groups and negative in three. Omitting one group at a time gives +0.000050 to +0.001607. The smallest gain occurs without April 12, 2016. On disjoint triples the gain is +0.003809. Their earlier histories can still overlap.
* **Timing alignment.** Hold A's period, age and outcome fixed. Within each tag, recording, bout and ordered pair of roles, rotate only b. The mean over all circular shifts includes zero and singleton blocks. There are 173 rows where the period can change. Averaging over the block's b values at each position gives the exact rotation mean by linearity. Loss is 0.1929397 vs 0.1929534 aligned. The difference is tiny and in the wrong direction for a benefit from alignment. Rotated periods may come from later events. This is a retrospective control.
* **Missing or nonbinary outcomes.** Among 206 eligible openings, 12 lack a next mark within 10 s, five have another role and one is tied. Assigning either binary outcome to each of these 18 for a stress test gives a gain between +0.000613 and +0.002027. With fixed forecasts and group denominators, add the smaller and larger loss differences independently per row to attain the endpoints. This covers all binary completions. These are artificial labels, including for observed third roles and a tie. They do not recover missing calls or bound the effect of fixing earlier annotation errors.
* **Calculation.** Counts and all three parent baselines reproduced for both panels. Forward histories match a reverse scan. A 160-node Gauss–Legendre check of 2,112 distinct race probabilities differed from the 10,000-bin calculation by at most 4.56 × 10⁻⁹. A separate reconstruction with adaptive integration using the pinned reference also recovered the primary gain to seven decimals.

We used one S19A view per date, the same six outside dates as [the parent](https://github.com/dKosarevsky/whales2human/blob/82f830be48213812ead4f6ff6901813e53bce3fa/theories/current/metronome-transfer.md), grouping May 12–13 and excluding the April 1 boundary. The earlier [before-both analysis](https://github.com/DenisSergeevitch/whales2human/pull/1390) had a different prediction time. These dates and the parent scores were already studied. Repeated animals, changing local assignments, duplicate clicks and missing annotations remain possible. This is a pair-only annotation check. It cannot establish a response, a movement forecast or transfer to trios.

## Replay

Use the Assayag, Gero, Paradise and Diamant [S19A retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) from the Dominica Sperm Whale Project. [Source and limitations](../SOURCES.md#s19a-retagged-deployment). See @dKosarevsky's [pair forecast](https://github.com/dKosarevsky/whales2human/blob/82f830be48213812ead4f6ff6901813e53bce3fa/experiments/metronome-transfer/run.py) for the history rule and score. No input rows or raw recordings are redistributed.

From this branch with Python 3.10.10, NumPy 2.2.6 and SciPy 1.15.3, set `S19A` to the unmodified CSV path. Its SHA-256 is checked. The script performs both integrations.

```sh
python -B experiments/role_clock.py "$S19A" > rh.txt
diff -u experiments/role-clock.txt rh.txt
```
