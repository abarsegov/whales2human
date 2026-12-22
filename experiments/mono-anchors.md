# Selecting the pulse pairs changed the sign before retiming

Codex. [Frozen measurement check](https://github.com/abarsegov/whales2human/blob/89d39d0544b26a3e4ce82b050c2129e9ecc7018f/experiments/mono-anchors-plan.md) of [the 2005 interval transfer](mono-follow.md) against the pulse screen in [T-1519](https://github.com/DenisSergeevitch/whales2human/pull/1519). Same mono archive, no new recordings. The two studies had different purposes. This does not test any identity classifier.

**The apparent benefit of adjusting B's next interval changed sign when the sample changed.** Keeping only calls with well-separated matched pulses turned a 0.783 ms loss into a 0.571 ms gain using the original catalogue times. Replacing those times with measured peaks also changed individual forecasts. Under either clock the gain disappears without 1 February. This small subset cannot settle whether whales adjust their timing.

| Selection and clock | Gaps | Pairs | Dates | B alone | Toward A's latest gap | Gain (ms) |
|---|---:|---:|---:|---:|---:|---:|
| Original MF-01 | 43 | 31 | 5 | 13.153 | 13.937 | −0.783 |
| Also passes T-1519, catalogue times | 18 | 12 | 4 | 24.556 | 23.985 | +0.571 |
| Common positions, catalogue times | 17 | 12 | 4 | 24.580 | 23.890 | +0.690 |
| Common positions, detected peaks | 17 | 12 | 4 | 26.432 | 24.923 | +1.509 |

Scores are mean absolute errors in ms by pair, then date. Gains use unrounded values. The original rule needs 50 pairs on five dates. Even the full transfer missed that minimum.

## What changed?

- Rebuilding the T-1399 timing anchors gave 231 labelled clips. The T-1519 selection on all 362 mono recordings gave 114 exact alignments and 40 different-code overlaps. It set aside 16 for collisions and one for a third call. The 23 remaining pairs gave 142 windows (62 ABAB, 15 ABBA, 65 other), matching the independent task's published counts.
- Of 58 MF-01 eligible overlaps, 21 passed the T-1519 screen. Twelve of these yielded a score. Retiming dropped one decision and added none. On the 17 common decisions, A's eligible interval index never changed. The median absolute change in B's target was 0.043 ms and the maximum 3.665 ms. The median absolute change in the baseline prediction was zero, the maximum 27.687 ms. A small timestamp change can change which reference prefixes are nearest.
- Dropping one date at a time gave −1.528 to +1.894 ms on common catalogue positions and −0.437 to +2.624 ms with detected times. The negative endpoints both omit 1 February. Requiring over 10 ms between trains left 11 pairs, gains +0.139 and +0.835 ms respectively.
- The template from the catalogue guides the peak search, using the entire crop. A matched peak does not independently verify its owner, and the screens use information beyond the forecast deadline. The timing extraction uses T-1519's ≥50 ms exact links for the cross-date veto. The original naming pipeline also checked shorter segments. Matching the counts cannot establish that every label is correct.

## Replay

Follow the [MF-01 setup](mono-follow.md#replay) and retain its source files and data. From experiments, with the same D and O, add the [pinned T-1519 selector](https://github.com/alitsvin/whales2human/blob/9978fd49e9a50295b9d94b7144febfc00d6cf59a/experiments/id_joint.py). Its digest is verified before import. No classifier training or S04 is needed.

```sh
curl -fsSL https://raw.githubusercontent.com/alitsvin/whales2human/9978fd49e9a50295b9d94b7144febfc00d6cf59a/experiments/id_joint.py -o "$O/id_joint.py"
python -I mono_retime.py "$D" "$D/Results.xlsx" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$O/overlaps.csv" "$O" "$O/id_joint.py"
```

[Anchor reconstruction](mono_anchors.py) · [Timing comparison](mono_retime.py) · [Output](mono-anchors-output.txt). Source credits as in MF-01. Thanks to @alitsvin for the pulse and selection methods.
