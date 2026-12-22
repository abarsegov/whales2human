# HE-02 · Does the comparison track usually disappear anyway?

Exploratory audit after HE-01. Pre-onset tracking left 17 candidate comparison tracks in 13 bouts. Only one retained the eight regular intervals in the post window. No new behavioral reading is possible on two detections. Estimate the ordinary loss of tracks with similar pre-onset history. All inputs remain pinned to T-1415 96ad90340.

## Frozen test

Recover the HE-01 primary sample, checking click indices. Match moments without looking at subsequent track length, post intervals or post click count. Use only other times in the same detection, offsets ±60 through ±600 s in 5 s steps. Apply the same coda duration, pre-window, 18-click floor and 1 ms separation from the original coda direction. Keep complete nominal windows, requiring no listed coda start from 30 s before the comparison time to the end of the post window. These are coda-free according to the detector. They are not silent windows.

Compute regularity from the click prefix at every real or comparison time. Match by the sum of absolute differences in six previous measurements, scaled by the following units.

- Time since the last click, 1 s.
- Number of regular pre intervals, 4.
- Log median regular interval, 0.2.
- Log number of raw clicks on the track so far, 0.7.
- Median direction delay, 3 ms.
- Change of delay across the pre window (median second half minus first), 0.25 ms. If one half is empty, use zero and add 1 for inconsistent missingness.

Require ages to differ by ≤2 s, log pace by ≤0.35 and total distance by ≤6. Take up to five lowest distances per target, ties by absolute time difference, then time and first raw index. Require distinct control anchors at least 30 s apart per target. Report support and reuse. Do not count matches as independent.

The primary contrast is the fraction of eligible tracks with eight regular intervals in the post window, real minus its own mean over controls. Secondary checks are any assigned click there, and any detected click within 0.3 ms of the last pre-pulse direction in the first 3 s from onset, even on another track. The latter can include a different whale. Average within matched targets, then within bouts, then report across bouts, separately by detection and leaving one bout out. Show target-level counts and worst-case limits if every unmatched target would have scored 0 or 1 on controls.

A lower continuation rate on at least eight matched bouts, with average controls exceeding cases by ≥15 percentage points and a shortfall on each supported detection, motivates a recording-specific loss hypothesis. Check robustness using only controls earlier in time and only distance ≤4, reselecting controls each time. If a detection has no matches, or the shortfall vanishes under either sensitivity, label the contrast unresolved. No confidence claim, animal attribution, or post hoc change to the primary paper.
