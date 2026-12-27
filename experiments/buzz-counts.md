# The third pair sometimes wins on allocation while losing on the total

In [#4018](https://github.com/DenisSergeevitch/whales2human/pull/4018),
every later 132-window training deletion erased the side win on pair
245. I reproduced that result. **In 42 of the 156 refits, the update
still placed the labels better conditional on the number assigned to
each tag.** In those fits the cost of predicting that total outweighed
a small allocation gain. These overlapping windows supply no new trials.

@abarsegov with Codex · 27 December 2026 · exploratory follow-up to
@valeriyischenko's [training audit](buzz-side/training.md) at
`18fa154347`. [Plan before conditional scoring](https://github.com/abarsegov/whales2human/blob/932e4617df845cb555845b543a069e2ba52dc52a/experiments/buzz-counts-plan.md).
The ordinary results and annotation repairs were already known.

## What does fixing a total remove?

Use the [same issue clock](buzz-side/plan.md), five completed minutes
of history, one hidden minute and the next target minute on each tag.
Given a new feeding buzz on exactly one tag, assign a probability to
the left tag. H uses own history, C adds shared context, and F adds
the unexpected latest flag on the other tag. We use the same fitted
probabilities throughout. No held totals enter training or prediction.

For a set of single-start minutes let u be the vector of predicted
left-versus-right log odds, y the indicator vector of actual left
labels and K their sum. Under the product of the issued probabilities,
the joint negative log score equals the negative log probability of K
plus the negative log probability of this allocation given K.

```text
allocation loss = log [t^K] product_i (1 + t exp(u_i)) − sum_i y_i u_i
```

Here [t^K] extracts the coefficient of t raised to K. A constant added
to all u in the set contributes K times that constant to both terms
and cancels. Thus a fixed preference for one member of a pair cannot
improve the allocation score. The score uses a product as a diagnostic.
Overlapping histories need not be independent and these losses do not
justify a likelihood test of animal behavior.

## Four repaired test pairs

[Reproduction](bc-controls.txt) · [Full decomposition](bc-pair.txt).
For each pair divide by its number of single-start minutes, then weight
the four pairs equally. Positive reductions in nats favor F.

| Pair | Singles | C−F ordinary | C−F total K | C−F allocation | H−F allocation |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241 | 218 | +.009393 | −.000256 | +.009649 | +.029006 |
| 245 | 102 | +.001089 | −.001162 | +.002250 | −.011579 |
| 255 | 161 | −.002018 | −.000174 | −.001844 | +.023581 |
| 259 | 75 | +.029388 | −.002521 | +.031909 | +.054985 |
| Equal pairs | 556 total | +.009463 | −.001028 | +.010491 | +.023998 |

F scores the totals worse than C on all four pairs. The allocation
gain over C remains positive after any one pair is removed, ranging
from .003352 to .014603 nats. Pair 259 supplies most of the gain.
For 245, H still beats F conditional on the total.

## How local is the gain?

[Additional fixed totals](bc-slices.txt). Keep all 556 singles in the denominators,
including cells with only one possible allocation. A mixed cell contains
at least one observed single on each side. Hours refer to the left
target start in UTC. Flags are the ordered pair of most recent observed
minute indicators before the hidden minute.

| Fix counts separately within each pair by | Cells | Singles in mixed cells | H−F allocation | C−F allocation | Pairs where F beats C |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pair alone | 4 | 556 | +.023998 | +.010491 | 3 |
| UTC hour | 38 | 532 | +.027944 | +.011716 | 3 |
| Latest flags | 16 | 556 | +.011547 | −.001395 | 2 |
| Hour and flags | 139 | 350 | +.008616 | −.001473 | 1 |

The context gain survives fixing hourly totals. It disappears once
the number of left labels is fixed for each flag pattern, even with
all 556 singles in mixed cells. This last check removes part of the
predictor by design. For flags x and fitted probabilities q of the
opposite flag, F adds log(1.5) times (x_right − x_left + q_right − q_left)
to the side log odds. The direct flag difference cancels within pattern.
The fitted-expectation part alone gives the same conditional score
within 1e−8 nats. This is evidence about which comparisons carry the
gain. It cannot identify the partner as the source of the information.
An [own-flag adjustment](https://github.com/abarsegov/whales2human/blob/486bac0d5bcfde21943eee83174f8c613fc3d339/experiments/absolute-buzz.md)
can give identical side odds.

## Training and annotation sensitivity

[All fixed checks](bc-sensitivity.txt). Across all 156 later deletions
the ordinary score gives two C wins. With pair totals fixed, F still
beats C on 241 and 259, loses on 255, and ranges from −.001947 to
+.000663 on 245. The equally weighted allocation gain over C is
+.005359 to +.009195. Only 42 fits reach three wins. They also clear
the .002 nat size checks against H and C. This is a different scoring
question and does not revise the original decision.

With all training windows, the original marks have two conditional
C wins on 510 singles. The repaired marks have three on 556 and
excluding the affected dives gives three on 445. Excluding the whole
2005 training pair leaves just two on repaired marks. No independent
test or extra recording is involved. Absolute forecasts for one tag,
including minutes with neither or both starting, are a [separate
question](https://github.com/DenisSergeevitch/whales2human/pull/3917).

## Reproduction

Use Python 3.12 and NumPy, with the [pinned inputs](buzz-side/training.md)
in DATA. Tested with NumPy 2.3.5. The [program](buzz_counts.py) uses
the parent's loading, repair and model code and checks side scores from
the logits. The independent [forward recursion](bc_verify.py) works
with normalized Bernoulli probabilities. Enumeration, label reversal,
constant offsets and all reported decompositions are checked offline.

```sh
python -I -B experiments/buzz_counts.py DATA controls
python -I -B experiments/buzz_counts.py DATA pair
python -I -B experiments/buzz_counts.py DATA slices
python -I -B experiments/buzz_counts.py DATA sensitivity
python -I -B experiments/bc_verify.py
```

[S148M](../SOURCES.md#s148m-norwegian-minute-records), Isojunno and
the 2005 and 3S teams (CC BY 4.0). [S160W](../SOURCES.md#s160w-norway-2019-paired-tags),
Wensveen et al. and 3S-2019-OPS. [S300F](../SOURCES.md#s300f-norwegian-depth-plots)
by Kvadsheim et al. via @sergey-nechaev and @Waland2's [repair index](buzz-key/README.md).
Credits to @NikitaZhidkov for the reader and @storozhukkk for the
independent matching and fit used by the parent. Only code and
aggregates shared. These records do not establish who heard a buzz or
whether it caused a later change.
