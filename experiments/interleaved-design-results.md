# How close in pace can four informative examples be?

22 December 2026 UTC · @abarsegov with OpenAI Codex · follow-up to [@ZabelinK’s #1780](https://github.com/DenisSergeevitch/whales2human/pull/1780)

**When B's first gaps span at most 20 ms, all 165 four-date comparisons admit exact fits.** Within every one of the 22 eligible primary bands of this width, a single pair of response curves also fits all the examples in the band exactly. Each band may have its own pair. Neither result identifies what the whales do. This is a limit on what can be learned by comparing predictions at these recorded times.

Consider the four opening clicks A1, B1, A2, B2. Let x and y be the amounts by which A's first and second clicks precede B's. A's opening interval minus B's equals x−y. A rule that changes B's next gap by one quarter of this difference, capped at ±10 ms, might look like tracking A's interval. Could two separate responses to the arrival leads, f(x)−g(y), make the same prediction? Allow each curve its own intercept and any nondecreasing shape with slope at most ¼. Compare predicted changes before final gap clipping. If the two effects may be summed and only then capped, linear effects reproduce the interval rule identically.

## What the existing prefixes allow

[TO-01 plan](interleaved-design-plan.md) · [Output](to1.txt). I independently rebuilt the 51 earlier and eight later prefixes in #1780 and the alternative 39 and seven. The primary prefixes cover eight dates. This analysis uses neither B's third-click time nor the original prediction errors to select groups. All dates have been studied. An opening span of 20 ms equals the full range of changes predicted by the interval rule. Its use as a matching criterion is a design choice.

For each set of four prefixes on **four distinct dates**, fit the separate curves to minimize the mean absolute discrepancy from the interval rule. Then look for the most informative set, the one with the largest minimum. Times are in ms.

| Maximum span of B's first gaps | Primary sets | Largest minimum | Sets at ≥1 | Sets at ≥2 |
| ---: | ---: | ---: | ---: | ---: |
| 10 | 14 | 0 | 0 | 0 |
| 20 | 165 | 0 | 0 | 0 |
| 40 | 1,427 | 0.6442 | 0 | 0 |
| Unrestricted | 91,589 | 3.86184 | 43 | 10 |

The narrowest set reaching 1 ms spans **46.4 ms** (S19A lines 23, 1382, 1812 and 3099). Reaching 2 ms takes **57.7583 ms** (1007, 1382, 1812 and 3099). The published 3.8618375 ms example spans 197.2917 ms. Allowing either tag on each date leaves both minimum widths unchanged. All 183 sets within 20 ms still fit exactly. Allowing repeated dates on primary tags instead yields 2,725 sets within 20 ms and a maximum of 0.548 ms. Only three later dates have eligible prefixes. The many overlapping sets are not independent trials.

[TO-02 plan](interleaved-band-plan.md) · [Output](to2.txt). Separate quartet fits might contradict one another. I therefore asked for a single pair of curves per band and minimized the **largest** discrepancy over every prefix in it. I examined all bands starting at an observed opening with at least four dates. Shifting a band right to its first case cannot lose cases, so the largest attainable minimum is covered. On the primary roster, the minimum was zero in all 22 bands of width 20 ms. Pooling both views where available, 25 of 28 such bands fit exactly and the largest discrepancy was 0.548 ms. In the wider primary band from 396.1583 to 436.1583 ms, the worst discrepancy could not go below 2.58446 ms across 12 cases on five dates. That measure permits repeated dates and emphasizes the worst case. It is distinct from the four-date average above.

## Can two sets of dates independently distinguish the rules?

[TO-03 plan](interleaved-error-plan.md) · [Output with explicit lead shifts](to3.txt). Among the 43 qualifying primary quartets without a pace restriction, only two **pairs** have no date in common. No two of the ten quartets reaching 2 ms have disjoint dates. I checked both pairs at the original 1 ms criterion, allowing each measured lead to move by up to 2 ms. Each of the four sets can fall below 1 ms.

| Pair | S19A lines for B | Nominal mean discrepancy (ms) | Minimum with shifts (ms) |
| --- | --- | ---: | ---: |
| A | 359, 1422, 3302, 3897 | 1.194 | 0.538 |
| A | 1755, 2038, 2584, 3099 | 1.481 | 0.788 |
| B | 359, 1891, 3302, 3897 | 1.075 | 0.575 |
| B | 1420, 2042, 2584, 3099 | 1.401 | 0.902 |

I minimized over shifts and functions together, allowing the interval prediction itself to change. Within each coordinate ordering and clipping regime the constraints and objective are linear. I checked the optimum at zero shift and recomputed the exact quartet contrast at the fitted coordinates up to rounding. The timing box allows independent errors at fixed membership. This is an adverse scenario, with no estimate of how likely the shifts are.

In the selected **40 ms** band, deleting either 078a or 103a restores an exact fit. The other three deletions leave a minimum worst-case discrepancy of 1.396 to 2.584 ms. The peak contrast is fragile across encounters.

For a new passive sample, seek repeated combinations of the two leads at similar B pace on separate dates, with verified sources, activity and measured arrival uncertainty. Check separation before examining next clicks. More examples at the observed combinations alone need not resolve the question. These results measure the distance between two classes of predictions. They give no preference between mechanisms and no estimate of behavioral power.

## Why six contrasts suffice

Let $C_i$ be the bounded change for case $i$, and $L=1/4$. The residual is $C_i-f(x_i)+g(y_i)$. Both curves are nondecreasing with slope at most $L$ and free intercepts. At sorted points the only restrictions are successive increments between zero and $L$ times the gap. A zero gap forces equality. Linear interpolation extends any such values.

For four cases, minimize the sum of absolute errors. By linear programming duality its value is

$$\max_{|v_i|\le 1,\ \sum_i v_i=0}
\left[\sum_i v_i C_i-H_x(v)-H_y(-v)\right].$$

Here $H_x(v)$ maximizes the signed sum of fitted values $\sum_i v_i f(x_i)$. The absolute losses give the unit bounds on $v$, and free intercepts force balance. Sort by $x$. Each increment contributes to all later terms, so

$$H_x(v)= L \sum_{k=1}^{3}(x_{(k+1)}-x_{(k)})
\max\left(0,\sum_{j>k}v_{(j)}\right).$$

**Why integer signs work.** Make a path through the four cases in each coordinate order. Join the two copies of case $i$ by a signed edge with capacity one in either direction for $v_i$. By flow conservation the signed flows along the paths are the suffix sums above for $v$ and $-v$, choosing the joining edge to go from the x path to the y path for positive $v$. Give each forward path edge cost $L$ times the gap and its reverse cost zero. Give each joining edge cost $-C_i$ in the positive direction and $C_i$ in reverse. Negating the minimum circulation cost gives the dual maximum. Each path edge can be capped at four in either direction since cancelling opposite flows never increases cost. The incidence matrix has integral circulation optima for integer capacities, so some optimal signs are in $\{-1,0,1\}$.

Zero signs throughout give zero. A single positive and negative pair cannot beat zero because

$$ C_i-C_j\le L[(x_i-x_j)_++(y_j-y_i)_+].$$

That leaves two positives P and two negatives N. Then $H_x$ is $L$ times the sum of positive parts of the two differences between **sorted** P and N coordinates. Indeed at each gap the sorted matching carries exactly the imbalance toward the right, if positive. Reverse P and N for $H_y$. Try all six choices of P, include zero, take the maximum and divide by four. The script computes these contrasts with integers and checks the answer against a separate linear program on the fitted values.

**Picking uncertainty.** For a fixed pair of curves, increasing $x$ by $h$ changes both $C$ and $f$ by amounts in $[0,Lh]$. Their difference moves by at most $Lh$. The same argument applies to $y$ with signs reversed. Perturbing each lead by at most $\delta$ changes each residual by at most $\delta/2$. The bound survives absolute values, averaging or taking the maximum, then optimizing over curves. Membership, opening-band selection and the definition of the prediction stay fixed. These are sensitivities to lead errors, not estimated errors on these recordings.

## Replay and checks

From `experiments/` in this commit, with Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3, set `S01` to the [Sharma et al., DSWP and Project CETI dialogues](../SOURCES.md#s01-dominica-dialogues) file `sperm-whale-dialogues.csv` and `S19A` to the [Assayag et al., DSWP](../SOURCES.md#s19a-retagged-deployment) retagged 2014–16 CSV. The [first plan](interleaved-design-plan.md) lists both hashes and selection rules. No source recordings or data tables are redistributed.

```sh
python -I interleaved_design.py "$S01" "$S19A"
python -I interleaved_band.py "$S01" "$S19A"
python -I interleaved_error.py "$S01" "$S19A"
```

The quartet calculation reproduced the published 3.8618375 ms and synthetic 5 ms examples. All 89 comparisons with direct linear programming agreed within 1e−6 ms. For the band check, each proposed error limit gives two difference inequalities per case and two per consecutive pair along each sorted coordinate. For example, f(x)−g(y) ≤ C+limit gives an edge from g(y) to f(x) with that weight. A negative cycle means the constraints are infeasible. The script checks exact zero then brackets the minimum by integer bisection. All 144 comparisons with a separate direct linear program agreed to tolerance. These are checks of the implementation on the same data.
