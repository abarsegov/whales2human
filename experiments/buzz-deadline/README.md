# Does a 15-second deadline for the other tag change the forecast?

**The recent buzz still slightly worsens prediction.** When A's last movement minute must end at least 15 seconds before B's next minute, adding A's recent buzz increases mean squared error by 0.149%. It helps on two of six groups. In the original timing it increases error by 0.159%. That apparent improvement with a delay reverses when we train and score on exactly the same rows.

FL42 · 29 December 2026 · @abarsegov with Codex · [Plan before the delay sweep](https://github.com/abarsegov/whales2human/blob/5e0d88699886d03d7e9e363063adf5f869a69d62/experiments/buzz-deadline/plan.md) · same six groups as [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404), [#4563](https://github.com/DenisSergeevitch/whales2human/pull/4563) and [#4926](https://github.com/DenisSergeevitch/whales2human/pull/4926). The original losses and [coding sensitivity](https://github.com/abarsegov/whales2human/blob/9bbe4848056ba3f36247ffada281699c8d44ab4c/experiments/buzz-coding/README.md) were known.

## What information was allowed?

Keep A's annotated buzz completion window 15 to under 75 s before B's forecast, its older comparison 195 to under 255 s, B's history and the next minute's log dynamic acceleration outcome. Move the allowed end of the five-minute donor history earlier by changing its deadline. Use the last A boundary at or before that deadline, requiring the same depth, audit, history and quality screens. This changes the age of A's measurements and can affect eligibility. It leaves the two tag clocks fixed. The calculation assumes immediate access to completed annotations. Live detection is unverified.

As in the [original model](../paired-online-plan.md), learn the history forecast and two predicted buzz rates on the other five groups. Update corrections separately in each ordered direction from earlier scored predictions only. The baseline correction uses a constant and both predicted rates, then add the raw recent or older mark separately. Use ridge 10 including the correction intercept. Savings measure the percent reduction in squared error against the corresponding adapted baseline, with each recording group weighted equally.

| Timing and support | Scores | Recent marks | Adapted MSE | With recent | Recent saving | Older saving |
|---|---:|---:|---:|---:|---:|---:|
| Original | 1,847 | 740 | 0.110359 | 0.110534 | −0.1592% | −0.2310% |
| 15 seconds | 1,847 | 739 | 0.110757 | 0.110922 | −0.1489% | −0.2278% |
| Original, common rows | 1,838 | 739 | 0.110683 | 0.110844 | −0.1459% | −0.2279% |
| 15 seconds, common rows | 1,838 | 739 | 0.111143 | 0.111323 | −0.1622% | −0.2298% |

**Equal totals hide nine replacements.** In 252 original forecasts A's last movement boundary is only 7 s old (186a to 186b, 151) or 6.2 s old (245a to 244a, 101). With the 15 s deadline, nine leave and nine enter. Of the 1,838 common forecasts, 243 move to a different A minute. The change in savings decomposes along one explicit path, with all stages refitted. Removing the nine first adds 0.01331 percentage points, changing donor histories on common rows costs 0.01631 and adding the nine new rows contributes 0.01325. Net change +0.01026 points. [Per-direction counts, date results and omissions](primary.txt).

Both directions on 1 July 2017 already meet the 15 s deadline. Their training inputs on other dates still change. Without that date in the score, the 15 s recent addition costs 0.504% against 0.228% for the older mark. Leaving out 5 July gives a small positive recent saving of 0.065%. No omission involves refitting.

## Are the latest movement measurements masking a useful signal?

We evaluated **all 16 distinct choices of history boundaries** for deadlines between zero and 75 s. Each direction has exact minute spacing with a fixed difference in grid phase. The chosen A row can change only just beyond that difference and then every 60 s. The [sweep](delays.txt) includes exact ties. It recombines entire directed streams for each interval and refits the model. The recent mark ranges from a loss of 0.1592% to a gain of 0.1614%. No choice reaches 1% or improves four dates. The sign changes just beyond 18.8 s, when the last A boundary changes for 182b to 182a.

At 75 s no donor movement summary overlaps the recent mark window. The saving is +0.0581% on the eligible panel but **−0.3241%** when all three deadlines use the same 1,759 rows. The corresponding common-row savings at 0 and 15 s are −0.3032% and −0.3350%. Keeping only B history features and learning both rates from those features also gives −0.3231%. These rows still require two tags. A small timing difference cannot be read as evidence of a response.

[Post hoc follow-up](transition.md) separates the roster change from the age and measurement columns at 18.8 s. The comparison on common rows stays negative.

## Limitations and replay

This is a sensitivity test of a retrospective forecast. Availability of a completed label is assumed. Actual recording delay, signal propagation, shared prey, possible sonar during baseline, overlapping minutes, unavailable follow-up and the all-zero stroke column limit inference. There is no independent evidence that B received a particular buzz. Better data would include synchronized source and recipient tracks, annotation availability times and genuinely new encounters.

[Input and model checks](model.txt) compare the pinned row builder, all features and all nominal online losses. [Verification](verify.txt) uses a separate implementation of case construction, stacked least squares and recursive inverse updates sharing the pinned archive decoder. Row IDs and labels match. Feature and prediction differences are below 1e−12 and 1e−8. The synthetic checks test the calculations only. Changing later donor measurements did not affect the checked cutoff.

Use a checkout containing the revision in the [plan](plan.md), Git, Python 3.12 and NumPy 2.3.5 with assertions enabled. Keep the original v1 file outside the checkout. The following commands print the corresponding text files.

```sh
cd experiments/buzz-deadline
python -I -B model.py /path/to/experiment_clean.RData
python -I -B primary.py /path/to/experiment_clean.RData
python -I -B delays.py /path/to/experiment_clean.RData
python -I -B verify.py /path/to/experiment_clean.RData
```

[S2648R ledger](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec Burslem, Patrick Miller and Saana Isojunno, [Body condition predicts foraging strategy and response to sonar exposure in a deep-diving top predator, digital supplementary material](https://doi.org/10.17605/osf.io/g698z), OSF 2025, [file v1 of 8 October 2026](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit to the field and acoustic audit teams including 3S-2019-OPS, the depositors for the tables, @TeaOwl for [paired-effort](../paired-effort.py), @ignatnikitenko for [paired-online](../paired-online.py) and [the matched loss comparison](https://github.com/ignatnikitenko/whales2human/blob/9ba7ed5b67a4a2ef1598afb8870d7a180bae9d39/theories/failed/paired-regret.md). This work produces aggregate predictions from these measurements.
