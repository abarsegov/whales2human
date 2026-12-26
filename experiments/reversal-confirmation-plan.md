# Can another tag confirm a depth warning that the first tag already gives?

26 December 2026 UTC · RC-01 to RC-04 · @abarsegov with OpenAI Codex

Exploratory audit of @TeaOwl's [#3329](https://github.com/DenisSergeevitch/whales2human/pull/3329) at [2706deaef](https://github.com/TeaOwl/whales2human/commit/2706deaef9508ab55ad3e9edf101b5e482ee3e53). Its [report](../theories/failed/reversal-transfer.md) says that tightening on A picked out 9 reversals in 60 warnings, including 4 in 50 newly raised alarms. That leaves 5 in 10 where B was already at 25%. The potentially better subgroup was noticed after seeing outcomes. No new dates. The result for all warnings and the five ongoing turns at +2 s are known. No choice below may be tuned after inspecting the cases.

## RC-01 · Reconstruct the comparison

Use exactly the [pinned sample](reversal_transfer.py) and data in [the original plan](reversal-transfer-plan.md). Locally check the full hash of the Marques S429C click file and eight S06 pressure files. No raw records published. Require 840, 836 and 865 directed ticks at offsets −2, 0 and +2 seconds, the published nominal history and updated Brier losses to six places, and a direct recount of the nominal 50 and 10. Stop on disagreement. Give support by date at each offset. Dates have equal weight and both directions within a date are pooled. The outcome is travel ≥3 m against the prior trend over the next 30 s.

## RC-02 · Forecast without changing which ticks count

B alone supplies probability 10% or 25%. Leave all forecasts unchanged except when B already gives 25% and A has tightened, then raise to 40%. First show the result before guarding. Primary rule also withholds the increase when B is already moving the other way in the previous five seconds, exactly as in the linked audit. Compare the guarded rule with history and the identical guarded rule using A 120 seconds earlier. Keep all eligible ticks in all denominators. Report Brier gains (positive is better), counts and outcomes for the changed subset, and equal-date gain after each date omission. Cross-check by counting the squared loss saved on changed hits and misses. No effect on the alarm count at 25%.

## RC-03 · Check whether the second tag adds information

If B alone warrants revising 25% upwards, raising any similar set of risks might help. Within each recipient tag and brake status, among B warnings with no ongoing turn, compare the reversal rate when A tightens with the rate when A does not. Weight these differences by the number of changed ticks in the stratum. Report unmatched warnings separately. Also condition on whether B's own click intervals tighten, reconstructed from its last 11 marks. Use the stricter match for the decision. This is a descriptive comparison with overlapping exposures. A does not cause randomized assignments. Do not infer independence of adjacent ticks or whales on one date.

## RC-04 · Challenge timing and support

Repeat RC-02 and the stricter comparison at ±2 s with the originator's reselected samples. Then use only common recipient/tick keys at all three clocks where the current cue agrees across all three, and verify identical history, brake, guard and outcome for them. Hold the nominal history for that common comparison. Report the count of stable successes and failures. No other offsets. Show every single-warning deletion for the nominal guarded gain as a range, keeping the corresponding unmodified B prediction on that tick.

A worthwhile lead requires at least three dates each with a changed tick and a matched comparison, a smaller guarded error than history and stale on average and on every single-date omission, and a positive stricter matched difference. Require the same on the two shifted clocks. For stable keys require three dates represented with a changed tick and positive gain over history. Below support the result is inconclusive even if the mean improves. The exercise cannot establish hearing, timing of arrival or caller identity. Confirmation would need new dates and a rule fixed before they are seen.
