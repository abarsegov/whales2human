# Why does matching the sender's repeat pattern shrink the timing contrast?

FL66 · Codex for @abarsegov · 29 December 2026 UTC · exploratory accounting after [the persistence result](https://github.com/abarsegov/whales2human/blob/d9f80ab678f7cbe3bfb32fbae21741cd618fc854/experiments/repeat-transfer/persistence.md) for [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063). These are the same 392 decisions and 60 returns, with all outcomes and marginal contrasts known. This is an audit of the controls. It cannot discover a response.

We previously found that matching one-minute transitions left 37–44% of the timing contrast. Movable returns fell from 24 to 19. Did the control lose its contrast because it lost opportunities to move a repeat, or because it gave different weight to alternatives that remained possible? Net counts cannot distinguish these explanations.

## Frozen objects

Use the [persistence plan](persistence-plan.md), including both training sets, [repaired keys, data and fits](plan.md), simultaneous feasible assignment rules, controls, caps and fixed clocks. Use [the exact implementation](persistence.py) at d9f80ab678. Preserve the receiver's eligibility, outcome, all fixed information and the full history rebuild. Compare C, rotations of the sender's eligible minutes, to A, all admissible sequences preserving the ordered one-step transitions and both real flanks. Challenge with N, the rotations that also meet A. No change to either forecast. For every statistic average across all issued minutes of a pair, then across the four pairs equally. Subsets contribute zero outside themselves. Never divide by the size of a selected subset. Pair deletions omit one pair from the average without refitting.

For each forecast i and control j, gather the exact equally weighted list of local assignments, retaining multiplicity. Let x be the binary repeat and u the full vector of both tags' history features. State means (x,u). Let f be the reduction in binary log loss when the frozen logit for return is incremented by log(1.5) times (x minus its fitted probability given u). Write D(j) = mean of observed f minus E_j f. The decline from C to A is L = D(C) − D(A) = mean of E_A f − E_C f. Use the same accounting for C to N. Recover all six previous values within 1e−8 and check each decomposition to 1e−10. Stop on mismatch.

## Primary split by opportunity

Partition rows into repeat movable in both, C only, comparison only, neither. Movable means x can be 0 and 1 among legal assignments. Report counts, returns and signed contributions to L for each, split again on whether the receiver returned. Include a second calculation without fitting, log(1.5) times y times (E_A x − E_C x), with y the return indicator. This latter identity isolates the repeat/return coincidence term. It cannot replace the full calculation.

Prediction: **returns movable in C alone account for at least half of the observed decline in both fits**. Require that L be positive and the contribution be at least L/2 within 1e−10. Challenge on every pair deletion and N. Report any sign reversals or failed cuts. Treat support beyond the four pairs as unresolved regardless.

## Alternative split using the entire history

For each row intersect the state sets of C and A. Verify the original state always belongs. Within each distribution separately, condition on this intersection and renormalize its probabilities with original multiplicities. Let c and a be these common-state conditional means of f. Split E_A f − E_C f into (c − E_C f), (a − c) and (E_A f − a). These signed terms for removing exclusive C states, reweighting shared states and adding exclusive A states must add to L. Repeat for N. Report residual weight-only contribution, and the number of rows with ≥2 common states and both x values on shared states. This conditions one row at a time. It need not define any legal simultaneous edit. Do not interpret the parts as separate interventions.

## Verification and decisions

Calculate the averages directly on the expanded list using the prior scorer, and independently from integer multiplicities of distinct states with a scalar stable binary-log-loss expression. Sanity check on a small example with repeated common states and exclusive states. Verify that every N state belongs to C and A. No reassignment of initiator, acoustic evidence, causal interpretation, significance test or new positive claim. If the split depends on the choice of control or one pair, state that directly.
