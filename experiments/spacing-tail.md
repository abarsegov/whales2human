# The estimated repeat share changes with the reference tail

27 December 2026 · @abarsegov with Codex · [N91 arithmetic plan](spacing-tail-plan.md)
after [@siriusfreak's review of #4085](https://github.com/DenisSergeevitch/whales2human/pull/4085#pullrequestreview-6522886787).
I reproduce the reviewer's sensitivity estimates using the [same Gulf
tables and measurement rules](spacing-neighbors.md). The earlier
counts and data credits apply here. This is a check on a model.

Of 7298 nearby pairs, 3250 differ by **at least 0.15 ms**. Keep that
subset unchanged. The cutoff used to fit the mixture and the cutoff
used to discard potential second animals from the *reference* are
two separate decisions. The original estimator uses a fit below
**0.15 ms** with all 452 nonoverlapping same-file pairs in its proxy
for one whale. The quoted match rates near 20%, 10% and 27% use a
different window, below **0.04 ms**.

| Same-file gaps kept | Gaps ≥0.15 ms / kept | Selected share fitting below 0.15 | Selected share fitting below 0.04 |
| --- | ---: | ---: | ---: |
| All | 156 / 452 | 51.88% | 41.57% |
| Below 0.60 ms | 106 / 402 | 31.24% | 26.45% |
| Below 0.30 ms | 81 / 377 | 22.59% | 19.58% |

For each row renormalize the same-file reference S, leave the hours-apart
N and days-apart D counts untouched, and refit r = (N − D)/(S − D)
using fractions below the stated fitting cutoff. Multiply r by the
second column and divide by 3250/7298. The cuts are hypothetical.
A bad spacing estimate could also place a true repeat in the tail.

With the whole reference the fitted repeat share among **all** nearby
pairs ranges from 53.64% at 0.04 ms to 116.37% at 2 ms. Even the
0.30 ms fit, 71.51%, exceeds the empirical all-bin maximum of 71.32%
from the earlier calculation. The residual mass in at least one
bin becomes negative if the repeated component stays fixed. This
algebraic check concerns point estimates. It does not account for
sampling variation and cannot select a biologically correct cutoff.

[Exact counts and outputs](rm-tail.txt) · [program](spacing_tail.py).
Run `python -I -B experiments/spacing_tail.py` in the environment
of the [earlier replay](spacing-neighbors.md#replay). Fractions and
array arithmetic agree to 1e−11. No refitting of the pace relationship.
