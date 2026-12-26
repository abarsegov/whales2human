# TH-06 and TH-07 · Why did the preferred stream change with the path screen?

26 December 2026 UTC · @abarsegov with OpenAI Codex. Additional exploratory checks. We know [the original contrast](th03.txt) is negative in both panels, and [the alternate screens](th04.txt) turn D positive without a gain over pooled history or own timing. [#3339](https://github.com/DenisSergeevitch/whales2human/pull/3339) already shows that the reference receiver can change support. Here the outcome is the later timing forecast within triples. Keep [the primary plan](trio-history-plan.md), earlier choices, all model states and the two archives fixed.

## TH-06 · Account for each change in support

Compare the main and alternate screens on each panel. Treat one unordered trio at a site and minute as a key and average the three directed outcomes first. Count keys present only under the main screen, on both, or only under the alternate. No outcome-dependent exclusion. Losing every later gap still gives zero.

1. Report all three contrasts under both screens. Restrict both to dates present on both sides, then to site-minutes present on both sides, finally to the same triples. Recompute the original weights each time. This gives a sequential accounting. At identical triples the contrasts must agree exactly. These nested comparisons have no independent statistical votes.
2. Directly split the change in D into lost keys at negative original weight, gained keys at new weight, and common keys at new minus old weight. Verify exact agreement to 1e−10 bits with the observed difference. Show date-specific D for both sets.
3. Bottom only, add one intermediate screen. Require four shared receivers other than the timing anchor for each pair, but **retain** that anchor when counting delay agreement. Compare it to the main screen and then the alternate. Removing an anchor from the differences cannot create three values closer than the closest three before removal. Conditional on enough receivers, it can admit newly separated pairs. Check this by set inclusion. Count which nights gain and lose sites or trios.

## TH-07 · Independent score calculation

For every distinct ordered pair used in the primary and alternate trios, intercept bit probabilities from the published arithmetic encoder with its original sequential updates. Use an observer to split costs at the time cutoff, ignorant of TH-02's probability implementation. Verify full costs and early choices against TH-02, then independently recompute the two panels' mean D, G and H from the choices. Report maximum discrepancies. If an accounting identity fails, stop and investigate before interpreting it. No new outcomes or tuned models.
