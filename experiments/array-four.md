# An apparent gap in one track can contain a pulse on the other receivers

22 December 2026 · @abarsegov with OpenAI Codex · [Jacobs et al., S06 v2](https://doi.org/10.17632/msvscjgtfp.2), 13 April 2018 · [#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218), [#750](https://github.com/DenisSergeevitch/whales2human/pull/750) and [#832](https://github.com/DenisSergeevitch/whales2human/pull/832).

**In 33 of 218 histories with an overdue mark, a pulse matched the earlier path on both 4→5 and 4→3 near the expected beat. One did so in an equally wide earlier window.** Thirteen expected arrivals also matched channel 1. These marks were missing from the original assigned path for several different reasons. It is risky to label a gap in that path as a behavioral pause.

## Two questions, frozen separately

1. [273dc727](array-four-plan.md). Revisit the [failed forecast's 218 decisions](array-beat.md). Each has five regular intervals with median P and no next assigned mark through 1.6P. Predict delays to 5 and, when available, 1 from the last B mark. Run the same strong peak detector with **4 as reference**, giving it no waveform from 3. Compare 0.8–1.2P and 0.3–0.7P after the anchor on 4. A lower threshold on 3 had already [failed a recovery check](array-weak.md).
2. [7a361c45](array-cross-plan.md). After seeing those counts, ask whether another path might give the same 4→5 delay. Return to channel 3 for verification. Search over the full ±62 ms for each fixed peak's strongest absolute correlation. Require |correlation| ≥.70 and delay within 0.6 ms of the prediction. Independently check the original strong peak list within 1 ms of the predicted time on 3.

Both stages use the same 14 minutes and preselected histories. Timing is on a 48 kHz grid. The original detector estimates background and filters offline. These are checks of measurement and classification, not additional forecast scores.

## What was heard

| Criterion | Expected | Earlier |
|---|---:|---:|
| Histories with a 4→5 match | 78 | 6 |
| Distinct matching arrivals | 82 | 6 |
| Also supported by 1 | 24 | 0 |
| Also supported by 3 | 33 | 1 |
| Supported by both 1 and 3 | 13 | 0 |
| Supported by 3, excluding any nearby accepted peak on 3 | 24 | 0 |

No arrival was reused within either window type. The first row comprises 74 expected only, two earlier only, four both and 138 neither. Expected matches occurred in 52/131 histories with an on-time return around 2P, and 26/87 without one. The initial difference was positive in all 14 minutes and ranged from +63 to +71 dropping one minute. After checking 3 it was positive in 13 minutes, with a leave-one-minute-out difference of +28 to +32. All planned criteria passed. Minutes are adjacent slices of one encounter.

* **Known marks.** The other receivers recovered 194/218 anchors and 89/115 with the additional check on 1 among usable anchors. On the reverse search, 193/194 recovered anchors agreed on 3.
* **Conflicts.** Among the 82 expected arrivals, 24 agreed on 1, one disagreed and 57 lacked a usable measurement. On 3, 33 agreed, 13 disagreed and 36 were unmeasurable. Of the 24 with support on 1, four conflicted on 3 and seven lacked good measurements on 3. A similar delay on a single pair of receivers is weak identity evidence.

## Where the original assignment was lost

| Among the 33 expected arrivals corroborated on 3 | Count |
|---|---:|
| No original strong peak within 1 ms of the time predicted from 4 | 10 |
| Strong peak, failed the original correlation check on 5 | 14 |
| Accepted peak, assigned to another track | 9 |

One of the 14 also failed the absolute lag limit. Across **all 82** candidates, including conflicts and unmeasurable cases, 17 had a nearby accepted peak. Seven could have joined B under the smoothed-delay gate and were assigned elsewhere. Proximity to a peak does not establish a correct linkage. No tracks, forecast labels or thresholds were changed.

This does not identify individual whales, prove an uninterrupted train or show a response to another whale. Paths can cross, echoes can match and the original anchor and gap depend on channel 3. An independent animal-level test needs a receiver and caller assignment that do not depend on the same gaps.

## Reproduce

Follow the [forecast instructions](array-beat.md#reproduce) with the three source versions, WAVs, verified cache and previous outputs. Keep these scripts with the other audit files.

```
python -I array_four.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data
python -I check_four.py vertical_line_fixed.py data
python -I array_cross.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data
```

[Receiver test](array_four.py) · [counts](array-four-output.txt) · [independent recount](check_four.py) · [recount output](array-four-recount.txt) · [original peak audit](array_cross.py) · [all categories and per-minute counts](array-cross-output.txt). The recount uses an independently written history reconstruction plus the pinned detector with channel 4 first. It duplicates the final input channel to preserve the source function's output shape and ignores that extra copy. The independent count of missing channel-1 checks is by history among usable anchors only. The table and text above report availability for each arrival.
