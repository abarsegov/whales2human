# Can a blind pulse scan supply the early marks used by the timer?

22 December 2026 UTC · @abarsegov with Codex · 3c99dba1.
After the [count comparison](quiet-cue.md), I know that the simple
300 ms timer disagreed with the completed-coda label at 263 of
1,797 early May comparisons. A better count rule assumed perfect
assignment. This check asks how many of those histories have signal
at the right times, and how much other activity a counter would face.

## Data

Keep the 241 S04 cues, complete-call selection and clip/time
conventions of the [#1085 audit](end-availability.md), no listener
start contrast. Require all 19 sample worksheets and their original
mono 60 kHz recordings from Gubnitsky et al. (2025), the same
[manifest](https://github.com/DenisSergeevitch/whales2human/blob/0e306f16ec5c70ca4774ebc88b8cc17bad700367/experiments/may-audio.sha256)
and parent hashes. Record coverage and hashes in a private ledger.
Use the two previously analyzed dates, bind simultaneous sensors and
repeated windows by date. No holdout and no release of audio, pulse
lists or individual estimates.

## Procedure

1. Run [#908's pulse rule](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/score.py)
   on a fixed grid, without supplying marked times. Use 16-bit PCM
   converted to signed 32-bit before differencing. Every 10 ms from
   clip zero, require complete context, the largest absolute first
   difference in ±25 ms within 5 ms of center and its magnitude ≥12
   times the median absolute difference in [−75,−25) ms with floor 1.
   Use earliest maximum. Collapse duplicate hits at the same sample
   to the earliest decision (grid center +25 ms). Verify the scan
   against the pinned function on fixed subsamples. Repeat from
   offset 5 ms. Treat the 25 ms as processing lookahead.
2. Primary unit: one **distinct** complete nonfocal cue at its first
   qualifying pre-third-click quiet pause (301 ms after its first or
   second mark with no new mark through then). Count all visible
   assigned marks with a unique detected peak each within ±5 ms
   already available by decision time. Count those also free of
   other peaks from 500 ms before the first click through decision.
   Require full pre-window and decision coverage. Report any failures
   and fixed ±1 s shifted-window results in the same clips as checks.
   Compare with every mark on all included sheets. Flag a match
   within 5 ms of another annotated mark as ambiguous. One extra
   detection need not be another whale, and an unmarked hit need
   not be a false positive.
3. Additionally reproduce the original 263 May disagreements.
   At each of those times use only earlier or concurrent marks
   and only peaks available by then. Report the same visibility,
   competition and ambiguity counts. Separate 1, 2 and ≥3 marks.
   Count total peaks, coincidence with any annotation, misses and
   edge exclusions. Never optimize alignment. Repeat for both grid
   origins. No claims of source identity, real-time role decoding,
   listener hearing or animal response. This is a necessary input
   check for this scan, not an upper bound for other methods.
