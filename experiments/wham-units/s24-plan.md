# Peleng · S24 · Does a third independent rendition help find a repeat without given boundaries?

**26 December 2026 UTC · Prospective synthetic test · Freeze before generating any S24 record**

[S23](s23-status.md) showed that the paired WhAM projection often recognized a continuous spectral trajectory when given its position, but lost many matches during boundary search. Here a new test supplies a second candidate bank with unknown correspondences. A three-way match must use the **same query interval** twice and agree on the intervals in both other recordings. Merely adding a second copy of the same receiver data is excluded.

## Source and readouts

Use a fresh extension of the [S22 construction](s22_source.py), with PCG64 SeedSequence([26122724, i, stream]). For each draw, stream 1 draws three independent 110-value backgrounds of uniform contrasts on [−.9,.9]. Streams 2–4, 5–7 and 8–10 independently render query Q, target T and support S with the previous timing jitter, carrier phases, gain and noise rules. Fixed sigma .0037, one pulse per 100 ms, 2700 and 6800 Hz carriers. Each is an independent physical realization in this simulation.

For i = 0–23, calibration has no planted trajectory. For test indices 24–47, stream 0 draws a length L uniformly from 16 through 24, then three independent starts q,t,s uniformly from 1 through 39−L, then L independent uniform marks on [−.9,.9] with the last set equal to the first. Insert the same marks at offsets 60+q, 60+t and 60+s. No cue at the edges. Reserve i = 48 for engineering only. Verify distinct renderings, exact outside samples under replacements, matched energy and reversal Fourier magnitude to 1e−10. Use the [W v1.1 clock](clock-v1.1.md) including earlier crop registration. Require unique new model inputs against S12, S13, S15, S20 and S22.

Use **H** (primary paired projection of frozen WhAM block 10), **HR** (mismatched training pairs), **D** (paired codec projection), **U** (full WhAM), **V** (full codec) and **P** (direct acoustic contrast). Carry over the [S22 directions](s22_fit.py) unchanged, archive SHA-256 `30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff`. No fitted direction sees the new bank in training. H and D depend on matched synthetic manipulations in prior development. No identities, timings, latent values or links enter a search. A common grid and chosen frequency bands favor this task.

## Banks and controls

Each query searches all 24 T and all 24 S records. There is no supplied T-to-S assignment. Independently permute both banks once using PCG64 SeedSequence([26122724, 1000, side]) with side 0 for T and 1 for S. The same permutations apply in all conditions. Search sees only ordered arrays. Convert winning bank positions to draw indices after proposal lock. Do not force one-to-one matching between queries.

| Condition | Query | Target bank | Support bank |
|---|---|---|---|
| Cal | Calibration Q | Unrelated T | Unrelated S |
| A | Q | Forward T | Forward S |
| B | Q | Forward T with receiver B error | Forward S with receiver B error |
| E | Q | Forward T with input 7/16 s earlier | Forward S with input 7/16 s earlier |
| Missing | Q | Forward T | All S replaced by unrelated marks |
| Reverse | Q | All T motifs reversed | Forward S |
| Null | Q | All T replaced by unrelated marks | All S replaced by unrelated marks |
| Noise | Q background only | T backgrounds only | S backgrounds only |

Controls use original clocks and receiver A. Mark replacements retain all available matched nuisance draws. Missing tests whether evidence is sufficient without the extra repetition. Reverse is a strong control because Q and S still agree in order. Every condition also gets the two-record comparator using only Q and T. Its A and Missing inputs are identical and must produce identical proposals.

## Exact search

On each 40-bin centered feature record consider all spans of length n = 12…28 at all starts, centering each span by its own column means. An edge is the S22 score √(n−3) atanh(r clipped to ±.999999) with Frobenius cosine r, zero if either norm ≤1e−12. Round each edge score to the nearest millionth, ties to even, before comparing, including in calibration. Two-record search maximizes the Q–T edge. Three-record search maximizes the **minimum** of Q–T, Q–S and T–S scores for equal length and mutually consistent starts. Break a three-edge tie by larger sum of all three rounded scores. Then break any remaining tie by smaller length, earlier q, lower target bank position, earlier t, lower support bank position, earlier s, in that order. The pair uses the corresponding ordering with no support fields.

Search all legal combinations exactly. Pruning is allowed only if an upper bound is strictly below the current maximum. For example, if a triangle can tie or beat a lower bound, each of its three edges must equal or exceed that bound. No top-k shortlist. Resolve ties before any use of identity. Set the declaration threshold per arm and method to the largest winning score over its 24 calibration queries. Use a strict exceedance. Seal all thresholds before testing, then all proposals before truth replay.

## Decisions

Use 24 queries per condition. Count first-choice target identity, localization of both Q and T (all four half-open endpoints within two bins and correct target), and triple identity and localization (add the correct S and both S endpoints within two bins). Report intersections on the same queries over A, B and E. No declaration is required for these metrics. For each arm separately:

1. **Third-record gain** requires at least five more jointly localized Q–T queries by three-record search than by pair search, and no decrease in joint target identifications. Report paired gains and losses. Also report the number localized in A with populated versus Missing support. No claim of reliable retrieval on gain alone.
2. **Reliable localization** requires ≥20/24 jointly localized queries, with all required endpoints and identities for that method (six endpoints for three-record search).
3. **Detection with abstention** requires ≥20/24 jointly localized queries declared across A, B and E, and ≤3/24 calls in each applicable negative bank. For pairs use Reverse, Null and Noise. For triples also require Missing. Report all negative counts.

A shared bank creates dependence. Results describe this bank, not independent assay error rates. A positive result would concern repeated **continuous** trajectories, not discrete states. Keep raw and paired controls separate. No rescue by another arm.

## Budget and stop

One pass, four engineering and 384 study inputs (72 calibration and 312 test), 2,304 winning proposals including calibration. ≤1 GPU hour for extraction, ≤45 CPU minutes for search and checks, ≤512 MiB new derived files. Verify repeatability, dimensions, file integrity, source and clock constraints, compare the exact selector with toy brute force, independently certify the winning scores and global optima, and replay counts, thresholds and truth. On failed invariants, numerical disagreement or overrun stop as incomplete. No new choices on S22, S23 or S24 draws. No field recordings, external assessment materials or new outreach.
