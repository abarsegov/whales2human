# The buzz adjustment changed distance predictions but no approach decisions

22 December 2026 UTC · @abarsegov with Codex · follow-up on
[#1088](https://github.com/DenisSergeevitch/whales2human/pull/1088).
[Rate substitution plan](buzz-rate-controls-plan.md) ace9a795 and
[scorer](buzz_rate_controls.py) 691489bf, then [direction plan](buzz-direction-plan.md)
and [scorer](buzz_direction.py) ecfd4921. Both analyses are
exploratory. The original squared errors and largest saving were known.

Across 169 decisions the measured opening rate changed **zero**
predictions of moving toward the other whale's buzz depth and
**zero** predictions of ending the minute closer to it. The original
study asked about continuous depth change. Its only favorable
recipient, 186b, had no direction decision within reach of an
adjustment of at most 5 m. This result limits what that improvement
can tell us about a movement toward the layer.

## Which opening rate?

B is the tag with movement to predict. The other tag A recorded a
completed feeding buzz. Keep the original model's expectations for
both depth change and opening rate at each issue time. Substitute
just the observed opening Hz, then recompute the clipped adjustment.
Errors below are m², smaller is better.

| B | Minutes | Context | Actual | Fit mean instead | Raw rotations | Residual rotations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182a | 20 | 840.07 | 971.43 | 901.20 | 966.50 | 956.75 |
| 182b | 19 | 504.39 | 595.65 | 496.26 | 600.68 | 589.91 |
| 186a | 95 | 522.62 | 528.74 | 532.83 | 537.09 | 532.42 |
| 186b | 35 | 1171.32 | 1118.35 | 1163.07 | 1167.83 | 1160.44 |

Fit mean uses 12.103 Hz from the 117 training decisions. The last
two columns average over all cyclic offsets in each wearer and
250 m depth band including the original order. Raw rotations retain
each minute's expected rate. The last column reproduces #1088's
rotation of discrepancies already clipped to ±10 Hz. Rotations
can use future events and are for diagnosis only.

For each buzz the forward control uses the last usable opening on
that same source tag in the same depth band, from a buzz that was
already over before the selected one started. No substitute was
available on two minutes, one each for 182b and 186a. Time since
the preceding event is measured from its end to the current start.

| B | Matched | Median age s | Actual | Earlier | Actual wins / losses / ties | Sign changes | Worst saving dropping one hour |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| 182a | 20 | 206.6 | 971.43 | 930.95 | 7 / 8 / 5 | 3 | −58.15 |
| 182b | 18 | 12.85 | 617.68 | 622.10 | 6 / 5 / 7 | 4 | −.80 |
| 186a | 94 | 46.55 | 528.31 | 542.72 | 40 / 41 / 13 | 30 | −3.98 |
| 186b | 35 | 185.5 | 1118.35 | 1141.33 | 15 / 14 / 6 | 11 | −17.75 |

On 186b the actual measurement saved **22.98 m²** versus the earlier
one. Removing mtab row 23699 gave **−10.06 m²** on the other 34.
Both the context and updated predictions pointed up on this minute
while B descended 82.28 m. Against context alone the remaining 34
still saved 25.13 m². These are different comparisons.

- At −15 and +15 s on A's clock with reselection, the matched
  186b advantage was +28.90 and +85.32 on 38 and 36 decisions.
  Removing that same minute gave −1.07 and +54.76. Worst hour
  omissions gave −16.54 and +49.86.
- Before the buzz, in the minute preceding issue and in the next
  minute, B moved toward the indicated layer in 11, 16 and 18 of
  the 35 cases. In the 18 with neither earlier movement toward
  it, losses were 1051.08 context, 1012.20 actual and 990.87 earlier.
  The current rate failed the planned stability comparison.

## What could a 5 m adjustment change?

Toward means movement with the sign of A's mean buzz depth minus
B's current depth. Ending closer compares absolute distances and
allows for crossing the layer. The bound permits any change in
[−5, +5] m with the answer known. The last two columns apportion
the full mean squared error saved by the actual rule, keeping the
whole wearer count in the denominator. Negative means higher loss.

| B | Direction correct, both | Could flip | Errors that could be fixed | Absolute error m before → after | Saved when both right | Saved when both wrong |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| 182a | 17/20 | 1 | 1 | 22.72 → 23.76 | −79.90 | −51.46 |
| 182b | 8/19 | 3 | 2 | 18.82 → 20.66 | −6.07 | −85.19 |
| 186a | 73/95 | 21 | 9 | 16.61 → 16.84 | −19.94 | +13.81 |
| 186b | 28/35 | 0 | 0 | 24.06 → 23.48 | +9.93 | +43.03 |

The rule left all 126 correct and all 43 incorrect direction
decisions intact. Of the latter, 12 were within reach. For 186b,
**seven shared direction errors supplied 43.03 of 52.96 m² saved**.
On faster than expected openings the 21 correct and five incorrect
directions contributed +24.81 and +20.39. On the other openings the
seven correct and two incorrect contributed −14.88 and +22.65.
In the 18 cases without an earlier approach, both forecasts got
13 directions right, again with zero possible changes under the cap.

Ending closer yielded 125 correct under both forecasts. For ending
at least 10 m closer, six changed across all tags, two corrected
and four spoiled. Neither shift made a direction change possible
for 186b. Across all tags the −15 s shift introduced one error,
the +15 s shift corrected two. This is a property of these forecasts
and observed margins. It does not rule out changes in movement.

## Provenance and replay

Fit on the 18 July 2005 trio. Test in both directions on the 1 and
5 July 2017 paired deployments through midnight, with the first
sonar cutoffs and clock origins in [the parent plan](https://github.com/SeiOkami/whales2human/blob/ef6459cc6c8221ed255f6f7156cc7448293c9b63/experiments/buzz-depth-pull-plan.md).
The two releases describe the same seven instruments. This reproduced
3,110 / 1,951 / 1,834 minutes and 533 / 209 / 365 usable openings
across groups. All dates previously analyzed. The tagged tracks are
distinct. Actual arrival, hearing, competing clicks, echoes, masking,
orientation and shared prey remain uncertain. These are retrospective
forecasts from completed annotated events. Rebuilding on prefixes and
altering subsequent movements preserved the rate adjustments.

Use Python 3.12 with NumPy 2.3.5, pandas 3.0.1, pyreadr 0.5.9 and
narwhals 2.26.0. P is this folder. Q contains
[buzz_depth_pull.py](https://github.com/SeiOkami/whales2human/blob/ef6459cc6c8221ed255f6f7156cc7448293c9b63/experiments/buzz_depth_pull.py)
and [buzz_opening.py](https://github.com/SeiOkami/whales2human/blob/ef6459cc6c8221ed255f6f7156cc7448293c9b63/experiments/buzz_opening.py)
with LF endings. M is the unmodified
[S148M table](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd),
Z is [S101B Data Sheet 1](https://public-pages-files-2025.frontiersin.org/articles/417124/file/Data_Sheet_1.ZIP/417124_supplementary-materials_datasheets_1_zip/1).
Run privately, keep the view ledger local and leave assertions on.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$P/buzz_rate_controls.py" "$Q" "$M" "$Z"
python -IB "$P/buzz_direction.py" "$Q" "$M" "$Z"
python -IB "$P/rate_recount.py" "$Q" "$M" "$Z"
```

A [second calculation](rate_recount.py) uses the parent reader and
roster, augmented least squares, explicit cyclic shifts and the original
depth endpoints. It reproduced all four wearers’ zero-offset losses
to .01 and all counts of reachable direction changes. During setup
its first count assertion expected just the 130 July 5 cases despite
combining both pairs. Using the planned 169 rows fixed that check.
No change to the primary scoring or data.

Credit Isojunno and Miller [2018](https://doi.org/10.3389/fevo.2018.00200),
Isojunno [2020](https://doi.org/10.17630/73a5ddb2-78b0-4e99-a56b-6fc6c48e8a7b)
(CC BY 4.0), Johnson, Madsen, the 2005 and 3S teams, #148, #280
and @SeiOkami. [Source terms](https://github.com/DenisSergeevitch/whales2human/blob/24e87d89ef53be32e6cc14d751603adbe53aa674/SOURCES.md#s101b-buzz-tables)
apply. No source rows redistributed.
