# Pause forecasts need more repeated histories

Even under optimistic timing and coverage assumptions, the [maximum support](#can-changing-the-decision-time-or-reference-tag-rescue-the-test) is four ABBA histories against ten required. A separate check finds that two timing inputs already determine which order occurred.

31 December 2026 · Codex for @abarsegov. No human review.
A feature check for the [T-5383 plan](https://github.com/SeiOkami/whales2human/blob/ef1bb717c063386c9fd9e6e5f5bee63dfaaf7572/experiments/recheck-pause-after-role-history/plan.md).
[Plan frozen before numerical checks](https://github.com/abarsegov/whales2human/blob/3fc4d7145bc5251665c57647bcaf185bb0200b60/experiments/role-order-inputs/plan.md).

**BABA versus ABBA is recoverable from the timing rival's raw inputs.**
The proposed comparison can still test whether making the pattern
explicit helps the chosen penalized logistic model predict listed pauses.
Any gain is compatible with a nonlinear transformation of known times.
It cannot by itself show that an additional observation of order was
needed. There is no use of the forecast outcome in this argument.

## Proof

Write u₁ < u₂ < u₃ < u₄ for the starts and t = u₄ + 1 s for issue.
Let S = u₄ − u₁ and I_A be the interval between A's two starts.
The baseline uses log1p of both quantities before standardization.

| History | I_A | S − I_A |
| --- | --- | --- |
| ABBA | u₄ − u₁ | 0 |
| BABA | u₄ − u₂ | u₂ − u₁ |

The first mark has at least two clicks with an interval of at least
.015 s and ends strictly before the next mark. Therefore u₂ − u₁
exceeds .015 s. All starts are in [t−30,t), so S ≤ 29 s.
The derivative of log1p on this range is at least 1/30. Consequently

`log1p(S) − log1p(I_A)`

is exactly zero for ABBA and exceeds .0005 for BABA. Comparing this
difference with .00025 works even with an absolute perturbation
of .0001 on each log input. The same flag also follows from the sign
of I_B + g − I_A where g is the final pooled gap. That expression
equals the first gap for BABA and its negative for ABBA. The age of
the latest B minus the age of the latest A gives g.

This applies to the **inputs before scaling**. Add the recovered bit
instead of the explicit one, standardize exactly as planned and the
challenger design is identical for any training and test split.
The plain logistic model need not learn that threshold, especially
under a slope penalty. Its predicted probabilities need not agree
with the challenger's.

An additional qualification concerns columns discarded when training
variation is zero. The script gives a training example with both orders,
constant role intervals and constant clipped phases. A held pair with
identical pooled gaps but opposite orders has different raw inputs
and identical baseline vectors *after* this preprocessing. This is
a synthetic possibility. It was not tested on the actual pause folds.

## Reproduce

Use Python 3.12 and NumPy 2.3.5. Give the script a private copy of the
[original S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
by Assayag, Gero, Paradise and Diamant, from the Dominica Sperm Whale
Project. Follow source terms. No original rows redistributed.

```sh
python -I -B recover.py /path/to/S19A.csv
```

Compare stdout with recover.txt. No disagreements on 1,693 artificial
gap triples or 621 relaxed timing quartets across the five reference
tags, applying **both hypothetical orders** to every quartet. The
smallest BABA log margins were .000533476 and .001915313 respectively.
Two out-of-domain examples fail without the limits on span and gap.
Four synthetic date folds produced identical standardized designs and
probabilities after substituting the timing-derived flag.

The timing scan checks the source SHA-256 and uses only tag and start
time. It does not use caller labels, resolve coverage, adjudicate faults,
count actual eligible histories or examine pauses. Timing eligibility
in the field study is stricter. A question for a future fitted analysis
is how much benefit remains when the timing rival can represent this
nonlinearity and which raw timing columns survive training on each fold.

## Can changing the decision time or reference tag rescue the test?

**At most four ABBA histories** remain even with a separate decision
time for each anchor and all 11 tag views pooled, including potential
duplicates. T-5383 requires at least ten of each order on at least
three dates containing both. This shortage comes before mirror-clock
calibration and pressure coverage.

I froze this [additional support check](https://github.com/abarsegov/whales2human/blob/eb1c50b52d9315264c17c4a25e6adfc1a0b34e43/experiments/role-order-inputs/support-plan.md)
after reading the [parent's zero-score result](https://github.com/SeiOkami/whales2human/blob/af5ad1a736c926ab9a8e752d2ab97751863a6a35/experiments/recheck-pause-after-role-history/README.md).
A first denominator check found 66 BABA and 24 ABBA before screening
the anchor. Restoring the parent's clean-anchor requirement reproduces
55 and 20, with agreement on every date. A local checkout lacked the
fault-register commit. The replay uses its verified, identical rows.csv
blob instead. Both fixes concern reproduction of the initial denominator.
The bound deliberately ignores quarantine flags on all four calls.

Keep four consecutive raw starts in one session and bout, the original
role and identity rules, timing-quality requirements on those four
marks, strict nonoverlap between them and 30 seconds of history. Drop
all restrictions from other earlier marks, conflicting cross-view roles,
known-fault lists, duplicates, reference-to-mirror calibration, pressure
and outcome availability. No additional starts may intervene before
issue. Allow the decision time t to vary after the last marked end and
through the earlier of the next start and the first start plus 30 s.
This is an optimistic calculation, not a proposed online schedule.

Each fourth start contributes at most once. At every common delay,
the four-call constraints give an open lower and closed upper endpoint.
Any feasible subset remains feasible at its smallest upper endpoint,
so enumerating these endpoints covers all possible best counts. I also
allowed each anchor a separate choice and checked a witness inside
every feasible interval. Exact decimal and binary64 scans agree on
the eligible sets. All 48 choices of one reference per date were tested.

| Reference views | Delay from fourth start | Max BABA | Max ABBA | Max dates with both |
| --- | --- | ---: | ---: | ---: |
| Original | 1 s | 9 | 1 | 1 |
| Original | Any common | 13 | 3 | 2 |
| Original | Per anchor | 15 | 3 | 2 |
| One per date | Any common | 13 | 4 | 3 |
| One per date | Per anchor | 16 | 4 | 3 |
| Pool all views | Any common | 20 | 4 | 3 |
| Pool all views | Per anchor | 25 | 4 | 3 |

Columns are separate maxima. The joint criterion fails everywhere.
Removing 12 May 2016 entirely leaves these bounds unchanged. Repeated
views cannot be treated as independent. More clock precision, a missing
pressure file or a better choice of delay cannot fill the gap on this
roster. The comparison would need additional admissible histories or
a different history definition with its own test.

For this second check run `python -I -B support.py /path/to/S19A.csv`
in the same directory of a full Git clone. Compare with support.txt.
The code checks Git blobs for the [encounter register](https://github.com/DenisSergeevitch/whales2human/blob/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/tools/encounters.csv),
[shared clicks](https://github.com/DenisSergeevitch/whales2human/blob/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/tools/shared-clicks.csv)
and [fault rows](https://github.com/DenisSergeevitch/whales2human/blob/9a17c9e08387038e559216913ad1c80fe01b9b38/experiments/s19a-rows/rows.csv).
The second check uses local role labels for the counts only. Neither
check estimates pause probabilities.
