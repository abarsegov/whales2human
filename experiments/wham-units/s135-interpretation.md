# S135 · Which kinds of shared errors can the paired design separate?

31 December 2026 UTC · [Registered comparison](s135-plan.md) · [Causal observer counterexample](s134-proof.md)

## A fixed path and an acoustic realization

Fix a full path of 30 physical delays, the event index, panel and recording slot. Write this information as P. In particular the slot fixes the applicable distribution of noise levels. A rendering R supplies the time schedule, phases, levels, background and remote edge packets. The two clocks are deterministic placements of that rendering. Write E₀(P,R) and E₃₀(P,R) for the two wrong-sign indicators. Their conditional means over independent acoustic realizations are m₀(P) and m₃₀(P).

Consider a hypothetical repeat of the whole design in which both R and R′ are independently drawn from the same conditional distribution. Assuming no missing calls, two conclusions follow. The identities apply to the indicators with the specified missing-call convention too, but then a smaller error count could reflect more abstentions.

* The expected double error on one rendering, W, equals the expectation over P of m₀(P)m₃₀(P) plus the expected conditional covariance of E₀ and E₃₀ over R.
* For errors at opposite clocks on separate renderings, X, conditional independence of R and R′ removes this covariance. The expected product at P is m₀(P)m₃₀(P). A large X can remain when certain physical paths are difficult under many nuisance realizations.

The elementary identity behind the contrast is

```text
2D = (a₀−f₀)(a₃₀−f₃₀)
   = a₀a₃₀ + f₀f₃₀ − a₀f₃₀ − a₃₀f₀
```

per event, before averaging. If only the error at one clock changes between renderings, that event contributes zero. If both clocks change in the same direction, it contributes +1/2. Changes in opposite directions contribute −1/2. Swapping the labels of the two renderings jointly leaves this statistic unchanged. Such swaps cannot provide a randomization test for D.

## Why the interpretation is conditional here

The first rendering A was inspected previously. The new rendering F is fresh. With A and P fixed, write v(P) for the conditional covariance over fresh realizations. Then

```text
E[D | A,P] = { v(P) + (a₀−m₀(P))(a₃₀−m₃₀(P)) } / 2.
```

The old residual product need not be the covariance in the population. Even though all old paths are retained, the question arose from previous outcomes. The principal test asks how consistently a practical contrast occurs across fixed draws. A positive result need not identify whether timing, noise, spectral phase, a signal interaction or another shared property is responsible. A small or negative result does not bound every such effect.

## What the second comparison changes

Whole-draw permutations break exact correspondence of physical sequences between A and F while preserving entire recordings at both clocks. In original order, two values paired after permutation need not share either sign or magnitude. In the matched version, each position in a recording corresponds to the same sign, magnitude interval and occurrence number. The physical delays, times, context and neighboring events can still differ.

Only under the stated permutation invariance do these re-pairings give a null distribution. The excess over the reference describes what aligning the exact paths contributes compared with aligning different paths. It does not identify a pure error channel or establish information about a discrete source. A positive cross-render association can coexist with an excess on the same rendering.

## Two limiting examples

Imagine a readout that always gets a fixed subset of physical paths wrong at both clocks, whatever the rendering. Its W and X are equal. Re-pairing different paths can still reduce shared errors. Now imagine an independent nuisance switch per rendering that reverses every answer at both clocks with probability p. Then the expected W is p, the expected X is p² and the expected difference is p(1−p). No property of the delay path is required for that difference. These examples use algebra alone.

The [S134 result](s134-status.md) concerned two placements of one waveform. Re-rendering supplies a stronger perturbation. Neither construction makes an inventory of units observable without further evidence.
