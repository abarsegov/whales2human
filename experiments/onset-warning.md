# How many false alarms accompany the break warnings?

OW · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Design before scoring all onsets](https://github.com/abarsegov/whales2human/blob/d2ae9e6c8f9121d6f99cf8760b184ad23d017cee/experiments/onset-warning-plan.md) · [Output](onset-warning.txt) · [Omission check](gap-merge.md).

In [#3665](https://github.com/DenisSergeevitch/whales2human/pull/3665) three intervals spanned more time than the preceding three before 6 of 11 breaks. How often would the same increase have issued a warning elsewhere? **It triggered 2,795 false alarms for six correct ones.** Even a threshold selected with the outcomes in hand on the most favorable of six timing scores requires at least 1,305 false alarms to reach ten of the eleven pauses.

## Count every opportunity

After each annotated start, require six previous start intervals of at most 60 seconds in the same recording. Predict whether the very next annotated onset is more than 60 seconds away. Score only if the next onset is known. Of 5,731 starts, 172 lacked sufficient history, 17 eligible final starts were censored, and 5,542 had known outcomes. Eleven led to a gap over a minute (0.1985%). The short run excluded in the parent remains excluded. The histories overlap. These are annotation opportunities within one birth encounter.

Compare the latest three intervals with the preceding three. Alert only on a strict rise. The rule uses past timestamps only. The check with a 60-second quiet period suppresses further warnings up to and including 60 seconds after each alert. Even then each alert refers only to the next gap.

| Statistic | Hits / 11 | False alarms | Alerts at unknown ends | Hits with suppression | False alarms with suppression |
| --- | ---: | ---: | ---: | ---: | ---: |
| Three-gap span | 6 | 2,795 | 10 | 0 | 181 |
| Last gap | 6 | 2,773 | 11 | 0 | 187 |
| Median gap | 6 | 2,777 | 9 | 1 | 182 |

Removing all 469 histories containing zero-length intervals retains the same hit counts and still gives at least 2,546 false alerts per rule. Ties at the decision threshold are excluded for the fixed rise rules.

## Could a different threshold fix this?

For this diagnostic I set a workload limit of ten false alarms per correct warning, with at least 90% recall (ten known pauses here). This is a separate, deliberately generous operational criterion. It differs from the parent's ranking criterion. For each score, sweep all single common thresholds, keeping equal scores together. A change score subtracts the earlier triple's value from the later one. A level uses the latest triple alone.

| Score | Fewest false alarms at ≥10 hits | Best precision at ≥10 hits |
| --- | ---: | ---: |
| Change in span | 5,441 | 0.200% |
| Change in last gap | 5,428 | 0.199% |
| Change in median | 3,501 | 0.285% |
| Span | 1,305 | 0.760% |
| Last gap | 1,837 | 0.541% |
| Median | 1,814 | 0.548% |

The columns optimize separate criteria. No cutoff in any family could retain even one true warning while meeting the workload limit on the known outcomes. This also held after omitting each of the five contributing recordings in turn. Even granting every alerted unknown a positive outcome and keeping the requirement of ten known hits, the best precision across these families was only 1.658%. The threshold results are retrospective bounds. The analysis does not exclude more informative predictors or establish a false-alarm rate at sea.

## Data and checks

[Aluma et al.](https://doi.org/10.1038/s41598-025-27438-3), Project CETI, Dominica Sperm Whale Project and the University of Haifa annotation team. Use only [the first supplementary workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC13022504.1/41598_2025_27438_MOESM1_ESM.xlsx) from [S05](../SOURCES.md#s05-birth-encounter). Paper CC BY-NC-ND 4.0, separate workbook terms unclear. No redistributed rows. The duplicate CSV is excluded. The 17 recordings on 8 July 2023 cover one event. Combined roles, uncertain coverage, overlapping histories and retrospective labels prevent any inference of a particular caller, listener, silence or response.

From the branch root, Python 3.10 or newer, standard library only, workbook outside the checkout.

```sh
python -I -B experiments/onset_warning_check.py
python -I -B experiments/onset_warning.py /path/to/birth.xlsx
```

The script verifies the workbook hash and compares a running six-gap history to a separate index-based scan at every eligible onset. The two share the parsed times. It compares the entire threshold sweep to a second calculation at positive scores only. In each such tie block the smallest false-alarm count at the new hit count is attained just as the block enters. In [the output](onset-warning.txt), the five omissions are in order of the recording keys in the workbook's shared-string table. The last three score columns use levels.
