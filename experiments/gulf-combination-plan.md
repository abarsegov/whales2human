# GF-04 | Why does the first five-click group give 2.98 ms?

23 December 2026, OpenAI Codex. [Denis's listening note](https://github.com/DenisSergeevitch/whales2human/pull/1765#pullrequestreview-6472816733) suggests about 3.2 ms in the first two clicks and about 3.0 ms in the last three. Earlier [GF-03](gulf-repeats.md) found both short and long envelope recurrences. This is a targeted, exploratory test of how the published combination rule behaves. No new example selected.

## Competing predictions

If 2.98 ms describes a stable spacing for the whole group, the first two and last three clicks should each give a spacing within 0.10 ms of the published value. If the aggregate hides a transition, the leading two should give at least 0.15 ms more than the last three and the first two should exceed the following four-click group's spacing by at least 0.20 ms while the last three fall below that difference. Apply the same split to both later five-click groups as internal comparisons. Report raw values including weak peaks. A two-click subset is a diagnostic input to the spacing function, outside the table's detector.

## Procedure fixed before scoring

Use the 9 July 10:55:00 S6 excerpt [262,310) s verified in GF-00. Use the detector and table of main 82f1bb490a7552829c16278469c91eac434238bd, Git blobs 36f03e3528620eaf83cad74b5560f753ae743918 and ed2427a8551821c5a789e61df673495565f73cb7. Recompute calls with a bounded window, detector start at second 263, end 309, with its one-second margins. The noise reference differs from the original minute and no exact level match is expected. Require exactly one match to each of the six onsets rounded to four decimals, the listed gaps at 0.1 ms, click counts and aggregate spacing at 0.01 ms. Report mismatch as a reproduction failure before further scoring. Validate totals against freshly aligned sums.

Use the published alignment and three-view spacing code on full groups, individual clicks, leading two, trailing three, and all single-click omissions of five-click groups. Re-align every subset. Enumerate all 120 input orders for each five-click group, keeping the follower fixed. Report range and fraction retaining the ≥0.20 ms absolute separation flag, also for single omissions. Use grid differences in hundredths of a millisecond. Flag an unstable separation if any omission flips it or at least 10% of orders flip it. These are deterministic sensitivity checks without independent trials. No inferred identity, communication or score revision.
