# Peleng · S23 · How much matching evidence survives the search for boundaries?

**26 December 2026 UTC · Retrospective diagnosis of S22 · Locked before computing restricted comparisons**

[S22](s22-status.md) failed to retrieve and localize hidden continuous trajectories with the WhAM projection. These diagnostics use the generator's true coordinates to measure what was already present at the planted location. The only blind decision is the original S22 decision. Do not select a new detector, lag, score, length range, threshold or subset on this bank.

## Frozen scope

Reuse all 24 S22 test queries, all 24 candidate identities, all A, B and E views and all seven arms. H and D are the projections trained on paired manipulations, HR and DR the mismatched controls, U and V the full frozen WhAM and codec vectors, P the direct spectral contrast. Use only sealed feature archives, maps, proposals, thresholds and decisions. Recover implanted starts q, t and length L from the first three draws of PCG64 SeedSequence([26122722, i, 0]) as in [S22](s22_source.py). These positions are external information used for diagnosis only. No waveform generation or new fit.

## Four nested comparisons

Use the exact [S22 scoring rule](s22-plan.md#unchanged-span-search-and-locked-bank-decision), including separate span centering and the original length scaling. For each query use **one common search space for all 24 targets**, without looking up a distractor's planted position. An exact-coordinate comparison is deliberately favorable to the correct target. Both candidates and views retain the original test order.

| Stage | Information supplied | Candidates per target |
|---|---|---|
| Fixed | q, t and L | One comparison at the true coordinates of this query and its mate |
| Slide target | q and L | All legal target starts, 41 − L |
| Slide both | L | All legal start pairs, (41 − L)² |
| Blind | None | Use the sealed unrestricted S22 score and proposal for each target, 7,905 spans |

Record the best true-target score and the largest of the other 23 target scores at each stage, their difference, and the pessimistic rank (one plus the number of other scores at least as large). Count strictly positive margins and report median ranks and margins. Record the count with positive margins on the same query across all three views. Count losses and gains of those joint wins at each successive stage. Maxima within each target cannot decrease as the search expands, apart from numerical error. Rank may improve or worsen. The stages are nested diagnostics of one dataset, not independent trials.

## Order and localization

- At the fixed location compute the raw span cosine and its score. Compare the score to the separately rendered matched reversal at **exactly the same** q, t and L for all views. Also compare to the unrelated replacement for A only. Count strict wins and joint wins. For noise-only query and target of the same draw report the exact-location cosine on A as a reference. Equality is not a win. These are paired checks with supplied boundaries.
- Locate the best S22 span on the true target **regardless of rank**. Call it near if the maximum absolute error of the four half-open endpoints is at most two bins. With the original allowed lengths, also enumerate every span on the true target within that tolerance and take its best score. These scores are diagnostic upper bounds for successful localization using the S22 score. Check that they lie between the true-coordinate and unrestricted own-target scores.
- For each unrestricted comparison record three independent obstacles. **Within** means the chosen own-target span fails the endpoint tolerance. **Outside** means the best near score cannot strictly beat the maximum on the other 23 records. **Threshold** means the best near score cannot strictly exceed the original S22 calibration threshold. The flags can overlap. Verify that the absence of the first two reconstructs the original localization and absence of all three reconstructs its declared localization. Do not apply S22 thresholds to any restricted bank as a replacement decision.
- Report counts per view and same-query intersections. A high fixed-location rank alone cannot establish blind recurrence. A low fixed-location rank cannot prove a representation lacks information. This question is conditional on the existing projection, span metric, shared grid and exact synthetic construction.

## Verification and stop

Verify SHA-256 of the S22 archive manifest, model directions, limits, picks and scored table, then each used feature file against the manifest. Verify stage scores via independent arithmetic, including direct cosine at the planted location and a separate check of the near-span optimum. Verify ranks, margins, nesting, all obstacle flags, original decisions, paired controls and group counts. Use float64. Allow 1e−7 score discrepancy for arithmetic checks, no tolerance for a decision change. Report nonunique top scores. At most 10 CPU minutes per implementation and 20 MiB of new artifacts. Stop on inconsistency or resource overrun. No GPU, animal recordings or independent assessment material. All previous decisions stand.
