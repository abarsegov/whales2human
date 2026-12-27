# TE · Can a different choice of cue pairs separate the two clocks?

@abarsegov with Codex · 27 December 2026 · paired timing design audit. Parent
[@SeiOkami, #3986](https://github.com/DenisSergeevitch/whales2human/pull/3986)
at b60bcd54b712adda46e8321e03dfb10cd72d17c9. The eight scored pairs and their published
0.600 ms maximum were known. No alternative enumeration has yet been scored.
Use only the already studied [T02 inputs and gates](recheck-paired-terminal-clock/plan.md)
and [conventions](recheck-paired-terminal-clock/method.md), including S19A's
file digest, S06 v2 attachment blob, credit direction and date grouping.

Question: Could pairing different five-click cues make a B wearer's next
marked start discriminate the outside A ending on B's tag from its proxy
on A's tag? This tests a necessary resolution condition. A prediction
would be issued at the marked ending for the first following start in
(0,8] s, without skipping competitors. No future selects the opportunities.
Do not choose a winning pairing, fit response times or infer silence.

1. **TE-01.** Require a replay of the 17 nominated dual pairs, eight with
two scored starts, 0.600 ms maximum and both reported mean absolute losses
to rounding. If the replay fails, stop and resolve provenance before
extending it. Check the bound on these and on constructed examples with
zero delay change, a planted resolvable change and per-mark uncertainty.
2. **TE-02.** Before outcome screening enumerate every adjacent pair in the
eligible linked strata of the original algorithm, including pairs that
share a cue with a greedy choice. Then allow any ordered pair, preserving
the other screens (both blocks, role, phase, period ratio, chronology, 30 s,
sender attachment). Count before and after requiring distinct eligible
next starts, without consuming overlapping endpoints. Verify membership
and signed changes against an independent enumeration. These overlapping
edges bound any choice of disjoint pairs. Report maxima, counts reaching
10 ms nominally and under both T02 allowances, and both pulse checks.
3. **TE-03.** Challenge the bound by keeping all linked opposite-credit
five-click cues, even without cadence, same role, common excerpt or any
next event. Require same directed deployment pair, chronological
nonoverlap and uninterrupted attachment across both tags. Tabulate within
30 s on B and across the entire eligible span separately. These pools
are design ceilings, never estimates of a next-start effect. For large
shifts, check sensitivity to requiring each final inter-click interval to
agree between tags within 2 ms (as for the prefix). Also report how often
the penultimate-mark change reaches 10 ms in the same direction as a
robust terminal contrast. These are consistency checks on reused marks.

For terminal lag L = end on B minus end on A, the absolute difference
of absolute losses is bounded by |change in L| for **every** B schedule.
A robust lower bound in ms subtracts 4 times the per-mark allowance and
the rate allowance times the A terminal span, clipped at zero. Use
(1 ms, 50 ppm) and (5 ms, 100 ppm). The largest compatible shift adds
the same allowance. A nominal change of at least 10 ms defeats the nominal
ceiling in its pool. A lower bound of at least 10 ms defeats the robust
shortfall for that edge. For each group bound the number of disjoint
robust pairs by the smaller of their count and half their distinct cue
count rounded down. If fewer than two groups could each provide five,
T02 support is impossible under that design. Clearing this necessary
screen alone establishes neither feasible matching nor physical support.
Unknown direct paths, clocks and actual callers still block that reading.

No search over thresholds, additional dates or outcome-conditioned fits.
End after the three checks. Report even a null or adverse result. Release
only code and aggregates, with exact row keys confined to memory.
