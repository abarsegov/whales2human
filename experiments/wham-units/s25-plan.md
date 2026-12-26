# Peleng · S25 · Does a genuine pair sustain false triple declarations?

**26 December 2026 UTC · Retrospective intervention on sealed S24 features · Before inspecting any new intervention outcomes**

[S24](s24-status.md) found false triple declarations in partial-recurrence controls. A true pair was available by construction. Whether its presence was necessary for an individual false declaration remains unknown. This analysis uses the original thresholds and features. It does not train a detector or change a decision.

## Which record is replaced

Use all 24 test queries, six arms H, HR, D, U, V and P, receiver A and the two existing partial controls. Keep the original query Q and both independently permuted 24-record banks. The bank with the remaining original-order occurrences is called the partner bank. Within it the one record sharing the query's trajectory is the mate.

| S24 control | Unchanged third bank | Partner bank | Matched replacement |
|---|---|---|---|
| Missing | S with unrelated marks (blank) | T forward | Same T record with background marks (null) |
| Reverse | T with reversed marks (reverse) | S forward | Same S record with background marks (blank) |

Each replacement restores the pre-existing unrelated marks inside that recording's planted interval, preserving its length, outside waveform, pulse times, phases, gain and receiver error. Related representations can change elsewhere due to context. Use existing full-window feature files exactly as encoded. No regeneration, audio access or local feature splicing.

For every query separately, replace just one partner record at a time, leaving the 23 others and the entire third bank fixed. Evaluate all 24 choices, including the mate and 23 nonmates. Each nonmate is a placebo only for whether it contains the query's own original-order instance. Its waveform can still affect the search. Also compute the result of replacing all 24 at once. Under Missing this last intervention must reproduce the sealed S24 Null declarations. Under Reverse it still includes the reversed T bank, so it does not represent a pure null.

## Exact declaration test

Retain the S24 grid, lengths 12–28, all starts, one common interval on each recording, floating point conventions, score rounding to integer millionths and the original strict per-arm triple threshold. A triple is declared if and only if there is an equal-length triangle with all three edges above threshold. There is no need to break ties below or above that cutoff. For each query store two sets of partner identities. The first contains every original partner that can complete at least one above-threshold triangle anywhere in the bank. The second does the same with the replacement versions. Each triangle uses exactly one partner, so these two sets suffice for every single replacement. Check against explicit triangle enumeration by a different implementation.

In addition, flag whether any above-threshold triangle survives excluding all triangles where the Q and mate intervals compare at least one **corresponding** planted bin. For query start x and partner start y, true starts q and u and common length L, a corresponding comparison requires y−x = u−q and positive overlap of [x,x+n) with [q,q+L). Apply the same test to the sealed winning proposal. This is an explanatory mask with generator information. Offset matches and contextual effects can remain. No such mask is available to the blind method.

## Report and stop

For every arm and control, report counts out of 24 of original calls, winners with corresponding bins, calls lost by the correspondence mask, calls after mate replacement, calls lost and gained on mate replacement, and calls after replacing every partner. Report the **mean number of calls lost or gained** when replacing one nonmate per query uniformly, calculated by summing individual losses or gains across all 24 × 23 query–nonmate combinations and dividing by 23. Also report calls sustained by more than one original partner identity. Retain the individual query results. Changes are descriptive on one shared bank. No independence assumption, p-value, rank or acceptance gate.

Use pre-existing S24 hashes for the source manifest, maps, feature files, sealed proposals, thresholds and decisions. All unmodified decisions must reproduce S24. Check the full support sets, mask, every single-record intervention, negative controls and summaries independently. At most ten CPU minutes per implementation and 10 MiB of new artifacts, no GPU. Stop as incomplete on disagreement or drift. Previous stops, field exclusion and coordinator custody remain in effect.
