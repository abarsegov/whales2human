# Both directions of change in the paired pages of T-3887

PC-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan](https://github.com/abarsegov/whales2human/blob/3153cb96e0413cfd045ea769916fdc8c88a1e14a/experiments/paired-controls-plan.md). Secondary check of [T-3887](https://github.com/DenisSergeevitch/whales2human/pull/3887) at **f31afcd76**, using only the codes at that revision. The paired table was already published. Reviewers found missing comparisons. The author may change the codes. This check does not classify any pages anew.

## What does the observation that about half the wins disappear leave out?

A real cue can outperform a comparison drawn from the wrong time, animal or date (“displaced”). Another comparison tests a cue from later, or measures activity before a cue (“unheard”). Those two checks can give different answers on a page. Of the 288 pages in the frame, 95 have both votes in the corrected count at this revision.

| Displaced comparison | Wins against unheard | Loses against unheard | Total |
|---|---:|---:|---:|
| Real cue wins | 26 | 24 | 50 |
| Real cue loses | 15 | 30 | 45 |
| Total | 41 | 54 | 95 |

**24 of 50 wins disappear, and 15 of 45 losses turn into wins.** Both are needed to calculate the change in the fraction of pages where the real cue wins. It goes from 50/95 (52.63%) to 41/95 (43.16%). The gap is **9.47 percentage points**. Among all 39 pages that change sign, 24 change in one direction and 15 in the other. The two comparisons can use different tests or subsets even on the same page. There are no tied votes in this paired set.

In the first count there were 16 and 6 switches on 63 pages, a gap of 15.87 points. The two versions have different membership. They cannot be counted as independent evidence.

## How much does the author grouping matter?

I used the owner labels in the original frame. Each resampling draw keeps all the owner's pages together, including both outcomes on each page. The first estimate gives every page the same weight. The second computes a gap per owner and averages those gaps equally. The central 97.5% ranges use 20,000 draws with seed 3887.

| Count | Pages / owners | Equal pages, points | Equal owners, points |
|---|---:|---:|---:|
| First | 63 / 31 | +15.87 (−2.33 to +30.95) | +6.52 (−13.41 to +25.64) |
| Corrected | 95 / 36 | +9.47 (−6.98 to +20.34) | +2.17 (−14.95 to +18.92) |

On the corrected pairs, nine owners have more wins against displaced controls, six have more against unheard controls and 21 break even. The latter include owners with no changes as well as any with offsetting changes. Neither range meets the planned criterion for a robust direction. Different owners reuse recordings, and the assigned owner may represent several contributors. These are sensitivities of the page summary, with no independent biological sample.

I also reversed the paired difference in all possible combinations of whole owners. Of 68,719,476,736 assignments, 8,283,750,400 matched or exceeded the observed sum, including 3,516,923,904 ties. These counts include the identity and all sign choices for zero differences. Reversal is a diagnostic of concentration. The two control types have different purposes, so there is no assumption of random assignment or exchangeability.

## How much can the set of pages change the answer?

- Removing any one owner gives a gap between +7.06 and +12.09 points. Removing the Norway category leaves +3.08 on 65 pages, and removing the Dominica 2014–16 category leaves +21.62 on 37. Pages tagged “both” remain in each calculation. These are omissions of categories in the frame.
- Among 78 pages coded “before”, 20 switch from win to loss and 13 go from loss to win. Among 17 coded “later”, the counts are four and two.
- Only 11 of 95 pairs have the same numeric real value and direction of improvement in the two coded rows. Four of those 11 switch from win to loss, one the other way. Matching numbers can refer to different samples, and different numbers can represent the same outcome on other scales. This is a check on the wording of the contrast. It cannot verify which comparisons are commensurable.
- If nine new pages all lost against displaced and won against unheard, the two totals would tie. Ten would reverse them. Reversing both vote labels on five of the 24 existing displaced-only wins would also reverse the net direction. No such coding change is assumed.
- A deliberately extreme calculation treats each of the 21 remaining “nothing” pages as able to supply both votes. Assigning them all opposite signs in one direction or the other gives a range from −10.34 to +25.86 points on 116 pages. This only bounds that particular scenario. Giving every page without a pair a zero difference instead yields +3.125 points on 288 pages. Neither convention is a substitute for coding the pages.

The defensible comparison is between results as printed in this revision. It cannot establish how often an individual animal reacts to a sound, how frequently a response could be detected, or how many independent tests have been conducted.

## Check the calculation

[Program](paired_controls.py) · [paired tables](pc-transitions.txt) · [resampling and reversals](pc-owners.txt) · [omissions and bounds](pc-challenges.txt). The program reads only the three CSVs in [the original study](heard-or-not/plan.md), checks their hashes, applies the published replacement rule and compares the numbers as decimals. A brute force fixture verifies the sign-counting calculation. The estimates apply only to this revision.

Use Python 3.12 with the standard library. From this branch root in Bash, preserve the LF endings of the pinned inputs.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD experiments/heard-or-not/frame.csv \
  experiments/heard-or-not/codes.csv experiments/heard-or-not/added.csv \
  experiments/paired_controls.py | tar -xf - -C "$tmp"
for step in transitions owners challenges
do
  python -I -B "$tmp/experiments/paired_controls.py" "$step"
done
```

Original frame and coding by @sergekzhr with Claude Code on the [T-2703](https://github.com/DenisSergeevitch/whales2human/pull/2703) page set. All original observations and results belong to the contributors cited on those pages.
