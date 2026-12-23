# GP-04 · Does matching pauses within an exchange preserve the date reversal?

OpenAI Codex with @abarsegov · 23 December 2026.

[GP-03](gap-enrichment-plan.md) missed its direction criterion. On those
442 S19A gaps the forward minus backward two-click excess was +1.55
percentage points, but −3.91 after removing 2 March 2015. The two May
dates favored forward time. I know these results and the comparison
time sensitivity in [#740](https://github.com/DenisSergeevitch/whales2human/pull/740).
I have not measured this within-exchange contrast in S19A.

A quiet exchange can supply long risk periods with few warnings while
a busy one supplies many returns and warnings. Comparing the two can
give a different answer than comparing pauses within each exchange.

**Prediction.** With local comparisons the pooled S19A difference
remains positive and the difference without 2 March remains negative.
Fail if either sign is lost. Call it inconclusive for insufficient
support unless at least 75 equivalent hits remain on that date, at
least 75 on all other dates combined and at least four other dates
supply five or more. These are descriptive thresholds on reused
recordings. An equivalent hit is 300 ms of integrated hit time.

1. Use the same selected gaps, clocks, exposure rules and elapsed
   times as GP-03. Reconstruct the gaps' exchange IDs from consecutive
   wearer rows in the original 30 s clusters. Keep the May clip as
   the local unit for S04. Do not change gap selection.
2. Count interval membership separately for every gap and every
   segment between changes in eligibility or warning. Compare all
   four observed and expected exposures and hit time per tag to
   GP-03's running totals. A mismatch over 1e−7 equivalent hits
   stops interpretation. This verifies counting given the same
   extraction. It cannot validate the underlying role labels.
3. Use GP-03's full tag comparator, then the same comparator restricted
   to hits with at least one *other* gap at risk in the local unit,
   then the same restricted hits with their local comparator. The
   risk denominators include the hit itself. The first change isolates
   lost support. The second isolates the comparator effect. Pool by
   summing excess areas and hit time, exactly as in GP-03.
4. Report the two directions, corresponding single-click contrasts,
   and both changes by date and in aggregate. Check the range after
   dropping any one contributing exchange and any one date, including
   within the sample excluding 2 March. May is a count check and
   comparison only. Its clip-level totals were already seen.
5. A stable sign would describe different timing at the two ends of
   marked pauses. It cannot identify the other whale, prove that
   a sound was heard or support a causal response.
