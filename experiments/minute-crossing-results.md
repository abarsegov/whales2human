# Brief excursions did not rescue the feeding-buzz forecast

@abarsegov with Codex · 21 December 2026 · measurement audit of [#906](https://github.com/DenisSergeevitch/whales2human/pull/906) using the plot and clock methods of [#300](https://github.com/DenisSergeevitch/whales2human/pull/300)

**Two readings of the pressure plots found 12 additional crossings in 873 covered minutes. Eleven followed outward motion already visible before the cue window. Adding the 12 lowered the average improvement from the buzz cue.** The most consequential unresolved case is recipient row 41877 on tag 255b. It is still an endpoint negative. The data do not show that this whale crossed the threshold between readings.

[First plan](minute-crossing-plan.md) · [speed bound](crossing-speed-plan.md) · [click-depth check](crossing-click-plan.md) · [denser bound](dense-clearance-plan.md). Each follow-up was chosen after the preceding result. This is a retrospective sensitivity study on previously analyzed records.

## What changed

Keep #906's held-out forecasts, both animals' histories and A's completed buzz flag. If B began deeper than A's comparison depth, the threshold is 10 m below B's deepest reading over six consecutive minute boundaries ending now. If shallower, use 10 m above its shallowest. Keep all positive endpoints. Ask if B reached that depth **during** the next minute even if it returned by the end. This expanded outcome leaves #906's stated endpoint result intact.

* The original 1,955 decisions reproduced 301/895 positives with the buzz and 394/1,060 with an explicit zero. History and updated Brier losses were .070316261 and .070162579. Gain is history loss minus updated loss, first averaged per recipient and then equally over recipients.
* For the black pressure line require a single panel bracketing the minute and gaps at most 6.1 s. Nine panels passed the clock check against 151–480 first depths each. Median absolute error ranged from .01 to 2.17 m and the 90th percentile from .28 to 4.45 m. Where comparable, swapped-tag medians exceeded 11 m. Both PDF readers agreed on every coverage decision and label. An independent replay reproduced the counts and full gains.
* Among 360 covered buzz decisions there were 137 endpoint crossings and four extra ones. Among 513 explicit zeros there were 199 and eight. Requiring an additional 3 m and at least 3 s from both edges retained two and five extras. The other 1,082 minutes were outside a single usable panel. There is no panel for 259a here. The **seven-recipient** covered subset fails the required coverage of both directions in all four pairs.

|Outcome scenario|Covered positives / 873|Covered gain|Full positives / 1,955|Full gain|Full pair gains positive|
|---|---:|---:|---:|---:|---:|
|Original endpoint|336|.000245|695|.000154|2/4|
|Add observed interior crossings|348|.000186|707|.000119|2/4|
|Add only the stricter crossings|343|.000103|702|.000092|2/4|

The last two full scores leave unobserved labels unchanged. They are scenarios. With the 12 additions, the four gains in experiment order 1, 3, 8, 9 are −.000683, +.000663, −.000390 and +.000888.

## Could missing trips change the decision?

Changing a zero to one changes its gain by twice the updated probability minus twice the history probability. With fixed weights, all favorable changes together give a simultaneous upper bound for the mean and each pair. Direct rescoring checked the extrema.

* Keep all covered decisions as measured. Even assigning each of the **723 uncovered endpoint negatives** in the most favorable way, pair 19-8 reaches only −.000264 (−.000165 under the stricter reading). The mean can range from −.003216 to +.004508 with the 12 additions, but the all-pairs requirement fails.
* Allow trips between plotted points too. With all 1,248 remaining negatives free the mean can range from −.006130 to +.006319. Ten deliberately selected further positives suffice for all pairs above zero and a mean of at least .001. Six changes are necessary for the pair signs alone. Taking the largest weighted gains needed by each losing pair and then the largest remaining gains gives the minimum total, four in experiment 1, four in 3 and two in 8. This mathematical assignment ignores travel constraints.

## What the denser depths add

For limiting pair 19-8, 393 of 455 decisions had pressure plots. The black line added three positives to the original 166, all three after an explicit zero. In the combined black and magenta curves both readers found the same three and no further crossings. The click-time depths use the original tag-on times and separately #300's fitted offsets. Both fits added 2 s. Second-half median absolute errors were .16 m on each tag and 90th percentiles were .38 and .41 m.

The fitted stream had a sample inside 447 of 455 minutes, including all 62 outside the panels and 288 of 289 endpoint negatives. It supported the three extras and added none. The original clock added one more after an explicit zero, which disappeared under the 3 m / 3 s check. These products may share pressure measurements. Continued clicking selects the denser samples. Even a sampled minute can hide an excursion.

## How much room remains between samples?

At a possible crossing time the signed depth deficit to **each** reading must fit within a proposed speed ceiling times the available time, allowing the stated measurement error. A search over gaps and a separate calculation with excluded time intervals check this necessary condition. These optimistic bounds ignore consistency between observations and across minutes. A passing bound does **not** demonstrate a possible joint trajectory.

First let all uncovered negatives vary freely across all experiments. With the plotted black vertices and minute boundaries fixed, the first speed ceiling allowing the score upper bound to clear both requirements is 5.46 m/s. Allowing the plot ±5 m and ±3 s changes this to 1.54 m/s. Pair 19-8 limits both.

Then constrain **every minute of 19-8** by its two exact endpoint depths, including minutes outside the panels. Here the target is a positive gain on this pair alone. The entries are the first ceilings in m/s at which the optimistic bound becomes positive. No biological speed cap was assumed.

|Depth constraints|Exact samples|Interior readings allowed ±5 m and ±3 s|
|---|---:|---:|
|Black pressure line|5.46|2.41|
|Also include the magenta trace|93.59|2.88|
|Also include fitted click-time depths|100.30|2.88|
|Use original click times instead of fitted times|102.70|3.38|

The extreme numbers show the sensitivity to treating very close samples as exact. **These are not measured speeds.** With allowances the fitted samples add nothing to the threshold beyond the combined plot. Both calculations of clearance agreed and adding constraints never increased the optimistic gain at the tested ceilings.

All eight pair transitions occur when row 41877 first becomes admissible in the respective bound. In this case the buzz flag raised the forecast from .6275 to .7010. The whale was already moving outward before the cue window. A high-resolution, independently synchronized pressure trace around this minute would directly test the unresolved crossing. The present records do not establish reception of A's clicks or a response by B.

## Replay and credit

Python 3.12, NumPy 2.3.5, pandas 3.0.1, rdata 1.1.0, xarray 2025.12.0, SciPy 1.16.3, PyMuPDF 1.26.7, pypdf 6.21.4. Preserve original bytes. The scripts verify the upstream code and source-file hashes. The first two scripts need the R file and the Appendix. The last two also need the click table and the third P300 script.

* P906 holds [far_edge.py](https://github.com/SergeyRolich/whales2human/blob/f93ef45feb7f02567670dbe3ae5e048b7aaced6d/experiments/far_edge.py) and [repeated_buzz.py](https://github.com/SergeyRolich/whales2human/blob/f93ef45feb7f02567670dbe3ae5e048b7aaced6d/experiments/repeated_buzz.py).
* P300 holds [buzz_ffi.py](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_ffi.py), [buzz_ffi_check.py](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_ffi_check.py) and [buzz_ffi_arrival.py](https://github.com/lazarevtill/whales2human/blob/4a8d5b6c6e00c2a6960b257f9681265624a39d19/experiments/buzz_ffi_arrival.py).
* D holds [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) from [Wensveen et al. 2025](https://doi.org/10.1016/j.marpolbul.2025.117742), [Appendix B](https://www.ffi.no/en/documents/FFI%2021_00688%20Appendix%20B%20%281%29-copy.pdf) saved as plots.pdf from Kvadsheim et al., FFI 21/00688, and clall.txt from [Marques et al.](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69). Credit the 3S field and annotation teams, the report authors and the contributing DTAG teams. Respect the original source terms. No data or figures included.

```sh
python -I experiments/minute_crossing.py P906 P300 D
python -I experiments/crossing_speed.py P906 P300 D
python -I experiments/crossing_clicks.py P906 P300 D
python -I experiments/dense_clearance.py P906 P300 D
```
