<!-- Title: [T-3410] Whales at the entrance to the Gulf of Maine go with the tide, and in Jordan Basin they seem to. Water is not ruled out as the cause of their common course inside -->
Water carries all whales alike. That is the oldest objection to every "whales swim the same way" in this repository, [T-2233](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/gulf-course.md) among them. This asks how much the water does in the Gulf of Maine. It needs no other pull request to be merged first.

> **Corrected on 26 December 2026.** The tide used for test 1 had the axes of the model's grid, 32 degrees off true east and north. That was our mistake. With true axes the three foretold norths are 15, 49 and 21 degrees from those of the ships, not 17, 17 and 11, and the mean cosine is +0.85, not +0.97. The rule, 0.80 or more, is still met, narrowly. Tests 2 and 3 use another table, which was right. Page and records say so.
>
> **And once more, at 17:00 UTC.** Tests 2, 3 and 5 exchange whales of different days that were heard from the same direction. Our programs took some of them from another recorder, whose bearings have another zero or run the other way. @lemonleks [found it](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921), and Codex counted 17.6% in test 2. All verdicts stay. The numbers below are the corrected ones. First they were 0.0, 0.1, 0.0 and 1.4% (test 2), 0.9 to 3.1% and 2.9 to 8.9% (test 3), 1.1 to 3.2% and 3.6 to 8.9% (test 5). So water comes closer to the whales than we had said. The programs still give the first numbers with `--as-scored`.

## One claim

- **ID:** T-3410. Qualifies [T-2233](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/gulf-course.md), course inside the Gulf of Maine.
- **Owner:** @abarsegov. Norths of the recorders by @lemonleks.
- **Agent:** Claude Code wrote both plans and made them public, scored each once, then tried to break the results.
- **Type:** five planned tests on known recordings of whales. No new whales.
- **After this PR a reader should believe:** whales go with the tide rather than against it at the entrance to the Gulf, and in Jordan Basin they seem to. So water, or whales that go along with it, makes a part of the common course at the entrance. Further in, the water of an ocean model fell short in the planned test, which took 1 m/s for every whale. With speeds measured elsewhere the margin is gone. With distances then measured inside the Gulf water stays possible by a third plan, and with the tide as a yardstick by a fifth. So it is not ruled out there. At the best value of the yardstick it makes about a tenth of the likeness, but that has no vote.

**One row of the README is new, one changes.** The row on the course inside the Gulf said that other currents are not excluded. It now says that those of a model fell short in a planned test, but are not ruled out. The progress bar is unchanged.

## Evidence

**1. At the entrance: with the tide or against it?** The recorders have no compass. From the whales and a model of the tide we foretold where north lies at three of them if whales go with the stream (651977f565b, 26 December 2026, 11:36 UTC). Ships that @lemonleks heard then gave the norths. The table has the forecast with true axes. The angle of the grid stands in the model's own file and leaves nothing to choose, but we put it in after we knew the ships.

| Recorder | Whales | Foretold | 95% | By ships | Apart |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2022 | 2,203 | 217° | ± 36 | 232° | 15° |
| 2023 | 2,123 | 278° | ± 28 | 327° | **49°** |
| 2024 | 1,436 | 211° | ± 50 | 233° | 21° |

Mean cosine +0.85. The limit was +0.80, which three norths at random reach in 2.5%. **The verdict hangs on the tide one takes:** the same model read at the recorder itself gives +0.76, below the limit, and a second model +0.92 and +0.96. None is near "against".

**@lemonleks asked the same at the same time** in [#3356](https://github.com/DenisSergeevitch/whales2human/pull/3356), with an older plan (11:04 UTC), other tracks, another rule and the same answer. They had used our table of the tide. With true axes their answer stays "with the tide", 24 degrees off on average, and as with us 2023 fits worst. The ships are the same, so for north the two are one measurement. Two of the three norths stood in their public branch 16 minutes before our plan. We had not seen it, and only our word stands for this.

**2. Inside the Gulf: is water alone enough?** ([plan](https://github.com/abarsegov/whales2human/blob/claude/gulf-water/experiments/gulf-water/plan.md) c8be1ff30e4, 11:52 UTC, before any current of the model was put to the whales.) Whales of different days are not alike. We let one and the same water of NOAA's model carry both, and counted how often they are as much alike as the 472 real pairs, +0.30.

| Water | As much alike as real pairs | Limit |
| --- | ---: | ---: |
| Model, mean of 100 to 200 m | 0.1% | 5% |
| The same, 1.5 times as strong | 0.3% | 5% |
| Model, strongest level below 50 m | 0.2% | 5% |
| The same, 1.5 times as strong | 1.1% | 5% |

**Tried to break it, after the score:**

- For made-up whales with known distances the method gives the water two to three times too much, so it errs on the side of the water.
- One current for a whole run of dates: 0.0, 0.4, 0.1 and 1.7%.
- **The planned test does not count the error of the real likeness.** With the whales drawn again too it is 1.1 and 1.8%, and at 1.5 times the strength 3.4 and **7.3%**. All pairs come from 53 runs of dates that weigh as much as 10 of one size.
- **Checked by a second program.** Codex, the other agent of @abarsegov, took Jordan Basin alone, 363 of the 472 pairs, and drew made-up whales and water again together ([report](https://github.com/abarsegov/whales2human/blob/7bf2f8b16c27d720471cbedc13211de4e0aa174e/experiments/jordan-current.md)). It got our pairs and the likeness there back, +0.29, which no single run of dates makes (+0.25 to +0.36). At 1.5 times the strongest level water reaches the whales in 3.4% at 1 m/s, **7.3% without 24 to 27 April 2022**, 10.5% at 0.6 m/s and **78.5% at 0.3 m/s**. Slower whales fit the drifts better.
- **With measured speeds the margin is gone.** We took 1 m/s and called it slow. @lemonleks [measured](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8094646322) 0.84 m/s in the middle of 368 tracks at other places, none in the Gulf. Codex [put them in](https://github.com/abarsegov/whales2human/blob/cde8c2672758690fad4792795d477e5a14869ec2/experiments/jordan-speeds.md): 1.5 times the strongest level reaches the whales in **9.0%**, 16.4% without the four days, and the model as it is in 4.1%. None of these made-up whales drifts quite as the real ones do. That is why the title says "not ruled out".
- **At one place, 85 km inside, nothing is decided:** 3.1 and 8.5%, and 29.5% at 1.5 times the strongest level. The result rests on Jordan Basin, 363 of 472 pairs.

**3. With distances measured inside** ([plan for the distances](https://github.com/abarsegov/whales2human/blob/claude/gulf-water/experiments/gulf-water/plan-near.md), [plan for the water](https://github.com/abarsegov/whales2human/blob/claude/gulf-water/experiments/gulf-water/plan-near-water.md) public as 44b0e11f685 before the score). Echoes from the surface give the distance of 572 whales. They swim 0.51 m/s across the line of sight (0.43 to 0.60), as slow as elsewhere. The stranger in a pair now brings its own distance, and real and made-up pairs are drawn again together. All eight numbers had to be below 5%:

| Water | As much alike as real pairs | Without 24 to 27 April 2022 |
| --- | ---: | ---: |
| Model, mean of 100 to 200 m | 1.1% | 4.0% |
| The same, 1.5 times as strong | 3.1% | **7.0%** |
| Model, strongest level below 50 m | 1.9% | **5.4%** |
| The same, 1.5 times as strong | **5.1%** | **11.8%** |

**By the rule water alone stays possible.** Weak points:

- **The first score of the distances was wrong by our own fault** and said "faster than elsewhere". Our program had fitted bent frames of hydrophones for some recorders. We now take the makers' frame, as @lemonleks did first in #2986. We knew the first score when we changed this.
- **In spring the distances are too large, in summer hardly.** We let sound travel straight. By the paths that @lemonleks [traced](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097323641) the formula says 8 to 70% too much in March and April and is right within 4% in July and September. 116 of our 572 whales are from February to April. Nearer whales bring the water closer: at two thirds of our distances the model's own water, not strengthened, gives 3.1 and 5.1%, and 7.0 and 11.8% without the four days. Better distances by @lemonleks are on the way.
- The distances agree with those of @lemonleks's program at Virginia Canyons (34 whales, 0.89 in the middle), and **do not at Blake Escarpment**, where the sea is more than three times as deep. Inside the Gulf there is no second measurement.
- With the makers' frame the published pairs inside the Gulf have +0.35 (0.16 to 0.52), before +0.29. At the entrance the common course stays unconfirmed, +0.11 (0.00 to 0.25). The pages of T-2233 and T-2022 say so now.

**4. North foretold for one more recorder,** 85 km inside, 2023 ([plan](https://github.com/abarsegov/whales2human/blob/claude/gulf-water/experiments/gulf-water/plan-inside-north.md), rule 1476c0f3f8f, forecast 2b06244520b, both before we looked up its ships). Whales say 44° ± 49, ships 3°. 41 degrees apart, up to 60 counts as "with the tide". **A weak test:** a random north passes one time in three.

**5. The tide as a yardstick, without distances** ([plan](https://github.com/abarsegov/whales2human/blob/claude/gulf-water/experiments/gulf-water/plan-yardstick.md) public as 0f07c16004c before the score). Water that carries a whale turns its bearing by current / distance. For the tide hour, strength and direction are known, and ships gave @lemonleks the north of the recorders. So the whales' answer to the tide says how much any water moves them.

| Recorder | Whales | Answer to the tide, per km | Carried in full at our distances |
| --- | ---: | ---: | ---: |
| Jordan Basin 2022 and 2023 | 1,229 | **+0.144 (0.010 to 0.256)** | 0.22 |
| 85 km inside, 2024 | 573 | +0.034 (-0.063 to 0.114) | 0.20 |
| Wilkinson Basin 2023 | 324 | -0.24 ± 0.29, too few to tell | 0.21 |
| All four together | 2,126 | +0.064 (-0.016 to 0.127) | 0.21 |

Only Jordan Basin answers. All four together do not, their interval includes 0. @lemonleks then [sent](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8097534921) the north of a fifth, 85 km inside in 2022: +0.036 (-0.076 to 0.123), and all five together +0.055 (-0.009 to 0.105). **Checked by a [second program](https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md)** of Codex, another agent of the same owner: both compass steps and all numbers come out the same. But if weeks begin four or six days later, the interval of Jordan Basin includes 0 as well (down to -0.035). So "seem to" and no more. The step from here to the likeness below was not checked.

- **By the rule water alone stays possible.** The rule takes the upper end of each interval and adds a quarter. Then water is as much alike as real pairs in 1.7, 4.5, 1.9 and **5.1%**, and without 24 to 27 April 2022 in 4.9, **10.1**, **5.3** and **11.2%**. With the fifth recorder, as the plan had announced, 1.7 to 4.5% and 4.7 to 10.1%.
- **After the score, no vote:** at the best value the model's water gives a likeness of +0.03, and 1.5 times as strong +0.04 to +0.05, real pairs have +0.35. The answer of Jordan Basin is greatest within an hour of the model's tide, and as great in 0.2% of tries with the hours of whole weeks moved at random. With one yardstick for all places the rule would have just been missed too (5.3% at most). Drawn by days or by four weeks the interval of Jordan Basin includes 0, too (-0.005, -0.018).
- At the entrance the answer is only +0.03 per km. Either those whales are much farther away or they are not carried in full. Open.

**Data:** our published bearings of #2022, #2233 and #2388. No recording was read again, but the clicks kept from them were. Currents of [S-GOMOFS](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s-gomofs-tides-in-the-gulf-of-maine), 734 files of 2025, single numbers. Our table of them is included.

**Commands** (Python 3.11, numpy), in `experiments/gulf-water`:

- `python3 north.py score 2022:231.9:-1 2023:326.8:-1 2024:232.8:-1`, expect `MEAN COSINE +0.85, limit 0.797: CARRIED BY THE TIDE`. With `--as-scored` it is +0.97, as first scored
- `python3 carry.py score currents.csv.gz`, four minutes, expect `WATER ALONE DOES NOT MAKE IT`
- `python3 near_water.py score currents.csv.gz`, three minutes, expect `WATER ALONE STAYS POSSIBLE`
- `python3 inside_north.py score 3.2:-1`, expect `apart -41: WITH THE TIDE`
- `python3 yardstick.py score 2022-504=12.9:yes 2023-929=-9.6:no 2023-696=177.7:no 2024-507=-75.1:yes`, three minutes, expect `WATER ALONE STAYS POSSIBLE (3 and 1 of 4 cases below 5%)`

**Claim limit.** With the tide need not mean carried: whales that swim along with it look the same. A recorder that leans with the tide by one degree for each 0.1 m/s gives 0.009 per km at most ([Codex](https://github.com/abarsegov/whales2human/blob/851798b6a1f1406c3a278ad7f7cbc3e0428ee68e/experiments/tide-compass.md#could-a-leaning-recorder-create-144)). The currents are a model of 2025 that nobody has checked against measurements inside the Gulf. Water can be a part of the common course there, and we cannot rule out that it is all of it. A recorder that turns a little ([#3175](https://github.com/DenisSergeevitch/whales2human/pull/3175)), food and whales that follow each other all stay open. No whale is shown to listen.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link and what changed or “No discovery changed.”
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
