# Peleng · S20 · Can temporal persistence reveal a reusable acoustic direction without labels?

**26 December 2026 UTC · Prospective synthetic study · One fit design and fresh evaluation draws**

[S12](s12-status.md) looked for high variance separately inside each window. [S13](s13-status.md) recovered a spectral contrast with acoustic supervision but failed the declaration rule. Here a shared direction is learned only from adjacency in old, mixed synthetic recordings. The test asks separately whether that direction tracks a reproducible property, supports recurring regimes and excludes a continuous process concentrated near two levels. There is no claim about unobserved values between emissions.

## Training contract

Use all 240 original windows from S12 then S13, in each archive by draw 0–23 then binary, phase, saturated, shuffle, noise. No alternate views, labels, acoustic features, cross-condition differences or identification of related rows enter either neural fit. This ordering defines reproducible file traversal only. Old evaluations are development material for this new method. No searching directions on those outcomes. Use frozen WhAM block 10 (H, primary) and pooled codec input (D, comparator), each at the original 100 ms resolution. Every window has 40 vectors. Center each by its temporal mean in float64. Use one model per representation with equal weight per window. No normalization by individual vector length or per-window energy.

For each window, let X and Y be the first and last 39 rows respectively. Pool by stacking. For N = 240 × 39, use

- C = (XᵀX + YᵀY)/(2N)
- L = (XᵀY + YᵀX)/(2N)
- R = C + 0.1 trace(C)/dimension times the identity.

Take the single largest **algebraic** generalized eigenvalue of L v = λ R v. This favors persistence over one step under a regularized variance constraint. Normalize v to unit Euclidean norm, choosing the largest absolute coordinate positive, first on ties. For the adjacency control permute the 40 rows separately per centered training window with NumPy PCG64 seeded by SeedSequence([26122720, 1000, window ordinal starting at zero]). Use the same permutation for both representations. Recompute both matrices after permutation. Call these directions HR and DR. Verify a top gap >1e−10, finite arrays and relative residual norm ≤1e−8, using the sum of norms of the two equation sides as denominator. Otherwise stop as incomplete. No lag, rank, feature, regularizer or layer search. Seal and hash all four directions before generating any evaluation waveform.

## Test on new draws

Repeat the [S12 source, nuisance and view contract](s12-plan.md) with only its PCG64 prefix changed to 26122720. Index 24 is for engineering only. Use 24 new matched draws and nine windows per draw. Enforce the S12 invariants, including energy, latent Fourier magnitude and autocorrelation agreement within 1e−10, input uniqueness, crop registration and deterministic repeatability. Check no shared draw fingerprint, model input or readout waveform with S12 or S13. Use the [W v1.1 clock](clock-v1.1.md) and the original frozen extractor. Save no audio.

Project the centered 40-bin vectors of each new window onto the fixed directions. Include the direct acoustic contrast P from S12, centered identically. All neural scores are computed without P. Seal all tracks, binary proposals and declarations before evaluating alignment to P or replaying truth. No adaptation to individual windows beyond centering. A centered sum of squares ≤1e−12 gives zero correlation, positive bits and no declaration. No reordering of test data or test-time lag correction.

## Decisions

1. **Unlabeled spectral tracking.** Measure signed Pearson correlation r with P for each neural track. No sign estimated from a recording. For a chosen global sign s in {+1, −1}, a draw passes a view if s r ≥.50 and s r − |r of its permuted-training counterpart| ≥.20. Require ≥20/24 in **each** of the eight signal conditions for the **same** s. Report both sign counts. The existential global sign resolves arbitrary loading orientation for evaluation only. Noise results are descriptive. H and D evaluated separately. This gate concerns information about one known acoustic variable, not unit discovery.
2. **Recovery of persistent regimes.** Reuse the [S12 detector and full decision](s12-plan.md#evaluation-and-refusal) on each scalar track. Zero is positive. A call requires normalized fourth moment ≤1.50 and 3–12 internal sign changes. Score binary accuracy under the better polarity, ties positive, and one-to-one transition F1 within one bin. A recovery is a call with accuracy ≥.90 and F1 ≥.80. Each of original, B and earlier crop needs ≥20/24 recoveries, ≥10/12 disjoint consecutive pairs with both recovered and consistent polarity, ≤3/24 phase calls and ≥20/24 joint recoveries with matched phase rejection. Also require ≤3/24 calls each on shuffle and noise. A common direction means its alignment to itself is positive for every pair. The binary hypothesis is imposed. No boundaries or run lengths are supplied to the readout.
3. **Excluding the saturated continuous alternative.** In addition to the regime gate, require ≤3/24 calls on saturated. If P fails this gate, the assay is limited even with direct acoustic access. Passing against this finite set of alternatives would still not prove discrete latent states in general.

Report all arms, including control calls, binary accuracy and F1 even on abstentions. The three questions have separate decisions. A comparator cannot rescue WhAM. Report intersections across all binary views and dispersion of continuous-alternative calls by draw. No bin, alternate view or paired control is an independent replication. No p-values, selection by outcomes or claim of field transfer.

## Budget and stop

One training pass per direction and one set of 216 test inputs plus four engineering inputs. At most one GPU hour for collection, 15 CPU minutes for fitting and scoring and 512 MiB of new derived files. Independently check the eigenproblem, projection, scoring and group decisions. For a broken invariant, invalid test, inconsistent score or budget overrun report incomplete and stop. A failed gate stops that interpretation. No replacements, additional runs or adjustment on these draws. Existing decisions stay fixed. No natural recordings, external test data or access to coordinator-held results.
