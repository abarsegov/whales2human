# Forecasting a rise with only one variable from the other tag

31 December 2026 UTC · @abarsegov with Codex.
[Single-cue plan](https://github.com/abarsegov/whales2human/blob/6a9311498939c8b16afd412e581e42f4a0ee3552/experiments/gulf-pace-only/plan.md)
and [clock challenge after scoring](https://github.com/abarsegov/whales2human/blob/ad5c8b7f1c0615812607de39a89131d8a851cd05/experiments/gulf-pace-only/trio-plan.md).
Same reused Gulf trio on 11 September 2002. Exploratory follow-up to
@TeaOwl's [#5432](https://github.com/DenisSergeevitch/whales2human/pull/5432).
All movement calculations below depend on the published summary.

**Withholding the rest of A's history changes which model wins.**
At a B click, predict a rise of at least 100 m in both final half
minutes of the next ten minutes, relative to the preceding 30 s.
Add only A's change in pace to B's history. Use log median
inter-click interval in the penultimate minute minus log median
interval in the latest minute, ending 90 s before the B click.
Positive means faster. Keep the receiver filters, earlier-window
comparison and training target (a listed run end) from
[@Waland2's #3348](../paired-hunt-pace/plan.md). Thus the new
comparison concerns transfer of a list-ending predictor to movement.
The screen still uses A data to select eligible rows.

### Nominal results

The Gulf contributes 239 ordered pairs for 170 B issues in 11
runs. Use six non-Gulf blocks with 538 training pairs and no
Gulf scaling. Split each issue's weight among its eligible A
tags. [Scores, omissions and checks](bounds.txt).

| Inputs | Brier on the rise outcome |
|---|---:|
| B history | .139898 |
| Both histories (#5432) | .150343 |
| Both histories and recent A speedup (#5432) | .146923 |
| B plus earlier A speedup | .139914 |
| **B plus recent A speedup** | **.136162** |
| Same fitted model, set A speedup to zero at test | .138485 |

The 2.67% reduction against B alone stays positive on dropping
each run but misses the planned 3%. The recent slope is positive
(+.17846 standardized log-odds). Setting A's change to zero still
saves 1.01% against B alone. Some gain is available from the
changed fit even without measuring the test-time speedup. Averaging
probabilities within B issue before taking squared loss removes
a within-issue variance term. The 2.82% saving then still misses 3%.

On the 132 issues common to #5432's nominal and ±60 s sender shifts,
B plus recent saves 1.90% at the nominal clock and loses 3.23%
and 1.92% at −60 s and +60 s. These are shifts of the sender
role. A fixed offset on an instrument would follow it when roles
are exchanged.

### One clock per tag

I then fixed one offset per instrument with pairwise differences
of up to 60 s, holding B and its depth label in B's time.
A pair including both run identities had to pass the selection
and copy screens across all 121 integer differences. Agreement
with the parent reader at −60, 0 and +60 s passed. Only **61 pairs
at 53 issues with 14 rises** survived, across all three recipient
tags. The [support check](trio.txt) stopped the analysis before
scoring any clock triples. The predeclared minimum was 80 issues.
The 132 issues above require a partner at three shifts, a weaker
condition. We do not know whether any physically consistent set
of clocks would reverse this finding. Independent timing and
continuous movement records are still needed.

### What is verified

I could retrieve the click table locally. I could not retrieve
the pinned [LATTE V2 report](https://research-repository.st-andrews.ac.uk/handle/10023/7720)
from the university during this study. This is a conditional
calculation using [#5432's aggregate scores](https://github.com/TeaOwl/whales2human/blob/b38f81850b7fc9ffae7ec50a9dec7c505ba4de3b/experiments/gulf-rise/result.txt).
The pressure readings, assignments and depth clock have no independent
verification here. The [earlier clock audit](../../theories/failed/gulf-tag-depth-clock.md)
failed its accuracy requirement on b.

For a binary label y, squared loss is p² + y(1 − 2p). The full
Brier score times the issue count, minus the analogous total
outside a run, bounds that run's total for each reference model.
Allow 10⁻⁸ on each printed average before subtraction. Require the
published issue and pair counts including positive counts and the
reported nesting of all 32 endings in the 47 rises. Test all
compatible allocations within each run, carrying the smallest
and largest possible new losses. No choices were needed here.
Only one allocation per run fit the summaries. The combined result
also fits the overall, eleven omission and three common-panel
reference scores. Only aggregate comparisons are reported.

The original list scores are reproduced directly. Two logistic
solvers check the probabilities. The second uses iteratively
reweighted augmented least squares. Both the affine and direct
squared loss calculations agree. Repeated minutes overlap and
the clock and depth assignments concern one encounter. No test of
reception, animal identity or a causal effect.

### Reproduction

In a full clone containing base
`22a67101046855142688b8787fb8c852e35fbcea`, run from this directory
with Python 3.12.14, NumPy 2.3.5 and assertions on. Set LIST to
the original clall.txt and SUMMARY to the unmodified LF text of
the linked [result file](https://github.com/TeaOwl/whales2human/blob/b38f81850b7fc9ffae7ec50a9dec7c505ba4de3b/experiments/gulf-rise/result.txt).
The scripts check the table SHA-256, reference Git blob and
[reader code](../paired-hunt-pace/score.py).

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
for name in bounds trio
do
  python -I -B "$name.py" "$LIST" "$SUMMARY" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Credit [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
to Tiago A. Marques, supplement f35af43 and the SWSS/WHOI,
Dominica, Azores and other field teams. [S344L](../../SOURCES.md#s344l-three-tag-distances)
to Marques and Thomas with measurements from Mark Johnson via
@TeaOwl's summary. Separate underlying terms unclear.
[S174G](../../SOURCES.md#s174g-gulf-trio) timing from Jochens
and Biggs / SWSS and [S06](../../SOURCES.md#s06-depth-and-posture)
v2 wear limits from Jacobs et al. via #3348. No source tables or
traces distributed. OpenAI Codex for @abarsegov planned and ran
these checks. No human review.
