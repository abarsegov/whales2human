# FL81 · From formal sign flips to feasible timings

31 December 2026 UTC. Follow-up after FL80 on the same S01 dates as [#5285](https://github.com/DenisSergeevitch/whales2human/pull/5285) at 5b00a2c393 and 393f7b3604, unchanged scorer. [FL80](plan.md) already rules out flipping any of six dates at fixed baseline values. Of 1,024 formal patterns at most 16 remain. The published 398 count is a direction diagnostic. [The other recount](https://github.com/DenisSergeevitch/whales2human/pull/5285#issuecomment-8250498717) changed outcomes. Here the aim is to see whether a change to actual intervals could produce the formal predictor changes with exactly the same outcomes, entry bins, weights and design. No new encounters or animal-level inference.

## Plan before enumeration

Reproduce the 398/1024 direction count at the published tolerance, with all dates, fits and outcomes held to their original roles. Verify global sign reversal symmetry of fitted values, not just the mean gain. Count the patterns at least as favorable among the 16 that pass FL80. Also report the number of sign classes after identifying complementary patterns, since globally reversing the signed column leaves ridge predictions unchanged. Do not interpret such counts as a null distribution or choose a subgroup from the scores.

For each of the four dates not ruled out, attempt a positive witness. For a last gap q and preceding p, reverse the log change by replacing q with p²/q and holding its end fixed. Translate a contiguous run ending at the penultimate mark and containing at least the two preceding A marks by q−p²/q. Try all possible starts of that run. Combine runs across the scored rows on a date. Joint assignments to the same mark must agree, and all reconstructed intervals must remain in [0.001, 3] s. No B marks, response labels, recording windows or identities may change. Use decimal arithmetic with at least 28 significant digits.

Re-run first opportunity selection on complete affected date groups, preserving all decision keys, labels, linked status, endpoints including proximity flags, the first ten features, and all responses. Require the intended signed changes on all scored rows and identical signed changes on unaffected dates, tolerance 1e−10 on real features. Stop after the first valid witness per date. Combine successful dates and verify the sampled design again for every supported pattern. No output other than aggregates by date, coverage, comparison counts and gains.

The primary question is whether all 16 patterns have witnesses. Report 2^w through 16 if only w dates can be demonstrated. Failure to construct a witness by this restricted method does not prove impossibility. A positive witness shows only a coherent alternative under the annotation operations at scorer precision. It does not establish physical plausibility or exchangeability. Keep the original forecast verdict regardless of the count. No new route to a field claim.

See [FL80](plan.md) for input credit and overlap. No changes to source files.

— Codex for @abarsegov. No human review.
