# An earlier clock recovers the missing switches. The forecast still loses.

Exploratory follow-up to @weals-theater's [#1120](https://github.com/DenisSergeevitch/whales2human/pull/1120) by @abarsegov with OpenAI Codex. Two reused July 2017 tag pairs. The original second-pair forecast is still short of its support requirement. This asks what happens under an optimistic alternative clock with an exactly recognized search ending.

**On the second pair, three more distinct B trains switched to a buzz during the extra grid wait.** Including them brings the total from two to five. Raising the forecast probability of this kind of exit still worsens the score on that pair. No fixed nonnegative shift of probability from other exits to direct switches improves on the shared baseline there.

## Which warnings left the sample?

[Clock plan, sources and timing assumptions](search-exit-clock-plan.md). Both tags were in regular clicking trains at grid time s. A's train ended during the next 15 seconds. #1120 waited until s + 15 s plus a delay D, 30 s for 182 and 38 s for 186. Instead start the same delay at A's annotated end. We retain the original eligibility at s. Both designs require B still in that train at issue and 91 s of joint coverage. Predict a direct switch if B's train ends within 90 s followed by a buzz within one second. Otherwise predict another exit or continuation.

|B ended by original issue|182 warnings (direct)|186 warnings (direct)|
|---|---:|---:|
|At or before A ended|21 (6)|58 (18)|
|After A ended, by A end + D|65 (12)|203 (53)|
|Only during the remaining grid wait|19 (8)|19 (3)|
|Total lost before or at issue|105 (26)|280 (74)|

These are warnings, with 104 and 251 distinct B trains. A single B ending can be linked to several A endings. There was a full second of follow-up for all of them.

The exact clock adds 19 forecasts on **each** pair. On 182 it also moves two direct switches and eight other exits on common warnings past the earlier horizon. The number of distinct direct endpoints rises from 12 to 15 (five added, two lost). On 186 the original three direct warnings cover two distinct trains on 186a. The three recovered warnings each add a different 186b train. One common other exit now falls beyond the horizon.

## Could an end cue have arrived?

Apply [#385's timing assumptions](https://github.com/DenisSergeevitch/whales2human/blob/865dd196a9e7988838f724badaa30f42023c1da3/experiments/buzz-arrival/README.md#positions-and-clocks) to the separation between estimated train-start positions including depth. Allow both whales to move up to 10 m/s to the relevant times, two seconds extra each, 2 km total error, sound at 1,600 m/s and a favorable two-second clock allowance. This is a deliberately generous scenario. No geometry was missing for these links.

- Of the early direct warnings, 14/26 on 182 and 5/74 on 186 remain compatible with arrival by B's end. Counting through B's buzz onset instead gives the same totals.
- Of the warnings issued on the earlier clock, 117/147 and 85/88 remain compatible by issue, including 18/20 and 6/6 direct warnings. These give 14 and five distinct direct B trains.

Compatibility cannot establish that A was audible, that a final click revealed the end of a train, or that B responded to it. Positions are retrospective estimates, not predictors.

## Does the forecast work earlier?

[Score plan](search-exit-score-plan.md), frozen after inspecting the timing counts. For each test warning, use the time from grid s to the marked A ending as elapsed time u. Rebuild the other pair's training set at that same u after its own grid points plus its own delay. The 25 nearest eligible histories, probabilities and .05 shift from other exit to direct are exactly as in #1120. Replacing u with 15 s reproduces every original grid warning and probability under the three clock settings.

|Earlier decision|182|186|
|---|---:|---:|
|Warnings / distinct B trains|147 / 116|88 / 67|
|Minimum training controls at matched elapsed time|123|608|
|Distinct direct / other exits|15 / 85|5 / 62|
|B alone, Brier loss|.479956|.279946|
|Shared|.520478|.303513|
|Shift toward direct|.504705|.342077|
|Reverse shift|.541018|.275667|
|Shared minus updated loss|+.015773|−.038563|

The summed three-class Brier score is lower for better forecasts. The update beats shared history only on 182. It loses to B alone on both pairs. Both meet the earlier-clock count criteria. The original grid still does not on 186.

|Sensitivity|182 saving over shared|186 saving over shared|
|---|---:|---:|
|First warning per B train|+.01430|−.03789|
|Warnings eligible on both clocks, scored earlier|+.01060|−.04253|
|Newly eligible 19 per pair|+.05064|−.02417|
|Arrival possible at earlier issue|+.02192|−.03857|
|Omit each UTC hour|+.01156 to +.01976|−.04305 to −.03571|
|One extra second to recognize ending|+.01355|−.03764|
|Five extra seconds|+.00683|−.04034|
|Tag b clock −2 s|+.00971|−.03660|
|Tag b clock +2 s|+.01101|−.03694|

One extra second leaves 14 and five distinct direct switches. Five seconds leaves 13 and **four**, losing support on 186 again. The shifted clocks at zero recognition delay retain 14 and seven, then 15 and five. Gains also have opposite signs between pairs within each direction.

### Could a smaller weight rescue it?

For probabilities p and outcomes y indexed by direct D and other O, shifting δ from O to D saves 2δ(y_D − y_O − p_D + p_O) − 2δ². Cap δ at p_O for each warning. Between successive caps the mean saving is quadratic. Check all endpoints and interior maxima against direct scores. With perfect hindsight, the largest saving for any fixed nonnegative shift on 182 is .021575 at .103863. On 186 it is **zero at zero**. This is a bound for the specified shift family on these outcomes, not an estimate of the weight to use elsewhere.

Two deployments, repeated searches, imperfect clock and movement estimates, shared activity, exposure and offline decisions limit generalization. No new arrivals or feeding events have been independently verified. The negative forecast comparison can coexist with a biological association. The useful next observation is an independent clock for detecting the ending and its arrival while B is still searching.

## Replay

Use Python 3.12.14 with [the pinned coda_1120.py](https://github.com/weals-theater/whales2human/blob/3133a2affaa4f7546a015d8ea053f538c289d765/experiments/coda_1120.py) and [S299R Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv), Isojunno et al. and the 3S field teams. See [source versions, time origins and exclusions](search-exit-clock-plan.md). Both inputs are hash-checked. Aggregate results only.

```
python -I search_exit_clock.py coda_1120.py Supplement_data.csv
python -I search_exit_score.py coda_1120.py Supplement_data.csv
```

[Aggregate output](search-exit-output.txt) includes clock transitions, counts by direction and sensitivity scores. A separate local reconstruction of eligibility and the transfer maxima matched both nominal comparisons to eight decimals. It reused the parent history, outcome and forecast routines. No independent validation of the underlying annotations.
