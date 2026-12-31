# Peleng · S98 · Exact signs can be separable while a wide gap is infeasible

31 December 2026 UTC · [Preregistered calculation](https://github.com/abarsegov/whales2human/blob/b269dd0b9d43bc91e6670070512f2534f4822f43/experiments/wham-units/s98-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/668c3e0348b75b87880009f589da67d662a64511) · [Per-source bounds](s98-bounds.csv) · [Paired draws](s98-draws.csv) · [Summary](s98-summary.csv) · [Decision](s98-gates.json)

**The specified WhAM space supports exact sign separation on all 24 separated draws when all answers are supplied. Only one draw admits the required wide gap for both source recordings.** Even the best direction within the first four principal components fails exact separation on every separated draw. Searching harder among those four components cannot meet this particular objective on these signals.

## What is being bounded

We reused the inspected synthetic event banks of [S96](s96-status.md) and [S97](s97-status.md). Each old recording contributes 30 detected events and defines one linear space. Two later recordings supply another 60 events, with no event matching between recordings. A second old recording defines a different space with the same two later recordings. Each draw needs both cases to pass. The two placements of an event are normalized and averaged with old recording parameters. Neither placement adds an event.

The optimizer sees **every physical sign**, chooses any direction in the specified source span and places its own cut. We require all 90 scores to have the correct sign relative to that cut. For gap fraction g the minimum clearance is g/2 in the source and g/4 on the later events, measured in units of source range. At the predeclared .40 threshold the clearances are .20 and .10. Each plotted value is the smaller of the two optima in the draw.

This is an optimistic retrospective calculation with respect to choice of direction. Its zero-error criterion is stricter than the sign agreement allowed by S96. S97 used a different predictive criterion. This calculation cannot revise either earlier decision.

## Results

| Features at detected peaks | Rank | G separable | G wide | G median g | R separable | R wide | F separable | F wide |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H, WhAM block 10 | 29 | 24 | 1 | .276 | 24 | 1 | 16 | 0 |
| H4, first four directions | 4 | 0 | 0 | <.000001 | 0 | 0 | 0 | 0 |
| D, codec at the same peaks | 29 | 24 | 0 | .217 | 23 | 1 | 16 | 0 |
| D4, first four directions | 4 | 0 | 0 | <.000001 | 0 | 0 | 0 | 0 |
| U, four-band acoustic control | 3 | 24 | 24 | .824 | 24 | 22 | 24 | 0 |
| T, previous interval | 1 | 0 | 0 | <.000001 | 0 | 0 | 0 | 0 |

Counts are out of 24. Separable means g above 10⁻⁶ numerically. Wide means g ≥ .40. No thresholds were ambiguous. Both source spaces must qualify. With independently permuted G signs all six methods had zero jointly separable draws. Results below resolution have no exact-zero interpretation.

- **Interpolation is cheap.** All 48 individual H sources and all 48 D sources have rank 29 after centering. Adding an intercept allows arbitrary signs to fit perfectly on those 30 events alone. The additional 60 constraints expose how little of that freedom remains.
- **The wide-gap criterion fails.** Nine individual H source cases reached .40 on G. Only one draw passed in both directions, below 20 required. D had three individual successes and zero paired successes. In the paired comparison one draw passed only H and 23 passed neither. U passed all 24 and T none. No general improvement over the codec follows.
- **Separation lacks specificity.** R and F append sparse-intermediate or uniform continuous delays to the same old G source. Even on F, H admitted separation on 16 draws. D also did so on 16 draws. The single H wide G draw, number 00, also passed R, where three intermediate events occurred. Its paired maxima were .435 on G and .480 on R. The optimizer could change its direction between conditions. This is a counterexample to equating existence of a separator with discreteness.
- **The acoustic controls address different questions.** U reached the wide target on 22 R draws here with full labels, a free cut and 60 later events. S97 kept two old cuts fixed for 300 later events in nine selected R cases. Its finding that all nine false gaps filled remains intact.

## Verification and stop

The [ledger](s98-ledger.json) pins the two synthetic feature banks, their locks and truth, the core and the outputs. The solver constructed a feasible projection and a numerical upper bound for each of 1,152 problems. A [separate checker](s98_verify.py) reconstructed placement normalization, signs, subspaces with an alternate singular value decomposition, later scores using cross-products and bounds from nonnegative dual weights. It then checked all 576 paired rows, 24 summaries and decisions. The largest reconstructed upper-minus-lower interval was below 9.68 × 10⁻¹² and the largest residual below 3.47 × 10⁻¹². These are floating-point checks. [Replay instructions](s98-readme-ru.md) describe the archive.

Close this exact-sign wide-gap target for the tested one-recording linear spans. The result leaves approximate decisions, other spaces, nonlinear structure and continuous organization open. A subsequent discovery test must use uninspected recordings, with a fixed rule and no access to signs for direction selection. No new model calls, field data or independent assessment material. W v1.0, W2, C134 and the S97 stop stand.
