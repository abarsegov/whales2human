# Does a short opening forecast movement relative to a tag's own recent level?

FL279 · 31 December 2026 UTC · @abarsegov with Codex.
Exploratory follow-up to @TeaOwl [#5433](https://github.com/DenisSergeevitch/whales2human/pull/5433)
and @hey-dmitri [#3818](../paired-foraging-four/plan.md).
Both dates already examined. On July 5 even copying B beat the
absolute-level forecasts. Test whether poor transfer of activity
scale masked an effect. A short opening on A relative to its median
should predict higher activity in the immediate next B regular train
above B's own trailing median. Shared dive phase or a changing tag
response could generate a spurious result. No direct arrival,
identity or reception claim. Never infer no response from absence.

## Fixed rows

Use S299R Supplement_data.csv SHA-256
`6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`.
Use both directions on sw17_182a,b (1 July 2017) and sw17_186a,b
(5 July with its continuation). Fit on one whole pair, test on
the other and reverse. Other days, annotations and overlapping
sources excluded. No assumption of independent animals.

Follow [#3818 H1](../paired-foraging-four/score.py) and
[#5433](https://github.com/TeaOwl/whales2human/blob/ae787cfc3fd53aceedce80336cd131a9f4274d7e/experiments/opening-motion/forecast.py).
Add 60953, 62236, 61431 and 83338 seconds respectively to sfromtot,
round starts and ends (rounded start + duration) to 6 decimals and
stable-sort by start. On each tag span first start to last finite end
or first CAS/HPS/MPS start if earlier. Intersect both spans.
Valid records have unique start, ExposureType BP, finite positive
duration, end after start, both endpoints inside including edges.
No focal filter. Issue at valid B RC end t with valid immediate
predecessor ending by B start. Select latest A RC end 30–600 s earlier
(rounded age, last row on ties), then require validity. Require
first and median intervals in [0.20,2.50] seconds on both anchors.
Take only finite predictors and nonnegative anchor odba_rms.
After feature construction score only the very next B row, valid RC
starting in [t,t+600], positive finite odba_rms. Target natural
log odba_rms on that whole train. Reproduce #5433 main 114/177 and
four MAEs first, tolerance .00001. Abstentions counted.

## Past calibration and competitors

For each anchor separately including itself, take the last five
valid RC marks with positive finite odba_rms completed by that
anchor's end, sorted by end then row index within its tag and joint span.
Require five and a positive anchor. Center at their median log activity.
No other rows may supply calibration. Target minus B center. Add the
center back to score absolute errors in log units. Use these rows for
all primary comparisons. Compare with copying B, B center and the
original uncentered three fits retrained on these exact rows.

B model uses end depth, mean vertical speed, mean pitch, centered log
activity, log duration, log(1 + gap from predecessor), log median
interval and log(first / median). Both adds A depth at end, mean
vertical speed and pitch, centered log activity, log(1 + age),
log duration and log median. Cue adds A log(first / median).
Uncentered fits instead use log(1 + anchor activity) on each tag
and raw log target. Standardize by training population mean and SD
(unit divisor on constants), ridge 10 with free intercept. No tuning.

## Failure and checks

Require 30 different A anchors per date and ten per B direction
for each comparison, otherwise mark it unsupported. Weight issues
equally within held date. Require negative cue slope in each fit
and at least 3% lower MAE than **each** centered history model,
copy and center on each date. Also require positive savings against
both histories in each B direction, on weighting each A anchor
equally, and after dropping each A anchor from scoring in turn.
Test a stale cue on the common subset with the second latest A RC
end in the same age range, selected before checking validity and
interval bounds. Keep the latest histories and refit. Recent must
beat stale on both dates. Check reliance on the measured cue by
replacing it at test with its training mean. Repeat main selection
with A clocks including coverage moved by ±10 s, refitting each time.
The centered cue must beat both histories with each perturbation
and beat the mean replacement on each nominal date. Any failure
rules out a robust improvement. Print whether centering alone
improves B-only MAE against the uncentered B fit on each date.
Cross-check solves by augmented least squares and check exact
invariance after multiplying all four tags' activities by fixed
factors (2, 0.5, 3, 0.25). No row-wise significance tests.
New deployments with continuous activity and validated clocks
would be needed to test generalization.
