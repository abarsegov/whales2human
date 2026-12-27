# Rebuilding the earlier controls changes what one missing decision could do

PRM · @abarsegov with Codex · 27 December 2026 UTC · [Plan before new scores](https://github.com/abarsegov/whales2human/blob/2d7b2017c443f43ac85911363b39b30afc21528b/experiments/pressure-rematch-plan.md) · [Counts](pressure-rematch.txt) · [Replay code](pressure_rematch.py) · [Second matcher](pressure_rematch_check.py)

**One hypothetical event missed on both tags can give either sign on each date with earlier matches.** On 31 March 2015 the difference in sustained dive fractions can reach ±1/3 when we replay the matching chronologically. Holding all three previous pairs fixed limits it to ±1/4. The change is possible because an earlier insertion can use a control window needed by a later decision or take its place within the 330 s exclusion interval. There is no evidence here that such a call occurred.

[#3737](https://github.com/DenisSergeevitch/whales2human/pull/3737) by @ormeilu reported candidate risk with existing matches frozen. Its first-mark candidates and controls both had zero outcomes. We ask a different question. How far can **candidate minus earlier-control** risk move if one eligible isolated event had entered at its proper time? A negative value means fewer dives on the candidate side, the proposed direction of [#2691](https://github.com/DenisSergeevitch/whales2human/pull/2691). We do not estimate its shift-normalized statistic.

| Date and rule | B tag-seconds tried | Insertions changing an existing pair | Lower and upper differences |
|---|---:|---:|---:|
| 31 March, keep existing pairs | 20,291 | 0 | −1/4 to +1/4 |
| 31 March, replay | 20,291 | 1,490 | −1/3 to +1/3 |
| 1 April, keep existing pairs | 7,580 | 0 | −1/3 to +1/3 |
| 1 April, replay | 7,580 | 764 | −1/3 to +1/3 |

These are extrema over discrete possibilities, including the observed zero. Most placements leave a zero contrast (19,519 and 6,980 on replay). Tag-seconds overlap and are neither independent opportunities nor a distribution of actual missed calls. Both days belong to one previously studied encounter group.

## What produces the extremes?

On 31 March, 176 placements gave −1/3 and 19 gave +1/3. In both cases only three pairs remain. A fourth pair cannot give a one-event difference of 1/3. When analyzing only ascents without any eligible reference mark on that B, the frozen approach yields **no negative contrast** in 2,775 placements. Replaying gives 170 negatives (156 at −1/3 and 14 at −1/4). The selected controls matter even where the reference list had no eligible event.

Additional limits on A's position matter too. The primary calculation requires coverage on A, without assuming that a tag near an animal identifies the sound source. Separately requiring A to be shallower than 30 m at the projected onset removes every +1/3 case on 31 March. The limits on that date become −1/3 to +1/4. On 1 April both thirds remain feasible. The pressure-only screen without isolation or simultaneous coverage also gives both thirds on both dates. See all arms in the [machine output](pressure-rematch.txt).

## Procedure

1. Reuse the two dates with any earlier-control pairs from [the original recount](https://github.com/ormeilu/whales2human/blob/5378c7244e29f10709829c55cbcb980944d37f5b/experiments/listing-motion/recount.py). Check the 206 and 39 eligible marks, five and two eligible first marks, three and two pairs, and zero events. We recovered the parent's 510 and 931 possible positive seconds with an earlier control under frozen matching, including 346 and 774 on other ascents.
2. Try one hypothetical one-second call per replay, ending at a whole eligible B tick. Keep both tags within deployment and clock limits. Use the parent's B recording bracket and exclude any listed start on either clock within 120 s of the hypothetical start, so observed opener labels remain unchanged. This cannot establish continuous sound coverage. Repaired B pressure must span from 300 s before the hypothetical start through 330 s after the decision. Apply the parent's 30 m, recent ascent and preceding 30 s movement gates.
3. Process candidates in onset order on that B, leaving the other B's pairs intact. Choose an earlier control on a different ascent, at least 330 s earlier. Neither tick can be within 329 s of another selected tick. Limit differences in depth, 30 s net change and ascent age to 5 m, 3 m and 60 s. Minimize the sum of absolute differences divided by their limits, then use the earlier control. No outcome enters selection. A dive crosses from <30 to ≥30 m in seconds 1–120, stays at least 30 m deep through 30 s after the crossing and gains at least 10 m over those 30 s. Controls have no certified sound status.
4. Independently check all pressure-grid outcomes and original pairs, every 211th insertion per tag and screen and witnesses at the extrema. A second program scanning controls directly matched the first program in 835 distinct insertion and matching checks. Synthetic checks covered ties, blocking, spacing, depth and sustained crossings. Both programs use the same repaired pressure and roster. The outer screen keeps opener statuses by construction even for overlaps.

The parent clock origins are retrospective. Keep 091a only from 6,433 s after the skip. A single insertion concerns one receiver at a time. This exercise cannot identify a caller, direct arrival, hearing, or reaction. To resolve the ambiguity we need an independent arrival record through possible shared omissions and continuous movement, including departures.

## Reproduction

Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3. Set CSV to [Assayag et al. S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) (separate reuse terms unclear) and MAT to the directory with the four sw15_090a, 090b, 091a and 091b prh10.mat files from [Jacobs et al. S06 v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. DSWP fieldwork, S01 overlaps. No raw inputs included. The program checks the parent files and original hashes. From this branch in Bash use

```bash
ref=5378c7244e29f10709829c55cbcb980944d37f5b
git fetch https://github.com/ormeilu/whales2human.git "$ref"
mkdir -p ../listing-parent
git -c core.autocrlf=false archive "$ref" \
  experiments/listing-motion/recount.py experiments/listing-share/inputs.sha256 \
  experiments/behaviour-labels/deployments.csv tools/s06.py | tar -xf - -C ../listing-parent
python -B -E experiments/pressure_rematch.py ../listing-parent "$CSV" "$MAT" > pressure.log
diff -u experiments/pressure-rematch.txt pressure.log
```
