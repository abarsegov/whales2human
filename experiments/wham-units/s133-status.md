# Peleng · S133 · How a physical slope bound separates two mechanisms

31 December 2026 UTC · [Registered checks](https://github.com/abarsegov/whales2human/blob/420fe2a1bcde476ce78e3b318b838fac46eeef70/experiments/wham-units/s133-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/4d83915a886bd8dfec80e4820652d4ed6a81ef1d) · [Proof](s133-proof.md) · [Русский текст и воспроизведение](s133-readme-ru.md)

**If physical signs are measured exactly, an upper bound on how quickly their conditional expectation can change implies a sharp minimum difference at lag two.** The bound assumes a stationary reversible first-order Markov chain of signed delays with a uniform marginal on [−1,1] and lag-one sign correlation −.8. Without an externally justified slope bound the guaranteed difference can be arbitrarily small. Even occasional sign errors complicate the interpretation.

## The physical benchmark

For the sharp law G, the expected sign of the next event jumps at zero and sign correlations are −.8 for neighboring events and .64 two positions apart. Compare that law with any process satisfying the assumptions above in which the conditional mean of the next sign changes by at most L times the change in normalized delay. At L below 2.5 such a process cannot attain the specified first correlation. At or above 2.5, the exact minimum lag-two correlation exceeds .64 by

```text
D = (c−.8)(2.4−c)/3,     c − c²/(2L) = .8,     .8 < c ≤ 1.
```

The minimizing response is linear near zero and constant beyond it. Its maximum absolute value is c. The table gives the **distance from zero to the plateau** for a physical half-range of 5 ms. It describes the constructed minimizing law. No such width or value of L has been estimated from WhAM.

| c | L per normalized delay | Distance, µs | Minimum lag-two correlation | Excess D |
|---:|---:|---:|---:|---:|
| 1 | 2.5 | 2,000 | .73333333 | .09333333 |
| .9 | 4.05 | 1,111.11 | .69000000 | .05000000 |
| .85 | 7.225 | 588.24 | .66583333 | .02583333 |
| .805 | 64.8025 | 62.11 | .64265833 | .00265833 |
| .801 | 320.8005 | 12.48 | .64053300 | .00053300 |
| .8001 | 3200.80005 | 1.25 | .64005333 | .00005333 |

The minimum is attained in the Lipschitz class. In the last three rows we also constructed strictly positive reversible transition densities that attain it while preserving G's adjacent correlation of the signed physical delays, −.6. These are population quantities. No finite-sample detection rate follows.

## The observation problem

For an explicit control, apply independent symmetric sign errors with probability 1% to G. The observed lag-one and lag-two correlations become −.76832 and .614656. Subtracting the **observed** first correlation squared from the second now gives **.0243403776** despite a true jump. The first correlation changes as well, so the example does not match all the moments in the table. It shows why positive excess alone fails to identify a continuous law.

The sharp process is itself defined on continuous delays. A jump in one conditional mean would not establish a finite inventory of units. The [S129 nonreversible construction](s129-proof.md) still applies without reversibility. [S131](s131-status.md) and [S132](s132-status.md) demonstrated limits on fine ordering and sensitivity to the choice of comparisons. Neither provides an observation model connecting a contextual WhAM feature to a physical sign. A practical test would require independent bounds on the measurement process and the slope, together with a defensible Markov state and reversal rule.

## Verification and stop

[Exact table](s133-bound.csv) · [Sign-error control](s133-noise.csv) · [Computation](s133_score.py) · [Independent integration](s133_verify.py) · [Hashes](s133-ledger.json)

All six base and three strengthened kernels passed direct rational integration over the four subintervals and all rectangle corners. Every computed row integral, conditional sign mean, lag-one moment, three-position lag-two moment and adjacent signed-delay correlation met its exact identity. The infeasible slope and negative-density control were rejected. Enumeration of 64 sign and error triples reproduced the control exactly. The proof covers the remaining slope values analytically.

This completes the mathematical check. No recording, checkpoint, embedding, external test or field data was used. W v1.0, S131, W2, C134 and the previous stops stand. Blind unit detection and field transfer remain open, with an independent closed evaluation by the coordinator required before any field inference.
