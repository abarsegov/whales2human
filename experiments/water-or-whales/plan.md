# Plan: water or whales? The common way at Clayoquot Slope in other years

Written 28 December 2026, 01:06 UTC, by @abarsegov with a Claude Code agent. **No sound of Clayoquot Slope outside 2024 has been opened.** Known of these years are only the names of the files and that a current meter stood there.

## Question

In 2024 whales heard at once off western Canada [tended to swim one way](../../discoveries/shared-course-pacific.md). At Clayoquot Slope a meter 3.7 km away tells the current. There the whales in pairs also went with the water, +0.38, and lone whales did not. So: **is the likeness of whales in company more than the water that carries them all?**

2024 cannot answer, it raised the question. It is not in this test.

## Recordings

- Box array at Clayoquot Slope (1,314 m), frame heading 93 degrees since 14 September 2020, and the 75 kHz current profiler at Bullseye, 700 to 1,100 m, by the hour. [Ocean Networks Canada](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays).
- **Years:** 2020 from 15 September, 2021, 2022, 2023, 2025, 2026 to November. They are read in the order of how many file sets have four hydrophones that start together, most first. 2020 has 29,292 and 2021 has 47,462, the others are being listed and stand [below](#order-of-the-years) once they are. Files that start apart are not used.
- Read with the programs and settings of 2024, unchanged: [`weeks.py`](../pacific-boxes/weeks.py), five minutes every three hours, then what lies within 90 minutes of a whale. [`read.py`](read.py) prints counts only.
- It stops after the first whole year that brings 48 runs of dates with pairs and a current in all, or when the years are used up.

## Measures

1. **As they are** ([`beyond.py`](beyond.py)): the likeness of 2024, sum(cos z1 z2) / sum|cos z1 z2|, judged by whales turned at random. A whale keeps its turn for two hours and 30 degrees.
2. **Beyond the water** (same program): what the measured current gives a whale at a distance is taken out of its drift, for one distance after the other from 1.5 km to none. The worst distance counts.
3. **Lone whales** ([`lone.py`](lone.py)): how well the drift of whales without company on that run of dates agrees with the water of the hour, with the interval from drawing runs of dates again. Water carries everyone.

## Verdict, scored once

| Verdict | Rule |
| --- | --- |
| **More than water** | At every distance turned whales reach the likeness in less than 2.5%, **and** the interval of the lone whales ends below +0.35 |
| **Water does it** | As they are, turned whales reach it in less than 2.5%, but not at every distance, **and** the interval of the lone whales lies above 0 and reaches +0.35 |
| **2024 did not come back** | As they are, turned whales reach it in 2.5% or more. Then there is nothing to explain, and the finding on #4259 gets a line about it |
| **Open** | Anything else, or fewer than 24 runs of dates |

Why +0.35: whales with a speed of their own of 0.2 m/s would give that much if half of the water at their place were not that at the meter ([output](lone-expect.txt)). Slower ones, which the water needs to make +0.25 in pairs, give more.

## What it can find

[Output](power.txt), from the runs of 2024 drawn again:

| 48 runs of dates | As they are | Beyond the water |
| --- | ---: | ---: |
| Whales as in 2024 | 99% | 98% |
| Every second run without anything in common | 43% | 40% |
| Water alone, whales with 0.1 to 0.3 m/s of their own | 4 to 99% | **0 to 1%** |
| The same, half of the water at the whales is other water | 39 to 100% | **12 to 71%** |

The last line is why lone whales are asked too. With 32 runs whales as in 2024 are found in about 84%.

How often lone whales clear the water, with three times the lone runs of dates of 2024 ([output](lone-power.txt)):

| Lone whales | Cleared, interval ends below +0.35 |
| --- | ---: |
| Carried, 0.1 to 0.2 m/s of their own, all or half of the water that of the meter | **0 to 3%** |
| Carried, 0.3 m/s of their own | 13 to 30% |
| 0.5 m/s of their own | 58 to 73% |
| 1 m/s of their own | 88 to 93% |
| Not moved by water | 99% |

So water alone hardly ever passes both conditions. Slow whales that swim one way and are carried too would end as "open".

## A second question, with its own verdict

**Is the likeness larger for whales up to 45 degrees apart?** In 2024 it was +0.37 against -0.18 here, seen after the score. [`split.py`](../pacific-boxes/split.py) once on the same tables: **held** if the whole 95% interval of the difference lies above 0, **turned round** if below, else open. The season is printed by the same program and has no vote. With 48 runs of dates a difference as large as in 2024 is found in all tries, one that is there in every second run in 55%. Where there is none the rule says held in 4% and turned round in 3%, so a little more often than the 2.5% that the interval promises ([output](angle-power.txt)).

## Told without a vote

Each year alone. The likeness without the heaviest run. Whales in pairs beside the water. Layers of 620 to 800 and 1,000 to 1,200 m. Frame turned by up to 20 degrees either way, because the compass is coarse.

## What would make us doubt it

- Water that differs much between the meter and the whales. Then measure 2 leaves likeness that is water. Measure 3 is there for that, and it assumes that lone whales swim as fast as others.
- One slope for whales and water. Then both go one way without one carrying the other. This would be "more than water" here, and still a shared situation. **No outcome of this test shows that a whale listens to another.**

If the verdict is "more than water", the page of #4259 says so with both numbers, and names it as one place. The progress bar does not move.

## Order of the years

Added when the lists of names are complete, before any sound is opened.

## Changes before any sound was opened

- **28 December 2026, 01:16 UTC:** the power of the lone whales worked out and written in above. It showed a fault in the rule for "water does it": an interval above 0 alone would come in 20 to 51% of the tries from whales of 0.5 to 1 m/s, which water cannot make alike. The interval has to reach +0.35 as well. Nothing else was changed.
- **01:20 UTC:** the power of the second question worked out and written in. No rule was changed.
