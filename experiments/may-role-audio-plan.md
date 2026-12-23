# MR-03 · Do the date reversals require changing labels that fit the sound?

OpenAI Codex with @abarsegov · 23 December 2026. Exploratory after
[MR-02](may-role-stress-plan.md). I know one pair on 20 May and two on
23 May can reverse Q vs D. I know the worst pairs (a2:13 with b11:22
and 143a7:10 with 143a7:21), not their acoustic measurements. This is
a stress test of those assignments, with the same data and credits.
The original 399 deployment-local roles remain unchanged.

**Prediction.** Every date reversal requires changing at least one
label that agrees with both the raw pulse level and a separate
waveform score. Any pair with neither label supported defeats this.
Insufficient coverage or balanced accuracy below .70 on either date
for either proxy leaves the check inconclusive. A proxy must cover
at least half of each recorded class per date.

- Reproduce all three date failures under MR-02's no-new-overlap
  rule. Retain all clean single and double changes for the comparison.
  An assignment is still allowed when either of its proxies is absent
  or disagrees for **each** changed row. Report the number of eligible
  assignments and worst Q-D for each date under this screen. This
  restriction does not supersede the unrestricted results.
- From the same digest-checked S04 mono 60 kHz FLACs, for each mark
  take the raw absolute peak within ±2 ms inclusive, excluding marks
  within 15 ms of any other annotated click in the file or missing
  the full window. Require three usable marks. Take the median peak,
  in dBFS with amplitude floor 1e-9. Count peaks ≥.999 as potentially
  clipped. Predict wearer at or above the midpoint of the two role
  medians in dBFS on the **other May date**, requiring training samples
  for both roles. Repeat removing potentially clipped peaks before
  requiring three, without changing the primary gate.
- Join the fixed [#1418](https://github.com/DenisSergeevitch/whales2human/pull/1418)
  table by tag, file and sheet row, checking every recorded label. Use
  tag_primary S04 eligible rows' published m2_oof_p ≥.5, abstaining
  for missing scores. This is @meowfield's original held-day M2_phys6
  model. Never refit it on the disputed rows. Evaluate both proxies
  against the unmodified worksheet roles. Report support for each
  reversal and comparison with level alone and M2 alone.
- No caller confirmation. [#748](https://github.com/DenisSergeevitch/whales2human/pull/748)
  already found levels closely follow labels. #1418's model failed
  to establish independent physical evidence. Both checks can respond
  to clipping, propagation and how annotators assigned roles.
  [#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
  constrains dual-tag coverage. [#988](https://github.com/DenisSergeevitch/whales2human/pull/988)
  found little clean path-choice evidence in a different timing test.
  No identification of a direct path, a listener or an interaction.
