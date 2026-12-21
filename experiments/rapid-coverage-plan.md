# Can missing whole minutes account for asymmetric rapid timing?

21 December 2026 UTC. Post hoc after d17b5b20. The tags often agreed on
ordinary clicks but had 15 vs 237 cells with rapid windows. #164 found
identical feeding labels. Is the discrepancy confined to holes in the
detection lists? This is a recording audit, with no causal outcome.

- Keep the same S300T timestamps, clock, span cells and directional
  rules. Take b cells with rapid source windows but no forward hit on a.
  In each, count any a detection, any ordinary matched nine-click window
  starting on b in the same cell, and a closer check. Take the first rapid
  window in the cell. Look for matching ordinary windows entirely in
  [start−60, start) and [end, end+60) using b's clock and the same ±5 s
  criterion. For the closer check also require an a detection in the cell.
  If a majority of misses have in-cell shared ordinary windows, missing
  entire minutes cannot explain most misses. Also report how many bracketed
  cases lack an a rapid start within 5.002001 s of ANY b rapid start in that
  cell. Neither check can exclude short recording gaps, tagging artifacts
  or classification differences.
- Independently align S160W all-phase 248a→b rows per #164. Require the
  same 558 comparable rows, 230 positive, no disagreement. This is not an
  independent gold standard. Use 04:33:54 and 06:23:40 UTC per corrected #507.
  For each tag compare each minute's initial depth with the nearest listed
  depth within 1 s. Require at least 30 pairs, median absolute error ≤5 m
  and 90th percentile ≤15 m on both before any cross-table reading. If
  this fails, only report disagreement within S300T. No clock tuning.
- Within #164 positive and negative rows, count each tag's minutes
  containing rapid starts, both, and b-only. Also report for b-only
  positive minutes how often both had a matching ordinary window, and
  how many still have no a rapid start allowing ±5 s on both bin edges.
  Repeat the counts with +2 s added to both origins as boundary stress.
  The difference in rates between positive and negative rows is descriptive.
  Selection, temporal clustering and possible shared processing preclude
  sensitivity claims or binomial intervals. These are tag-minute labels,
  not precisely timed emissions. A window can start within a longer train.
