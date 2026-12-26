# Do other whales go the same way later, inside the Gulf of Maine? A plan for new whales, and what known ones say

Whales heard 12 to 90 minutes apart inside the Gulf tend to go the same way. Is that one whale heard again, or do other whales go that way too? [T-2311](../../discoveries/own-course.md) asked this with whales told apart by their pulses. Another whale's earlier course gave +0.27 there, but the widened interval, -0.14 to 0.67, reaches 0. **It stayed open.**

Now @lemonleks has [worked out how far these whales are](https://github.com/lemonleks/whales2human/tree/788f900dd6b/experiments/whale-distances). So whales too far apart to be one can be taken as two.

**On known whales the rule of the [plan](plan.md) held: +0.24 (0.06 to 0.41),** 914 pairs on 67 dates, where 0 means no relation and 1 always the same way. Without the pairs that T-2311 had compared it is +0.22 (0.06 to 0.38), 755 pairs. First scored it was +0.23 (0.05 to 0.40) with 925 pairs. Codex [found](https://github.com/abarsegov/whales2human/blob/d96a97973a7e37fa55712895491c3035502ded40/experiments/gulf-geometry.md) that 11 of them allow one whale after all, because we had read "no upper limit" wrongly. They are out now. **This is not a finding yet.** The recordings are known, the question had been asked of them before, and most of the whales are the same. **New whales decide,** through the same program with nothing changed.

## A mistake of ours

We wrote a [second plan](plan-pulses.md) with whales told apart by their pulses, and it seemed to hold too, +0.24 (0.02 to 0.44). **It is no test. All 634 pairs had been compared by T-2311 and its second look.** We had overlooked our own page. Two ways to count the same pairs give intervals on either side of 0, so they show how much hangs on the count and nothing more. Neither plan was changed, both have a correction on top.

## What the known whales say besides, all without a vote

- **Wrong distances.** Where another whale of the second recording could be the first one, only +0.13 (-0.12 to 0.36) is left, and +0.37 (0.19 to 0.55) where none could. One whale taken for two would look like that. Two things speak against it. Its pulses: of the pairs too far apart 5% have one spacing (9 of 168), of whales heard together, surely two, 6% (5 of 81). The spacing is clear for less than half of the whales. And geometry: 607 of the 914 pairs could be one whale if one of the two distances were wrong by enough, as Codex counted. The other 307 could not, and they are as alike, +0.21 (-0.03 to 0.44) against +0.23 (0.03 to 0.43). By themselves they are too few to be sure
- **A recorder that turns** would make whales on one side alike and whales on opposite sides unlike, by as much. For the pairs too far apart the two parts add up to +0.45 (0.06 to 0.83), a turn gives 0. [Made-up turns](turns.txt) agree, tried on the pairs of both plans together
- **Mostly less than an hour.** Half of the pairs are up to 22 minutes apart, nine in ten up to 57
- **Water** that flows one way for an hour or two, food and the habit of a group all fit. No listening is shown

## Commands

Python 3.11 with numpy and scipy. `distances.csv` is the [table of @lemonleks](https://github.com/lemonleks/whales2human/blob/788f900dd6b/experiments/whale-distances/distances.csv), SHA-256 `6820c3f0ce14d4`…, saved outside the repository.

```sh
python3 other_whales.py count distances.csv     # count.txt, also power and after
python3 other_whales.py score distances.csv     # score.txt, the plan. score-capped.txt is the first score, from commit 2def8a0944e
python3 overlap.py distances.csv                # overlap.txt, what had been asked before
python3 attacks.py distances.csv                # attacks.txt
python3 marks.py score distances.csv            # marks-score.txt, the second plan, no test. Also count and power
python3 together.py distances.csv               # together.txt
python3 turns.py distances.csv                  # turns.txt, some minutes
```

**For new whales, once:** `python3 other_whales.py score NEW distances.csv known-dates.csv`. The rule is that of the plan: the lower end of the interval above 0, and strangers as alike in at most 2.5% of tries. Less than 12 stretches' worth is not scored.
