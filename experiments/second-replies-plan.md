# Did another recorder mark a return in an empty #1050 window?

21 December 2026 UTC · exploratory extension of the #1050 coverage
audit. All 186 decisions and their outcomes are known, including
69 without a subsequent start inside 3 s in the same S01 recording
label (REC). The previous audit concerned four observed replies.
Here the question is coverage after each triggering call. Keep the
clock, selection and 300 ms guard unchanged. Do not assign absent
roles or use new marks to rescore anything.

1. Rebuild the 186 decisions from #1050 at e19543e5. Reproduce the
   first later mark in the same REC through A5+3 s without the
   original outcome function. Across all labels for that deployment
   find the first subsequent start in S01 and S19A, separately.
   Keep the exact S01 A5, even if an export lacks A. Identify the
   number of the 69 with an observed start in the wider lookup
   on the same recorder, distinguishing leads below 300 ms. Check
   for altered first times on the other 117. No role translation.
2. Independently seek a second receiver for each A. Use S01.
   Require a unique reciprocal first-five match on the same day
   (four gaps within 2 ms), at least five other reciprocal matches
   in a unique modal second of onset difference, and agreement to
   10 ms on every A prefix click with the median offset of at
   least five other modal matches within ±120 s. If multiple tags
   qualify, keep each view separately and count each A only once.
   A's fifth click on the other tag sets that view's origin.
   Report its next same-REC mark and any-REC mark within 3 s.
   Show 5 ms sensitivity including clock construction. For the
   unmarked subset show each supported locator.
3. Of the 117 with a primary next mark, count whether the next
   starts at the alternate receiver agree on click count and all
   gaps within the corresponding tolerance, with next latency
   differing by ≤20 ms. Require ≥3 clicks to call a timing match.
   A different sequence can mean a missed call on either tag,
   a different receiver, a different ordering or a bad match.
   Report views that disagree or have no following mark. Give
   separate totals also for the original 52 B/C outcomes.
4. A previously unmarked window supplies credible additional timing
   evidence here only with a same-tag wider start from .300 to 3 s
   in both exports within 2 ms of one another or a corresponding
   same-REC start on a strict second receiver away from both
   boundaries by ≥20 ms. Check 10 ms clock agreement against a
   ±10 ms sensitivity to the relative origin. Report ambiguous
   cases. Even a new start cannot identify a missing continuation,
   transfer labels or prove listening. No change to #91 or #1050.
