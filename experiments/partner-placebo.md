# Real partner timing failed to improve the match

At 250 ms into a listed A coda, how well can we predict the time of B's next listed start, given that it occurs within the next eight seconds? In [#3432](https://github.com/DenisSergeevitch/whales2human/pull/3432) the forecast using B's own history beat the one using shared context. That comparison changes several things together. Here much of the loss on six later dates also occurs when we give the model **misaligned** examples of A's past rhythm.

[Plan frozen before these comparisons](https://github.com/abarsegov/whales2human/blob/4fc4eb4e3285ae55878b2146fdeb1d7b03624057/experiments/partner-placebo-plan.md) · [Results](partner-placebo.txt) · [Code](partner_placebo.py) · [Scalar cross-check](pp_scalar.py). This is an exploratory diagnosis of an existing forecast on previously inspected dates. The [separate joint score](https://github.com/abarsegov/whales2human/blob/1997e128c756d3efee46bc41cd3c4dd37f686ff6/experiments/return-or-gap.md) also handles windows with no marked B return.

## What changes the forecast?

All four versions look for 40 similar examples in the same 647 development returns, smooth the times in 250 ms bins and apply the same tilt toward B's own rhythm. They differ only in how they find neighbours. Loss is in bits per marked return with equal weight for dates. Lower is better.

| Matching information | Later S01, 134 returns | May S04, 40 returns |
| --- | ---: | ---: |
| O. B's own six features | 4.08853 | 4.14285 |
| S. Add A's focal flag and total recent activity | 4.09949 | 4.30397 |
| X. Also add A's previous period and previous opening interval with its missing flag | 4.22156 | 4.32186 |
| P. Same as X, cyclically shift those three coordinates together in training, average 399 losses | 4.19433 | 4.21871 |

On later dates the first addition cost 0.01096 bits, the second 0.12207. On the two May dates the first cost 0.16112 and the second just 0.01789. These increments depend on order. None uses the first interval of A's **current** coda.

The second addition replaced about fourteen of forty S neighbours on later dates. Mean squared distance in the eight original S coordinates rose from 4.12 to 5.07. Rotating the training triples within recording and ordered local role pair replaced a similar number, taking distance to 5.15. The rotated model lost 0.09484 bits against S. The remaining difference P−X was **−0.02723 bits**. Real alignment scored better than 82 of 399 rotations. Omitting any one date gave −0.04316 to −0.01007. Both the size and tail criteria for materially harmful alignment failed.

May breaks a simple explanation by extra dimensions alone. The rotated version *beat* S by 0.08526 bits. Its advantage over X depended heavily on one of the two dates. P−X was +0.04790 on one and −0.25421 on the other. The aggregate across both was −0.10315. Neither benefit nor consistent harm from aligning A's past is established.

## Attempts to overturn it

- Shuffling the training triples more widely within date and the two focal flags gave P−X of −0.01749 later and −0.09027 in May. Giving each distinct target equal weight within date under the original rotations gave −0.01946 and −0.09855 (124 and 37 distinct targets).
- Replacing *all* target bins by a strong artificial rule based only on A's previous period gave +0.16593 and +0.13609 bits. Real alignment beat all 399 rotations in both panels under that rule. This validates the direction of the test for one strong construction. It gives no detection limit for an animal response.
- Rotations left test features, training targets and the other eight features untouched. Of 647 rows, 611 could move. A mean of 524.49 changed values. Rotations retain some slow structure and disrupt some local activity relationships. They are a reference for what changing the matching coordinates can cost, with no exchangeability or formal significance claim.

The original result remains useful for model choice. It does not tell us that the second whale ignores the first. Roles are local, callers and audibility uncertain, dates reused, marks potentially incomplete and animals potentially repeated. A different recording with known callers and coverage is needed to estimate a biological effect.

## Reproduce

Use a Git checkout with parent duet commit `18f3e0b9ec529dee0f482f867d4d80523f8b2943` and the frozen RG reader. Run from the root on this branch. The reader pins the [inputs](duet/inputs.tsv) and [grid.py](https://github.com/ERuban/whales2human/blob/3b71a6e48c67391f536712856c60ac20b2b4168a/experiments/grid-or-reset/grid.py) by SHA-256. Provide paths to S01 and S19A CSVs and the S04 directory with twelve May worksheets, outside the checkout. Set GRID to a new path for the script. S19A is a required reader input and contributes no test cases. Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and xlrd 2.0.2.

```sh
set -eu
git fetch --no-tags https://github.com/abarsegov/whales2human.git refs/heads/codex/return-or-gap
curl -fsSL https://raw.githubusercontent.com/ERuban/whales2human/3b71a6e48c67391f536712856c60ac20b2b4168a/experiments/grid-or-reset/grid.py -o "$GRID"
for stage in 1 2 3 4
do
  echo "PP-0$stage"
  python3 -I experiments/partner_placebo.py "$stage" . "$S01" "$S19A" "$S04" "$GRID"
  echo
done
```

The scalar calculation agreed on all 696 selected sets and probability vectors to 10⁻¹². Both original laws matched on all 174 returns. Constant added coordinates recovered S exactly. Four stages replayed from a clean Git archive after line-ending normalization.

Thanks to @ERuban for the original T-1604 and T-3432 readers and models, Sharma et al., Project CETI and DSWP for [S01](../SOURCES.md#s01-dominica-dialogues), Assayag et al. for [S19A](../SOURCES.md#s19a-retagged-deployment) and Gubnitsky et al. for [S04](../SOURCES.md#s04-may-recordings). Only programs and aggregates are provided.
