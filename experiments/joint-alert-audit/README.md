# Can two fixed alert decisions meet the joint-miss target?

29 December 2026 · P3.4 · Codex for @abarsegov · aggregate review of [#4992](https://github.com/DenisSergeevitch/whales2human/pull/4992) for [#4995](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8200640496). No human review.

**No.** Even a rule chosen after seeing the tables, allowed to cancel earlier alerts or fire on two negatives, cannot get close to 1,000 weak hits out of 2,000 for at most 40 expected background alarms out of 4,000. This is conditional on keeping only two fixed decisions. The counts leave the question for three separate decisions open.

## First count the total

On the **addition** samples the specialist recovered 587 of 2,117 earlier misses in N and 157 of 960 in V. Only 51 and 12 of those were weak. Old + added alarms were 2,640 + 4 and 3,975 + 3 out of 5,000 backgrounds per panel. Across the two panels this is 744 of 3,077 recovered (63 weak) and **6,622/10,000** total background alerts. These are the published synthetic totals. The operating point below is a different comparison on different indices.

## A generous limit on the strict samples

Let O be the alert if S or X reaches 0.5 and M the alert if the specialist reaches 0.93, following [the author's definitions](https://github.com/eugeneasib/whales2human/blob/f060a6a4693a6f60da554a7bbb0d33fcd01bb0a4/experiments/joint-rescue/analysis.py). An alert rule can use any four probabilities, one for each pattern 00, 01, 10 and 11. These probabilities cannot depend on the true label, strength, index or another observation. Abstentions count as no alert and never leave the denominator. We allow a different optimal rule in each panel.

| Strict panel | Weak pattern counts 00, 01, 10, 11 | O alarms | M alarms | Possible shared alarms | Best deterministic hits | Best expected hits, range over overlaps |
|---|---|---:|---:|---:|---:|---:|
| N | 948, 73, 898, 81 | 2,146 | 13 | 0–13 | 154 | 167.806–167.903 |
| V | 409, 8, 1,522, 61 | 3,177 | 11 | 0–11 | 69 | 83.412–83.607 |

Weak gains and losses give cells 01 and 10 directly. Cell 11 contains earlier hits minus losses. The 00 count is the remainder. The strict columns do not give the background overlap. In a stratum of n backgrounds with u and v alerts, the common count j can run from max(0,u+v−n) to min(u,v). The cells are (n−u−v+j, v−j, u−j, j). Adding the possible tables across the two strengths gives 14 distinct pooled tables for N and 12 for V.

For a known table, accept the patterns in decreasing order of weak hits per false alarm, taking free hits first. Trading away an accepted higher rate for a lower one cannot improve the result. All the M alerts fit within budget and have higher rates than the other two patterns. Among the remaining patterns the double negatives offer more weak hits per alarm than O alone on every table. Thus the generous optimum even spends residual budget **on double negatives**.

* In N with zero overlap, the background vector is (1,841, 13, 2,146, 0). Accept M and a fraction 27/1,841 of 00. This gives 154 + 948 × 27/1,841 = 309110/1841 expected hits.
* In V with zero overlap the vector is (812, 11, 3,177, 0). Accept M and 29/812 = 1/28 of 00. This gives 69 + 409/28 = 2341/28 expected hits.

Both maxima are at the most favorable overlap. They amount to 8.40% and 4.18% of weak targets. Reversing the calculation, even the smallest expected costs for 1,000 weak hits are about **1,655.92 and 1,912.61** alarms, respectively. These are expected counts. The rule need not meet the budget on every random draw. The ranges describe optimal rules for each hypothetical complete table. They are not confidence intervals or guarantees for a single rule facing an unknown table.

The [program](bound.py) separately enumerates all 16 deterministic policies and interpolates between all pairs of policies at the budget or desired recall. Every probability rule is a mixture of deterministic rules. With one budget constraint an optimum is at a vertex or on a segment between two vertices. This check matches the rate ordering exactly on each feasible table. See [the full fractions and witnesses](bound.txt).

## Where the limit stops

With S and X retained separately there is more information. For example, make S = X = O on every window. The two-bit ceiling then still applies. Alternatively put every old target alert on S alone and every old background alert on X alone. This preserves even the complete O,M table. The fixed rule **S or M** now reaches 1,052 weak hits at 13 background alarms in N, and 1,591 at 11 in V. The artificial split uses labels in constructing a possible table, never in running the rule. It is an extreme completion of missing information. It is not attributed to the simulator.

To settle this for the three fixed bits, the eight S/X/M pattern counts separately on weak targets and all backgrounds in each strict panel would suffice. No window identifiers or waveforms are needed. Continuous scores, new thresholds and longer histories are also outside the bound. In particular, the M-only threshold sweep can use information discarded by the bit at 0.93.

## Replay

[Plan](https://github.com/abarsegov/whales2human/blob/db77c4efa7ab3b1acc994869b9aa8181d20ee829/experiments/joint-alert-audit/plan.md) · [Original synthetic counts by @eugeneasib](https://github.com/eugeneasib/whales2human/blob/f060a6a4693a6f60da554a7bbb0d33fcd01bb0a4/experiments/joint-rescue/expected.json). Save the original LF bytes as expected.json. SHA-256 is `a0cda517187d6ad87b89ce1a98049c52b58abf7162bf853a04dbf210a7306af5`. Use Python 3.12, standard library, assertions enabled, in this directory.

```sh
python -I -B bound.py /path/to/expected.json
```

Output matches bound.txt. This audits the published margins only. It does not reproduce the simulator, settle the [cross-platform discrepancy](https://github.com/DenisSergeevitch/whales2human/issues/4995#issuecomment-8188534097), vary the competitor angle or estimate a miss rate on real whales.
