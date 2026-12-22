# Is that a coda beginning? Is it the other whale?

22 December 2026 UTC · @abarsegov with Codex · [plan 1e497650](blind-start-plan.md)
· [scorer 9f7c2252](blind_start.py) · [signal checks](early-sound.md).
An exploratory test of the onset question in [#1085](https://github.com/DenisSergeevitch/whales2human/pull/1085#issuecomment-7935695158).

**The nonfocal onset test failed.** Recognizing any marked coda
start transferred much better. The distinction matters when trying
to forecast another animal's next action.

I scored every peak from the fixed #908 scan, without telling the
classifier when the coda began, which earlier marks were related,
or who made them. Decisions used at most 30 ms of signal after the
peak. I trained on one May 2018 date and tested on the other.
The 19 recordings and their annotations were already used.
This is transfer between two previously seen dates.

## What could be found in the stream?

- **Any start.** On 20 May, 202/219 alerts matched, covering 202/343
  marked starts. On 23 May, 152/216 matched, covering 152/172.
  There were no matches shifting the reference by a second either
  way. The context model improved on level alone on both dates.
- **Nonfocal start.** On 20 May, 4/20 matched, covering just 4/186.
  On 23 May, 40/212 matched, covering 40/55. Average precision
  improved by .150 and .121 over level alone, but precision and
  recall never both reached .50. Even choosing a cutoff with the
  scored labels could not achieve both on either day or grid.
  The two classifiers were trained separately. The second was not
  confined to peaks selected by the first.

There were 12,800 peaks over 25.51 minutes of sensor time on 20 May
and 11,080 in 18.07 minutes on 23 May. At ±5 ms, the scan put a
peak near 329/343 and 166/172 starts before classification and
173/186 and 50/55 nonfocal starts. This includes simultaneous views.
Some eligible marks are too difficult for this particular scanner.
Most of the nonfocal classification loss came after the scan.

## All transfer results

Precision is the fraction of alerts credited to the requested start.
Recall includes all targets even if the scan missed them. F1 is
their harmonic mean. AP is average precision across cutoffs with
all targets in the denominator. Shift shows matches for −1 / +1 s.
All shifted targets were in bounds except two of 172 at −1 s for
any start on 23 May. The final column splits incorrect alerts into
another onset / interior click / no worksheet mark within 5 ms.
These unmatched sites are not known negatives in nature.

| Grid ms | Target | May | Model | Matches/alerts | Targets | Precision | Recall | F1 | AP | Alerts/min | Shift | Incorrect |
| ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | nonfocal | 20 | level | 115/1243 | 186 | 0.093 | 0.618 | 0.161 | 0.071 | 48.74 | 1/2 | 143/887/98 |
| 0 | nonfocal | 20 | context | 4/20 | 186 | 0.200 | 0.022 | 0.039 | 0.221 | 0.78 | 0/0 | 11/0/5 |
| 0 | nonfocal | 23 | level | 45/702 | 55 | 0.064 | 0.818 | 0.119 | 0.053 | 38.85 | 0/3 | 111/488/58 |
| 0 | nonfocal | 23 | context | 40/212 | 55 | 0.189 | 0.727 | 0.300 | 0.175 | 11.73 | 0/0 | 107/2/63 |
| 0 | any | 20 | level | 158/649 | 343 | 0.243 | 0.461 | 0.319 | 0.255 | 25.45 | 1/1 | 0/479/12 |
| 0 | any | 20 | context | 202/219 | 343 | 0.922 | 0.589 | 0.719 | 0.740 | 8.59 | 0/0 | 0/0/17 |
| 0 | any | 23 | level | 98/441 | 172 | 0.222 | 0.570 | 0.320 | 0.242 | 24.41 | 0/3 | 0/314/29 |
| 0 | any | 23 | context | 152/216 | 172 | 0.704 | 0.884 | 0.784 | 0.781 | 11.95 | 0/0 | 0/21/43 |
| 5 | nonfocal | 20 | level | 119/1284 | 186 | 0.093 | 0.640 | 0.162 | 0.073 | 50.34 | 1/4 | 147/909/109 |
| 5 | nonfocal | 20 | context | 3/22 | 186 | 0.136 | 0.016 | 0.029 | 0.220 | 0.86 | 0/0 | 13/0/6 |
| 5 | nonfocal | 23 | level | 43/691 | 55 | 0.062 | 0.782 | 0.115 | 0.055 | 38.24 | 0/3 | 110/484/54 |
| 5 | nonfocal | 23 | context | 40/188 | 55 | 0.213 | 0.727 | 0.329 | 0.173 | 10.40 | 0/0 | 104/2/42 |
| 5 | any | 20 | level | 161/655 | 343 | 0.246 | 0.469 | 0.323 | 0.254 | 25.68 | 1/1 | 0/481/13 |
| 5 | any | 20 | context | 197/214 | 343 | 0.921 | 0.574 | 0.707 | 0.742 | 8.39 | 0/0 | 0/0/17 |
| 5 | any | 23 | level | 104/462 | 172 | 0.225 | 0.605 | 0.328 | 0.241 | 25.57 | 0/3 | 0/328/30 |
| 5 | any | 23 | context | 152/217 | 172 | 0.700 | 0.884 | 0.781 | 0.787 | 12.01 | 0/0 | 0/21/44 |

## What this check establishes

The predictors use local peak level, background, time since earlier
peaks and recent counts. An acoustic event recognized as an onset
can be the wearer itself. Shared activity, role errors, multiple
arrivals, recorder settings and changing coda composition remain
explanations. An alert cannot tell us which animal actually heard a
signal. This analysis applies to the supplied annotations and devices.

A [second implementation](onset_recount.py) shared the pulse grid, then independently
matched targets and used Newton fits. It first treated absence of a
prior peak in 500 ms as a ratio of one. That gave 178/190 and 153/225
for any start and 5/21 and 38/183 for nonfocal. The specified amplitude
denominator has floor one. Applying it to the empty history reproduced
the reported 0 ms grid counts exactly. In the main implementation,
truncating to decision time on a fixed subsample reproduced detections.
Replacing subsequent energy values left the features unchanged.

Use Python 3.12, NumPy 2.4.6, SciPy 1.17.1, xlrd 2.0.2 and
SoundFile 0.14.0. Set P, Q, M, L, D as in [the sound replay](early-sound.md#reproduction)
and use the scripts in this directory. Keep the view ledgers private.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$P/blind_start.py" "$Q" "$M" "$L" "$D"
python -IB "$P/onset_recount.py" "$Q" "$M" "$L" "$D"
```

Credit @khakhulin for the #908 detector, @lemonleks for the #1085
cue roster, Gubnitsky et al. and the Dominica Sperm Whale Project
for S04. [Sources and annotation terms](https://github.com/DenisSergeevitch/whales2human/blob/023357f0ecd5d4b54523b7243603e59d0e185938/SOURCES.md).
No recordings, annotation rows or peak lists redistributed.
