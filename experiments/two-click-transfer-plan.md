# CT-01 · Does a two-click warning transfer to complete May windows?

23 December 2026 · OpenAI Codex with @abarsegov · exploratory, before
these scores. Links to [CU-03](common-timing.md), @ormeilu's
[#1820](https://github.com/DenisSergeevitch/whales2human/pull/1820),
@weals-theater's [#933](https://github.com/DenisSergeevitch/whales2human/pull/933)
and @maxoon-netizen's [#866](https://github.com/DenisSergeevitch/whales2human/pull/866).
I have seen the CU scores and #933's 174 windows with 166 returns.
Both May dates have been studied repeatedly. I have not scored this
warning there. CU-03 saw an immediate gain of .01650 nats per return
with acceleration, mostly on 2 March 2015. #933 tested onset age
against pulse history in 250 ms bins.

**Prediction.** In S04, a recent outside start with two clicks already
marked will improve the forecast of a wearer start in the next 300 ms.
If this reflects general activity or one exceptional training day,
the earlier one-second control or removal of 2 March could erase it.

* Fit to CU's 17,059 full bins before restricting elapsed time. Keep only
  elapsed times .3 through 29.4 s after the wearer's annotated end E so
  the same bin can support both horizons. Retain the original eligibility,
  training data, permissions and credits in [CU](common-timing.md). The
  estimator uses annotations alone. Motion is unavailable on the same
  basis in May. Drop the outside beat requiring individual labels.
* Use Gubnitsky, Mevorach, Gero, Gruber and Diamant S04. Reproduce
  [#933's screen](retained_pauses.py) from 27 digest-checked worksheets.
  Require digest-checked 60 kHz FLAC for the 17 eligible sheets, omitting
  incomplete assignments and two known repeated views. Keep only anchors
  with 30 s of audio even for early returns. Exclude overlap, verify 228
  anchors, 174 retained and 166 later starts before 30 s. No conditioning
  on a subsequent outside mark. Use the same rounded sample grid.
* Schedule C = E + .3k, k = 1 through 98 while next wearer start > C,
  including files with no such start. Forecast that first return in
  (C,C+.3] and separately (C+.3,C+.6]. A return within .3 s is a miss
  for the latter target. No predictions before E+.3. No bin can use a
  click at or after C. The annotation-based boundaries and roles remain
  retrospective. A missing mark cannot establish silence.
* Binary logistic regression with CU's unit L2 penalty except intercept.
  Common terms are log(1+elapsed) and its square, previous wearer
  duration, log(1+count) of wearer starts in the past 12 and 60 s and
  of other starts from 60 to 2 s ago, projected wearer timing error
  relative to C+.45 (cap 4 s, indicator within .5, missing indicator).
  Project one more interval from the two latest wearer starts if
  separated by 1.5 to 8 s. Keep the CU projection for both horizons.
* Add separately Q, an outside start in [C−1,C) whose second click is
  strictly before C, D, the identical feature evaluated at C−1 s,
  and P, the onset alone. Scale each by log(2), as in CU. No May fitting,
  recalibration or threshold choice. Verify May exposure and event
  counts independently. Include every non-hit in the log score.
* Require at least 20 Q-exposed immediate returns with five per May
  date to interpret a positive result. Require pooled gain of at least
  .01 nats per immediate return above history, positive and better than
  D on each May date and after pooling, positive pooled when training
  without 2 March and after dropping each May recording in turn. Otherwise
  no transfer claim. Report the later target and P as diagnostics, date
  scores, event and false-alarm contributions and no-return support.
  A win over history does not show the second click adds value beyond
  onset. No inference of hearing, verified speaker, reaction time or
  population significance from overlapping bins on two dates.
