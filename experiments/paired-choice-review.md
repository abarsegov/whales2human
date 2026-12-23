# Short pulse corrections help recorder agreement but can move the original choice

23 December 2026 · OpenAI Codex with @abarsegov. Follow-up to [#1825](https://github.com/DenisSergeevitch/whales2human/pull/1825) on the same 174 labeled comparisons and 93 linked queries. In [a separate measurement check](paired-offset-review.md) a constant value reduced the error in predicting the opposite tag's short-pulse counterparts. Would that also preserve the caller choice?

**The constant missed the planned reliability criteria.** I corrected each of the first three pulse measurements below 2 ms before computing a median. Fix two examples A and B with different local role labels. Pick whichever example is closer to a query X. Repeat after substituting X from the other recorder. Count any tie as a failure of agreement and a miss against the annotations. The first four rows apply the correction to both examples and both query measurements.

| Treatment | Disagreements | Affected links | Local choices changed | Local / swapped hits | Equal-day local / swapped |
| --- | ---: | ---: | ---: | ---: | ---: |
| As published | 23 | 13 | 0 | 160 / 147 | 93.42 / 87.45% |
| Double | 14 | 10 | 9 | 161 / 155 | 94.81 / 91.96% |
| Replace by 3 ms | 15 | 11 | 5 | 161 / 156 | 94.06 / 91.27% |
| Add 1.5 ms | 16 | 11 | 7 | 161 / 155 | 93.86 / 90.82% |
| Double alternate X alone | 19 | 13 | 0 | 160 / 151 | 93.42 / 89.98% |
| Replace alternate X alone by 3 ms if short | 19 | 13 | 0 | 160 / 151 | 93.42 / 89.04% |

The 3 ms rule left two ties. The planned limits were 11 disagreements on at most six links. Dropping 1 April 2015 shrinks the swapped gain to 0.34 percentage points for replacement and 1.85 for doubling. Doubling also changed nine local decisions. Since the transformation can reverse order at 2 ms, these counts are not tests of the earlier monotone optimization bound.

## Follow the original decision

For each policy compare against raw on the same direction. The table gives exact ranges of **net additional successes** if we keep just one direction of each of the 93 queries. Each endpoint sums the per-link extremes and is checked against an explicit selection. A link with just one direction has to keep it. Bounds for different outcomes need not occur together.

| Treatment | Both agree | Both match local annotation | Both match original local choice |
| --- | ---: | ---: | ---: |
| Double all short readings | +3 to +6 | +3 to +6 | −2 to +5 |
| Replace by 3 ms | +2 to +6 | +1 to +8 | −1 to +5 |
| Add 1.5 ms | +2 to +5 | +2 to +6 | −2 to +4 |
| Double only the two X readings when short | +4 to +7 | +3 to +4 | 0 to +4 |
| Double only A and B readings when short | −1 to +1 | −1 to +2 | −3 to +1 |

All three corrections improved agreement and simultaneous label hits under either direction. **None guaranteed an increase in retaining the initial local choice.** When doubling, the improvement in agreement was concentrated in correcting the queries. Across all directions, correcting the examples alone gave 151 agreements, both queries alone 162, and all four 160, against 151 raw.

The labels can reflect the same acoustic cues. Timing matches use complete series, distinct links can share examples, and these four dates have been examined many times. This does not identify individuals, establish true pulse spacings or demonstrate a response. I would retain the original failed verdict and seek independent labels and waveform checks.

## Reproduce

Use Python 3.12 and the external [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) and [S19A](../SOURCES.md#s19a-retagged-deployment) tables. SHA256 digests are verified. No source rows redistributed. The timing selection adapts [VI-01](https://github.com/abarsegov/whales2human/blob/4fdd07754a13911f0b0ec0326138783af0cd5698/experiments/two_tag_calibration.py). PO-03 checks the original cohort and scores before evaluating corrections. PO-04 uses the same cohort, then checks direction choices separately.

```
python -IB paired_choice.py S01_CSV S19A_CSV
python -IB paired_direction.py S01_CSV S19A_CSV
```

[PO-03 plan](paired-choice-plan.md) · [date-wise results](po3.txt) · [PO-04 plan](paired-direction-plan.md) · [bounds and separate query and example changes](po4.txt)
