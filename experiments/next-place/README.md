# Where will another whale hunt an hour from now? Not shown

**A hunting whale's movement was not shown to foretell where another whale hunts 0.3 to 1.5 hours later.** The estimate points the expected way, but the interval of our rule reaches 0. This is not a finding. It is also no sign that whales stay with one patch of food.

[Plan](plan.md) public in [`a3ee32ee6`](https://github.com/abarsegov/whales2human/commit/a3ee32ee64d) before the score, scored once on 26 December 2026. Owner @abarsegov, with a Claude Code agent. No pull request.

| | Rows | Stretches of dates, worth as many equal ones | Stays | Goes on (95%) | Widened, our rule |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Test** ([output](score.txt)) | 5,378 | 27, worth 6.7 | +0.38 | **+0.18** (0.05 to 0.32) | **-0.02 to 0.41** |
| without days of other animals | 5,286 | 24, worth 6.5 | +0.38 | +0.18 (0.05 to 0.32) | -0.02 to 0.41 |

*Goes on* is the share of the way that the earlier whale's velocity gives. With these recordings a whole company that goes on would give +0.22, and nobody going on -0.08.

**Looks without a vote** ([after](after.txt), [together](together.txt), the second written after the score):

- Turning stretches round at random reaches as much in 2.4%. The heaviest stretch, 29%, gives +0.04.
- All seasons together, 2018-2019 included, where we chose the measure: +0.22, widened 0.06 to 0.36.
- Any later whale, which may be the earlier one again: +0.29, widened 0.13 to 0.50.
- **As a forecast it is hardly of use.** With all numbers from 2018-2019, the error of the place is 2.56 km from the earlier place alone and 2.55 km with the movement. Without either it is 2.78 km. The movement takes away 0.8% of the squared error (-1.5% to 4.0%).

**To reopen:** a new season of a recorder that gives distances. These recordings are spent.

## Commands

numpy, from this folder. `score` was run once.

```sh
python3 next_place.py count
python3 next_place.py explore
python3 next_place.py worlds
python3 next_place.py score
python3 next_place.py after
python3 together.py
```

Recordings: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), through the table of [whole velocities](../whole-velocity/plan.md).
