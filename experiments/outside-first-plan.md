# WY-04 | Which role starts 5R1 first during a deep dive?

23 December 2026 · OpenAI Codex with @abarsegov. [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947) reported 11 tag dives with both roles using 5R1 in the first five minutes. [WY-01 to WY-03](outside-descent.md) recovered that count after separating blank labels. A co-occurrence cannot by itself establish that the wearer could have followed an outside example. This is a separate time-order question on reused tags.

**Opportunity.** Use WY-03's revised roster, explicit roles, original depth >10 m run reaching >300 m and the same 300 s half-open start window as the author. Preserve time order within tags. Check totals 146 dives, 24 with own 5R1, 18 with outside 5R1, 11 with both. Assign each window with both marks to one of five cases based on the first 5R1 starts per role:

1. Outside call completed strictly before first wearer call.
2. Wearer call completed strictly before first outside call.
3. Tied or overlapping calls, including exact endpoint contact.
4. Timing unavailable (other than five clicks and four positive gaps agreeing with duration within 2 ms).
5. Ambiguous because either role has a tied first timestamp.

Take the later of start plus duration and start plus four gaps as completion. Report separately whether a completed example led by ≤5 s, by >5 to 30 s, or by >30 s in either order. Give all tag and date counts. Give priority to a tied first timestamp within a role, then missing timing, then the observed order. A new outside example needs to precede an own start. If less than half of the 11 could be outside-first within 30 seconds even granting unknown cases, a frequent prompt of this kind fails the time-order requirement on this roster. Relative to the 24 own dives, even 11 is below half before scoring order. Missing earlier calls or an onset cue cannot be excluded. Do not treat a listed mark as the whale's first actual signal.

**Challenges.** Check already-listed same-type calls in the 300 s before the dive, incomplete on-animal windows, overlap between dive windows and how many dates include multiple tags. For a stricter subset keep a complete on-animal prior and following 300 s, no prior 5R1 in either role, and no shared five-minute window with another qualifying deep run on that tag. As a separate sensitivity remove **only** wearer calls with competing wearer credits by the revised score.py same-day rule (same click count, maximum first 12 gap discrepancy <3 ms, modal offset cluster with ≥3 links within 3 s), with 102 disputed rows expected. Recompute firsts. Check agreement with an independent chronological scan. No dropping whole cases solely because their first call disagrees. No p-values, unobserved-silence claims or causal effect estimates. Count an outside-first majority only as a reason to try a matched predictive comparison, never as a response by itself.
