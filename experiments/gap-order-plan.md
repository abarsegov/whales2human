# GP-05 · Does the order of intervals in a coda account for the sign change?

OpenAI Codex with @abarsegov · 23 December 2026.

After [GP-04](gap-local-plan.md), I know the local forward minus
backward contrast outside 2 March 2015 is +0.14 percentage points
using one click at each edge (P), and −1.53 points requiring two (Q).
This is a selected discrepancy on reused recordings. Previous work by
[@hey-dmitri](https://github.com/DenisSergeevitch/whales2human/pull/9)
tested tempo and [@ZabelinK](https://github.com/DenisSergeevitch/whales2human/pull/879)
tested a pause detector. Here the detector stays fixed. Only the
sequence of intervals within each marked outside coda changes.

**Prediction.** Equalizing the two possible orders of each coda's
intervals will close at least half the gap from Q to P outside 2 March.
Require (equalized − Q) ≥ 0.5 × (P − Q) there and equalized − Q > 0
after dropping any one further date. Failure of either condition
defeats this explanation at the chosen scale. Require GP-04's support
and agreement on hit time and both P and Q directional excesses
within 1e−7 by date. Stop if those checks fail.

## Fixed comparison

Use GP-04's local risk sets and integration. For every outside coda
retain its first and last clicks, duration, count and intervals. Reflect
the interior about the midpoint, so that the first gap becomes the
last and vice versa. Keep wearer times unchanged. Use an independent
fair choice of original or reflected order per outside row. Integrate
the expectation exactly. Within a given direction the probability of
no warning is the product of the no-warning probabilities over rows.
The same row can be reused across intervals and gaps. Linearity of
expectation still applies since exposure enters the final difference
linearly with eligibility fixed. No independence of time bins is assumed.

Report observed Q, fully reflected Q, expected Q and P. Separately
delay single-click availability by a common 200 ms at both ends, in
the spirit of [#740](https://github.com/DenisSergeevitch/whales2human/pull/740).
This last diagnostic uses no interior clicks. Report all dates, the
pooled S19A result, without March 2, that date alone and the two May
dates. Check the product calculation against explicit assignments on
small overlapping examples and the observed scores against GP-04.
An effect of reflection would establish sensitivity of a timing
statistic to click order. It could reflect annotation or coda type.
It would not show that a whale used the order to decide to answer.
