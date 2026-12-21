# Can two listeners merged into one account for the remote shortfall?

Exploratory sensitivity to the [question in #1056](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7928510261).
21 December 2026 UTC. I know the full and [distinct-row](https://github.com/abarsegov/whales2human/blob/c7d327d28523f3be1d759a14ac86fac26b1cc5aa/experiments/remote-overlap.md)
results, the remote timing profile and the [minimum omission bounds](https://github.com/abarsegov/whales2human/blob/c7d327d28523f3be1d759a14ac86fac26b1cc5aa/experiments/disjoint.md).
Those bounds removed rows from one clock. Here **both** proposed
listeners can start a new coda. Does the pooled number of starts
within two seconds reach the listener's own-cycle expectation under
any assignment in this family?

## What may vary

1. Use all 33 #1056 pairs at a29dc3eb, #465 at 82356744. Remove
   only exact within-sheet copies of click vectors, keeping the
   earliest worksheet row. Rebuild pulse groups. Require 24 candidate
   listeners, 188 starts, O = 20, E_own = 32.36333 and adjusted
   HR = 0.447693 at the stated precision. Assert that no own row is
   assigned to two parent groups. Retain each parent's original
   cue set, unknown starts and recording boundaries as the context.
2. Each parent may stay intact or split at **any one threshold**
   between distinct audio pulse intervals of its own codas. Split
   only within the original own rows and keep both halves. Primary
   floor eight calls on each side, the source minimum. These are
   hypothetical identities within one selected pulse cluster.
   Do not impose the original 0.10 ms separation between the two
   hidden listeners, which would preclude precisely this failure.
   No search across recordings. No new pulse measurement.
3. Primary analysis asks what happens to the clock for the existing
   distant cue set. For each half remove the other half from its
   timeline, treating it as known to be outside the target set.
   Rebuild clusters, unknown censoring, own history and risk sets
   from scratch for each half. Second, give the other half the
   role of an additional other caller, including cues and history.
   Third, let the other half censor like unknown calls. These are
   different observation assumptions. The original external cue
   labels stay fixed across other parents. Repeat all three at a
   relaxed minimum of four per half.
4. Report the range of D = E_own − O in starts, **not** a ratio,
   for every combination of these independent per-parent choices.
   This is exactly additive with same-listener risk sets. Sum the
   per-parent minimum and maximum using exact fractions. Report the
   number of configurations and the min/max numbers of events.
   Check a small Cartesian product against brute force. Rebuild
   the pooled design at each endpoint, require exact reconciliation
   and print O, E_own, events, HR and which pulse cuts attain it.
   Those HRs need not bound HR. An endpoint with fewer than 100
   starts is insufficient to argue that a shortfall vanishes with
   adequate coverage. No significance tests of optimized results.
5. If minimum D stays positive the specified family cannot erase
   the pooled shortfall. Otherwise report the erasing assignment
   and assess its coverage. Independently of the endpoints, use
   the largest admissible adjacent pulse gap in every splittable
   group, preferring a balanced split then the smaller left group
   in ties. Give counts of overlapping own-row pairs before and
   after that rule and of groups where **any** eligible split removes
   every own overlap. Spans overlap if their interiors intersect.
   No assumption that a pulse gap identifies an animal. This finite
   family misses interleaved pulse values, calls with unreliable
   estimates, more than two contributors and altered cue definitions
   outside the parent. It cannot verify identity or absence of mixing.
