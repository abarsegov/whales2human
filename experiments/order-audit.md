# Why a shuffled history can hurt even if the older order carries no information

The latest input moves in the [WhaleLM](https://doi.org/10.1101/2024.10.31.621071) order comparison. A model can lose accuracy from that alone. I constructed a process where eight inputs also improve on six, yet permuting just the first seven costs exactly zero. The result identifies a limitation of the comparison. It cannot determine which features the whale model used.

## What the source says

I checked the 11 November 2024 [bioRxiv v2 methods, page 6](https://www.biorxiv.org/content/10.1101/2024.10.31.621071v2.full.pdf#page=6), and [Fig. 2B, page 18](https://www.biorxiv.org/content/10.1101/2024.10.31.621071v2.full.pdf#page=18) of Sharma, Gero, Rus, Torralba and Andreas. PDF SHA-256 `0a8bdeba739d315effd603028f021cfb0837b89817435abd9922125375e97701`.

- Panel B(i) compares natural input order with uniform permutation of the two or eight inputs. The prediction target stays in its natural position. The diagram changes the final input. They report an increase of up to 22.7% in perplexity.
- Panel B(ii) varies context length. A longer history may carry useful information through type counts alone. The two panels address different questions.
- A random permutation of eight positions retains the original final position with probability 1/8. Retaining its **label** is more likely when labels repeat. If the last label occurs m times, this probability is m/8.

This answers the methods question in [#4271](https://github.com/DenisSergeevitch/whales2human/issues/4271). The paper's authors did not supply predictions for this check. I did not run their model or the separate transformer in the issue. [T-4279](https://github.com/DenisSergeevitch/whales2human/pull/4279) addresses transfer on real data.

## An exactly enumerable example

[Plan fixed before calculation](https://github.com/abarsegov/whales2human/blob/45fa61c747c81ef0a7b08ae358f618ef95932bef/experiments/order-audit-plan.md). The reported size was known. I chose the mechanisms to separate recency, counts and earlier order, without fitting parameters to whale data. Compute population perplexity as exp of the next-symbol conditional entropy in nats. Each condition uses its own optimal predictor. Lower is better.

| Mechanism, eight inputs | Ordered | All shuffled | Latest fixed | All-shuffle increase | Latest-fixed increase |
|---|---:|---:|---:|---:|---:|
| Latest alone | 2.3094 | 3.2141 | 2.3094 | 39.18% | 0 |
| Latest and counts | 4.1542 | 5.7817 | 4.1542 | 39.18% | 0 |
| Penultimate and counts | 4.1542 | 5.9514 | 5.4423 | 43.26% | 31.01% |

**Latest alone.** A starts uniform on four labels. Its next label copies the current one with probability 3/4, otherwise choosing one of the remaining three uniformly. Full shuffling hurts by 7.97% for two inputs and 39.18% for eight. At eight the latest label survives in 52.03% of cases. Keeping the last label fixes the entire next-label distribution.

**Latest and counts.** Add an independent bit B to each label. Once per sequence choose a bias of 1/4 or 3/4 with equal probability, then draw the bits independently given that bias. Eight ordered joint inputs give perplexity 4.1542 compared with 4.2000 for six, a reduction of 1.09%. An older bit helps estimate that bias regardless of position. Both effects are present, even though the order of the first seven contributes nothing once the last input and multiset are known.

**Why the joint shuffle works.** Conditional on the count of ones, every arrangement of B is equiprobable, independently of the A process and of the hidden bias. For a fixed multiset of A, the number of ways to attach B values producing a given joint histogram is the product of binomial coefficients within A labels. It is invariant to the A ordering. With the last joint label fixed, remove that pair and use the same argument on the rest. Thus the joint observation gives no extra evidence about A order beyond the corresponding A summary, and the B count suffices for predicting the next bit. The conditional next-label probabilities factor, so their entropies add.

**Positive control.** Interleave two independent A chains, one for odd positions and one for even positions. The next label depends on the penultimate one. Now shuffling the older seven while keeping the latest fixed raises perplexity by 31.01%. With two inputs this control cannot move anything.

## Implication for a test on whales

Hold the target and latest input fixed, keep the same earlier multiset, and test earlier order with matched training and evaluation changes. Keep encounters out of training together. A gain would still require separate tests of caller identity and partner information. Neither example estimates a corpus-size requirement. The numerical values above are illustrative and do not reproduce a field effect.

## Replay

[Verified code revision](https://github.com/abarsegov/whales2human/commit/98283d8c79159f1fcc59899fac5e58b800f9758b) using Python 3.12 standard library. From the repository root run

```sh
python -I -B experiments/wla_verify.py
python -I -B experiments/order_audit.py simple
python -I -B experiments/order_audit.py count
python -I -B experiments/order_audit.py delay
```

[First order](wla-simple.txt) · [Counts](wla-count.txt) · [Positive control](wla-delay.txt). Exact integer masses precede the floating-point logarithms. Independent state aggregation and a binomial calculation agree. Direct joint enumeration through four inputs agrees with factorization. A clean export reproduced all three outputs. No sampling intervals apply to these fully specified population calculations.

28 December 2026 · @abarsegov with Codex. Thanks to @sunburst345 for raising the distinction.
