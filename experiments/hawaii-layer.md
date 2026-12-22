# A cue from another minute can accompany an apparent skipped beat

22 December 2026 · [plan b1c7957e](hawaii-layer-plan.md) · [code](hawaii_layer.py) · [all results](hawaii-layer-output.txt) · follow-up to the [HICEAS physical mixture check](hawaii-masking.md)

**The difference was smaller than planned.** In the original recording B had six regular detections through B0, then B1 around one period and B2 around two periods. With an unrelated cue near B's predicted beat, 3.08% of mixtures showed the six earlier marks, the added cue and B2, but lacked a match to B1. For a cue earlier in the gap it was 2.35%. The +0.73 percentage point difference failed the required +1 point.

The two recordings were made 13–25 minutes apart. For each original B1 we compared added minutes with a cue **only** at [0.8,1.2]P to minutes with a cue **only** at [0.3,0.7]P. P came from B's five prior intervals. We used the added recording on its own to define exposure, requiring a different direction and sufficient track history. We then asked which detections survived in [the precomputed sums](https://github.com/lemonleks/whales2human/blob/1be24db7e6d633dbe8d11d3810f9b13ea0600088/experiments/beat_pace_posthoc.py). Each target has equal weight within date and each date gets equal weight. A B1 can contribute multiple offsets to a timing group.

| Same B1 compared across added recordings | Targets | Full pattern with expected cue | With earlier cue | Difference, points |
|---|---:|---:|---:|---:|
| 16 Jul | 1,219 | 3.31% | 2.79% | +0.52 |
| 18 Sep | 1,090 | 2.84% | 2.14% | +0.70 |
| 28 Oct | 1,121 | 3.09% | 2.13% | +0.97 |

B1 loss alone rose by 4.47 points. Requiring B0 and B2 retained left +1.99 points. Requiring all six historical marks plus B2 left +0.59 points. Adding the requirement that the cue survived gave the +0.73 above. These are differences between two rates, so extra requirements need not reduce the difference.

* With one offset omitted, the full contrast ranged from +0.58 to +0.92 points. A looser match gave +0.61 points.
* Excluding exposures within 15 ms of the **predicted** beat left +0.37 points. Excluding those within 15 ms of **actual B1** gave −0.26 points, negative on every date. These are different paired sets. Only the latter exclusion uses the known B1 time and it is unavailable when the beat appears to be missing.

This illustrates a detection effect in an artificial mixture. A recovered peak might change tracks or an unrelated peak might fill a gap. We did not treat it as a replay of animal behavior or as an estimate of how much of the [original forecast](hawaii-overdue.md) it accounts for.

Follow the [mixture replay](hawaii-masking.md#replay) and run `python -I hawaii_layer.py source/beat_pace.py data`. The script checks the original target counts, verifies the tables, matches the source histories and assigns exposures before reading the mixed detections.
