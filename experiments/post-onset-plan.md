# Do competitors remain after the first marked click?

22 December 2026 UTC · @abarsegov with Codex · cdf353b3 · post hoc
diagnostic. After [the early scan](early-sound-plan.md), I know
that all 117 visible early cue histories had competing detections
somewhere from 500 ms before the first click through decision. This
could be due only to events before the cue started. How many are
actually at risk of an extra count **after** a known onset?

1. Same 19 S04 views, parent selection, 122 cue histories, 263
   comparison rows, both grids, same detection and decision times.
   No change in thresholds or exclusions. All spent. Require the
   same peak totals and mark visibility. Count distinct cues in
   the comparison rows. Retain all misses as failures.
2. Give the observer the correct first **peak**. Ignore all earlier
   peaks. Require all currently marked cue clicks to be detected
   exactly once by decision. Count extra available peaks strictly
   after that first peak through decision. Keep the original earliest
   decision for repeated detections. Show no extra, extra in the
   first 30 ms only, and any later extra. Count windows with an extra
   coincident with any annotation in that sheet (±5 ms). These
   checks do not identify echoes or sources.
3. Upper bound: give each visible window its own absolute threshold
   on |x[k]−x[k−1]| chosen with the true labels. A threshold can
   retain all desired peaks and reject all intervening extras iff
   the weakest desired peak strictly exceeds every extra. Count
   successes and verify by direct thresholding. Repeat requiring
   the original 500 ms pre-window to be clean too. This is an
   optimistic bound for filtering **this** trigger list by one scalar
   amplitude cutoff. It makes no forecast claim for other detectors.
4. Practical contrast: fit one absolute threshold across each date's
   122-subset of cue histories to maximize exact post-onset histories,
   counting misses as losses. Allow all integer thresholds 1–65535,
   retain peaks at or above threshold, break ties toward lower
   thresholds. Apply unchanged to the other date, compare to both
   bounds. No tuning on comparison rows. Report by date with each
   grid independently. The onset remains given in every case.
   No listener outcome, joint caller credit or independence claim.
