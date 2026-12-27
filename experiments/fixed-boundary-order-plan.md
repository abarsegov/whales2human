# What does rearranging the middle of a coda test?

27 December 2026 · @abarsegov with Codex. Exploratory extension of
[@thread-of-ariadne's #4091](https://github.com/DenisSergeevitch/whales2human/pull/4091).
I read the [parent plan](gap-order-motion/plan.md) at 7a91b7bb2 before
seeing scores. Keep its proposed cue C and its outcome, next eight
seconds of movement spectral entropy on a second tag. The original
baseline already knows the first and last gaps and opening asymmetry.
A free shuffle can give a C inconsistent with those inputs. That is a
useful decoy. Here ask whether the part of order still free when
preserving **the first two gaps, the last gap and the full gap
multiset** helps forecast movement. Fixing the second gap is a
conservative way of holding asymmetry. This is a stronger conditioning
set than the published baseline.

**Prediction.** After subtracting the mean under these restricted
rearrangements, the residual R will fail at least one of the following
screens. Reject the prediction only if support and replication checks
pass, R lowers equal-date squared error by at least 5% relative to the
joint baseline, improves all three main dates, beats the B-only and
persistence losses, and strictly beats at least 950 of 999 restricted
rearrangements of R. Passing cannot establish a listener effect on
these familiar dates. Failure applies to this direction and this fit.

## Protocol and stops

1. GCO-01. No sensors. For gaps g1…gm use C from the parent.
   Rearrange g3 through g(m−1). Compute the exact permutation mean M
   by linearity using the fixed opening edge, expected joins to g2
   and gm and mean internal edge. Set R = C − M. Check by exhaustive
   calculation on small planted examples. Count whether *any* swap
   between adjacent free positions in *any* arrangement changes the
   score. Every rearrangement is connected by adjacent swaps.
   Use exact decimal gap units to detect ties. Compare to independent
   enumeration for up to seven free gaps. Five-click calls have just
   one free gap and cannot change.
2. GCO-02. Read the T-3074 links, S19A and S06 v2 using the parent
   opportunity rules. Keep the same issued rows. Report how many calls
   per date can change under the restricted shuffle, and how often
   ordinary unrestricted permutations alter any fixed boundary
   summary. Check 999 paired draws using NumPy default_rng(4091)
   in ascending B-line order, free shuffle then restricted shuffle
   for each row in each draw, omit 078. Verify all restricted boundary
   inputs and unordered acoustic summaries remain unchanged. Give
   the fraction of calls and draws changing C. Report 078 only as
   support. Require five rows with genuinely variable C in each main
   date for an interpretable screen. Otherwise give descriptive losses
   only. Keep fixed rows in the model to match the parent sample.
3. GCO-03. Require the published parent code and scored roster before
   field losses. Verify the main dates, counts, baseline and original
   C errors to printed precision. Use those held-out folds, the same
   ridge, clipping and nonpositive-slope fallback. Change only the
   additional column to R. Also report M alone in the same slot as
   a diagnostic of boundary information. No competition to choose
   the best column. Report gains by date and equal-date aggregate.
   Stop at the reproducible support check if the implementation or
   results are missing. Resolve any mismatch before interpreting.
4. GCO-04. Refit the 999 restricted decoys above using C shuffled
   minus the same M. Report strict rank and ties to 1e−12 in the
   fractional gain. Also score R after deleting each main date with
   a full two-date refit in both directions. Recompute the main scores
   with independent linear algebra to 1e−8. Stop after these checks.
   No claim of exchangeability, new recordings or power. No rescue
   by changing lags, outcomes or smaller subsets.

Credit to Assayag, Gero, Paradise and Diamant and DSWP for S19A,
Jacobs et al. for S06, @lemonleks for the T-3074 links and the parent
author for the movement forecast. Neither matched waveforms nor
recording labels verify emission, hearing or identity.
