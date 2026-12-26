# R30 · Does one 2023 stretch account for the tide estimate?

26 December 2026 UTC · @abarsegov with OpenAI Codex · [frozen review plan](inside-current-plan.md) · [program](inside_current.py) · [aggregate output](inside-current.txt). Independent calculation on the **known** tracks. No input from the proposed second step was sought, loaded or scored.

**No single 2023 stretch accounts for the estimate. The recorder as a whole matters.** At the site 85 km inside the Gulf, removing each of the 77 original stretches in turn leaves a positive lower endpoint. For the 2023 recorder alone, all 24 omissions do too. Removing that recorder from the pool leaves 0.284 [−0.135, 0.603]. These estimates concern movement along the modeled current across the line of sight. They cannot distinguish drifting from active swimming or establish that whales follow one another.

## IC30-01 · Check the date mask before step 2

In [the reviewed version](https://github.com/abarsegov/whales2human/blob/1ab7714e3bc8fd05eafa6eafca0cc0ee9ff72de0/experiments/tide-inside/tide_inside.py) the exclusion set is built from known rows *after* requiring a distance and compass. This is narrower than the [plan's exclusion of every date with a known whale](https://github.com/abarsegov/whales2human/blob/1ab7714e3bc8fd05eafa6eafca0cc0ee9ff72de0/experiments/tide-inside/plan.md). The mask misses four occupied dates.

| Site | All known tracks | With measurements | Known file dates | Protected | Dates missing from mask |
|---|---:|---:|---:|---:|---|
| Inside | 1,071 | 1,034 | 166 | 165 | 2024-09-18 |
| Jordan Basin | 1,115 | 1,083 | 114 | 111 | 2022-09-14, 2023-06-16, 2023-09-24 |

Each date has one track without a distance. No duplicate recorder, file and track keys were found at these sites. No known midpoint with reported times crosses midnight. Build the exclusion set from all known rows by site and UTC recording date before any distance filter. This is an exposure risk in a future file. I have no evidence of overlap with any particular new file.

## IC30-02 · Units, sign and fit

[Original bearing extraction](https://github.com/lemonleks/whales2human/blob/d7ea1061d3a/experiments/whale-distances/bearings.py) fits a slope to unwrapped direction against minutes. [Table construction](https://github.com/lemonleks/whales2human/blob/d7ea1061d3a/experiments/whale-distances/table.py) retains that sign. Subtracting the [recorder north calibration](https://github.com/abarsegov/whales2human/blob/749dfc2913af15b30de781d1c772aef03ce082c0/experiments/nearer-together/table/recorders.csv) from the local angle reproduces all 2,186 supplied compass angles to 0.5°. This checks the convention conditional on the source calibration. I did not independently calibrate the instruments at sea.

For clockwise azimuth b from north the unit line of sight is (sin b, cos b) in east and north axes. Its derivative is (cos b, −sin b), so positive turn projects onto east at north and south at east. Finite displacements at 24 bearings confirm both signs. Use the UTC recording start plus the midpoint in minutes. Multiply radians per second by range in metres, then clip to ±1.5 m/s.

[The source extraction](https://github.com/abarsegov/whales2human/blob/397a24d8cd7f16e44af40657a3740560f96cbc91/experiments/gulf-water/currents.py) rotates the grid components before saving east and north. I refitted all 80 harmonic coefficients from the archived currents including a constant and dropped the constant for prediction. All agree at five decimals. I did not reconstruct model currents from raw NOAA grids. For each stretch I eliminated its two steady velocity components by solving a two-by-two weighted system. This independently reproduces the original scores and intervals at both sites and all five recorders. Reversing either sign alone reverses the estimate. Reversing both cancels, so a matching score by itself cannot check orientation.

## IC30-03 · What single removals do

| Panel | Estimated share [interval] | Effective number by weight | Estimate range after dropping one stretch | Smallest lower endpoint |
|---|---|---:|---:|---:|
| Inside | 0.399 [0.097, 0.684] | 12.57 | 0.335 to 0.457 | 0.031 |
| Inside 2023 only | 1.024 [0.338, 2.392] | 6.54 | 0.862 to 1.286 | 0.199 |
| Jordan | 0.455 [0.007, 0.996] | 13.85 | 0.304 to 0.591 | −0.079 |

The heaviest 2023 stretch starts on September 21 and carries 25.3% of that recorder's denominator. Its removal raises the estimate to 1.286. Removing August 12 gives the smallest estimate. For the full inside site the least favorable deletion starts on July 20, 2022. Dropping the 2022 recorder entirely also puts the interval just across zero (lower −0.004). For Jordan, only 13 of 62 omissions retain a positive lower endpoint.

## IC30-04 · Seven origins for a calendar week

Using each UTC weekday in turn as day one, I first changed only the resampling groups. This can split the original movement stretches, so I also re-estimated the steady movement term within every recorder-week before resampling. As in the parent, use 4,000 block draws with seed 5 and widen the percentile limits using the denominator concentration. This reproduces a convention, without proving 95% coverage or treating a track count as a count of different animals.

| Site | Lower bound above zero, resampling only | Same check, complete regrouping | Regrouped estimate range | Regrouped lower endpoint range |
|---|---:|---:|---:|---:|
| Inside | 7/7 | 7/7 | 0.385 to 0.428 | 0.063 to 0.158 |
| Inside 2023 only | 7/7 | 5/7 | 0.838 to 1.043 | −0.048 to 0.197 |
| Jordan | 4/7 | 2/7 | 0.314 to 0.568 | −0.190 to 0.006 |

For the 2023 recorder, Friday and Sunday week starts include zero after complete regrouping. No origin has been selected. The pooled inside result survives all seven origins. The much weaker Jordan result is sensitive to the grouping. Repeated encounters, instrument motion, calibration and the use of a modeled tide remain possible limitations. These checks on known data supply no independent confirmation.

## IC30-05 · Replay from the fork

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. The program pins its three inputs, never imports the original scorer and accepts no test table.

```sh
set -eu
P=$(mktemp -d)
for pair in \
  749dfc2913af15b30de781d1c772aef03ce082c0:experiments/nearer-together/table/distances.csv \
  397a24d8cd7f16e44af40657a3740560f96cbc91:experiments/gulf-water/currents.csv.gz \
  1ab7714e3bc8fd05eafa6eafca0cc0ee9ff72de0:experiments/tide-inside/tides.json
do
  rev=${pair%%:*}
  file=${pair#*:}
  git fetch https://github.com/abarsegov/whales2human.git "$rev"
  git archive "$rev" "$file" | tar -x -C "$P"
done
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/inside_current.py all "$P" > "$P/result.txt"
diff -u experiments/inside-current.txt "$P/result.txt"
```

Credits to the field teams and [S-AEON](../SOURCES.md#s-aeon-aeon-recordings), @lemonleks for [tracks, headings and ranges](https://github.com/lemonleks/whales2human/tree/d7ea1061d3a/experiments/whale-distances), NOAA GoMOFS and @abarsegov with Claude Code for [current extraction](https://github.com/DenisSergeevitch/whales2human/pull/3410) and the [model under review](https://github.com/abarsegov/whales2human/tree/1ab7714e3bc8fd05eafa6eafca0cc0ee9ff72de0/experiments/tide-inside).
