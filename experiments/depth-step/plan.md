# Does another track help once the focal depth is known?

FL30 · 29 December 2026 · @abarsegov with Codex. Exploratory, frozen before fitting this comparison. No change to a progress claim. No new PR.

[The closest comparison](https://github.com/DenisSergeevitch/whales2human/pull/4784) hides B's depth. On the same Blake recordings it gave 23.65% lower squared error with A in 2,085 cases. Repeating B's known depth missed by 43.03 m in 1,898 of them. Those outcomes and the full roster are known. [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331) used a different baseline and horizon. [T-2621](https://github.com/DenisSergeevitch/whales2human/pull/2621) imposed a fixed step under disagreement. [T-4486](https://github.com/DenisSergeevitch/whales2human/pull/4486) used an earlier whale in another time window. Here we fit a single increment for the next minute on the exact current-depth subset of T-4784. An informative current signal should improve on the recipient's own measured trend **and** beat earlier measurements of the same companions. A persistent shared layer or a common range error could improve a hidden-depth forecast without either of those properties.

## Data and cutoff

Use the 14 SHA-256 checked T-2986 files in inputs.txt, Git tree 5fe5c07a9e9255d59b8215a760015a361a9e8531. Minute tables by @lemonleks, tracking by @abarsegov. University of New Hampshire and JASCO Applied Sciences with ADEON via NOAA NCEI [2020](https://doi.org/10.25921/0ysj-0c90). [SADEON terms](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) apply. Day table also credits Martin and Miksis-Olds (SADEONP). Only the track-based day type is used. No audio added.

Follow the [eligibility and split](https://github.com/levdikpavel/whales2human/blob/20900399ac173d604373d19894eb2f396ad9f395/experiments/depth-from-clicks/plan.md) by @levdikpavel and Codex. BLE2017-501, BLE2018-508, BLE2018-384, BLE2019-705 only, all dates. Four channels, 8, 8, 16 and 16 kHz respectively, local recorder time without offsets. Each file belongs to its UTC start day, including partial days. Train through 2018 and evaluate from 2019. Group consecutive dates with any T-4784 issue across recorders before any current or future depth filter. This keeps adjacent midnight observations and overlapping arrays together. No track links between files. Animals may recur. Every date was already used. Two other sites only had six scores combined in the parent plan.

Training dates
20180206 20180217 20180330–20180401 20180430 20180625
20180710–20180712 20180714 20180909–20180912 20181004 20181006
20181008 20181125–20181126 20181129 20181205 20181213 20181218–20181219
Later dates
20190130 20190208 20190323 20190410–20190411 20190416 20190616–20190617
20190629 20190826 20191003–20191004 20191015–20191016 20191023
20191028–20191102 20191104–20191106 20191111 20200113 20200126
20200415 20200428 20200518 20200601 20200607–20200609
20200615–20200616 20200621 20200625–20200626 20200703–20200704
20200706 20201024

Use only recordings with fit ≥70 and day kind other than "other". Times are seconds from the start. Issue at t = 60(m+1) for integer m ≥1, t+60 ≤ file seconds. Minutes are zero-based and half-open. A local track must have steady ≥60, 0.5 ≤ uneven <10, first centre +150 ≤ t. Valid minutes require ≥15 clicks plus reported bearing, height, interval and loud. B must be valid in m−1 and m. Companions are **all** other eligible valid tracks in m with depth and spherical separation from B ≥15° (dot product ≤ cos 15°, height is elevation). At least one required. A is their mean depth. Use the full list even if redundant. The trajectory screen and calibration may use future sound. Echo rejection and source separation in [tracking](../whale-minutes/listen.py) cannot certify identity, species, hearing or a real-time warning. Use published depths as given. Delete future minute rows and replace the next row in cutoff checks, retaining fixed upstream track metadata.

Keep each B with current depth D. Outcome is the change from D to B's reported depth at m+1, positive downward, no validity filter on the target. Report all missing outcomes and exclude them from every loss. Do not substitute silence. The past comparator is the **latest** eligible T-4784 issue at least two minutes earlier with identical file, recorder, B and exact companion set, whether or not B then had a depth or outcome.

## Fixed forecast

Use metres and untransformed features. Fit weighted least squares with an intercept and no penalty to training rows with outcomes. Each recorder-file has equal total weight, divided equally among its rows. Use centred, population-SD-scaled columns and a minimum norm solution on nonconstant columns. Stop for rank loss in the main fit. No tuning or clipping.

- Repeat D (predicted change zero).
- Own model O uses D, D minus the previous minute's depth (zero if unavailable), previous-depth missing flag, B's interval, clicks, loud and height in each of m−1 and m, number of companions, sine and cosine of UTC time at t with period 86,400 seconds.
- Full model F adds exactly one feature A. All fits use the same rows. A positive slope predicts a deeper next position when the other tracks are deeper, after conditioning on O. Changing from depth to depth change leaves the F minus O prediction invariant here.
- On the past-comparator subset only, also replace A in fitted F by that earlier A. No refitting or choosing among donors. Compare with F and O on that subset only.

## Readouts and stops

1. Recover parent counts (2,034 / 3,583 issues and 1,115 / 2,085 observed), the 1,898 known-current later outcomes and the 43.03 m repeat RMSE rounded to two decimals. Check masked cutoffs, issue keys and companion sets. Stop for any mismatch. Report missingness, dates and independent support.
2. Primary S = 1 − MSE(F)/MSE(O), file-weighted as in training. Show RMSE for all models, absolute error, per-block results and worst individual loss increase. Report 95% percentiles (linear interpolation) over 20,000 resamples with replacement of as many later scored date blocks as observed, pooled file means, NumPy PCG64 seed 4784, fits fixed. Delete each evaluation block, then each training block with refitting separately. Show equal-block scoring and each evaluation recorder separately. Resample the lag comparison separately with seed 4785. The single claim needs S ≥5%, positive lower endpoint, positive A coefficient, F beating repeat, positive S on every training and evaluation deletion, positive lag advantage 1 − MSE(F)/MSE(earlier) with positive lower endpoint on at least ten later matched blocks. Five percent is the parent criterion, about a 1 m RMSE improvement around 43 m. Retire this rule if S ≤0, otherwise inconclusive if any guard fails. No equivalence claim.
3. Challenge the readout on the identical feature design with synthetic outcomes only. Residualize A against O using the training weights. Form artificial changes equal to the fitted O prediction plus zero or 0.10 times that residual and independent N(0,43²) noise. Use 500 repeats per setting, PCG64 seed 4786, null draws first, each drawing training followed by evaluation noise in recorder/file/minute/B order. Refit both models each time. Report median S, central 95% range and frequency S ≥5% with positive slope. This calibrates the primary threshold only, no estimate of field power. A noiseless injected coefficient must recover 0.10 to 1e−8. Rebuild the primary comparison independently from raw tables. Document discrepancies and stop before any new choices.

Shared instrument errors, incomplete depth coverage and repeated whales survive these checks. A stable gain would require new pressure-tagged encounters before a behavioral interpretation. Do not optimize cutoffs or compare other sites on these results.
