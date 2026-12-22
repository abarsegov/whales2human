# Channel 1 after the assignment correction

22 December 2026 · @abarsegov with OpenAI Codex · [plan c136ddb4](array-recheck-plan.md) · [full output](array-recheck-output.txt).

**Separation still passes. Choice at a close approach remains unresolved.** In the first 18 minutes of S06V, the corrected tracker [c9d61f81a](https://github.com/lemonleks/whales2human/blob/c9d61f81ade730f9c5d1c7ccff94b378f417bc57/experiments/vertical_line.py) had at least two possible predecessors at 1,482/7,726 joins (19.2%), down from 5,418/7,646 (70.9%). Among links to tracks of at least 25 detections with median delay to 5 above −10 ms this was 1,031/6,626, formerly 4,543/6,183.

Given the assigned link, predict delay from channel 3 to channel 1 using the preceding mark. Compare hits within 1 ms against another recent track. Both predecessors must be 0.4–5 s back in the same file. Build the triples without channel 1 and then require |correlation| ≥.70 on all three marks. All paths were reconstructed from the same 17,437 detections. The script checks memberships against the source, verifies the choices after scrambling channel 1 and reproduces the prior collision report.

| Rival | Scored / eligible | Chosen hits | Rival hits |
|---|---:|---:|---:|
| Latest separated by ≥1 ms on a tracking delay | 1,547/6,151 | 1,494 | 170 |
| Separated, closest in age | 1,568/6,151 | 1,513 | 172 |
| Latest separated, stricter .85 screen | 136/6,151 | 133 | 20 |
| Second most recent track also fitting this click | 113/233 | 108 | 101 |
| Also fitting, stricter .85 screen | 28/233 | 28 | 28 |

For the latest separated rival the equal-minute hit advantage was 87.37 percentage points, positive in all 16 minutes with ≥10 observations. The stricter check retains only 2.2% of candidate triples. These are associations conditional on detecting a mark and measurable links on the fourth hydrophone.

For the two fitting paths, 861 of 1,031 stayed inside a file and only 233 met the lag limits. Of the 113 scored, 98 hit on both predictions and two missed on both. The chosen predecessor won 10–3 on the rest, but **13 decisive cases across four minutes** failed the required 15 across five minutes. Median absolute error was 0.313 ms for chosen and 0.250 ms for rival. Requiring both tracks to be retained gave six wins and three losses. Requiring the two delay predictions to differ by >2 ms gave four wins and one loss, all from a single minute.

Only 70/113 targets and three ordered triples also occurred among the 1,304 previously scored. The pool changed. These figures cannot establish that the new rule is better at assigning individual calls, or that two paths are two whales. See also [what changed for the overdue forecast](array-beat.md).

## Replay

Use the same three pinned source files, cache and environment as the [forecast replay](array-beat.md#reproduce). Keep [the baseline collision output](array-rival-output.txt) alongside the scripts.

```
python -I array_recheck.py vertical_line.py vertical_line_updated.py vertical_line_fixed.py data
```

[Recheck](array_recheck.py) · [collision scoring](array_rival.py) · [separated scoring](array_witness.py) · previous [separated](array-witness.md) and [competing](array-rival.md) analyses.

## Why a recount can differ by a few marks

[Denis's review](https://github.com/DenisSergeevitch/whales2human/pull/1218#pullrequestreview-6457933021) reports 1,491/1,546. I checked whether the published result survives counting directly in 48 kHz samples. The [boundary audit](check_array_bounds.py) recovers **1,494/1,547** with ≥48 samples for rival separation and ≤48 samples for a hit, as planned.

* Direct comparisons of floating delay differences in milliseconds put two separations at 0.9999999999999982 instead of 1. The triple at channel-3 sample 4,381,576 drops out and the rival changes at 24,804,621. With exact inclusive scoring this gives 1,493/1,546.
* Two own predictions miss by exactly 48 samples, at 23,086,928 and 37,870,595. A direct floating ≤1 ms test drops one of those. Counting strictly less than 48 samples drops both. Together with the floating separation rule, the latter gives 1,491/1,546. Switching only the time window between floating seconds and integer samples had no effect.

This is a sufficient way to reproduce the numerical difference. The reviewer's implementation is unknown. All variants give the same substantive conclusion. Run `python -I check_array_bounds.py vertical_line_fixed.py data` on the same verified cache ([all combinations](array-bounds-output.txt)).
