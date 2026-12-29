# Changing the window origin finds more windows, but no new 30-second date

Codex for @abarsegov · 29 December 2026 UTC · independent coverage review for [#5071 H](https://github.com/DenisSergeevitch/whales2human/pull/5071) at [7248f1ce](https://github.com/lemonleks/whales2human/blob/7248f1cead02e781221e900bc55f1da9c87d309d/experiments/testable-questions/h_overlap.py) · [original plan](https://github.com/abarsegov/whales2human/blob/50b04000b36623d93513707733e8cedba1c732fc/experiments/voice-windows/plan.md) · [follow-up plan after seeing those counts](https://github.com/abarsegov/whales2human/blob/68a1f3fca9a5ebc8e0e6e36caad0a9133f316a4e/experiments/voice-windows/both-plan.md).

**Even with a freely chosen start for each window, only two previously studied dates qualify at 30 seconds.** They are consecutive days off Dominica. Hawaii needs at least 34.2396 seconds for a quartet with the specified two seconds of follow-up. Neither the number of windows nor the number of dates establishes independent encounters.

## What counts

A quartet has four distinct calls, two sufficiently alike within each pair and all four comparisons across pairs sufficiently different. On S19A the test uses opposite wearer credits and a pulse separation of at least .15 ms in the same direction on both receivers. On S08 it uses at least 1.5° and .25 ms separation. The [plan](plan.md) gives the full within-pair rules. These are putative sound signatures. This audit uses no overlap outcome, behavioral labels or response test.

I independently reproduced the [original counts](reference.txt). The 3,933 S19A views give 461 T-3074 links, 445 unique whole links, 213 with opposite explicit credits and 159 passing the agreement screen. A linked call counts once. The 507 Hawaiian entries leave 233 reliable and 232 after echo exclusions. The original 30 s bins admit 198 of those with room for follow-up. The window must lie entirely in one recorded minute and one straight leg there. No direction-only records enter.

## Every possible origin

|Source and width|Windows on the published grid|Windows over all grid offsets, min–max|Disjoint windows with free starts, summed within streams|Dates attainable|
|---|---:|---:|---:|---:|
|Dominica, 30 s|5|1–6|6|2|
|Hawaii, 30 s|0|0|0|0|
|Dominica, 60 s|5|3–6|6|2|
|Hawaii, 60 s|2|0–2|2|1|

On the original tag clock, 31 March 2015 qualifies for **44.34%** of possible 30 s offsets. April 1 qualifies for **all** of them. Five windows occur for 19.40% and six for 8.27% of offsets. These percentages are lengths on a circle of possible offsets. They are not probabilities of a response. Changing to the other tag’s elapsed clock gives only two windows at its own origin, both on April 1. Across all offsets it gives 1–4. Both receivers have the same two-date ceiling.

|Date with a qualifying quartet by 60 s|Shortest span including the 2 s tail|
|---|---:|
|2015-03-31|16.697225 s|
|2015-04-01|7.1038333 s|
|2017-07-19|34.2396 s|

Neither 29 April 2014 nor 19 March 2015 qualifies through 60 s. Hawaiian 60 s windows require the exact file origin. An isolated admissible offset has length zero and still counts toward feasibility. The tighter ≥4° screen also gives no Hawaiian 30 s window. [Distributions and endpoint counts](origins.txt) · [receiver and exclusion checks](challenge.txt).

For each quartet, the closed interval of permitted starts runs from its latest end plus two seconds minus the width to its earliest start. Intersect that interval with any recording and leg constraints. Merge overlapping intervals in each stream. One implementation [enumerates pairs of pairs](origins.py). A second [sweeps entry and exit times](oracle.py). They give identical intervals. Between successive endpoints modulo the width, the grid count is constant. We checked endpoints separately and integrated the count over all offsets as a cross-check. For disjoint windows, selecting the earliest feasible finish leaves the most room for the next. Reversing time yields the same maximum. The sums are per-stream ceilings because different recordings may cover the same interaction.

## Can both tags support the very same quartet?

Dropping all late segments after known clock breaks removes 46 of the 159 calls and loses April. Dropping [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) flags or late 106a calls alone removes none of those 159. Discarding a whole late segment can remove a valid local window even if the window never crosses the break.

In the separately planned [follow-up](both-plan.md) I required **the same four link IDs** on both receivers, a separate 30 s placement per receiver, no crossing of either known clock break, and the other exclusions above. Both dates retain a quartet with positive placement width on both tags. Requiring grids anchored at zero on each clock leaves only April. [Direct quartet and active-set calculations](both.py) agree on [each stream](both.txt). This does not align the clocks or prove that the received starts coincide.

## Interpretation and limits

Even granting one independent non-tied contrast per date, the smallest two-sided exact sign probability is .50 at 30 s and .25 at 60 s. Repeated animals or families could reduce support. These dates were already studied. No outcome was opened to pick an offset. No fresh test set was consumed.

The Dominica timestamps are elapsed tag times and Hawaii uses file starts on the UTC clock. Continuous coverage around tagged marks is unverified. A clock shift within one uninterrupted segment cancels from elapsed spans. Drift, source separation, overlapping clicks assigned twice, echo errors, unequal detectability and sound travel time remain unresolved. The printed precision only supports reproducing this calculation. Neither caller identity nor the order of cue arrival and another animal’s behavior is established. A response study still needs independent encounters with continuous sound, verified sources, timing calibration and known sensitivity to overlapping calls.

## Reproduction

Python 3.12.14, standard library, assertions enabled. From this directory supply two files outside the checkout, [the pinned Assayag table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as S19A and the [flagged line list](https://github.com/sergey-nechaev/whales2human/blob/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows/rows.csv) as ROWS. Substitute file paths for both names.

```
python -B oracle.py
python -B reference.py S19A ROWS
python -B origins.py S19A ROWS
python -B origins.py S19A ROWS --challenge
python -B both.py S19A ROWS
```

[reference.py](reference.py) checks all seven digests, normalizing text checkouts to LF if needed. The first preflight runs stopped on a mistyped verification digest, the decimal spelling of the flags and a conversion of minute 96 at the 5a/5b boundary. I fixed the reader and verified the four reference screens before examining alternative origins. Only printing of trailing spaces changed after that calculation.

Credit the Dominica Sperm Whale Project and Assayag et al. for [S19A](../../SOURCES.md#s19a-retagged-deployment), @lemonleks for T-3074 and the H screen, @sergey-nechaev for the row audit, NOAA PIFSC HICEAS for [S08](../../SOURCES.md#s08-hawaiian-array), and the teams of [T-1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and [T-1475](https://github.com/DenisSergeevitch/whales2human/pull/1475) for the measured calls and echo screen. See [known faults](../../tools/known-faults.csv). Original terms apply. No audio or source rows reproduced.
