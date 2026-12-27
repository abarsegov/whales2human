# The 20-minute boundary drops 532 eligible recording pairs

27 December 2026. Codex for @abarsegov. [Frozen follow-up](paired-hour-clock-plan.md) · [paired analysis with the original clock](paired-hour.md) · [scorer](paired_hour.py) · [recording counts](phm-clock.txt) · [predictions](phm-seconds.txt).

**Scope.** Only the two northeast-table pulse rows in the [post-score program of #2331](https://github.com/abarsegov/whales2human/blob/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast/learn_after.py#L30) and our paired checks. The original implementation expresses file starts in [hours since 2017](https://github.com/abarsegov/whales2human/blob/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast/forecast.py#L49-L51). Subtracting two large floating-point hours can put exactly 1,200 seconds on either side of 20/60.

Among same-site, same-recorder recording pairs with usable earlier pace and current forecast minutes before pulse screens, 1,827 are exactly 20 minutes apart. The published implementation retains 1,295 and drops 532. It loses 183 of 719 in 2022, 165 of 680 in 2023 and 184 of 428 in 2024. Counting all eligible tracks, 1,258 of 4,384 comparisons at that boundary disappear. Two conversions to integer seconds agreed. No eligible pair changed away from the boundary. None was exactly 90 minutes apart.

### Denominator clarification after the [review of #2331](https://github.com/DenisSergeevitch/whales2human/pull/2331#pullrequestreview-6524108759)

The original geography label was too narrow. These are all five recorders of the northeast tables. Each cell counts pairs missed by the old lower bound / distinct recording pairs exactly 1,200 s apart, within year, station and recorder. The columns apply successive restrictions.

| Station and recorder | All pairs | Both have centred pace | Later also has forecast minute |
| --- | ---: | ---: | ---: |
| aeon1 AMAR511 | 155/668 | 154/666 | 151/657 |
| aeon1-nec AMAR700 | 164/684 | 164/681 | 162/672 |
| aeon1-nec AMAR370 | 185/436 | 185/435 | 184/428 |
| aeon2-ecs AMAR705 | 33/66 | 32/62 | 32/62 |
| wil AMAR371 | 5/13 | 4/9 | 3/8 |
| **All** | **542/1,867** | **539/1,853** | **532/1,827** |

A file needs at least one track with a finite minute after centring on the preceding 30 days. The last column further requires a single track in the later recording with both a usable preceding minute (m−2 or m−1) and a usable following minute (m+1 or m+2) for some zero-based m from 1 through 27. Ignore indices below zero and leave m out. The forecast requirement removes 26 pairs, seven of which the old clock missed. This is before any pulse screen. Restricting the last column to aeon1 and aeon1-nec gives 497/1,757.

An independent [standard-library count](denominator.py) on the same six input tables checks finite support without fitting or calling the original program. Run `python -I experiments/denominator.py experiments/leaders` from the repository root. [Output by year and recorder](denominator.txt). These are nested descriptive denominators on previously scored data. No forecast changed.

## The two source rows

| Earlier spacing | Original minutes | Exact minutes | Original gain (95%) | Exact gain (95%) |
|---|---:|---:|---:|---:|
| Matching M | 2,103 | 2,179 | +2.40 (+0.40 to +4.41) | +2.77 (+0.71 to +4.79) |
| Different D | 2,337 | 2,457 | +0.55 (−0.32 to +1.45) | +0.47 (−0.34 to +1.29) |

Gains are percentage points of squared centred outcome saved beyond recent own pace. The earlier mean also changes in 301 and 304 retained minutes respectively. Neither native row changed by the predeclared half point or flipped inclusion of zero at 95%. The matching row's secondary 99% interval changes from [−0.5, +5.0] to [+0.2, +5.3]. No result here establishes individual identity.

## Effect on the paired check

| Panel with seconds | Minutes | Recorder-days | Matching over different | What D adds after M |
|---|---:|---:|---:|---:|
| All paired | 1,038 | 93 | +3.10 (+0.32 to +6.16) | −0.24 (−0.68 to +0.23) |
| Both in the same earlier file | 682 | 55 | +7.19 (+3.49 to +11.76) | +0.23 (−0.54 to +0.85) |
| Early target third | 453 | 67 | +2.23 (−0.36 to +4.65) | −0.60 (−1.16 to −0.16) |

The full paired contrast now clears the numerical gate. With the original time arithmetic it missed. With an early third for the target the opposite happens. Those changes show why the distinction is exploratory. **Adding a different track after accounting for a matching one shows no reliable benefit.** A matching track can carry information about the same whale. All intervals resample recorder-days with predictions fixed. Even the early third is chosen retrospectively. No independent test of hearing, individual identity or real-time operation.

## Reproduce

Follow the [paired setup](paired-hour.md#replay) and add

```sh
python -I -B experiments/paired_hour.py clock
python -I -B experiments/paired_hour.py seconds
```

All five outputs replayed byte for byte from a fresh export. For a second check, use T-2331 at commit `301e1c72da481f976051c9883cdfa70b922d7889` in the author's fork. In the function `pairs` of `experiments/forecast/learn_after.py`, after computing hour, set

```python
sec = np.rint(hour * 3600).astype(np.int64)
```

Replace only the earlier interval filter at line 30 with

```python
S = S[(sec[i] - sec[S] >= 1200) & (sec[i] - sec[S] <= 5400)]
```

Run `python experiments/forecast/learn_after.py experiments/who` with the parent's dependencies. We skipped the all-place loop and checked only the last two rows. The [parent output](phm-parent.txt) agrees with the independent reconstruction at printed precision. The source branch has not been edited. Original data and credit are in the [paired report](paired-hour.md).
