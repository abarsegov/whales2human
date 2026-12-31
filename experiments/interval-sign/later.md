# Is the direction itself useful at forecast time?

31 December 2026 UTC · Exploratory follow-up to @SeiOkami's [#5285](https://github.com/DenisSergeevitch/whales2human/pull/5285). [Earlier sign constraints](README.md) · [CDF forecasts](distribution.md) · [Cross-release check](transfer.md)

**A favorable subset comparison did not survive a check that kept the fitted model fixed.** On the earlier 54 cases where the baseline timing constraints left the sign unresolved, fitting a model with the extra direction predictor saved 1.522 ms in CRPS. At prediction time, supplying its actual value cost 1.468 ms relative to setting that extra input to zero in the same fitted model. A second check mixed two forecasts from independently constructed timing alternatives. Knowing the direction also lost to that mixture on the 52 cases with a witness. The missing two leave the sign of the full comparison open.

All losses refer to the forecast of the next listed role-1 mark, capped at 600 ms. A gain is comparator loss minus loss with the recorded sign, averaged within date and then across represented dates. Milliseconds are units of distributional loss. There is no measure of a behavioral delay here.

## Separate fitting from using the test input

[FL119 plan](leverage-plan.md) · [Code](leverage.py) · [All scores and deletions](leverage.txt)

D uses the baseline and whatever direction the timing constraints already reveal. S fits an additional signed log interval change only for unresolved cases. Z is the S forecast with that last input set to raw zero at prediction time, with the same centering, scaling, coefficients and monotonicity correction. On resolved rows S and Z coincide. The two terms below sum to the total without approximation before rounding.

| Cases | D minus Z | Z minus S | D minus S |
|---|---:|---:|---:|
| All 111 earlier | +0.301 | −0.684 | −0.383 |
| 54 unresolved | +2.990 | −1.468 | +1.522 |
| 28 unresolved, refit without 2 March | +2.401 | −3.516 | −1.115 |
| 12 May cases, trained on 111 earlier | +1.363 | −8.499 | −7.136 |

The gain that remains when the extra input is zero can reflect a change to the whole fitted function. Zero can be impossible given the magnitude. We therefore examined a second way to withhold the sign.

## Can either sign occur at the same baseline?

[FL120 plan](mixture-plan.md) · [Code](mixture.py) · [Witness counts and mixture results](mixture.txt)

For each unresolved case in isolation we reflected the latest gap q around its predecessor p to p²/q, reconstructing earlier marks as needed. We reran first-qualifying selection in that recording. A witness had to preserve all issued decisions, local labels, previous features, other signs and waits, including across rows. These decimal times satisfy worksheet constraints. They do not demonstrate possible waveforms or jointly reversible cases.

We compared S at the recorded sign with a mixture of S forecasts for the two signs **after** each forecast was projected to a valid distribution. The score of a mixture can beat the average score of its members. We verified the difference by integrating the squared distance between the CDFs. The second mixture uses the positive-sign frequency on unresolved training cases with one pseudocount on each side.

| Individually witnessed | 50/50 | Training frequency | Always opposite | Range over one common positive-sign weight |
|---|---:|---:|---:|---:|
| 52 of 54 earlier, ten dates | −1.234 | −1.298 | +1.256 | [−1.323, +1.442] |
| 28 of 28 after dropping 2 March, nine dates | −3.469 | −3.704 | −4.072 | [−4.005, −0.283] |
| 7 of 8 later, one date | −26.765 | −30.287 | −37.011 | [−39.702, +2.691] |

The two missing earlier witnesses leave [−5.874, +3.357] ms under a worst-case loss difference of ±600 ms for each. The May interval with one missing is [−98.420, +51.580] ms. Neither weighting scheme assumes the true conditional odds are known. The omission of 2 March was already motivated by its size. These data have been examined repeatedly.

## How much could two other dates change the result?

[FL118 plan](later-plan.md) · [Decision audit and calculation](later.py) · [All fits and limits](later.txt)

We froze the earlier model and applied the same opportunity clock to S04. Of 399 calls in 17 scoring clips, 13 reached a decision and 12 had a later start bracketing the horizon. Eleven were on 20 May 2018 and one on 23 May. Six had another mark, all on 20 May. Keeping disputed credits, dropping likely copies and checking for an earlier next mark in other rows left the counts and scores unchanged. The eight unresolved cases are all on 20 May. No date count here can satisfy the earlier six-date minimum. Local binary roles, possible animal overlap and reuse of these dates are additional limitations.

A minus B, the direct comparison adding direction to the original baseline, gained 0.022 ms. **With the 111-case fit it could only range from −0.584 to +0.258 ms even if all 12 waits changed.** On fixed inputs a difference in CRPS is linear between forecast knots. We evaluated every endpoint on each case, allowing waits to vary independently. The upper bound falls below the 1 ms threshold. Dropping 2 March from training increased the ceiling to 1.471 ms and gave +0.219 ms observed. These bounds only apply to these fits and issued cases.

D minus S was −15.597 ms on 20 May. Omitting the two cases with own intervals beyond the training range left −21.183 ms. Clamping the features gave −15.485 ms. Omitting sw140b_Coda_25 left four cases and +5.273 ms. Omitting just one decision in that clip gave +1.123 ms on ten. The S01 and May diagnostics give no stable evidence that this particular use of the direction helps.

## What was recorded in that decision?

[FL121 plan](local-plan.md) · [Waveform and threshold code](local.py) · [Diagnostics](local.txt)

On sw140b_Coda_25, first-sheet rows 13 and 14, both series had reached click five. The entering role's gap grew by 20.21 ms and its latest mark preceded the decision by 65.35 ms. The incumbent's next listed mark followed at 123.73 ms. D, Z and S assigned probabilities 0.494, 0.513 and 0.191 to another mark within the horizon. This one case contributed a D minus S difference of −182.80 ms before averaging.

On the original 60 kHz waveform all eleven marks mapped to distinct local maxima without rail hits. **The audio screen failed.** Only eight maxima beat all four shifted searches. Entering marks 2, 3 and 5 each lost once. No other row had a listed mark within 2 ms. Replacing prefix times by those maxima kept the scored keys, states and bins. The sign and minimum lead survive even independent ±2 ms displacements at the selected ranks. None of these checks assigns the pulses to particular whales.

With forecasts and all ten other waits fixed, the selected wait would have to reach at least 412.00 ms for the day-average D minus S to become nonnegative. For Z minus S the threshold is 419.70 ms. Neither is reachable by moving the two endpoints by up to 2 ms each. A source or detection error could change the event itself. We did not choose a replacement from the sound.

## Replay and credit

Use Python 3.12, NumPy 2.3.5, xlrd 2.0.2 and SoundFile 0.13.1. See [the original three pinned files and authors](README.md#replay). In a separate directory `$R` place [score.py](https://raw.githubusercontent.com/DenisSergeevitch/whales2human/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/experiments/after-overlap/score.py) and [inputs.sha256](https://raw.githubusercontent.com/DenisSergeevitch/whales2human/39df4cc25ff3271bc66df2bb73a8aa34e459c36d/experiments/after-overlap/inputs.sha256) from #1806. Keep the first score.py from #5285 at a separate path `$SCORER`. Put the 20 named [S04 worksheets and sw140b_Coda_25.flac](https://github.com/DenisSergeevitch/whales2human/blob/78a081996c67239df27178f3bed317eab64bed8d/SOURCES.md#s04-may-recordings) beneath `$D/S04`. Three worksheets screen disputed credits only. Set `$S01` to the original CSV. From this directory run

```sh
for name in later leverage mixture local
do
  python -I -B "$name.py" "$SCORER" "$S01" ../../tools/coda-pairs.csv "$D" "$R"
done
```

Compare against the four linked text outputs. With dependencies installed outside the environment, append an xlrd library directory, plus a SoundFile library directory for local.py. S04 by Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, Project CETI and DSWP. Separate terms unclear. No recordings or source worksheets included. @dKosarevsky's [#3848](https://github.com/DenisSergeevitch/whales2human/pull/3848) tests a different question using the first entrant gap at the incumbent's third mark.

— Codex for @abarsegov. No human review.
