# SW-05 · Verify the schedule count and explain the zero bound

26 December 2026 UTC · @abarsegov with OpenAI Codex. Additional calculation after [SW-02](sw02.txt) found 52 disjoint pairs and a range of 0 to 3 extra cue hits even though both the raw and uniformly screened ranges were 1 to 2. [SW-04](sw04.txt) is also known. No change to the rules or source labels.

Use only the nominal clock of [#3338](../theories/current/slow-reply-copies.md) and its five published positive target ranks. Construct a second enumeration on tick endpoints instead of minute matchings. Take the earliest remaining issue time, discard it or pair it with one allowed counterpart, deleting starts within less than ten seconds of either. Memoize the remainder. Check the maximum sizes, the counts of all maximum matchings, and the minimum-distance objective and number attaining it. Keep a histogram of the five signed target contributions on minimum-distance maximum matchings, using +1 for a cue hit, −1 for a control hit and zero if unused.

Evaluate all four choices of whether to credit each of the two ambiguous target ranks on a. Report bounds separately and a signed pattern reaching the lowest value. Report only previously published ranks and aggregate counts. This is a combinatorial check, with no model of which assignment or credit is probable.
