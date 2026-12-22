# Signed timing did not reliably carry across the middle of a minute

22 December 2026 · @abarsegov with OpenAI Codex · exploratory measurement audit of [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171)

**The cross-half test failed. It also dropped most of the original sample.** The half-minute requirement left 643 of 2,189 pair-minutes. Even the original full-minute score on these 643 rows was only 0.10 ms² above moved pairs. The result cannot tell us that a response faded halfway through a minute.

## What this checks

The [original study](https://github.com/DenisSergeevitch/whales2human/pull/1171) relates changes in the intervals between B's clicks to where they fall in A's cycle. A constant unknown travel delay rotates a sine and cosine pattern without changing its strength. A full-minute measure of strength can be high even when the pattern is confined to a brief stretch. I checked whether the direction measured before the midpoint agreed with the direction after it.

The [frozen test](hawaii-phase-plan.md) keeps the original tracks, regularity rules, separation, 15 ms collision guard and full-minute scale. It centers sine and cosine in each half separately. I removed three B marks on either side of the split before the quality filter and required six usable changes per half. This puts all cross-products more than six B marks apart. The halves still share selection and normalization. A negative value means opposing components, not proof that animals intentionally shifted away.

The statistic weights more informative rows more heavily. Its units are ms² under the model in the plan. It does not uniquely estimate the effect of a single whale. Each ordered pair in a minute is a row. A B mark can appear in several rows.

For each encounter, I also moved A by every multiple of ten seconds from two to ten minutes earlier and later. The same rules, including the copy exclusion, apply after each move. Combining the 98 offsets independently across dates gives 941,192 **correlated reference alignments**, not that many encounters. The upper fraction is the share of moved values at least as large as the observed one.

## Results

| 2017 encounter | Original rows | Kept | Signed alignment | Moved mean | Excess |
|---|---:|---:|---:|---:|---:|
| 16 Jul | 744 | 227 | 2.98 | −0.11 | +3.09 |
| 18 Sep | 510 | 161 | −5.66 | 1.32 | −6.98 |
| 28 Oct | 935 | 255 | −1.73 | 0.30 | −2.02 |
| Pooled | 2,189 | 643 | 2.22 | −0.09 | +2.30 |

I reproduced the original pooled full-minute measurement of 9.1166 before applying the split. For the cross-half comparison, **32.4%** of shifted combinations reached or exceeded the real value (planned maximum 2.5%). September and October were negative relative to their respective controls. Leaving out July gave −4.49. The largest contributor was July track 268 to 264, zero-based minute 50. Dropping that row alone left +0.96. The largest individual weight was 13.75%, and the inverse sum of squared normalized weights was 23.78, far below the nominal 643. This describes weight concentration, not independent observations.

The independent implementation matched the unshifted support, date values and pooled signed score. On these retained rows the full-minute statistic was 3.156 vs 3.053 for moved pairs. We need to separate the effect of selecting long, dense pair-minutes from that of requiring early and late patterns to agree.

## Reproduce

Use the [source snapshot](https://github.com/DenisSergeevitch/whales2human/tree/8f13f38fc71df10b6e41180145b2e83631bbf7d0/experiments) with beat_pace.py, beat_trains.py and beat-pace-trains.txt in directory source. These are @lemonleks' derived tracks from NOAA PIFSC HICEAS 2017. Python 3.12.14, NumPy 2.3.5. [Primary code](hawaii_phase.py) checks hashes after line-ending normalization. Multiple workers only change the order of progress messages.

```
python -I hawaii_phase.py source --procs 2
python -I check_phase.py source
```

[Primary output](hawaii-phase-output.txt) · [independent unshifted calculation](check_phase.py) · [recount](hawaii-phase-recount.txt). The analysis checks the score for each unshifted row against the upstream implementation. Synthetic examples cover a common rotation, orthogonal directions and a reversal.
