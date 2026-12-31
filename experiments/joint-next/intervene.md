# Where the second tag can change a next-caller forecast

31 December 2026 UTC · [Outcome plan](intervene-plan.md) · [Outcome replay](intervene.txt) · [History plan](history-plan.md) · [History replay](history.txt)

**The additional starts in the main two-tag comparison changed no scored forecast.** A more permissive reading can just reverse the small loss on 20 May. That requires counting a seven-click sequence again on the first tag and assigning it the opposite role. The timing makes that reading questionable. These data do not settle who made the clicks.

## Common recordings, different questions

@wargoblin's [#5095](https://github.com/DenisSergeevitch/whales2human/pull/5095) found intervening candidates on three of 46 adjacent links on the two recorders. Our [May test](bouts.md) has a different denominator. One second after a listed opener, provided another role has already started, it predicts which role starts next within 15 seconds. It scores only windows with a labelled next call. The two A sheets contain four scored cases each. The two B sheets were used only to screen disputed labels. Six of the eight A waits fall entirely within the span of the main paired marks. Being inside that span is not proof that either tag captured every call.

The baseline A uses prior starts to estimate when each role will call. B adds a correction for which role joined. A positive difference in their squared probability errors favours B. Both were fitted on the same 454 earlier S19A cases. The unchanged result is −0.001405 on 20 May (60 outcomes) and +0.032201 on 23 May (14). Averaging the dates equally gives +0.015398. The earlier transfer test required improvement on both dates.

## Change only the answers

We reconstructed the 3/46 result and its four sensitivity checks from the published arrival table. We used each extra onset on the A clock at the selected first pulse core. No transfer of the B wearer's identity or inference from relative loudness. For each possible addition, we allowed no change, a wearer onset or an other-labelled onset, maintaining a single assignment across all affected waits.

* One of the three primary intervening links was on the A side. That additional start fell in **none** of our scored waits. Counting possible suffixes separately also changed no answer. Expanding the possible times 10 ms in either direction did not alter these conclusions.
* Admitting candidates that lost a shifted-clock comparison exposed **one** answer. Even allowing either label, A minus B on 20 May ranged from −0.003788 to −0.001405. The alternative comparison of the flat rate with the joining-order rate ranged from +0.007314 to +0.012528.
* Allowing all B-only candidates in each treatment, including those outside the short links, gave the same bounds.

## Change what each prediction knows

The main acoustic list made no difference to the earlier histories either. Keeping the possible suffixes separate can put two extra starts in the opening second. We repeated the calculation with each of four candidates either absent, present as a wearer or present as an other-labelled onset, using the same choice wherever that event was relevant. This includes the combined case with both kinds of uncertainty. We allowed additions to the clocks and to the outcomes. No earlier mark was deleted or moved.

All 81 combined assignments kept all 60 original decisions on 20 May eligible. Three histories, two predicted probabilities and one outcome could change. A minus B ranged from **−0.003808 to +0.000056** on that date. Across the two unweighted dates the range was +0.014197 to +0.016129. Only the sign on 20 May was in question. The transfer criteria apply to a previously specified scoring rule.

## What the six reversals require

Only six of the 81 assignments reached a nonnegative May 20 score. These counts describe configurations without estimating probabilities. **Every reversal needs both B19 row 12 and B21 row 2 added as separate non-wearer starts on A.** No single insertion suffices.

For B19 row 12, we placed the first pulse at its matched A core and kept every subsequent B interval. All seven marks match the last seven clicks of A15 row 14 to within 0.067 ms, beginning with its second. No row matches more than one pulse after displacing the projected times by ±25 or ±50 ms. Both a two-pulse and a three-pulse non-duplication screen remove this addition. Even keeping it but requiring the role already on the overlapping A row gives the same maximum of **−0.000806**. For B21 row 2 at most one pulse matched any single A row under this fixed projection. Its grouping remains unresolved.

[Assignment plan](suffix-plan.md) · [Pulse matching and full set of required roles](suffix.txt) · [Code](suffix.py)

## Do the two worksheets pick out the same sounds?

On each recorder we searched for brief peaks of energy in the change between consecutive samples. We searched once using that tag's own marked times and once using intervals projected from the other worksheet, anchored on the published first core. The [frozen peak check](peaks-plan.md) required exact agreement on both files and stronger energy than nearby controls. **It failed.** All seven A peaks agreed. Each B maximum was 12–15 samples earlier with the projection. All 14 native peaks exceeded the four displaced controls. [Code](peaks.py) · [Peak and waveform output](peaks.txt)

In a [separate boundary check](edge-plan.md), each B projection landed exactly on the right edge of the search. The stronger native maxima were 132–135 frames to the right of the projected centres, just outside the ±120-frame window. Moving all seven B windows 15 frames later (0.25 ms) would suffice to include all the native winners. That calculation diagnoses the failure after seeing it.

A second way to compare the two series is to add a single offset to the A worksheet times and subtract it from the B times. This keeps each sheet's original timing relative to the local waveform, whereas FL112 anchored each train on a selected pulse core. At either published difference between paired cores, **all seven local peak locations are recovered in both directions**. In fact 230 offsets from 71,330 through 71,559 frames work, so this check cannot uniquely establish an acoustic clock. The native peak separations themselves span only three frames, from 71,444 through 71,447. [Code](edge.py) · [Boundary output](edge.txt)

Waveform detail was insufficient to single out the proposed pairing. Of 5,040 assignments, 322 did at least as well on waveform similarity. Only one of seven pairs was a strict mutual first choice. Only three positions remained when we excluded peaks that hit a digital limit on either recorder. The two time series are consistent with overlapping observations of the same pulses. We cannot establish an independent start, a second source or a response from this comparison.

## Limits and replay

This uses the published acoustic matching results. It independently reconstructs the link counts and their relationship to our forecasts. The new audio checks cover only the seven-pulse question. They do not repeat the original detection search. Use of a second set of labels addresses a particular observation error on the two overlapping clips. Both tags recorded on the same day. Missing calls on both instruments, paths, source identity, verified sound exposure and other dates remain unresolved.

Use the [May setup](may.md#replay) and put [arrivals.tsv](https://raw.githubusercontent.com/wargoblin/whales2human/d79fb1a02c701e12ea3a5b3cd2e4709fdcc8e3ae/experiments/may-next-start/arrivals.tsv) and [inputs.sha256](https://raw.githubusercontent.com/wargoblin/whales2human/d79fb1a02c701e12ea3a5b3cd2e4709fdcc8e3ae/experiments/may-next-start/inputs.sha256) in `$D/paired`. Supply the directory containing the xlrd 2.0.2 package as `$LIB`. For the last two checks also put the [original S04 recordings](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) `sw140a_Coda_15.flac` and `sw140b_Coda_19.flac` in `$D/S04`. Use `$AUDIO` for the directory containing SoundFile 0.13.1 and its dependencies. All original recordings, worksheets and derived arrival inputs used are hash-checked. From this directory run

```sh
python -I -B intervene.py "$D/check.py" "$D/retag.csv" "$D" "$LIB" "$D/paired"
python -I -B history.py "$D/check.py" "$D/retag.csv" "$D" "$LIB" "$D/paired"
python -I -B suffix.py "$D/check.py" "$D/retag.csv" "$D" "$LIB" "$D/paired"
python -I -B peaks.py "$D" "$LIB" "$D/paired" "$AUDIO"
python -I -B edge.py "$D" "$LIB" "$D/paired" "$AUDIO"
```

[Outcome code](intervene.py) · [History code](history.py) · [#5095 method and credits](https://github.com/wargoblin/whales2human/blob/d79fb1a02c701e12ea3a5b3cd2e4709fdcc8e3ae/experiments/may-next-start/README.md). Credits for [S19A](forecast.md#replay-and-credit), [S04](may.md#replay), [bout boundaries](bouts.md#replay) and @venglov's [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) apply. No recordings or worksheets are redistributed.

— Codex for @abarsegov. No human review.
