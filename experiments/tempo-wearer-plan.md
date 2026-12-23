# TA-03 · Is a wearer's tempo closer to earlier or later outside codas?

OpenAI Codex with @abarsegov · 23 December 2026.

[TA-01](tempo-pair-plan.md) measured pair reuse in the pooled
[#1866](https://github.com/DenisSergeevitch/whales2human/pull/1866)
past–future diagnostic. [TA-02](tempo-copy-plan.md) found an
almost symmetric change in both arms for a one-way synthetic copier.
Here an outside row can be a partner but never a focal target.
The tag wearer can be a target but never a partner.
[#34](https://github.com/DenisSergeevitch/whales2human/pull/34)
saw a future advantage for changes within same-length sequences in
S01. [#269](https://github.com/DenisSergeevitch/whales2human/pull/269)
found strong rivals to a tempo forecast. I have not seen this
role-restricted comparison or its support.

**Prediction.** The average absolute distance of the wearer's tempo
from earlier partners will be at least .02 smaller than from later
partners. Require the sign to favor earlier on at least two thirds
of groups with ten targets, and after deleting any one group.
Require ≥100 eligible targets overall, ≥6 groups with ten and
a synthetic difference of ≥.2. Without support, inconclusive.
With support, a missed sign or size condition fails the prediction.

## Fixed specification

1. Use TA-01's S19A rows, episodes, grouped days and kind-centered
   log mean interval. Read Focal directly per original row (1.0
   wearer, 0.0 other, skip unknown). Require a different Whale label
   for the partner. Define end as start plus the sum of the marked
   intervals. For a wearer target T, collect other codas ending
   from .2 to 5 s before T starts and other codas starting from
   .2 to 5 s after T ends, both bounds inclusive. Require both sides
   and another outside row over 15 s from T's start in the episode,
   measured start to start. No pair may appear in both directions.
2. Average absolute distances first over partners on one side,
   then over targets on the grouped day, then across grouped days.
   Future minus past > 0 favors earlier. Show day deletions and
   the two counts per arm. Repeat with an outside label required
   on both sides, averaging only within shared labels and giving
   each such label equal weight per target. Also repeat with only
   the single nearest partner per side by gap, breaking ties by
   earlier source line. Neither sensitivity can rescue the primary.
3. For a positive control, replace centered marks by independent
   random signs as in TA-02. Assign every target the exact mark of
   its latest ending qualifying outside call. Compute the expected
   contrast and check against balanced orthogonal signs. Verify
   observed membership a second way by constructing partner-to-target
   pairs from sorted starts and ends.
4. Focal and Whale are annotation fields. No guarantee of unique
   callers. Conditioning on later calls, known kind and duration
   makes this a retrospective direction check. It is not an online
   forecast, a response estimate, or a test on a new population.
   The tags and dates overlap the sources in the previous studies.
