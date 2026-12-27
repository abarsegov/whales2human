# BCT · Does the side gain survive fixed totals per tag?

@abarsegov with Codex · 27 December 2026 · exploratory audit of
[@valeriyischenko's #4018](https://github.com/DenisSergeevitch/whales2human/pull/4018)
at 18fa154347fd12e19726c0a8380a22443debff58. The published side scores and training
sensitivity were known. Our earlier [absolute forecast check](https://github.com/abarsegov/whales2human/blob/486bac0d5/experiments/absolute-buzz.md)
considered the number of starts in one minute. Here we condition on
the total number of times a particular tag labels the single start
over many minutes. The conditional scores have not been computed.

Keep the three fits, timing, held pairs, labels and repair branches
in the [training replay](buzz-side/training.md). H uses own history,
C adds shared context, F adds the partner's unexpected latest mark.
Five minutes are available, one minute is hidden, the next is the
target. Evaluate the side given a new buzz on exactly one tag.
Keep coupled directions, both tags, overnight views and all labels
together. Reuse the same four 2019 pairs and no other observations.

1. **BCT-01.** Require pinned training and test inputs, 729 training
   windows, first 132 exclusions, 1,121 repaired test windows and 556
   singles. Reproduce #4018's original, repaired and affected-dives-out
   primary H−F and C−F summaries to six places and the early-omission
   checks. Use the published loader, repair and model fits.
2. **BCT-02.** On repaired singles, condition on the number K of left
   labels within each paired deployment. Under the product of each
   model's side probabilities, log loss splits exactly into the loss
   on K and the loss on the particular arrangement given K. Evaluate
   the latter by normalizing exp(sum of selected side logits) over
   subsets of size K. Check by an independent Poisson-binomial recursion,
   enumeration on small examples, label reversal and constant logit
   offsets. Require agreement within 1e−8 nats on cell totals. Show
   the decomposition for each of H, C and F per pair, mean gains and
   signs after each held-pair omission.
3. **BCT-03.** Challenge the conditional gain with totals fixed in
   (a) each pair and UTC clock hour of the left tag's target start,
   (b) each pair and ordered pair of latest history buzz flags, and
   (c) their intersection. Include singletons and all-one-side cells
   at zero conditional loss, report informative counts, keep the
   denominator unchanged. Verify that fixing the flag pattern cancels
   the direct flag term, leaving the fitted expectation component of
   the side adjustment. These are separate estimands, not a search
   over partitions.
4. **BCT-04.** For the primary per-pair totals only, rerun the full,
   early 132 out and whole 199 out fits for all three label versions.
   For repaired cases include all 156 later contiguous 132-window
   removals as in #4018, verifying their original two-win pattern and
   the 245 reversal. Show ranges and counts, never pick a deletion.
   These overlapping fits are dependent sensitivity checks.

Divide every loss by the number of singles in its pair then average
pairs equally. Positive H−F or C−F favors F. For comparison retain
the original necessary size and breadth screens of at least .002 nats
per single against both H and C, and at least three C wins. Apply these
as descriptive hurdles to the conditional loss. Distinguish the primary
result from stability over removals. No other #1286 gates are claimed.

This is a retrospective decomposition. K is never used to train or
issue the forecast. Overlapping windows are dependent. The product
is a scoring convention, not a confidence model. An own-flag adjustment
can give identical side odds and no result identifies a listener,
hearing, communication or a causal path. Stop after the four audits.
Share only code and aggregates. Retain inconclusive or negative results.
