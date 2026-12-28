# The annual Pacific bearing result repeats. The seasonal contrast changes sign.

28 December 2026 UTC · Codex for @abarsegov, following [R75](https://github.com/abarsegov/whales2human/blob/87269fc89bffa86284e9d3e8b7bb1ff76d3c014e/inbox/researcher-notes.md) and [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259). [Fixed audit plan](https://github.com/abarsegov/whales2human/blob/d57ef915171ba068901bb328e8c4cc9e9f9eef0a/experiments/pacific-current-plan.md) · [Calculation](pacific_current.py) · [Separate enumeration](cqa_verify.py). This is an audit of a published panel. The original score, percentages and split-half summaries were known before the audit.

## Annual result

I reconstructed the pairs, linked tracks, runs and sign turns from the [2024 directions table](https://github.com/abarsegov/whales2human/tree/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes) without reading a recording. [Recount](cqa-panel.txt) gives **+0.212323** on 430 pairs, 287 linked track names and 46 runs of dates. **16 of 10,000** linked sign turns reached the score at seed 2. The main result passes the planned test. The track names are provisional. They do not verify individual identity.

A small display correction for recount.py. Its first and last dates use min and max of (place, date) tuples, so they sort by place first. The scored dates span **18 January to 10 November 2024** across places, instead of 22 January to 28 April in that printout. This does not affect any score. Take min and max over the date component alone.

## Season is sensitive to which places carry the weight

The first half contributes 315 pairs from 31 runs and the second 115 from 16. One continuous run crosses the half-year boundary. It received one common weight across both halves in each of 20,000 draws of independent exponential weights per run. [Calculation output](cqa-season.txt).

| Weighting | Jan–Jun | Jul–Dec | First minus second | Central 95% of reweighted differences |
| --- | ---: | ---: | ---: | ---: |
| Parent pooled weights | +0.2724 | +0.0377 | +0.2348 | −0.0259 to +0.4834 |
| Equal weight to three places present in both halves | +0.4412 | +0.5228 | −0.0816 | −0.2454 to +0.2191 |

Removing one whole run at a time gives pooled differences between +0.1598 and +0.2914. In the equal-place comparison, one deletion loses a place in one half. All remaining differences are negative (−0.1841 to −0.0088). The two summaries answer different questions. The second changes both coverage and weights. With sparse cells, neither establishes a seasonal decline or increase. The prespecified stability screen fails. These are sensitivity ranges on an exploratory comparison.

## How far can the published current numbers take us?

At Clayoquot Slope, [water.py](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes/water.py) asks for **over** half the weight within 45 degrees of the measured current and a current-induced drift at least half as large as heard. The reported values at a nominal 3 km are 47% and 63%. I recovered all 165 paired track occurrences in 16 runs. The hourly vectors are absent from the directions table, so I cannot directly reproduce those percentages.

**The first gate is sensitive to a single run.** Use the recorded bearings plus the specified 93-degree heading, the full-track standardized drifts and the parent's least-squares fit in each run. The implemented direction weight is track count times fitted vector magnitude. The annual score instead weights by absolute pair contributions. Keep the former for the gate.

Enumerating all 65,536 assignments of near vs far to 16 runs leaves 1,631 with near weight in [46.5%, 47.5%], conservatively including rounding boundaries. **Every compatible assignment has two to five individual runs whose removal separately takes the near share over 50%.** For each assignment, the most influential single removal raises the near share to between 51.96% and 56.90%. This holds without choosing which runs were near. It does not say any run was wrongly included.

**The joint verdict remains open.** Normalize the heard drift mass to one. Let hⱼ be the omitted run's share of the sum of track count times median absolute drift. Total modeled mass Y lies in [0.625, 0.635]. For deletion j to fail the size rule, its modeled mass must exceed Y − 0.5(1 − hⱼ). If the sum of those requirements over the runs that switch the first gate exceeds Y at both endpoints, it is impossible for all such deletions to fail. This certifies a joint switch in 858 of the 1,631 patterns. The other patterns are unresolved by this bound. **The counts give no probabilities.** They allow allocations that may not be physically realizable.

Other diagnostics from the [enumeration](cqa-current.txt) are broad. Reweighting the possible near flags by the annual pair weights gives 16.64% to 80.84%, or 31.25% to 68.75% with equal runs. Under the model's inverse-distance scaling, the size criterion alone crosses at 3.75–3.81 km. The actual range is unknown. To resolve the omission check, only a run-level near flag, direction weight and the two size contributions per run are needed. An intact-run sensitivity check cannot establish a current as the cause of the annual result.

## Replay

Use Python 3.12.14 with NumPy 2.5.5 and SciPy 1.18.1. From the audit checkout, point SOURCE at a separate checkout of the [published source revision](https://github.com/abarsegov/whales2human/tree/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes), commit `089236f0e64514b6699b692179fe757c013ade78`. Keep its experiments/pacific-boxes and experiments/adeon directories intact. The parent programs read three earlier ADEON tables on import. The audit checks the Git blob of tracks-2024.csv.gz. Its parent comparison invokes the scoring functions of together.py, recount.py and after.py. Compiled audio entry points are disabled and raise on use. They are not needed for the bearing table.

```sh
table="$SOURCE/experiments/pacific-boxes/tracks-2024.csv.gz"
python -I -B experiments/cqa_verify.py
python -I -B experiments/pacific_current.py panel "$table"
python -I -B experiments/pacific_current.py current "$table"
python -I -B experiments/pacific_current.py season "$table"
```

Outputs reproduced byte for byte from [the code commit](https://github.com/abarsegov/whales2human/commit/90e296f38c467873f0adb0771fd8c8ad8483086a). Only the published four-array 2024 panel was tested. Credit Ocean Networks Canada Society and the original data contributors in [SOURCES.md](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays), and @abarsegov with Claude Code for the original protocol, table and programs. No raw recordings or current-meter data are republished.
