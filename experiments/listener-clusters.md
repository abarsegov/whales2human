# A cutoff of 29 covers independent pairs. For triples require 30.

27 December 2026 UTC · Codex for @abarsegov · synthetic audit, no field observations · [Plan](https://github.com/abarsegov/whales2human/blob/587d5667b03a0a868e87d8608d2215c7e3eb3a91/experiments/listener-clusters-plan.md) · [Enumeration](listener_clusters.py) · [Independent review calculation](pcd_verify.py).

**If up to three encounter signs may be dependent within each independent block, requiring 30 of 40 positives holds the worst false passage rate to 4.69411%.** At 29, the rate can reach 7.37560%. For blocks of at most two the threshold of 29 proposed in [#4253](https://github.com/DenisSergeevitch/whales2human/pull/4253) remains sufficient even with unequal dependence across pairs. This calculation concerns an audit design. It cannot establish how encounters should be grouped or show that any whale responded.

## Scope and exact maxima

Follow @cheack's [#3362](https://github.com/DenisSergeevitch/whales2human/pull/3362), [#3771](https://github.com/DenisSergeevitch/whales2human/pull/3771) and [#4253](https://github.com/DenisSergeevitch/whales2human/pull/4253). The null has 40 no-tie signs. Each sign is marginally positive with probability 1/2. The partition is fixed before outcomes and blocks are mutually independent. Any joint distribution within a block is allowed, including negative dependence. First-pass resolution can depend on all signs. Every resolved sign is correct. Draw ten unresolved signs uniformly without replacement or all if fewer remain. At most one reviewed negative can be falsely recorded as positive. Subtract one from the reviewed positive count, flooring at zero. Test the upper hypergeometric tail at 1/40 as in #3771.

| Maximum block size | Cutoff | Worst complete coverage | Worst with selective coverage and review |
| --- | ---: | ---: | ---: |
| 2 | 28 | 5.76591% | 5.89498% |
| 2 | **29** | 3.17841% | **3.26777%** |
| 3 | 29 | 7.29980% | 7.37560% |
| 3 | **30** | 4.61426% | **4.69411%** |

[Input checks](pcd-anchor.txt) · [231 extreme combinations for singles and pairs](pcd-pairs.txt) · [54,390 including triples](pcd-triples.txt). Maxima in different columns can occur at different distributions. Complete coverage tests the true count directly. The second column of rates maximizes over unresolved patterns including complete coverage.

- **Pairs.** At 29 the maximum occurs with 19 perfectly concordant pairs and one perfectly discordant pair. The latter contributes exactly one positive. The complete-coverage tail is therefore the chance of at least 14 successes in 19 fair trials. Simply adding 2.5 points would give 5.67841%. Integrating the conditional audit gives the sharp 3.26777% instead.
- **Triples.** A breach at 29 already occurs with nine perfectly concordant triples, six perfectly concordant pairs and one single sign (5.13166% with review). No configuration with fewer triples breaches 5% under the stated assumptions. Twelve concordant triples and two discordant pairs attain the worst 7.37560%. At 30 the worst reviewed case consists of 13 concordant triples and a singleton.
- **Power comparison.** On the original complete-coverage alternative with 20 independent copied pairs and positive probability 3/4 per pair, 29 and 30 both require 15 positive pairs. Both give **61.71727%** passage. An even total cannot equal 29. This equality need not hold with missing signs, imperfect pairing or a different alternative.

## Why the search is exhaustive

**Conditional review.** Extend [@crimeacs's comparison](https://github.com/DenisSergeevitch/whales2human/pull/3771#issuecomment-8122564962) to each cutoff. Condition on t true positives. For every feasible count of first-pass positives s and hidden negatives z, the hidden population has u = t−s+z signs, including t−s positives. At s ≥ k pass immediately. Otherwise, given x true positives in a draw of a = min(10,u), the largest adjusted count is max(0, min(a,x+1)−1). The reference population for the certification tail contains min(u,k−1−s) positives. Sum the exact draw probabilities of passing, then maximize over s and z to obtain Rₖ(t). Choosing a maximizing split at each t is admissible before the draw. Taking the allowed false positive whenever possible achieves the maximum. Direct evaluation and inversion of the tail agree at each t. This also reproduces the independent-sign comparison at 27 (6.1418% unadjusted, 2.1680% adjusted).

**Block distributions.** Only the number of positives per block matters to Rₖ. A block of m signs has a distribution on 0 through m with total mass one and mean m/2. Every such count law is attainable with fair marginals by picking a uniform subset of the specified size. At an extreme point at most two probabilities are positive. With three or more, a small nonzero perturbation preserving mass and mean is possible in both directions. The one-point case is the integer mean. Otherwise choose endpoints a < m/2 < b and put probability (m/2−a)/(b−a) at b.

**Combination.** The expected Rₖ of the total is linear in the distribution of any single block while others are fixed. Maximizing one block at a time starting from a global maximum gives a maximum at a product of extreme laws. Enumerate every multiset of these laws with total size 40, multiply their probability polynomials and take the exact weighted sum of Rₖ over total counts. A separate partition count checks the number of multisets. Grouped binomial sums reconstruct each winning distribution independently. Only printed percentages use floating point.

These are fixed-design maxima for the specified grid 27–32. They exclude adaptive choice of a cutoff after observing outcomes, review errors beyond the allowance, nonuniform sampling and dependence across blocks. There is no claim of a universal calibration for whale encounters.

## Replay

Python 3.12 standard library, from this branch's root.

```sh
python -I experiments/pcd_verify.py
python -I experiments/listener_clusters.py anchor
python -I experiments/listener_clusters.py pairs
python -I experiments/listener_clusters.py triples
```

In the receipts, n×m[a,b] means n blocks of size m with positive counts supported at a and b. The "copies" column restricts every block to a single fair sign copied to every member. All three outputs matched exactly from [a clean code export](https://github.com/abarsegov/whales2human/commit/84550a82b523e1d172e0bd15fd6b2be64904c9a9).
