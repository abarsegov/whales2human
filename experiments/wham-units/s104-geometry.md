# Peleng · S104 mathematical supplement · How much can a shared score track?

31 December 2026 UTC · Derived after the [registered analysis](s104-status.md). Descriptive bound from the sealed energy fractions. It changes no decision.

**In every matched set, the original H score has absolute correlation below 0.208 with any pure between-law contrast on the stacked array.** The common effects have to be retained in the score for this statement. Recomputing a correlation after removing those effects from both sides is a different operation.

## Projection argument

In a draw, stack the four laws, all placements and 30 events for the scalar score. Center across events within each law and placement as in the protocol. Call this vector x. For each event and placement, P subtracts the mean of its four entries across laws. P is symmetric and idempotent. The retained energy fraction is f = ‖Px‖² / ‖x‖². All law contrasts z satisfy Pz = z. Thus

```
|xᵀz| / (‖x‖ ‖z‖) = |(Px)ᵀz| / (‖x‖ ‖z‖) ≤ √f .
```

All vectors in this comparison have global mean zero. Equality is attained in the direction of Px when Px is nonzero. A true delay contrast must also agree across placements, so the unrestricted bound is conservative for that target. For a full centered delay vector y with contrast energy fraction g, splitting both vectors into the P and I−P components instead gives

```
|xᵀy| / (‖x‖ ‖y‖) ≤ √(fg) + √((1−f)(1−g)).
```

Each term follows from Cauchy–Schwarz within its own subspace. The second expression equals the cosine of the difference between the vectors' angles to the common subspace. A large value only leaves room for a correlation. It does not establish one.

## Computation

Use the [calculation](s104_geometry.py) on the archived s104-draws.csv after checking the [ledger](s104-ledger.json). Pair each score with L0 from the same draw, fold and bank. The [complete table](s104-geometry.csv) includes every arm. Entries below summarize per-draw bounds before rounding.

| Bank / test fold | Median √f | Maximum √f | Median bound for full y |
|---|---:|---:|---:|
| S102 / 0 | .1526 | .1921 | .6286 |
| S102 / 1 | .1608 | .2017 | .6354 |
| S99 / 0 | .1656 | .1967 | .6279 |
| S99 / 1 | .1561 | .2080 | .6262 |

The largest unrounded √f is 0.20796101 or less. Therefore at least 95.67% of H's law-centered squared norm lay in the common subspace in each observed set. A common component can include average delay response and interactions. Its origin cannot be assigned uniquely to timing, carrier, sensor or background by this argument.

This geometry applies to the stacked, unweighted, signed scalar under the stated centering. It gives no bound for individual laws, single placements, a rescaled or residualized score, a nonlinear decoder or the whole WhAM state. In particular, the registered matched correlation uses Px and Py with their own norms. It could have been near one even for very small f. The low observed value is additional evidence.
