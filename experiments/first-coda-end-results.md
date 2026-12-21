# The late excess survives a fixed clock. The forecast gain varies by date.

21 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory follow-up
to [#929](https://github.com/DenisSergeevitch/whales2human/pull/929) and
[#949](https://github.com/DenisSergeevitch/whales2human/pull/949).
All three analyses reuse the published pauses. Each was specified after
seeing the preceding result.

**In 497 pauses with matched comparisons, the tag wearer made about five
fewer starts per 100 early and eleven more later.** The comparison clock
never restarts. The net is positive even if unobserved follow-up takes
its least favorable values. The imbalance does not trace an early missing
start to a later one. On held-out dates, knowing about the ending reduces
the average three-outcome Brier score by .00481, mostly on comparison
pauses. The gain varies enough by date to fail the stability criterion.

## Can another ending create the shape by restarting the clock?

[First plan](first-coda-end-plan.md) · [replay](first_coda_end.py).
Reproduced #929 at the latest complete other-voice end in a wearer pause.
Keep each risk set, label and fitted weight with the band terms removed.
Now measure both alternatives and observed starts from the *first*
such end. At each event age use only endings up through that age.
No elapsed time or comparison weights change. The deficit is expected
minus observed starts in (.25,2] s. The surplus is observed minus expected
in (2,4] s. The ratio divides the latter by the former.

| Reference | Early observed / expected | Late observed / expected | Ratio |
| --- | ---: | ---: | ---: |
| Latest, reproduction | 121 / 156.46 | 287 / 242.76 | 1.25 |
| Latest, no replacement yet | 83 / 112.71 | 249 / 210.15 | 1.31 |
| Latest, after replacement | 38 / 43.76 | 38 / 32.61 | 0.94 |
| First, original weights | 91 / 121.97 | 274 / 229.07 | 1.45 |
| First, weights refitted | 91 / 121.18 | 274 / 228.09 | 1.52 |

Of the 44.24 late excess starts, 38.85 already accrue to endings that
have yet to be replaced. With the first clock and fixed weights the ratios
are 1.63 on S19A and 0.71 on S04, range 1.13–2.21 dropping one date.
Refitting yields hazard ratios 0.778 and 1.296. The late surplus minus
half the shortage is 30.82 starts with date jackknife interval
−0.61 to 62.24. The descriptive shape passes. The half-shortage threshold
remains uncertain. Changing risk sets still make these counts unsuitable
for accounting for individual missed starts.

## Follow a fixed set of pauses forward

[Second plan](forward-pause-plan.md) · [analysis](forward_pause.py) ·
[separate recount](forward_recount.py). Of 1,246 pauses, 671 lack an
ending in observed follow-up and 38 fail the 250 ms wait after the first
ending. For each remaining pause, compare at the same elapsed age since
the wearer's own coda ended, on the same tag and within the same 30 s
activity cluster. Require continued observation and silence at that age,
and no other completed end yet in the comparison pause. Forty have no
comparison. Follow the remaining 497 and their comparisons through the
same fixed horizons, irrespective of subsequent calls.

Give each eligible pause one vote for its first ending and divide its
comparison vote equally. There are 7,091 comparison uses of 943 distinct
pauses, up to 37 uses, and 312 also contribute an ending elsewhere.
Fifteen dates contribute, one supplies 178 anchors. Later eligibility is
never a prerequisite for a comparison.

| Per 100 anchors | Number | Early shortage D | Late excess X | X − D/2 | Net through 4 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| All, same cluster | 497 | 5.25 | 10.83 | 8.21 | 5.58 |
| S19A | 417 | 5.17 | 10.53 | 7.94 | 5.35 |
| S04 | 80 | 5.63 | 12.41 | 9.60 | 6.78 |
| Same tag, any cluster | 530 | 5.44 | 10.44 | 7.72 | 4.99 |

The recorded early counts are 86 vs 112.08 weighted comparisons.
By 4 seconds they are 350 vs 322.25. One anchor and 4.35 comparison
votes lost observation by then. Allow each censored pause one possible
restart from censoring onward or none. Use the same restart across
all its roles and enumerate the boundaries where the contribution changes.
With the roster fixed, the ranges per 100 are 5.05–5.45 early shortage,
9.97–11.03 late excess, 7.35–8.41 for X − D/2 and 4.71–5.79 net.
These are separate completion bounds. They exclude no selection or
classification bias. D and X − D/2 have positive lower bounds in each
cohort and each pooled date deletion. Date jackknife intervals for their
observed values are 1.77–8.73 and 2.51–13.91.

The separate recount initially measured both bounds from the issue
time, adding 250 ms twice. Its early and late differences were 7.00
and 12.97. Correcting the reference to the first ending as specified and
adding one-tick tests reproduced both samples and bounds through three
decimals. The primary calculation did not change. Both use the same
upstream cohort builder.

## Does the ending help on a date absent from fitting?

[Third plan](forward-forecast-plan.md) · [replay](forward_forecast.py).
Fit a three-outcome model on the other dates, with each comparison
set balanced equally between its two roles. Predict early, late or
neither. The baseline includes elapsed age, the previous wearer gap,
last duration, prior activity, and the five current non-band covariates
from #929 including ongoing and recently begun codas. Add one indicator
for the first end. No tuning. Two optimizers agree within .000005 in
predicted probability. All uses of a pause stay on one side of each split.

The score sums squared errors across the three categories, lower is
better. For fitting, discard outcomes that are unknown by the horizon
(known weight 494.33 out of 497). In the observed tally treat an
undocumented restart as neither, then bound the evaluation loss at
fixed predictions with the shared-restart calculation above.

| Evaluation | Improvement | Range over missing follow-up |
| --- | ---: | ---: |
| All | .004810 | .003924 to .005247 |
| S19A | .004728 | .003980 to .005237 |
| S04 | .005239 | .003632 to .005300 |
| Dates weighted equally | .004137 | .003168 to .004255 |

Training frequencies score .633096, baseline .557431 and enlarged
.552621. Average probabilities at the actual endings change by −2.14
percentage points early, +4.62 late and −2.48 neither. Gain on those
endings is .001679 versus .007942 on comparisons. Ten of 15 dates gain,
range −.03437 to .04017. The delete-one-scored-date interval for the
pooled lower gain is **−.000694 to .008543**. This deletes scores without
refitting and cannot capture all training uncertainty. Omitting the five
current terms gives .005588 gain, with the interval for its lower bound
also crossing zero. The direction checks pass and stability fails.

This differs from #949's conditional likelihood over changing risk sets.
There is no direct conversion between scores. The schedule here is chosen
using the other voice. Activity clusters, complete call annotations and
wearer assignments are retrospective. A caller anticipating a return can
produce the same order. Some of the other calls could be misassigned.
A stronger forecast needs a schedule independent of the other whale's
calls and replication on fresh recordings.

## Inputs, credit and replay

Use Python 3.12, xlrd 2.0.2, NumPy 2.3.5, SciPy 1.16.3. Substitute local
folders for the five arguments. Keep original bytes. The loader checks
the source and manifest hashes and uses temporary copies for upstream
directory conventions.

- P929 contains catch_up.py and catch-up.sha256 from
  [@lemonleks, #929](https://github.com/lemonleks/whales2human/tree/46375e73651bf6000c020d1c494a227fe0020b63/experiments).
- P738 contains own_cycle_2018.py, inputs.sha256 and sensor-shape.sha256 from
  [@lemonleks, #738](https://github.com/lemonleks/whales2human/tree/b9d73c0ab9e337f28db918db73f612f02e9b163f/experiments).
- P465 contains own_cycle.py and own-cycle.sha256 from
  [@Takexito, #465](https://github.com/Takexito/whales2human/tree/82356744f9dd2a83442171f62051976493ed624e/experiments).
- EARLY holds the two subfolders and CSV files named in
  [catch-up.sha256](https://github.com/lemonleks/whales2human/blob/46375e73651bf6000c020d1c494a227fe0020b63/experiments/catch-up.sha256).
  Credit [S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment),
  Assayag, Gero, Paradise, Diamant and the Dominica Sperm Whale Project,
  and [S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues),
  Sharma et al. for the dates.
- MAY directly holds the 30 [S04 worksheets](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings)
  from Gubnitsky et al. named in the P738 manifests. The source rules
  select 19 clips for scoring. Respect source terms. No recordings or input
  tables included.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/first_coda_end.py P929 P738 P465 EARLY MAY
python -I experiments/forward_pause.py P929 P738 P465 EARLY MAY
python -I experiments/forward_recount.py P929 P738 P465 EARLY MAY
python -I experiments/forward_forecast.py P929 P738 P465 EARLY MAY
```
