# Peleng · S106 · Why a monotone recalibration cannot fix the central signs

31 December 2026 UTC · Derived after the registered study. The [calculation](s106_bound.py) reads only the sealed [summary](s106-summary.csv) and verifies its [ledger](s106-ledger.json). It does not fit a calibration, choose a cutoff or alter the [decision](s106-gates.json).

**For the H score on these 149 central events, any common monotone rescaling followed by a sign decision must make at least 36 mistakes at the original placement and at least 32 at the displaced placement.** Each exceeds the 29 errors allowed by 80% accuracy. The argument even allows a different rescaling for the two placements and a reversal of orientation.

## Pair-count proof

Restrict attention to the truly central events, regardless of the predicted magnitude. There are P positive and N negative delays. Write W for the number of positive-negative pairs with the positive score strictly larger, plus half the ties. The sign AUC is W/(PN). This score uses the signed scalar prediction without any recalibration.

For a nondecreasing map and a common sign cutoff, a pair whose two labels are both correctly classified must have a strictly larger score on its positive member. A tied pair cannot be correctly separated. Hence the total pair deficit PN−W is bounded by the number of pairs touching a mistake. A mistake belongs to at most max(P,N) pairs. For a nonincreasing map the same reasoning replaces PN−W by W. For e mistakes under either orientation,

```
e ≥ ceil(min(W,PN−W)/max(P,N)).
```

This need not be tight. An upper bound on attainable accuracy is enough to exclude the target. The integer 2W is recovered from the reported AUC after checking that rounding error is below 10⁻⁷ of a count.

| Placement | P | N | W | Required errors, at least | Correct, at most |
|---|---:|---:|---:|---:|---:|
| Original | 76 | 73 | 2866 | 36 | 113/149 |
| 30 ms shift | 76 | 73 | 3161 | 32 | 117/149 |

The registered criterion requires success separately in each rendering index. With a common calibration, achieving it in both would imply pooled accuracy ≥80%. Even allowing an index-specific calibration, the first index alone is capped at 63/82 and 65/82. Both are below 80%. See the [full set of bounds](s106-bound.csv) including other channels.

The calculation holds for finite observed scores, including dependent events and ties. It has no sampling or generalization guarantee. It does not restrict a mapping conditioned on another feature, a different direction in the 1280-dimensional state, a nonmonotone decoder, a predictor using several placements or a different bank. The fixture exhausts weak score orders from a three-level alphabet on six artificial examples to check the integer bound. It never searches the scientific scores.
