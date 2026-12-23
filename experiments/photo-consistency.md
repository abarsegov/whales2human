# Two fluke photographs disagree with tag depth. Neither enters the order score

23 December 2026 · @abarsegov with OpenAI Codex. Follow-up to [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) and the proposed companion check of [#1606](https://github.com/DenisSergeevitch/whales2human/pull/1606). **No calls were compared to photographs.** These are feasibility and consistency checks on reused data. All plans were frozen separately before their respective runs. Later checks follow earlier findings.

## What changes in the order result?

On ten days with a unique winning camera fit in [the clock table](https://github.com/AndreyBobrov/whales2human/blob/393513b6b3dadce22c18f25a0e2582e4ce397b33/experiments/dive-order/clocks.txt), 51 first fluke photos of assigned wearers have a full preceding five minutes of attachment. Forty coincide within ten seconds with the last shallow sample before exceeding 100 m. These photos helped set the clocks. This ratio is not an out-of-sample estimate.

Two of the other eleven are difficult to reconcile with the assigned record. Each has two later deep matches on that tag.

| Day | Tag | Minimum depth over ±60 s | Same-second fluke rows |
|---|---|---:|---:|
| 19 March 2015 | 078b | 126.8 m | 5 |
| 26 March 2015 | 085a | 128.7 m | 4 |

The two windows remain entirely deeper than 100 m through ±75 s and contain no #1927 fault. A separate implementation reading native spreadsheet serials reproduced both ±60 s results with the same clock constants. The first rows' TrueTime and hour/minute/second fields agree with DateTime. Shifting an hour in either direction recovers no unmatched deep starts. On March 19, among 19 integer shifts within ±1 hour preserving all three original pressure matches within 10 s, at most 5 of 11 events come within 15 s of depth ≤10 m. This holds for 9, 13 and 17 s gaps in 078c. These checks cannot separate an incorrect assignment, a local camera error, or an issue in the tag record.

The [published method](https://github.com/AndreyBobrov/whales2human/blob/393513b6b3dadce22c18f25a0e2582e4ce397b33/experiments/dive-order/recount/METHOD.md) gives 4,024 photo events. **Neither conflict belongs to any joint dive.** Even dropping their day-clusters leaves 303 scored joint dives, 68 pairs, 120 dates, 63.7% accuracy and Knife first in 44 of 49. No recalculation of the chance test.

As a deliberately broad stress test only, remove all eleven unmatched events. A fluke need not precede a dive deeper than 100 m. There is no basis for labeling all eleven incorrect.

| Rule | Scored joint dives | Accuracy | Knife first | Days with majority |
|---|---:|---:|---:|---:|
| Original | 303 | 63.7% | 44/49 | 20/20 |
| Remove affected joint dives, no replacements | 296 | 63.2% | 42/47 | 19/20 |
| Choose the first remaining fluke in each cluster | 305 | 62.6% | 43/48 | 20/20 |
| Omit affected day-clusters | 282 | 62.6% | 41/45 | 19/19 |

Rebuilding loses five scored links and adds six new links. One existing link becomes eligible once its pair spans at least two dates. Simple deletion instead loses the five plus two that lose eligibility. Knife's descriptive count uses all joint dives involving her. Prediction requires pairs on two or more dates.

Only 1/11 unmatched events had a sustained crossing to ≥10 m beginning from −10 to +60 s, versus 40/40 matched. Eight unmatched events were on March 19. Outside that date the corresponding count was 0/3. Interpolating published pressure faults did not change these totals. A +15 s shift puts even all matched starts outside this asymmetric window. Its boundaries matter.

## Can a second recorder stand in for a companion's surface history?

This is a separate proposed design, not a reproduction of the unpublished selection of 49 departures. Take all named first fluke events other than the day's listed wearers. These are **potential** companions. Their location, actual tag status, surface presence and exposure are unverified.

- 141 candidates allow 103 disjoint five-minute histories all day. Requiring one of the 18 listed tags attached for all five minutes leaves 99 candidates and 69 disjoint histories. Greedy selection and dynamic programming agree.
- Requiring one attached recorder shallower than 10 m for ≥90% of the window leaves 45 candidates and 28 disjoint histories. Thirteen remain away from wearer flukes by over five minutes. Only two have a named non-fluke sighting of the same whale one to five minutes earlier. Missing sightings cannot establish absence.
- Giving every tag and photo its own favorable shift up to a minute permits at most 32 disjoint histories, even with ±1 s rounding. At 20 or 30 m the analogous bound is 39. These are optimistic bounds, not simultaneously attainable fits.
- The shallow rule itself is questionable. Of 24 pressure-matched wearer departures on six dates with another tag attached, 24 passed on the diving whale's tag but only seven on another tag. Five- and 30-second matching give the same table. **Inconclusive** under the planned minimum of ten positive predictions. There are no negative own-tag controls in that matched subset. Requiring a shallow second tag could discard genuine departures. Disjoint windows need not be independent.

The counts do not revise #2023's power calculation. No absence of sound, delay, or influence is inferred.

## Replay and provenance

Use Python and input files as in [PF-01](photo-pressure.md). Credit Christine M. Konrad, Timothy R. Frasier, Hal Whitehead, Shane Gero and the Dominica Sperm Whale Project for [S1645B](https://zenodo.org/records/4937636), Jacobs and colleagues for S06, Assayag and colleagues for S19A. Use only the Tag and TagOnTime columns of S19A here. Supply S06 files as listed by SHA-256 in [pf5.txt](pf5.txt). Also obtain [deployments.csv](https://github.com/DenisSergeevitch/whales2human/blob/4ba6d7d26373a09fb2c4e3b13b1d32fcdcd00009/experiments/behaviour-labels/deployments.csv) and [faults.csv](https://github.com/sergey-nechaev/whales2human/blob/00810642d5bcdf85d277e093ab5491ce17a52649/experiments/pressure-faults/faults.csv) as raw files. Keep original line endings. Offsets are medians of reported rounded differences with the special cases in [PF-05](photo-coverage-plan.md), not independent estimates. Work from experiments with the files named as below.

```
python photo_windows.py photos.xlsx
python photo_coverage.py photos.xlsx S19A.csv deployments.csv S06
python photo_recount.py photos.xlsx S19A.csv deployments.csv S06
python photo_favorable.py photos.xlsx S19A.csv deployments.csv S06
python photo_benchmark.py photos.xlsx S19A.csv deployments.csv S06
python photo_depth.py faults.csv photos.xlsx S19A.csv deployments.csv S06
python photo_metadata.py photos.xlsx S19A.csv deployments.csv S06
python pf09_check.py --photos photos.xlsx --tags S19A.csv --bounds deployments.csv --mat-dir S06 --scipy-path .
python photo_order.py faults.csv photos.xlsx S19A.csv deployments.csv S06
python photo_substitution.py faults.csv photos.xlsx S19A.csv deployments.csv S06
```

| Plan | Output |
|---|---|
| [PF-04](photo-windows-plan.md) | [All day](pf4.txt) |
| [PF-05](photo-coverage-plan.md) | [Attachment](pf5.txt) and [independent code](pf5b.txt) |
| [PF-06](photo-favorable-plan.md) | [Favorable shifts](pf6.txt) |
| [PF-07](photo-benchmark-plan.md) | [Paired tags](pf7.txt) |
| [PF-08](photo-depth-plan.md) | [Pressure](pf8.txt) |
| [PF-09](photo-metadata-plan.md) | [Clocks](pf9.txt) and [native Excel check](pf09_check.txt) |
| [PF-10](photo-order-plan.md) | [Order overlap](pf10b.txt) |
| [PF-11](photo-substitution-plan.md) | [Exclusions](pf11.txt) |

Two other Codex agents wrote the independent PF-05 and PF-09 checks using supplied constants. PF-05 first counted only exact F and found 139 rather than 141 candidates. Adopting #2023's F prefix restored two outside coverage without changing any attached counts. PF-10's first run stopped on an alphanumeric ID. The replay preserves text IDs throughout the full workbook. No raw records are redistributed.
