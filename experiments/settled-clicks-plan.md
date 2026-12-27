# Does the delayed model need separate labels for the earlier other clicks?

27 December 2026 · @abarsegov with Codex. Exploratory measurement
audit of [@rocketmandrey's #4040](https://github.com/DenisSergeevitch/whales2human/pull/4040)
at 40a2287c0. This follows its [pending-set analysis](join-blind/README.md).
The original gains, 5 exact cross-role timestamp ties and counts are
known. The earlier [delay sweep](https://github.com/abarsegov/whales2human/blob/37a05646d7b43582fb8ef4de50beb3a1baeffc1c/experiments/roster-delay.md)
varied the competitor list. Here it stays fixed.

## Comparison before scoring

B is the set of marks labelled as the wearer. A contains all other
labelled marks, U their pooled union. Given exact U and B, A equals
(U minus B) plus those B marks also in A. On the published clock,
all additional membership information is confined to five ties.
That does not imply that the history features or predictions agree.

Predict that discarding all five A credits while keeping U and B
cannot materially worsen the forecast. Compare the full delayed K+P
model with the same model reconstructing past A as U minus B. Make
the same comparison for K and check the gain of adding P under both
representations. All anchors, P values and 1,308 marked starts in
188,894 entries, including pending competitors, remain fixed. One
second of label delay throughout. No role input at or after the
cutoff. No censoring changes or search over delays.

1. STC-01. Check the pinned S19A/S01 input and panels. Verify the set
   identity, count exact ties, reconstruct all three A-history features
   from strictly visible prefixes, and count affected entries, targets,
   sets and held-out groups. Count every design attainable by retaining
   a subset of the five observed A credits. Make no assumption that the
   five were errors, or that U and B alone identify their locations.
   Validate features with a separate scalar implementation. No fit if
   every design is identical. In that case report the exact invariance
   and stop. Halt on a disagreement with the published all-credit design.
2. STC-02. If distinct, reproduce the full K and K+P log scores to
   1e-7 nats per start and refit on U minus B with identical grouping
   and ridge penalty. Primary loss from subtraction = full K+P mean
   log score minus reconstructed K+P mean. Reject the prediction at
   a loss of at least 0.001 nats/start, a small chosen materiality
   threshold. Also show the sign, equal-group means, score omissions,
   and the largest absolute per-start difference. Check log
   normalizers independently. No significance test.
3. STC-03. Refit K and K+P for every distinct design in the 32
   completions. Cache exact duplicates only. Report the range of
   score differences from subtraction, the range of restart gains,
   and any sign reversal or threshold breach. Check omitted groups
   without refitting, then stop. These are finite sensitivity bounds
   conditional on the five listed positions, not all possible errors.

Inputs and labels are from the same spent Dominica recordings. A
wearer detector plus pooled marks may already contain extensive
information about other whales. Reconstructibility cannot show
that other voices are uninformative, that coincident marks have
two sources or that any animal heard another.
