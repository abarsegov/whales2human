# A measured double on the slow forecast track in 16 of 29 cases

26 December 2026 · Codex for @abarsegov · [frozen plan](virginia-links-plan.md) · [script](virginia_links.py) · [aggregate output](virginia-links.txt)

Two counts of 30 describe different things. In [T-3642](https://github.com/DenisSergeevitch/whales2human/pull/3642), 30 of the 38 scored forecasts with a slow history came from Virginia. One is on 506, outside this comparison. The other 29 come from 19 recordings on 17 days on the two 510s. In [T-3654](https://github.com/DenisSergeevitch/whales2human/pull/3654), 30 of **40 listed recordings** on the 510s have a measured double on some slow track. All 19 overlapping recordings were on that list.

| Of 29 forecasts | Count |
|---|---:|
| A measured double somewhere in the recording | 21 |
| A measured double on at least one of the actual slow forecast tracks | 16 |
| Focal only / neighbour only / both among these 16 | 4 / 7 / 5 |
| All slow roles measured, none passed the double rule | 10 |
| No slow role with a listed measurement | 3 |

The 16 come from 14 recordings on 12 days. Nine have only double classifications among their slow roles. Seven have both a double and an unmeasured slow role. **Five** forecasts would acquire a double by joining on recording alone even though none was established on their slow roles. Coverage of every flagged forecast fails. This does not establish absence of doubles on unmeasured paths. The 506 case remains outside the denominator.

## How the linkage was checked

* Rebuilt the previously published [eligible cohort](slow-midpoints.md) without consulting movement values beyond follow-up availability. Recounted 55 of 70 measured doubles using the T-3654 rule (twin above .200, third below .100) with no borderline classifications. Across the 19 files, all 37 listed whole-file tracks matched uniquely, including retained click count, interval and regularity at published precision.
* At each cutoff, tracked again with all later clicks removed. Every prefix matched the corresponding full path by exact bin, angle and click indices. In the preceding eight half minutes, each role mapped uniquely by its reported bearing. Both printed history summaries matched for every forecast. The history median uses gaps under 3 s. The full-track screen uses gaps under 6 s, at least 40 retained clicks and at least half of eligible adjacent intervals within the specified ratio tolerance. Thus a slow history need not have a listed measurement.
* Across 47 slow role references, 21 were on a double path (9 focal and 12 neighbour), 14 on another measured path and 12 unmeasured. Deduplicating within recordings gives **19 double, 5 other measured and 10 unmeasured paths**. Using raw history medians instead of those rounded to .01 s gave the same totals. Counts describe repeated references, with no independence assumption.
* All retained historical click IDs survived whole-path thinning on every measured reference (35/35). In **16 of 21 double references**, the full path also contains retained clicks at or after the cutoff. T-3654 computes the double statistic over the train with waveform edge exclusions. That aggregate cannot identify which historical pulses carried the signature.

This is a retrospective quality check using published waveform measurements. Track continuity in the software cannot verify the animal, distinguish overlapping sources on the same bearing or show that a double could have been recognised in real time. No new audio measurements or slope fits. The authors' broader deletion remains a sensitivity analysis. This linkage does not give a new estimate of the effect of neighbours on movement.

## Reproduce

Run from this branch with Python 3.10.10, NumPy 2.2.6 and PyArrow 19.0.1. Set `D` to a fresh scratch directory. Fetch both pinned trees without changing the checkout. The three T-3654 CSVs are checked by SHA-256 after newline normalization and trimming outer whitespace. Both manifests must agree on the release hashes. Only listed eligible recordings enter click reconstruction.

```sh
set -eu
parent=4efcb0e523c31b20e45f4644eeff8f677c972124
tick=9d5dc7fc38d65b86a8be23598beb30d580a48c88
mkdir -p "$D/base" "$D/clicks" "$D/tables"
git fetch --no-tags https://github.com/codeproger/whales2human.git "$parent" "$tick"
git -c core.autocrlf=false archive "$parent" experiments/next-way-elsewhere/forecasts experiments/next-way-elsewhere/inputs.csv experiments/next-way-elsewhere/odd-trains.csv experiments/whale-minutes/recordings experiments/whale-minutes/recorders.csv experiments/whale-minutes/days.csv experiments/adeon-coupling-files.csv experiments/silent-neighbour/left-out.csv | tar -x -C "$D/base"
git -c core.autocrlf=false archive "$tick" experiments/virginia-ticks/inputs.csv experiments/virginia-ticks/listed.csv experiments/virginia-ticks/results/listed-measured.csv | tar -x -C "$D/tables"
for n in VAC2018-510 VAC2019-510
do
  curl -fL "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$n.parquet" -o "$D/clicks/$n.parquet"
done
python -B experiments/virginia_links.py "$D/base" "$D/clicks" "$D/tables/experiments/virginia-ticks" > "$D/vx.txt"
diff -u experiments/virginia-links.txt "$D/vx.txt"
```

Credit @codeproger for both parent analyses, selection rules and measurements, @lemonleks for [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), the ADEON and AEON teams at the University of New Hampshire and JASCO, and the NOAA archive. [Source terms](https://github.com/codeproger/whales2human/blob/4efcb0e523c31b20e45f4644eeff8f677c972124/tools/whale-minutes.md). Existing T-1545, T-1863 and T-3112 exclusions carried forward. No redistributed sound or pulse tables.
