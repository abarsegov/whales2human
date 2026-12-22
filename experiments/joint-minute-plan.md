# 519493ff · Does another whale's buzz predict when feeding and an approach coincide?

Exploratory forecast after reading [#1091](https://github.com/DenisSergeevitch/whales2human/pull/1091). The 1,606 decisions and parent failures are known. No joint outcome counts inspected. On the same minute a whale could both begin a feeding buzz and move closer to another's recent foraging depth. An effect on the association of these actions is a different prediction from increasing either probability separately.

## Fixed cohort

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann and Miller (2025), 3S-2019-OPS teams. [Supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904) SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8. Link only. Same minutes as [this selector](https://github.com/aumkara/whales2human/blob/99a5e3581ea2e2e23699fdde06adb8f3d36a4936/experiments/norway_overlap.py) from @aumkara, SHA-256 69e98c85afcef82b855228a59428d3ee1a11dfd2bf724deae496b43588b7df6a. Intersect #160 and #163 on tag and UTC ms. Use their baseline mask, both continuous history requirements and endpoint availability. Record candidate and exclusion counts. Availability is retrospective, otherwise use only the prefix through t. No on-line or generalization claim.

| Hold out together | Tags | Expected decisions |
|---|---|---:|
| 2019-08-29 | 241a/b | 697 |
| 2019-09-01/02 | 244a and 245a | 208 |
| 2019-09-12 | 255b/c | 426 |
| 2019-09-16 | 259a/b | 275 |

One fold per complete deployment group across midnight and both directions, train on the other three. No duplicate devices, failed pressure or other tags. Reuse includes #160, #163, #318, #442, #906, #1006, #1091 and our minute-crossing checks. All spent, no tuning or new test animals.

## Decision and model

At first depth B(t), forecast jointly (i) B's BUZZ_pres in [t,t+60 s) and (ii) finishing at t+60 strictly closer to A's layer than at t. A's cue is #163's binary buzz mark in the last minute ending at least 60 s before t, layer is its two bounding depths' mean. Both depths ≥100 m and initial gap ≥50 m. No within-minute order asserted. Check rounded tag-on clocks and ±5 s relative clock stress, which is a sensitivity scale, not a drift estimate. Labelled wearer starts vs explicit zero, no silence inference. Sensor offset, direct path, caller credit, prey, masking, exposure and audibility are unresolved.

Fit ridge logistic marginals per fold, minimize total negative log likelihood plus 15 times squared standardized slopes (unpenalized intercept, population SD, equal training rows). Use a five-minute history ending at each anchor (A at cue start, B at t). Include depth, five signed depth changes, absolute last change, last and mean buzz and stroke counts/flags, three-minute change. Include signed gap, absolute gap, sign, B's last change projected toward the layer, and A's depth change and strokes in its cue minute. Use the same model for A's cue probability q **without** its buzz flag. Add that flag for both B probabilities p and r. Clip predicted probabilities at .001 and .999.

Fit a common log odds ratio in [−4,4] on training predictions by matching expected and observed count of joint successes, saturating if necessary. Given p,r and log odds ratio solve the unique 2×2 table with these margins. Compare that table to one adding **log(2) × (A flag − q)** to the log odds ratio. This doubles the relative odds ratio for buzz versus zero at matched context. It increases joint successes and joint failures on positive A surprises. It cannot change p or r. Also score a model omitting A's flag entirely, an own-history model with the supplied layer gap and projected movement, the opposite sign, an always positive half-step and a sham replacing only the interaction flag by the one three minutes earlier. Keep q and marginal probabilities fixed for sham and reversed updates.

## Decision and challenges

Primary loss is negative log probability of the realized cell, nats. Average equally over directions within each group then over groups. Report the change for the joint-success event alone (Brier), both actual A states, cells and group deletions. Require positive saving vs constant association in each group and overall vs own, no flag, reverse, constant half-step and sham. Require positive joint-success Brier saving and positive log saving where B was not already closing in the minute before t. Require actual log saving to exceed the 95th percentile of 999 rotations (seed 519493) of the residual A flag minus q within consecutive eligible minutes of each direction, independent offsets including zero. Keep fitted margins unchanged. Report movable support. This is a diagnostic, not a population p-value. Require ≥10 joint successes per group, both directions and both A states available in each group, otherwise inconclusive. Show the result when B was not closing on the last complete B minute before A's cue began. Audit row counts, normalized tables, unchanged marginal probabilities, and invariance to replacing held-out future values. Test a synthetic positive dependency, and check the new cell counts independently. No inference about hearing a call or deciding to follow.
