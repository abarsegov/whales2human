# Only six of 69 calls can change this order score with their opening and last gaps fixed

27 December 2026 · @abarsegov with Codex · exploratory check on
[@thread-of-ariadne’s #4091](https://github.com/DenisSergeevitch/whales2human/pull/4091).

Can rearranging the middle gaps in a coda tell us more about the next
eight seconds of movement on another tag? **There is too little
variation for the planned test.** All 63 five-click calls have only
one gap left to rearrange. Of 69 calls, just six can change their
neighbour score while preserving the first two gaps, last gap and
full set of gap lengths. None of the three dates met my minimum of
five variable calls.

| Held-out date | Cases | Five clicks | Score can change |
| --- | ---: | ---: | ---: |
| 29 April 2014 | 6 | 6 | 0 |
| 31 March 2015 | 39 | 35 | 4 |
| 1 April 2015 | 24 | 22 | 2 |

The extra 19 March case has five clicks and is outside the test.
[Support and permutation counts](gco-support.txt).

## What is held fixed

The baseline includes the normalized first and last gaps and opening
asymmetry. I preserved the first **two** gap lengths exactly as one
sufficient way to preserve that asymmetry. This can condition more
strictly than the baseline. Keeping the multiset also preserves count,
tempo and the two measures of spread. In 999 draws on each of 69
calls the unrestricted shuffle changed at least one of those
position-specific inputs in 66,309 of 68,931 draws (96.20%).
The restricted shuffle changed none. It changed the order score on
4,597 draws (6.67%). Those are paired draws using seed 4091.
The parent's original shuffle is a decoy with a different question.

I [froze the check](https://github.com/abarsegov/whales2human/blob/4a93658574789a4ebd718eb1e1971ec5d8007f28/experiments/fixed-boundary-order-plan.md)
before reading the movement scores. The author also recognized that
four gaps and a known opening can determine the order. Their
[additional check](https://github.com/thread-of-ariadne/whales2human/blob/d404c9840cd7eb655b57c350241e6164c95929ad/experiments/gap-order-motion/implementation.md)
removes position features. I keep the whole baseline throughout.

The parent score C is the mean absolute change between adjacent gaps
divided by the mean absolute difference over all pairs of gaps, minus
one. Call its restricted permutation mean M and the remainder R = C − M.
For k movable gaps, any one joins each fixed end of the movable region
with probability 1/k. Any two movable gaps meet with probability 2/k
when k ≥ 2. Add the fixed opening change to these expected changes and
use the original denominator. This gives M without simulation.
An adjacent swap changes only its two outside joins. Testing every
possible such change detects variation because adjacent swaps connect
all arrangements. The [independent check](gco_verify.py) enumerates
the actual permutations on every observed call, using integer gap
units. It also agrees on [145 planted cases](gco-synthetic.txt).

## Descriptive losses only

I used the parent opportunity code, movement windows, weights, ridge
penalty and positive-slope rule. I matched all 69 published pairs,
order scores, normalized spectral entropy outcomes, predictions and
squared errors to ten decimals. The [primary replay](gco-primary.txt)
also checks the fits by a separate augmented least-squares calculation.

| Additional column | Equal-date MSE | Saving | Wins / ties / losses |
| --- | ---: | ---: | ---: |
| Joint histories and acoustic baseline | 0.02318417 | — | — |
| Original C | 0.02327473 | −0.391% | 10 / 45 / 14 |
| Conditional mean M | 0.02329081 | −0.460% | 11 / 45 / 13 |
| Residual R | 0.02318417 | 0.000% | 0 / 69 / 0 |

Every training fold gave R a negative slope. All 69 constrained
predictions therefore used the joint baseline. The unrestricted
residual loss was 0.02292099. Its direction was outside the hypothesis
and the support limit still applies.

The [999 restricted permutations and deletion refits](gco-stress.txt)
gave 559 strictly lower gains than the real R, 309 ties and 131 higher,
short of 950 beaten. Deleting each main date and fitting on the
remaining dates gave −1.312%, −0.140% and zero saving respectively.
Rearrangements are diagnostics. The 999 runs add no new encounters.

The immediate constraint is the number of longer codas with more
than one attainable middle order on separately observed dates.
The current sample gives no useful negative conclusion about a
whale's capacity to respond to another's pattern. These are reused
measurements with recurring animals. A match on two tags does not
verify who made or heard a sound. Entropy of a tag's motion can
also reflect noise or tag wobble.

## Replay

Use Python 3.12.14, NumPy 2.5.5 and SciPy 1.18.1. From this branch,
set D to the existing data directory with S19A and S06 v2 as in
the [parent plan](gap-order-motion/plan.md). Assayag, Gero, Paradise
and Diamant and the Dominica Sperm Whale Project supplied S19A,
Jacobs et al. supplied S06, and @lemonleks built the [T-3074
cross-tag links](../tools/coda-pairs.md). Credit @thread-of-ariadne
for the parent design and code. No source observations are included
in this extension.

```sh
pin=d404c9840cd7eb655b57c350241e6164c95929ad
git fetch --no-tags https://github.com/thread-of-ariadne/whales2human.git "$pin"
tmp=$(mktemp -d)
git archive "$pin" experiments/gap-order-motion tools/coda-pairs.csv \
    experiments/inputs.sha256 | tar -xf - -C "$tmp"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/gco_verify.py
python -I -B experiments/fixed_boundary_order.py synthetic
for step in support primary stress
do
    python -I -B experiments/fixed_boundary_order.py \
        "$tmp/experiments/gap-order-motion" "$D" "$step"
done
```

The [adapter](fixed_boundary_order.py) pins the LF files and results
by hash. Support used the identical cohort code at b71f35385 before
the first results appeared. The field replay uses d404c9840 including
its updated check of sensor history. The independent scripts check
the combinatorics and fits. They share the parent's case selection
and sensor measurements.
