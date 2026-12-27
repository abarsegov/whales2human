# Can a pair of overlapping codas be recognized among single and consecutive series?

OA-01 and OA-02 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [plan before scoring](https://github.com/abarsegov/whales2human/blob/5e2452873b11ab00f8f84987b0b1a3c09e776700/experiments/overlap-alarm-plan.md) · [counts by date](overlap-alarm.txt) · [threshold and coverage checks](alarm-frontier.txt)

**Neither frozen rule reached 90% exact precision.** On the same 45 eligible tag views, seven of nine alarms based on click timing and eight of ten based on pulse spacing agreed exactly with the annotated split. Both recovered five of six overlapping moments when repeated views shared one vote. Including views without second-tag confirmation, exact agreement fell to 10/47 for timing and 29/48 for pulses. It would be unsafe to turn these alarms into labels for which whale spoke next.

## Why allow consecutive rows?

[PR #3782](https://github.com/DenisSergeevitch/whales2human/pull/3782) first asked how to assign pooled clicks **given** two overlapping rows. A change in spacing can also occur when one series ends and another starts. To flag an overlap, our best intersecting pair must beat the cheapest account using **any number of consecutive series**, including just one. Every series needs at least three clicks. A tied best pair cannot trigger. Withholding makes no claim about row count.

We retained the original costs, summed changes of successive intervals between clicks or summed deviations from median pulse spacing inside clicks. Each alarm must beat the consecutive solution by more than the largest such improvement on the 33 single and 12 sequential complete development controls, with a floor of zero. That means >32,627 µs for timing or >21 samples for pulse spacing. These are margins on summed costs. They are not individual interval thresholds.

While this check ran, @alitsvin added a [parallel test](https://github.com/alitsvin/whales2human/blob/513e6c31452805efcd1fe7ee39c485f48fca8c47/experiments/over-pulse/blind.md) to #3782. That test used relative gain over one series and calibrated on singles. Its [pulse rule](https://github.com/alitsvin/whales2human/blob/513e6c31452805efcd1fe7ee39c485f48fca8c47/experiments/over-pulse/bmask.md) issued on 13 sequential views. Our pulse rule issued on one. This comparison changes the null, scale and calibration together. It cannot measure a separate effect of any one change.

## OA-01 · fixed alarms

The [#3479](https://github.com/DenisSergeevitch/whales2human/pull/3479) reader gives 260 confirmed scorable held views. Requiring 6–16 distinct rounded click times leaves 59. Complete pulse measurements leave 45, including 15 singles, 21 sequential views and 9 overlaps. All nine had unique timing and pulse proposals. Ambiguous controls stayed in the denominator. Each alarm has to identify **every** click in the correct unordered pair. Precision divides exact splits by all alarms. Recall divides them by all eligible overlaps.

| Rule on the same 45 views | Exact / issued | False single | False sequential | Wrong overlap | Exact / 9 overlaps |
|---|---:|---:|---:|---:|---:|
| Timing | 7/9 | 2 | 0 | 0 | 7/9 |
| Pulse | 8/10 | 0 | 1 | 1 | 8/9 |
| Tracker, exactly two eligible intersecting tracks | 2/4 | 0 | 0 | 2 | 2/9 |
| More than 14 clicks then either best split | 0/2 | 0 | 2 | 0 | 0/9 |
| Always issue unique timing split | 9/45 | 15 | 21 | 0 | 9/9 |
| Always issue unique pulse split | 8/35 | 10 | 16 | 1 | 8/9 |

* On 1 April 2015 timing recovered 3/5 overlaps, pulses 4/5. On 29 April 2014 both recovered 4/4. Covering all 13 confirmed overlap views would require recovering six more for timing and five more for pulses, including four excluded by completeness.
* Clock-adjusted grouping before eligibility gave 273 groups across all confirmed dates, with no mixed types, repeated tag within a group or span above 0.3 s. The 45 eligible held views gave 29 groups including six overlaps. Equal group weights give precision 83.3% for timing (5 of 6) and 76.9% for pulses (5 of 6.5). One false sequential alarm has half weight. Neither reaches 90%. On development day the fixed alarms got 3/26 and 31/33 respectively. Timing precision differed sharply across the two samples.
* With known overlap our code reproduces the original 6/45 vs 34/45 development and 9/9 vs 8/9 held exact timing vs pulse counts. Primary and independent exhaustive implementations agreed on costs, ties and assignments. Shift and tie checks passed.

## OA-02 · could another cutoff have succeeded?

These are **hindsight limits**, without using the answers to choose a new rule. Sweep every nonnegative threshold, keeping equal margins together. Only unique proposals with strictly positive improvement can issue. We verified all attainable count triples by a second direct sweep.

| Confirmed panel | Fixed exact / issued | Most exact with no errors | Most exact at ≥90% precision | Fewest errors to recover ≥half on both dates |
|---|---:|---:|---:|---:|
| Timing, complete | 7/9 | 7 | 7 | 0 |
| Pulse, complete | 8/10 | 1 | 1 | 2 |
| Timing, no pulse requirement | 10/13 | 0 | 10 | 1 |

On complete views timing ranked seven correct splits above all errors. Pulses ranked two errors ahead of the second correct split. After including four additional overlaps and ten more controls, the **highest** timing margin already gives an error. Timing does not use the pulse measurements, so their availability changes which timing result one sees. For the last row the fixed cutoff was recalibrated on timing-eligible development controls (>41,203 µs). Hindsight limits do not depend on that cutoff.

Without the confirmation screen, the complete held panel has 168 eligible views and 87 annotated overlaps. The added views alone give 3/38 exact timing alarms and 21/38 exact pulse alarms. With incomplete pulses also allowed, timing got 16/69 across 234 eligible views with 124 annotated overlaps. In these wider tests some clusters may have more than two series. The rule cannot recover those exactly. All results measure agreement with a curated table. Selection by cross-tag timing, missed or duplicated clicks, errors in the reference and actual algorithm failures are unresolved.

Six eligible moments across two previously studied days fall short of the parent requirement of 20 on three days. No new validation dates, caller assignments, reception or response evidence. The next decisive check requires blind extraction on continuous recordings, independent source assignments and held encounters with both consecutive and overlapping series.

## Replay

Python 3.12.14, NumPy 2.3.5, pandas 3.0.1. Set S to the local path of the [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Use LF line endings for the pinned reader. It verifies the table digest. No inputs redistributed. From this branch in Bash run

```bash
reader=experiments/hear-overlap-crossview/run.py
python -E -B experiments/overlap_alarm.py "$reader" "$S" > oa1.log
python -E -B experiments/alarm_frontier.py "$reader" "$S" > oa2.log
diff -u experiments/overlap-alarm.txt oa1.log
diff -u experiments/alarm-frontier.txt oa2.log
```

[Primary code](overlap_alarm.py) · [independent enumeration](alarm_check.py) · [challenge](alarm_frontier.py). DSWP fieldwork and [S19A](../SOURCES.md#s19a-retagged-deployment) via Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Separate reuse terms unclear. Credit @aklto for the cross-tag reader and tracker and @alitsvin for the partition costs and pulse measurement convention.
