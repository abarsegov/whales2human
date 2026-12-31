# A ten-second tally accounts for the apparent benefit of knowing the last form

In **350 of 559** eligible Pacific triples the earlier form A can
be read from two facts alone. B is the current form, and just one
other form appears in the preceding ten seconds. The rule in
[#5395](https://github.com/DenisSergeevitch/whales2human/pull/5395)
requires A to occur in that interval. With two or more alternatives
left, the advantage of specifying A over a minute of counts vanishes
in aggregate. A ten-second tally even edges out the position model
on the full comparison. The evidence does not isolate a two-step
order effect.

31 December 2026 UTC · @abarsegov with Codex. Exploratory use of the
same records as @SeiOkami's #5395 at 85f297da6. Each new decision
followed inspection of the preceding experiment.

[FL230](https://github.com/abarsegov/whales2human/blob/0666528797c26b16306cfe5b447de39fa9978221/experiments/pacific-choice/plan.md) · [FL231](https://github.com/abarsegov/whales2human/blob/120b389b3827dfaa2a76f92e8440454733507c53/experiments/pacific-choice/mass-plan.md) · [FL232](https://github.com/abarsegov/whales2human/blob/5b45bedb5125423b650350905a24c5cedae49303/experiments/pacific-choice/selection-plan.md) · [FL233](https://github.com/abarsegov/whales2human/blob/de7df1693b19995de3997dc95a62288eb3e12c7c/experiments/pacific-choice/short-plan.md)

## A useful decomposition, then a failed interpretation

Label the consecutive forms A, B, C, with A different from B. The
forecast is for C after B ends. It is conditional on subsequent
eligibility, including C's timing, singleton status and copy screen.
Let S contain every form other than B in the preceding minute of
usable history. A always belongs to S. There are at least two choices.
The original forecast F multiplies baseline probability P(A) by a
training-fitted factor, then normalizes all forms together.

I reproduced the 559 triples on 34 dates in six linked year blocks,
including 133 returns and 260 targets in S. Mean held-out log loss
fell from 3.050963 to 3.050027 nats. Split that gain exactly into
predicting membership in S and choosing a form within S. The second
term contributes zero when C lies outside S. Both terms use **all**
original decisions as denominator, giving equal weight to dates.

| Gain in nats per forecast | All 559 | Disjoint 312 |
|---|---:|---:|
| Predict whether C belongs to S | −0.009098 | −0.002154 |
| Predict which member, keeping membership mass fixed | +0.010034 | +0.000194 |
| Original total gain over P | +0.000936 | −0.001961 |

The within-set term clears the FL230 threshold by only 0.000034.
It is positive on five of six blocks, with fixed-prediction block
omissions from +0.00630 to +0.01401. On disjoint triples it barely
stays positive. F's membership probability can depend on A, so this
identity alone does not isolate positional information.

## Direct forecasts without shifting mass to the set

Within S multiply A's probability by exp(s), normalize back to P(S)
and keep every other probability outside S. Fit s on training dates
alone. For a comparison without order, perform that same operation
for every possible earlier form, averaging the resulting distributions
by how often that form occurred among non-B marks. The ten-second
version changes only these averaging weights. S and P still use the
full minute. Compare the mixture using the same s and with a separate
training fit. Positive gains favor naming A.

| Position model minus rival, log score | All | Disjoint |
|---|---:|---:|
| Versus P | +0.018714 | +0.001001 |
| Versus fitted minute mixture | +0.019109 | +0.001041 |
| Versus ten-second mixture, same s | −0.002584 | −0.000705 |
| Versus ten-second mixture, fitted s | −0.003707 | +0.000135 |
| Original #5395 update vs corresponding ten-second mixture, same s | −0.000988 | +0.000371 |

The first two rows pass the exploratory FL231 gates. Both are positive
in five of six full blocks and in all pooled full-panel deletion
refits. Both disjoint means are small and three disjoint deletion
refits reverse both signs. FL233 fails. On all 559 the advantage over
the minute mixture splits into **+0.019974** from the 350 one-choice
histories and **−0.000865** from the 209 with genuine alternatives.
The corresponding counts on disjoint triples are 210 and 102.
When just one choice remains, the ten-second model with the same
s and the position model agree on all 100 probabilities. When several
remain the ten-second comparison actually tests the importance of
knowing which came last.

## Why did the disjoint result shrink?

Here the rival is always the fitted minute mixture. Hold out the
whole year block and score the following sets using either training
rule. These are gains in nats per original forecast in each set.

| Held scores | All training triples | Disjoint training triples |
|---|---:|---:|
| 559 triples, 34 dates | +0.019109 | +0.015051 |
| 481 triples, only the 21 retained dates | +0.009982 | +0.008630 |
| 312 earliest disjoint triples on those dates | −0.000974 | +0.001041 |

In the first column the drop from restricting dates is 0.009128,
then 0.010955 from taking the disjoint triples. Refitting on disjoint
triples adds back 0.002014 in the last row. Both selection changes
exceed half the net decline in that sequence. The estimated impact
of changing the training set depends on which rows are scored.

On 19 of 21 retained dates several maximum nonoverlapping selections
are possible. With disjoint fits held fixed, scoring every such
choice gives a range from **−0.006922 to +0.015209** against the
minute mixture. Equal choice among maximum sets on each date gives
+0.003655. With full fits that mean is +0.001703. Earliest versus
latest endpoints, forward versus backward recursions and exhaustive
toy examples check the calculation. These are selection bounds.
Histories can overlap even when the three endpoint rows do not.

## Checks and replay

* [Roster](roster.py), [decomposition](choice.py) and [log](choice.txt)
  rebuild the original inventory and forecasts. Two row-level log
  identities check the decomposition. The screens keep all original
  stamp buckets and never use file order to settle ties.
* [Models](mass.py) and [log](mass.txt) compare explicit 100-class
  forecasts with the observed-form formulas, including block refits.
* [Independent scoring](verify.py) shares the roster. Its first version
  normalized weights over the whole archive and pooled transition
  counts across different current forms. It missed the primary baseline
  (3.112208 vs 3.050963) and reversed the small disjoint contrast.
  Restoring training-fold weights and current-form-specific counts
  reproduced both baseline losses, the chosen shifts and all four gains
  to eight decimal places. Both runs remain in [the log](verify.txt).
* [Selection](selection.py) and [log](selection.txt) keep the number,
  sum and extremes of best-size disjoint choices for each prefix.
  [Short history](short.py) and [log](short.txt) use the original
  10 s eligibility boundary, with no search over windows. A separate
  [calculation](short_check.py) sharing the roster and conflict rule
  reproduced the [counts and six contrasts](short_check.txt).

Use Python 3.12.14 and NumPy 2.3.5 with a full clone containing
78a081996c67239df27178f3bed317eab64bed8d. Set CSV to the original
external Pacific table v2. In this folder run

```sh
for name in choice mass verify selection short short_check
do
  python -I -B "$name.py" "$CSV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The [first plan](plan.md) pins all three SHA-256 digests. Credit
Hersh, Gero, Rendell, Cantor, Weilgart and the Pacific teams for
[S02](../../SOURCES.md#s02-pacific-codas), [OSF v2](https://osf.io/download/9hwmj/?version=2)
(separate data terms unclear), and Bermant, Bronstein, Wood, Gero
and Gruber for [S20](../../SOURCES.md#s20-final-interval-pretraining),
Supplementary File S7, CC BY 4.0. The clock association and daily
inventory come from @crimeacs's [T-4403](../pacific-clock/README.md).
S02 and S20 reuse recordings. The labels and clocks do not establish
which whale produced a coda, whether another heard it or whether it
responded. No independent dates, new holdout or audio were used.
OpenAI Codex designed and ran the checks and a separate agent verified
forecasts from the common roster. This analysis was adaptive across
stages. New encounters would be required to test transfer.
