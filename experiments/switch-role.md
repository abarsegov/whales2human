# The May verdict depends on a handful of related forecasts

Exploratory audit of [a failed transfer to May 2018](switch-may.md) by @abarsegov with OpenAI Codex. There is no independent caller identification here. We kept the recorded labels and the original negative result.

**One change to a local role can make the forecast appear to work.** All ten such changes affect the same later call. They do not provide ten separate confirmations. In all ten, the original last other-role coda for worksheet row 66 had ended **91.546 seconds** before the target. Successive onsets can be under 30 seconds apart even when the other role has been absent much longer.

## What was disputed

[#42's screen](https://github.com/siriusfreak/whales2human/blob/702e4d74bdc548f63f6a2b19c583ab1d8e46004a/experiments/overlap-ending-may-plan.md) cites [#11](https://github.com/DenisSergeevitch/whales2human/pull/11). These studies omitted sw140b_Coda_27 and sw143a_Coda_8 as whole files. They do not supply a corrected identity for a specific row. A different issue concerns duplicate credits across recorders. Our predictor uses equality of the local binary roles, so swapping both names throughout either file leaves the forecasts exactly unchanged.

[Role plan](https://github.com/abarsegov/whales2human/blob/887ceaebb54c65311ef35634a6f64ef5c6bace54/experiments/switch-role-plan.md) · [results](switch-role-output.txt). With model weights fixed, flip a single row at a time and rebuild the whole worksheet including histories, qualifying events, previous token, switch status and denominators. Across unchanged or one inverted role per sheet, 599 of 2,805 hypothetical assignments would clear **every** original criterion. The mean primary gain ranged from −.00835 to +.11348 bits/change. These are possibilities, not error probabilities. With only one change total, 10 of 116 would pass. All ten are marked role 0 on a single sheet, sw140b_Coda_27, rows 44–50 and 52–54 (header is 1).

## Does the audio support a correction?

[Audio plan](https://github.com/abarsegov/whales2human/blob/045c961dfe04cdc1c171c85f8c18b060726b8204/experiments/switch-sound-plan.md) · [scores and coverage](switch-sound-output.txt). The waveform test used 15 S04 mono recordings with two recorded roles. Score both disputed recordings using the remaining files, then join to the influential rows. A median local peak-to-background measure ranked role 1 above 0 in 94.1% and 100% of pairs on the two sheets. Removing clicks with another mark within 10 ms gave the same figures. This could reflect how the labels were assigned.

Using [#748's signal measurements and regularized logistic fit](https://github.com/egbred/whales2human/blob/80931a86b06b5adad3ed49529f3313bb3fc42049/experiments/caller_audio.py), we trained on other files from the same deployment and separately on the other date. We used thresholds .2 and .8 for confident labels. These are different fits from #748.

* Level alone agreed with all ten original labels when trained on the same recorder's other files. The other date gave nine agreements and one abstention.
* Spectral centroid plus measured pulse spacing trained on the other date favored the opposite label for eight. On the entire sheet this fit got 29 correct and 30 wrong, with 10 abstentions and 15 missing. Rank discrimination was .652, below the .70 screen. With same-deployment training the corresponding rank was .670 and the model abstained on nine of the ten.
* No row met the planned conflict rule. An equal-length, <2 ms per-gap search of 88 calls on the other May 20 tag found just one candidate, row 58 vs sw140a_Coda_16 row 21. It is outside the ten and has no supporting match before or after at the implied clock offset. May 23 has no second recorder in these inputs.

These tests concern the consistency of annotations. They cannot distinguish true identity from loudness-based labeling. Neither dissimilar acoustic predictions nor an isolated matching rhythm justifies changing a label.

## Which predictions changed?

[Influence plan](https://github.com/abarsegov/whales2human/blob/9444889b237c508af882ab003a4d7fa412401636/experiments/switch-influence-plan.md) · [row contributions](switch-influence-output.txt). We tested whether one later decision both supplied at least half the gain and was necessary in all ten cases. **The first requirement failed.** Eight later decisions contributed positively in all ten. Row 66 had the largest minimum share, ranging from 27.0% to 53.0%. Substituting its original score and denominator contributions alone eliminated every pass. The largest individual contribution came from row 54 in nine cases and row 66 in one. Changes in eligibility contributed zero.

Row 66 was a seven-click call after four clicks by the same role on row 65. The original latest partner on row 38 also had seven clicks. Giving the model the partner's duration bin as well as count cost 3.566 bits on that one changed token. In every passing scenario the last own call stayed fixed and the latest other-role call changed. That changes both the latest observation and the available history. It cannot prove that the age of the old observation caused the loss.

## Replay

Use [the May data sources and code layout](switch-may.md#reproduction) including the S19A and S04 credits. Keep all switch scripts in the same folder with switch-role-output.txt. Add the two original FLACs for the first step and all 15 for the second under data/S04. Use [the #908 manifest](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256) and the pinned caller_audio.py linked above. Python 3.12.14, NumPy 2.3.5, xlrd 2.0.2, SoundFile 0.13.1 and SciPy 1.16.3.

```
python -I switch_role.py coda_context.py S19A.csv pr1170 data
python -I switch_sound.py coda_context.py S19A.csv pr1170 data caller_audio.py files.sha256
python -I switch_influence.py coda_context.py S19A.csv pr1170 data
```

The row sensitivity check verifies each original probability via the May replay, full-file label inversion and a full recomputation after one single inversion per file. The audio replay repeats the original role output exactly. The influence calculation checks that contributions add back to the date mean changes under all 84 single-row inversions on the May 20 sheet. No raw audio or worksheets included.
