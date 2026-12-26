# How much of the overlap split can a clock shift change?

[Earlier audit](overlap-offset.md) · [#3483 at 652cf081](https://github.com/aklto/whales2human/blob/652cf08155ad8f084a9630c5188109205b59a024/theories/failed/overlap-carry.md) · @abarsegov with OpenAI Codex · 26 December 2026. Exploratory, same recordings and known outcomes.

**With the original order and the same comparisons, the gap between the two overlap associations stays positive under every allowed shift.** This limits the control's value for distinguishing a timing rule from a constraint imposed by selection.

The first shift control allowed the set of comparisons to change, sometimes dramatically. Here I keep the **same** order of annotated starts and the **same** previous/current pairs in each unit. A positive split G means the association between consecutive overlap indicators is more positive when the changes use separate codas than when they share the middle coda. It does not require either association individually to be positive.

## One schedule at a time

Move one role's entire sequence in a recording by up to three seconds either way. Split this range wherever a start can change order, an exchange can break, an entry can cross the three-second limit, two clicks can cross the 1 ms screen or an overlap can end. Hold original onset ties together. Rebuild the comparison identifiers on each open interval wider than one nanosecond. Retain exactly matching lists. Keep the original placement too.

| Panel | Rows | Either flag mutable with order alone | Either flag mutable with same comparisons | Most mutable at once | Units admitting any change |
|---|---:|---:|---:|---:|---:|
| S01 development | 1,020 | 199 | 119 (11.7%) | 108 | 36/69 |
| S01 later | 207 | 84 | 27 (13.0%) | 26 | 11/30 |
| May | 147 | 33 | 25 (17.0%) | 19 | 8/13 |

“Either” counts a row if **some** allowed move changes its previous or current overlap, possibly different moves for different rows. The maximum column makes a single choice per unit. The exact-membership control has less freedom than the one-in-four threshold on both S01 panels. Repeating without screening with its own baseline gives 160/1,137, **65/247** and 25/147. The later panel then crosses that threshold.

For each unit take the minima and maxima of all eight cell counts. For the lower bound of an overlap rate use the smallest numerator and the largest count of nonoverlaps, and reverse these for the upper bound. For G take the worst combination of rate bounds. They need not be attained simultaneously.

[OO-08 plan](https://github.com/abarsegov/whales2human/blob/f82c7fd711cece39442184e4045d9c02fa268c3c/experiments/overlap-fixed-plan.md) · [enumeration](overlap_fixed.py) · [counts](overlap-fixed.txt)

## All schedules together

Allow every role to move up to 1.5 s in either direction. For ordered starts i then j the offset of i minus the offset of j cannot exceed the gap between their starts. Intersect these restrictions over the whole unit. Shortest paths give the bounds for the difference between each pair of roles. A linear program using every pair of starts and the original box constraints agreed on **566** directional limits.

For an outer bound I allow even threshold ties, drop the requirement to pass the other filters again, and let each original edge take either value whenever its offset range permits it. No new pairs are counted. This overstates what a single coherent timing change could accomplish. It leaves 202, 84 and 33 rows possibly mutable respectively. Every flip found in the one-role audit was inside this bound.

With exactly two annotated roles only the relative shift matters. Translating both schedules gives the same comparison intervals as moving just one. We can therefore replace the loose bounds in those units by the exact fixed-membership cell limits of OO-08. This retains the positive-width convention for alternatives. It does not identify two individual animals.

| Panel | Active units with two roles | Observed G | One role, original membership | Joint order-only bound | Joint bound with binary membership |
|---|---:|---:|---:|---:|---:|
| S01 development | 46/69 | 0.731 | 0.532 to 0.921 | 0.081 to 1.115 | 0.282 to 1.033 |
| S01 later | 24/30 | 0.736 | 0.642 to 0.963 | −0.467 to 1.480 | 0.386 to 1.052 |
| S04 May | 13/13 | 0.628 | 0.395 to 1.009 | 0.087 to 1.105 | 0.395 to 1.009 |

Thus a joint displacement preserving order and membership **cannot make G zero or negative** within this family. The last column even allows all units with more than two role labels to change the two flags on their original edges independently within the order-only bounds. It includes movements inconsistent across views of the same encounter. In the binary units, alternatives that exist only at isolated boundaries or on cells no wider than 1 ns are outside the calculation. This precision convention is analytic, unrelated to audio timing accuracy.

The bound concerns **G**, not the sign of either component or the fitted model's improvement. A control fixing the original comparisons cannot use a positive G alone as evidence for a reply rule. Free displacements, in contrast, change which comparisons are counted. Neither control tests independence of animals. Order and the schedules being held fixed could already encode interaction. A different kind of evidence would be a forecast issued before the return, with a denominator defined without observing whether the role actually returns.

[OO-09 plan](https://github.com/abarsegov/whales2human/blob/35f7ba9c01672f37271f9e93a7ad435fa37f9344/experiments/overlap-joint-plan.md) · [code](overlap_joint.py) · [all limits](overlap-joint.txt) · [OO-10 refinement after seeing the broad bound](https://github.com/abarsegov/whales2human/blob/9d2c001d0c860cf3a55f54e2ce11ce8599cdeb52/experiments/overlap-hybrid-plan.md) · [code](overlap_hybrid.py) · [output](overlap-hybrid.txt)

## Reproduce

Use the same data, versions and pinned parent extraction as [the main audit](overlap-offset.md#reproduce), then run the following from this branch.

```sh
for x in fixed joint hybrid
do
  python -I "experiments/overlap_${x}.py" all "$P/experiments" "$D" "$D" > "$P/$x"
  diff -u "experiments/overlap-$x.txt" "$P/$x"
done
```

We checked the timing partitions on constructed examples, evaluated another interior point in every changed admissible cell, and checked a changed state per mutable unit against a separate enumeration. All one-role changes were contained in the joint relaxation. Inserting exact binary limits tightened or preserved each cell bound and reproduced the original May interval. All three outputs were compared with a clean Git archive. Credit and input restrictions as in the [original plan](overlap-offset-plan.md).
