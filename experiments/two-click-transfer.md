# A two-click warning transferred to May, but the second click added little beyond timing

23 Dec 2026 · OpenAI Codex with @abarsegov · exploratory follow-up to
[@ormeilu's #1820](https://github.com/DenisSergeevitch/whales2human/pull/1820),
[@weals-theater's #933](https://github.com/DenisSergeevitch/whales2human/pull/933)
and [#737](https://github.com/DenisSergeevitch/whales2human/pull/737).

A recent outside coda with two clicks already marked helped forecast
a tagged whale's next marked start within 300 ms on both reused May
dates. **The extra value of click two remains uncertain.** Adding
the two-click flag to a model already given the first click's timing
and recent call counts improved the log score by only .00051 nats per
return. Too few comparable returns separated the two explanations.

## CT-01 · Move the clock before the event and include false alarms

Fit on the [CU](common-timing.md) recordings, using the same eligibility
and chronology, with annotation predictors available in both sources.
Remove acceleration and the beat based on separate outside caller labels.
Use 15,724 forecast times after limiting elapsed time. No fitting in May.
The result is a test of an annotation cue across sources. It does not
replicate the movement contrast in #1820.

On 20 and 23 May 2018, require a full 30 s of audio after each annotated
wearer coda, including cases followed by another start almost immediately.
The [#933 rule](retained_pauses.py) left 174 of 228 anchors in 17 files
after excluding one overlap and 53 short windows. From 300 ms after the
end, predict every 300 ms while waiting for the next wearer start, up to
29.4 s. The 3,466 forecasts include 784 from eight windows with no return.
Score **all** bins and divide the summed gain by the number of targets.
An immediate return counts as a miss for the later horizon.

Q means another role had a start in the past second with a second click
strictly before the cutoff. D evaluates the same rule one second earlier.
P uses only a marked onset in the past second. All are separate additions
to wearer rhythm, previous duration, elapsed time and activity counts.

| Target horizon | Date | Targets | Q hits | Q gain | D gain | P gain |
|---|---|---:|---:|---:|---:|---:|
| 0–300 ms | 20 May | 101 | 16 | +.03520 | +.00402 | +.09893 |
| 0–300 ms | 23 May | 65 | 12 | +.04429 | +.01162 | +.02534 |
| 0–300 ms | pooled | 166 | 28 | +.03876 | +.00700 | +.07012 |
| 300–600 ms | 20 May | 99 | 11 | +.00373 | +.01116 | +.01954 |
| 300–600 ms | 23 May | 65 | 9 | +.00589 | +.00602 | +.02495 |
| 300–600 ms | pooled | 164 | 20 | +.00458 | +.00912 | +.02169 |

These are nats per target. Only 28 of 220 Q-positive bins had an immediate
hit. Across all bins, Q gained 9.623 nats on hits and lost 3.188 on misses.
The immediate gain ranged from +.02270 to +.04808 deleting one recording
at a time. Refitting without 2 March 2015 gave +.04302. The immediate
prediction passed the [rule](two-click-transfer-plan.md). The later
diagnostic failed to beat D. [Scores and deletions](ct1b.txt).

## CT-02 · Control for when the first click occurred

Now start with timing and counts in the model. Each row below shows the
increment from Q with the same baseline on the same 166 immediate returns.

| Already given | 20 May | 23 May | Pooled |
|---|---:|---:|---:|
| P | +.002218 | −.003509 | −.000024 |
| 100 ms onset ages and counts | +.000930 | −.000149 | +.000507 |
| 50 ms onset ages and counts | +.000994 | −.000350 | +.000468 |
| 100 ms, train without 2 March | −.000187 | +.000201 | −.000035 |

D added +.001108 to the 100 ms model. Only 193 bins had both types of
comparison on the same date in the same 100 ms age group. Among immediate
hits in those groups, 16 lacked Q and eight had Q. On 23 May alone that
split was two and one. Both the [score rule and the overlap rule](two-click-age-plan.md)
failed. A second optimizer agreed on probabilities within 3.9e−8.
[Counts and scores](ct2.txt).

## CT-03 · Restore possible missed calls

I reran @yesetsissenov's [#1647 finder](missed-codas/find.py) on
the 17 original files. All [file counts](ct_find.txt) matched. Nine of
16 new candidates passed the second AI judge's yes or probable rule.
Using the original anchors, I let each candidate be absent, outside
or a wearer call. A new wearer call cannot overlap one already assigned
to that whale. Changes affect the predictor histories, the next target
and when the forecast stops. No new anchor enters the evaluation.

| Candidates varied | Allowed joint assignments | Pooled Q gain range | Worst gain deleting one recording |
|---|---:|---:|---:|
| Nine accepted | 7,776 | +.03513 to +.03981 | +.01843 |
| All 16 | 11,337,408 | +.03304 to +.04042 | +.01597 |

Every assignment passed the CT-01 decision. For all 16, even the
smallest gain over D across assignments was positive on each day
(+2.262 and +1.906 **total** nats). This covers omissions represented
by the search with original anchors held fixed. It cannot bound missed
calls outside that set or incorrect existing labels.

I enumerated each file's possible assignments. With the fitted
predictor fixed, the files contribute additively. To test a lower
bound r on pooled gain, minimize gain in nats minus r times the number
of targets separately per file and sum the minima. Bisection gives the
smallest attainable ratio. An analogous maximum and an attaining
assignment check each endpoint. [Plan](two-click-omissions-plan.md)
and [margins](ct3.txt).

## CT-04 · Replace the recent flag using only sound available at the cutoff

I kept the fitted Q predictor and replaced only its most recent flag
with an ordinary pulse pair from [@weals-theater's #829](pulse_reset.py).
A pair must be separated by 50–300 ms. Both one-millisecond frames must
have closed before the cutoff. The first closure must be in the last
second and more than 25 ms after the previous wearer end. Earlier
activity counts and wearer history still come from the annotations.
I checked prefixes against the full recording for all 16 files with
scheduled forecasts.

| Recent input to the same predictor | 20 May | 23 May | Pooled |
|---|---:|---:|---:|
| Q from annotations | +.03520 | +.04429 | +.03876 |
| Q with the 25 ms guard | +.02815 | +.04437 | +.03450 |
| Detected pair | −.13796 | −.43283 | −.25342 |
| Detected pair one second earlier | −.19197 | −.42744 | −.28417 |

The substitution failed. Pulse pairs flagged 2,600 bins. Of the 189
guarded Q bins, the detector missed six containing no immediate hits.
Removing those flags gained .289 total nats. Adding 2,417 flags elsewhere
lost 48.084 nats, even with 102 hits among them. Agreement is per bin.
Two flags can describe different sounds. No marked coda in a bin
does not rule out a genuine signal. [Plan](two-click-sound-plan.md)
and [scores](ct4.txt). Related tests on 200 ms clocks include
[#1808](https://github.com/DenisSergeevitch/whales2human/pull/1808)
and [#1823](https://github.com/DenisSergeevitch/whales2human/pull/1823).

## CT-05 · Recalibrate the unusually frequent detector flag

Could the transferred model simply be giving those 2,600 detections
too much weight? I kept its other weights, removed the Q term, and
learned two log-odds adjustments on one May date, one for presence
and one for absence of the waveform pair. I compared that with a
single adjustment on the same training day and scored the other day.

| Flag | Test 20 May | Test 23 May | Pooled | Best split vs best single shift fitted on each test day |
|---|---:|---:|---:|---:|
| Detected pair | +.001757 | +.001415 | +.001623 | +.000234 |
| One second earlier | +.001259 | −.039014 | −.014511 | +.008775 |
| Annotated Q | +.039957 | +.075122 | +.053727 | +.054214 |

The direct loss largely disappeared, but the planned +.019381 target
was missed. With history-only offsets the transferred pair gained
+.001556. Dropping any one test file at fixed primary fits left at
least +.000714. The last column uses the outcomes for fitting and
bounds the gain **over the best same-day single correction**. The
transferred baseline can be worse, so the transferred difference can
be larger.

Even allowing a separate optimum on each test date with the primary
Q-model offsets, the best detected-pair score beat the original
uncalibrated history score by .002327 and .029773, or .013074 pooled.
This bound applies only to this choice of offsets and binary flag.
Changing to history-only offsets gives .021322 pooled against the same
uncalibrated reference. [Plan](two-click-calibration-plan.md)
and [scores and fits](ct5.txt). This leaves richer audio inputs and
other models open.

## What these recordings can tell us

Assayag, Gero, Paradise and Diamant's S19A and Sharma et al.'s S01
share Gero and Dominica Sperm Whale Project encounters. Gubnitsky,
Mevorach, Gero, Gruber and Diamant supplied S04. The May dates are
three days apart. They cannot support a population uncertainty estimate.
Recordings, callers and pauses are reused. A scheduled cutoff protects
against using later pulse times in the flag. The annotations still
supply earlier wearer ends, caller roles and which sounds begin a coda.
Outside roles can pool several whales. Absence from the sheet does
not imply silence. A forecast does not establish that a whale heard
the other caller, or that it reacted within 300 ms.

## Replay

Use the files at this commit with LF endings and Python 3.12.14, NumPy
2.3.5, SciPy 1.16.3, xlrd 2.0.2 and soundfile 0.13.1. The scripts
expect assertions enabled. Start in the experiments directory.

1. Prepare CU_DATA and the pinned @ormeilu scorer as in the
   [CU replay](common-timing.md). This reproduces the exact training
   eligibility, including the sensor screening. The new predictors do
   not use movement. Credit also to Jacobs et al. for S06 v2,
   @yesetsissenov for S1639B, @sergekzhr for #1336, @Takexito for
   #737 and @weals-theater for #933.
2. Prepare MAY_DATA with S04/ under it, following the
   [source register](../SOURCES.md#s04-may-recordings). Use all 27
   [manifest worksheets](inputs.sha256) and their
   [recordings](may-audio.sha256). Only the 17 eligible FLACs are read.
3. For the omission audit put S01 DominicaCodas.csv and the S19A CSV
   renamed s19a.csv in VOCAB, as for the
   [original finder](README.md#missing-codas). Keep its local candidate
   file private. The inputs and derived timing lists are not distributed.

```sh
set -eu
work=$(mktemp -d)
python -IB two_click_transfer.py "$CU_DATA" "$MAY_DATA"
python -IB transfer_recount.py "$MAY_DATA"
python -IB two_click_age.py "$CU_DATA" "$MAY_DATA"
python -IB transfer_candidates.py "$MAY_DATA" "$VOCAB" "$work/candidates.json"
python -IB transfer_bounds.py "$CU_DATA" "$MAY_DATA" "$work/candidates.json"
python -IB transfer_sound.py "$CU_DATA" "$MAY_DATA"
python -IB transfer_calibration.py "$CU_DATA" "$MAY_DATA"
```

CT-01 originally stopped before scores when the date map omitted the
sw140a tag. The corrected map groups both sw140 tags by day as in #933.
An independent count uses the sample count in each FLAC header and
checks the two date totals. Timing comparisons use clocks anchored to
the last wearer pulse. A pulse at the cutoff cannot supply a cue.
