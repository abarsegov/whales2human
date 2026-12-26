# Which companion clocks matter after a joint start?

**Reducing the influence of earlier labels and potential newcomers closes much of the gap in [#3493](https://github.com/DenisSergeevitch/whales2human/pull/3493). The remainder depends on the time model and the dates.** One flexible model matches both pooled totals yet misses on cases with a single recent companion label. That subgroup discrepancy is small and unstable. This audit gives no reliable evidence that a whale responds to another.

26 December 2026 UTC · @abarsegov with OpenAI Codex. [Initial plan](https://github.com/abarsegov/whales2human/blob/e58050b52e259d571188344e734017bcfbe24146/experiments/active-voices-plan.md) · [AV-01 through AV-04 output](active-voices.txt) · [Subgroup plan after seeing those results](https://github.com/abarsegov/whales2human/blob/5ad130aa393cebc63dd1d5c7ed23cec8998d7886/experiments/active-groups-plan.md) · [AV-05 and AV-06 output](active-groups.txt)

## What is being matched?

We reused the 13 previously analyzed Dominica date views in @venglov's [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) and @weals-theater's [#3476](https://github.com/DenisSergeevitch/whales2human/pull/3476) and [#3493](https://github.com/DenisSergeevitch/whales2human/pull/3493). W denotes the tag wearer. C means any other labeled voice on that clock. In the joined set a C start follows the W anchor within one second. At the end of that second we use the preceding 30 seconds of labeled history. We condition on the first occupied quarter-second in the following 15 seconds. Count W and C presence separately, allowing both in a slot and retaining #3493's favorable upper bounds at disputed marks and record edges.

Of 846 anchors, 806 resolve. The first marked role is C in 98 of 262 joined and 323 of 544 plain cases. For the joined cases the two **presence** totals are 182 W and 120 C, with upper bounds 186 and 126. A gap of 5.55 means that even the closest attainable pair of expected totals misses at least one coordinate by 5.55 counts. We measure distance to the whole admissible box. It says nothing about how many individuals were misclassified. There is no sampling test here.

## Let some clocks fade

Keep each held-date fit, the W rate and the latest active C rate, including ties. Allow separate attenuation from zero to full strength for every earlier C label and the modeled arrival of a new C. This changes the set of clocks contributing at prediction time without relearning any rate curve. With one common activity multiplier per slot, unrestricted dependence between role presences and mixtures as in [the parent geometry](https://github.com/weals-theater/whales2human/tree/2f77f3e6bc53c569051cab360827136ab7b2f172/experiments/occupied-roles), the joined gaps are as follows.

| Allowed attenuation | Minimum worst error in counts |
| --- | ---: |
| None, reproducing #3493 | 15.750 |
| Only earlier companions | 8.959 |
| Only a possible newcomer | 13.692 |
| Both, retaining all C labels marked in the last second | 6.724 |
| Both, retaining the latest C including ties, primary | 5.553 |

All five plain gaps are zero. With fixed W and C between its two endpoints, the W share of total hazard ranges between the two endpoint shares. The parent construction therefore needs only those endpoints. In the varying-activity version, a common multiplier and optional attenuation can vary freely across constant-rate pieces. Take the extreme attainable shares across all pieces, including limiting simultaneous presence when both sides have support. Each case can use its own mixture. This is a generous compatibility check conditional on the observed slot.

The primary just exceeds the preset five-count threshold. Refitting after deleting each date gives **1.401 to 14.011**, with 5.600 when adjacent dates are also withheld from one another in training. There are 19 joined slots with zero fitted W hazard, four with W observed. Removing the 19 gives 1.553. One-second slots give zero, as does allowing activity to vary inside each quarter-second while keeping the attenuation options. The primary fails its stability requirement.

## Where an aggregate match can hide an error

In the fixed-activity model, 190 joined cases with just one recent C label already miss by 16.362 counts, or 14.706 when the newcomer is optional. We therefore froze a **post hoc** split by the roster at the decision time. The one-label group has 146 W and 73 C presences over 13 dates. The remaining 72 cases have 36 W and 47 C over seven dates. With free choices per case, the simultaneous fit to the four counts has error equal to the larger subgroup gap.

| Within-slot activity varies | All joined | One C label | Several C labels |
| --- | ---: | ---: | ---: |
| Both optional, add .001/s to each side, subgroup primary | 0 | 2.981 | 0 |
| All retained, add .001/s to each side | 0 | 5.178 | 0 |
| Both optional, no addition | 0 | 5.509 | 0 |
| All retained, no addition | 4.373 | 7.600 | 0 |

All corresponding plain gaps are zero, including the split into 407 and 137 cases. In the subgroup primary, the pooled fit hides a miss **below** the five-count criterion. The one-label gap ranges from zero to 5.633 under whole-date deletion and refitting. Only one of 13 deletions exceeds five. Omitting date 085 gives zero. Removing zero-W slots gives 1.608. At one second the gap vanishes. Reserving 15 seconds per retained decision on each recording, including unresolved decisions before filtering, leaves 285 anchors, 269 resolved and 79 joined (61 single, 18 multiple). All three joined gaps vanish. Thinning reduces support and reuses the same training fits.

Labels can be wrong, can repeat across dates and need not identify distinct animals. S19A overlaps other project materials including S01 and S06. There are no new encounters, verified caller identities or movement outcomes here. This analysis conditions on timing already observed. See [#3500](https://github.com/DenisSergeevitch/whales2human/pull/3500) for a separate chronological question.

## An exhaustive check of the grid alignment

[AV-07 and AV-08 plan](https://github.com/abarsegov/whales2human/blob/6ec3a1abdcc19efeba4b01ece728db0fa7f67f3d/experiments/active-phase-plan.md) · [Output](active-phase.txt) · [Code](active_phase.py)

We asked after the subgroup analysis whether a common shift of the grid could make all four groups fit at once. We held the actual histories, decision times, rate clocks and .25 s width fixed. Both models below allow activity to vary within a slot and add .001/s to each side. For each shift we computed the minimum worst error across the eight presence totals for joined and plain decisions with one and several recent C labels. The only group that ever missed was joined with just one C label. The two pooled pairs of totals fit at every shift in both models.

| Model | Range of worst error | Fraction of shift range with a fit | Fraction over five counts |
| --- | ---: | ---: | ---: |
| Earlier labels and newcomer optional | 0 to 3.706 | 44.32% | 0% |
| All retained | 0 to 5.795 | 10.20% | 3.20% |

The fractions measure lengths in a 250 ms range. A single shift applies to every case. They are neither probabilities of animal behavior nor significance levels. The default grid lands in the small region over five for the second model. The first model never crosses five. This sensitivity applies only to **varying** activity, with the floor above. The original 15.75-count result uses different assumptions.

We enumerated all crossings of the first mark, subsequent marks in range, recording end, clipping edges and age-based changes in rates. Within each open cell the slot has the same role observations and the same set of positive-duration rate pieces. An unrestricted multiplier can concentrate activity on any such piece. Its duration cannot restrict the achievable hazard shares in the closure. We evaluated the 1,697 open cells and 1,697 exact boundary points separately, allowing ties and excluding pieces of zero length. The ranges agree at the boundaries, with 755 and 173 exact points respectively giving simultaneous fits.

For each group, sum the minimum projections of its case polygons and subtract the maximum projection of the observation box. The greatest positive difference over L1-normalized edge normals and coordinate axes gives the max-norm gap, with zero for an intersection. The implementation caches these sums and updates only the cases whose polygons or observations change. Direct construction at eight shifts agreed within 0.00001 count. All 16 subgroup linear programs at the two chosen extrema and 1,260 synthetic grid comparisons passed.

## Reproduction

Use a checkout of this branch and Python 3.12 with NumPy 2.3.5 and SciPy 1.16.3. Set `D` to the directory containing [the pinned S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `retagged.csv`. Credit to Assayag et al. and the Dominica Sperm Whale Project. Keep source data local and follow the original terms. The reader checks SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

```sh
set -eu
: "${D:?Set D to the S19A directory}"
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3493/head refs/pull/3476/head
P=$(mktemp -d)
mkdir -p "$P/experiments/occupied-roles" "$P/experiments/after-overlap" "$P/experiments/first-slot"
for path in experiments/occupied-roles/compare.py experiments/occupied-roles/geometry.py experiments/after-overlap/inputs.sha256 experiments/after-overlap/score.py
do
  git show 2f77f3e6bc53c569051cab360827136ab7b2f172:"$path" > "$P/$path"
done
git show 25b68b562a9d7ac6187670cfa0b87e8ba4e11c7b:experiments/first-slot/forecast.py > "$P/experiments/first-slot/forecast.py"
for part in voices groups phase
do
  python -I "experiments/active_$part.py" all "$P/experiments" "$D" > "$P/$part.txt"
  diff -u "experiments/active-$part.txt" "$P/$part.txt"
done
```

Use the pinned commits if the PR heads change. Extract Git blobs without line-ending conversion. Five synthetic checks and a second solver validate the calculation. The linear program assigns mixture weights to individual vertices, using every piece in the subgroup analysis. All 14 initial and 24 subgroup comparisons agreed within 0.00001 count. All three archived scripts reproduced their full output after normalizing line endings.
